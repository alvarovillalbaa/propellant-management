"""Quasi-steady pressure/area flow with exact oscillator and RK4 inventories."""
from fractions import Fraction as F
import math

G = 9.80665
FIELDS = ('mass_kg', 'temperature_K', 'outflow_kg', 'credited_mass_kg',
          'net_heat_J', 'outflow_enthalpy_J', 'head_work_J',
          'line_dissipation_J', 'valve_dissipation_J')


def midpoint(box):
    lo, hi = map(F, box)
    if hi < lo or hi - lo > F('1e-18'):
        raise ValueError('source numerical box exceeds registered midpoint domain')
    return float((lo + hi) / 2)


def active_seed(guard):
    if guard['closure'] is None:
        return None
    end = F(guard['closure']['time_exact'])
    matches = [r for r in guard['segments']
               if F(r['time_exact'][1]) == end and F(r['flow_kg_s_exact']) > 0]
    return matches[-1] if matches else None


def model(slot, guard):
    seed = active_seed(guard)
    if seed is None:
        raise ValueError('no active source closing seed')
    case = slot['case']
    c = case['config']
    geometry, fluid, consumer = c['geometry'], c['fluid'], c['consumer']
    rho = float(fluid['density_kg_m3'])
    area = float(geometry['length_m']) * float(geometry['width_m'])
    depth = float(geometry['height_m']) * float(c['fill_fraction'])
    omega = math.sqrt(G * math.pi / float(geometry['length_m']) *
                      math.tanh(math.pi * depth / float(geometry['length_m'])))
    eta, velocity = map(midpoint, seed['state_after'])
    m = float(F(seed['mass_after_kg_exact']))
    q0 = float(F(seed['flow_kg_s_exact']))
    p = {'case': case, 'config': c, 'rho': rho, 'area': area,
         'cp': float(fluid['heat_capacity_J_kgK']), 'omega': omega,
         'zeta': float(c['damping_ratio']), 'eta0': eta, 'velocity0': velocity,
         'mass0': m, 'temperature0': midpoint(seed['temperature_after_K']),
         'q0': q0, 'initial_mass': float(F(guard['initial_mass_kg_exact'])),
         'R': float(c['resistance_Pa_s2_kg2']),
         'backpressure': float(consumer['minimum_pressure_Pa_abs']),
         'command_exact': F(guard['closure']['time_exact']),
         'horizon_exact': F(str(case['sample_period_s'])) * len(case['boundary'])}
    if rho <= 0 or area <= 0 or p['cp'] <= 0 or q0 <= 0 or p['R'] < 0:
        raise ValueError('invalid registered hydraulic parameters')
    p['head0'] = head(p, m, eta)
    p['K'] = p['head0'] / q0 ** 2 - p['R']
    return p


def head(p, mass, eta):
    c = p['config']
    depth = mass / (p['rho'] * p['area']) + eta - float(c['geometry']['pickup_height_m'])
    return float(c['plenum_pressure_Pa_abs']) - p['backpressure'] + p['rho'] * G * depth


def flow(head_Pa, opening, resistance, valve_resistance):
    if not all(math.isfinite(v) for v in (head_Pa, opening, resistance, valve_resistance)):
        raise ValueError('finite hydraulic coordinates required')
    if not 0 <= opening <= 1 or resistance < 0 or valve_resistance <= 0:
        raise ValueError('positive passive valve and bounded opening required')
    return opening * math.sqrt(max(0., head_Pa) /
                               (resistance * opening ** 2 + valve_resistance))


def constant_head_mass(head_Pa, resistance, valve_resistance, duration):
    if min(head_Pa, resistance, duration) < 0 or valve_resistance <= 0:
        raise ValueError('registered positive constant-head domain required')
    return duration * math.sqrt(head_Pa) / (
        math.sqrt(resistance + valve_resistance) + math.sqrt(valve_resistance))


def oscillator(state, p, boundary, time):
    eta, velocity = state
    target = -float(p['config']['geometry']['length_m']) * float(boundary['acceleration_x_m_s2']) / (2 * G)
    alpha = p['zeta'] * p['omega']
    beta = p['omega'] * math.sqrt(1 - p['zeta'] ** 2)
    decay = math.exp(-alpha * time)
    co, si = math.cos(beta * time), math.sin(beta * time)
    displaced = eta - target
    return (target + decay * (displaced * co + (velocity + alpha * displaced) * si / beta),
            decay * (velocity * co - (alpha * velocity + p['omega'] ** 2 * displaced) * si / beta))


def sampled_margins(p, mass, temperature, eta, q):
    c = p['config']; f = c['fluid']; consumer = c['consumer']; g = c['geometry']
    depth = mass / (p['rho'] * p['area'])
    pickup = depth + eta - float(g['pickup_height_m'])
    pressure = head(p, mass, eta) + p['backpressure']
    return {'wetting_m': pickup,
            'temperature_low_K': temperature - float(consumer['temperature_range_K'][0]),
            'temperature_high_K': float(consumer['temperature_range_K'][1]) - temperature,
            'inventory_fraction': .02 - (p['initial_mass'] - mass) / p['initial_mass'],
            'linear_slosh_m': .15 * min(depth, float(g['height_m']) - depth) - abs(eta),
            'property_temperature_low_K': temperature - float(f['temperature_range_K'][0]),
            'property_temperature_high_K': float(f['temperature_range_K'][1]) - temperature,
            'property_pressure_low_Pa': pressure - float(f['pressure_range_Pa_abs'][0]),
            'property_pressure_high_Pa': float(f['pressure_range_Pa_abs'][1]) - pressure,
            'line_outlet_above_backpressure_Pa': head(p, mass, eta) - p['R'] * q * q}


