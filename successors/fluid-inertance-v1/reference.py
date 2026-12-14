"""Separate dimensional-flow 3/8 RK4 and directly integrated slosh equations."""

from fractions import Fraction as F
import math


def parameters(slot, guard, tau, ratio, source_reference):
    base = source_reference.parameters(slot, guard)
    c = slot['case']['config']; g = c['geometry']
    head = float(c['plenum_pressure_Pa_abs']) - float(c['consumer']['minimum_pressure_Pa_abs'])
    head += base['rho'] * 9.80665 * (base['m0'] / (base['rho'] * base['area']) + base['eta0'] - float(g['pickup_height_m']))
    return {**base, 'case': slot['case'], 'config': c, 'R': float(c['resistance_Pa_s2_kg2']),
            'head0': head, 'J': float(ratio) * float(tau) * head / base['q0'],
            'tau': tau, 'duration': float(tau), 'ratio': float(ratio),
            'cp': float(c['fluid']['heat_capacity_J_kgK']),
            'back': float(c['consumer']['minimum_pressure_Pa_abs'])}


def integrate(slot, guard, tau, ratio, settings, source_reference, rate):
    p = parameters(slot, guard, tau, ratio, source_reference); case = p['case']; c = p['config']
    dt = F(str(case['sample_period_s'])); horizon = dt * len(case['boundary']); end = min(horizon, p['command'] + tau)
    cuts = sorted({p['command'], end} | {j * dt for j in range(len(case['boundary']) + 1) if p['command'] < j * dt < end})
    limits = [-math.log(float(1 - (t - p['command']) / tau)) if t < p['command'] + tau else settings['log_cutoff'] for t in cuts]
    last = limits[-1]; points = {0., last, *limits}
    points |= {last * j / settings['log_checkpoint_divisions'] for j in range(1, settings['log_checkpoint_divisions'])}
    points |= {s for j in range(1, settings['physical_checkpoint_divisions']) if (s := -math.log1p(-j / settings['physical_checkpoint_divisions'])) < last}
    points = sorted(points)
    # q, outflow, temperature, credit, heat, enthalpy, work, line, valve, eta, v
    y = [p['q0'], 0., p['T0']] + [0.] * 6 + [p['eta0'], p['v0']]
    samples = []; steps = 0
    for index, (left, right) in enumerate(zip(limits, limits[1:])):
        boundary = case['boundary'][min(len(case['boundary']) - 1, int(cuts[index] // dt))]
        target = -float(c['geometry']['length_m']) * float(boundary['acceleration_x_m_s2']) / (2 * 9.80665)
        def rhs(s, value):
            q, out, temp = value[:3]; mass = p['m0'] - out; u = math.exp(-s); clock = p['duration'] * u
            if min(q, mass) <= 0: raise ValueError('positive reference column state lost')
            head = float(c['plenum_pressure_Pa_abs']) - p['back']
            head += p['rho'] * 9.80665 * (mass / (p['rho'] * p['area']) + value[9] - float(c['geometry']['pickup_height_m']))
            loss = p['R'] * q * q + p['K'] * (q / u) ** 2
            heat = float(boundary['heat_W']) - float(c['UA_W_K']) * (temp - float(boundary['ambient_temperature_K']))
            acceleration = -2 * float(c['damping_ratio']) * math.sqrt(p['frequency2']) * value[10] - p['frequency2'] * (value[9] - target)
            return [clock * (head - loss) / p['J'], clock * q,
                    clock * heat / (p['cp'] * mass), clock * min(q, float(boundary['demand_kg_s'])),
                    clock * heat, clock * q * p['cp'] * temp, clock * head * q / p['rho'],
                    clock * p['R'] * q ** 3 / p['rho'], clock * p['K'] * q ** 3 / (u * u * p['rho']),
                    clock * value[10], clock * acceleration]
        local = [s for s in points if left <= s <= right]
        for i, s in enumerate(local):
            if i:
                start = local[i - 1]; count = max(1, math.ceil(rate * (s - start))); step = (s - start) / count
                for j in range(count):
                    t = start + j * step
                    a = rhs(t, y)
                    b = rhs(t + step / 3, [v + step * d / 3 for v, d in zip(y, a)])
                    cc = rhs(t + 2 * step / 3, [v + step * (-aa / 3 + bb) for v, aa, bb in zip(y, a, b)])
                    d = rhs(t + step, [v + step * (aa - bb + dd) for v, aa, bb, dd in zip(y, a, b, cc)])
                    y = [v + step * (aa + 3 * bb + 3 * dd + ee) / 8 for v, aa, bb, dd, ee in zip(y, a, b, cc, d)]
                    steps += 1
            u = math.exp(-s); mass = p['m0'] - y[1]
            head = float(c['plenum_pressure_Pa_abs']) - p['back'] + p['rho'] * 9.80665 * (mass / (p['rho'] * p['area']) + y[9] - float(c['geometry']['pickup_height_m']))
            point = {'log_opening': s, 'scaled_flow': y[0] / (p['q0'] * u), 'relative_time_s': p['duration'] * -math.expm1(-s),
                     'opening': u, 'mass_kg': mass, 'temperature_K': y[2], 'eta_m': y[9], 'velocity_m_s': y[10],
                     'flow_kg_s': y[0], 'head_Pa': head, 'valve_inlet_pressure_Pa_abs': p['back'] + p['K'] * (y[0] / u) ** 2,
                     'column_kinetic_J': p['J'] * y[0] ** 2 / (2 * p['rho']),
                     **dict(zip(('outflow_kg', 'credited_mass_kg', 'net_heat_J', 'outflow_enthalpy_J', 'head_work_J', 'line_dissipation_J', 'valve_dissipation_J'), [y[1], *y[3:9]]))}
            if not samples or s != samples[-1]['log_opening']: samples.append(point)
    return {'final': samples[-1], 'checkpoints': samples, 'log_steps': steps,
            'inertance_m_inv': p['J'], 'initial_kinetic_J': p['J'] * p['q0'] ** 2 / (2 * p['rho'])}
