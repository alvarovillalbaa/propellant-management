"""Separate explicit-midpoint ODE and pressure-root controls; no primary import."""
from fractions import Fraction
import math


def parameters(slot, guard):
    c = slot['case']['config']
    command = Fraction(guard['closure']['time_exact'])
    seed = [r for r in guard['segments'] if Fraction(r['time_exact'][1]) == command
            and Fraction(r['flow_kg_s_exact']) > 0][-1]
    center = lambda box: float(sum(map(Fraction, box)) / 2)
    rho = float(c['fluid']['density_kg_m3'])
    area = float(c['geometry']['width_m']) * float(c['geometry']['length_m'])
    m0 = float(Fraction(seed['mass_after_kg_exact']))
    eta0, v0 = map(center, seed['state_after'])
    q0 = float(Fraction(seed['flow_kg_s_exact']))
    h0 = float(c['plenum_pressure_Pa_abs']) - float(c['consumer']['minimum_pressure_Pa_abs'])
    h0 += rho * 9.80665 * (m0 / (rho * area) + eta0 - float(c['geometry']['pickup_height_m']))
    k = h0 / (q0 * q0) - float(c['resistance_Pa_s2_kg2'])
    length = float(c['geometry']['length_m'])
    frequency2 = 9.80665 * (math.pi / length) * math.tanh(
        (math.pi / length) * float(c['geometry']['height_m']) * float(c['fill_fraction']))
    return {'m0': m0, 'T0': center(seed['temperature_after_K']), 'eta0': eta0,
            'v0': v0, 'q0': q0, 'K': k, 'rho': rho, 'area': area,
            'frequency2': frequency2, 'command': command}


def pressure_root(head, opening, line, valve):
    """Bisection of the dimensional pressure residual, distinct from sqrt flow."""
    if valve <= 0 or line < 0 or not 0 <= opening <= 1:
        raise ValueError('positive passive pressure-root domain required')
    if head <= 0 or opening == 0:
        return 0.
    coefficient = line + valve / opening ** 2
    lo, hi = 0., 1.
    while coefficient * hi * hi < head:
        hi *= 2
    for _ in range(70):
        mid = (lo + hi) / 2
        if coefficient * mid * mid < head:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def integrate(slot, guard, tau, subdivisions):
    c = slot['case']['config']; case = slot['case']; p = parameters(slot, guard)
    if p['K'] <= 0:
        raise ValueError('nonpositive inferred passive valve resistance')
    cp = float(c['fluid']['heat_capacity_J_kgK'])
    line = float(c['resistance_Pa_s2_kg2'])
    y = [p['m0'], p['T0'], p['eta0'], p['v0']] + [0.] * 7
    dt = Fraction(str(case['sample_period_s']))
    end = min(dt * len(case['boundary']), p['command'] + tau)
    cuts = sorted({p['command'], end} | {j * dt for j in range(len(case['boundary']) + 1)
                                       if p['command'] < j * dt < end})
    last_flow = 0.
    for left, right in zip(cuts, cuts[1:]):
        b = case['boundary'][min(len(case['boundary']) - 1, int(left // dt))]
        h = float(right - left) / subdivisions
        offset = float(left - p['command'])

        def derivative(time, state):
            mass, temp, eta, vel = state[:4]
            opening = max(0., min(1., 1 - (offset + time) / float(tau)))
            if time >= float(right - left) and right == p['command'] + tau:
                opening = 0.
            head = float(c['plenum_pressure_Pa_abs']) - float(c['consumer']['minimum_pressure_Pa_abs'])
            head += p['rho'] * 9.80665 * (mass / (p['rho'] * p['area']) + eta - float(c['geometry']['pickup_height_m']))
            q = 0. if opening == 0 or head <= 0 else math.sqrt(head / (line + p['K'] / opening ** 2))
            heat = float(b['heat_W']) - float(c['UA_W_K']) * (temp - float(b['ambient_temperature_K']))
            target = -float(c['geometry']['length_m']) * float(b['acceleration_x_m_s2']) / (2 * 9.80665)
            acceleration = -2 * float(c['damping_ratio']) * math.sqrt(p['frequency2']) * vel - p['frequency2'] * (eta - target)
            valve_power = 0. if opening == 0 else p['K'] * q ** 3 / (p['rho'] * opening ** 2)
            return [-q, heat / (cp * mass), vel, acceleration, q,
                    min(q, float(b['demand_kg_s'])), heat, q * cp * temp,
                    q * max(head, 0.) / p['rho'], line * q ** 3 / p['rho'], valve_power]

        for j in range(subdivisions):
            d0 = derivative(j * h, y)
            middle = [value + h * rate / 2 for value, rate in zip(y, d0)]
            dm = derivative((j + .5) * h, middle)
            y = [value + h * rate for value, rate in zip(y, dm)]
        last_flow = -derivative(float(right - left), y)[0]
    names = ['mass_kg', 'temperature_K', 'eta_m', 'velocity_m_s', 'outflow_kg',
             'credited_mass_kg', 'net_heat_J', 'outflow_enthalpy_J',
             'head_work_J', 'line_dissipation_J', 'valve_dissipation_J']
    return {**dict(zip(names, y)), 'flow_kg_s': last_flow}