def segments(p, tau):
    start = p['command_exact']; end = min(p['horizon_exact'], start + tau)
    dt = F(str(p['case']['sample_period_s']))
    if tau <= 0 or end <= start:
        raise ValueError('positive known closing tail required')
    cuts = sorted({start, end} | {j * dt for j in range(len(p['case']['boundary']) + 1)
                                 if start < j * dt < end})
    return [(a, b, p['case']['boundary'][min(len(p['case']['boundary']) - 1, int(a // dt))])
            for a, b in zip(cuts, cuts[1:])]


def integrate(p, tau, substeps, checkpoint_count=16):
    if p['K'] <= 0:
        raise ValueError('no compatible passive open valve')
    if type(substeps) is not int or substeps < checkpoint_count or substeps % checkpoint_count:
        raise ValueError('registered integer checkpoint mesh required')
    y = [p['mass0'], p['temperature0']] + [0.] * 7
    motion = (p['eta0'], p['velocity0'])
    checkpoints = []; minimum = {}; first_domain_exit = None
    identity_max = 0.
    duration = float(tau)

    for left, right, boundary in segments(p, tau):
        local_duration = float(right - left); step = local_duration / substeps
        opening0 = float(left - p['command_exact'])

        def opening_at(time):
            if time >= local_duration and right == p['command_exact'] + tau:
                return 0.
            return max(0., min(1., 1 - (opening0 + time) / duration))

        def rhs(time, value):
            eta, _ = oscillator(motion, p, boundary, time)
            a = opening_at(time)
            H = head(p, value[0], eta); q = flow(H, a, p['R'], p['K'])
            if value[0] <= 0:
                raise ValueError('nonpositive mathematical inventory')
            heat = float(boundary['heat_W']) - float(p['config']['UA_W_K']) * (
                value[1] - float(boundary['ambient_temperature_K']))
            valve_drop = max(H, 0.) * p['K'] / (p['R'] * a * a + p['K'])
            return [-q, heat / (p['cp'] * value[0]), q,
                    min(q, float(boundary['demand_kg_s'])), heat, q * p['cp'] * value[1],
                    q / p['rho'] * max(H, 0.), p['R'] * q ** 3 / p['rho'],
                    q / p['rho'] * valve_drop]

        def checkpoint(j):
            nonlocal first_domain_exit, identity_max
            t = local_duration * j / substeps
            eta, velocity = oscillator(motion, p, boundary, t)
            a = opening_at(t)
            H = head(p, y[0], eta); q = flow(H, a, p['R'], p['K'])
            margin = sampled_margins(p, y[0], y[1], eta, q)
            for key, value in margin.items():
                minimum[key] = min(minimum.get(key, value), value)
            domain_keys = [k for k in margin if k.startswith('property_') or
                           k in ('inventory_fraction', 'linear_slosh_m')]
            failed = [k for k in domain_keys if margin[k] < 0]
            if failed and first_domain_exit is None:
                first_domain_exit = {'time_s': float(left) + t, 'failed': failed}
            identity = 0. if not a or H <= 0 else abs(H - p['R'] * q * q - p['K'] * (q / a) ** 2)
            identity_max = max(identity_max, identity)
            checkpoints.append({'time_s': float(left) + t, 'opening': a,
                                'eta_m': eta, 'velocity_m_s': velocity, 'flow_kg_s': q,
                                'head_Pa': H, **dict(zip(FIELDS, y))})

        checkpoint(0)
        for j in range(substeps):
            t = step * j
            k1 = rhs(t, y)
            k2 = rhs(t + step / 2, [v + step * k / 2 for v, k in zip(y, k1)])
            k3 = rhs(t + step / 2, [v + step * k / 2 for v, k in zip(y, k2)])
            k4 = rhs(t + step, [v + step * k for v, k in zip(y, k3)])
            y = [v + step * (a + 2 * b + 2 * c + d) / 6
                 for v, a, b, c, d in zip(y, k1, k2, k3, k4)]
            if (j + 1) % (substeps // checkpoint_count) == 0:
                checkpoint(j + 1)
        motion = oscillator(motion, p, boundary, local_duration)

    result = dict(zip(FIELDS, y))
    result.update(eta_m=motion[0], velocity_m_s=motion[1],
                  flow_kg_s=checkpoints[-1]['flow_kg_s'])
    return {'final': result, 'checkpoints': checkpoints,
            'sampled_minimum_margins': minimum,
            'first_sampled_domain_exit': first_domain_exit,
            'pressure_identity_max_abs_Pa': identity_max,
            'mass_residual_kg': p['mass0'] - y[0] - y[2],
            'thermal_residual_J': y[4] - y[5] - p['cp'] * (
                y[0] * y[1] - p['mass0'] * p['temperature0']),
            'mechanical_residual_J': y[6] - y[7] - y[8],
            'continuous_compliance_certified': False, 'full_horizon_readiness': False,
            'substeps_per_segment': substeps}


def difference(a, b, tolerances):
    limits = {'mass_kg': 'mass_kg', 'outflow_kg': 'mass_kg', 'credited_mass_kg': 'mass_kg',
              'temperature_K': 'temperature_K', 'eta_m': 'eta_m',
              'velocity_m_s': 'velocity_m_s', 'flow_kg_s': 'flow_kg_s',
              'net_heat_J': 'thermal_energy_J', 'outflow_enthalpy_J': 'thermal_energy_J',
              'head_work_J': 'mechanical_energy_J', 'line_dissipation_J': 'mechanical_energy_J',
              'valve_dissipation_J': 'mechanical_energy_J'}
    return {key: {'absolute_difference': abs(a[key] - b[key]),
                  'tolerance': tolerances[limit],
                  'pass': abs(a[key] - b[key]) <= tolerances[limit]}
            for key, limit in limits.items()}

