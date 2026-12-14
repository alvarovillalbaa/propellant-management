"""Positive-flow column momentum with log-opening RK4 and explicit work ledgers."""

from fractions import Fraction as F
import math

G = 9.80665
STATE = ('scaled_flow', 'outflow_kg', 'temperature_K', 'credited_mass_kg',
         'net_heat_J', 'outflow_enthalpy_J', 'head_work_J',
         'line_dissipation_J', 'valve_dissipation_J')


def prepare(p, tau, ratio, hydraulic, settings):
    if not (tau > 0 and ratio > 0 and p['head0'] > 0 and p['K'] > 0):
        raise ValueError('positive inherited head, valve and inertia required')
    duration = float(tau); known = min(tau, p['horizon_exact'] - p['command_exact'])
    if known <= 0: raise ValueError('no known closing horizon')
    result = dict(p, tau=tau, ratio=ratio, duration=duration, r=float(ratio),
                  known_duration=known, complete=known == tau)
    exact = {'am': F(G) / (F(p['area']) * F(p['head0'])), 'ae': F(p['rho']) * F(G) / F(p['head0']),
             'kl': F(p['R']) * F(p['q0']) ** 2 / F(p['head0']), 'kv': F(p['K']) * F(p['q0']) ** 2 / F(p['head0']),
             'inertance_m_inv': ratio * tau * F(p['head0']) / F(p['q0'])}
    result.update({key: float(value) for key, value in exact.items()})
    result['kinetic0_J'] = float(exact['inertance_m_inv'] * F(p['q0']) ** 2 / (2 * F(p['rho'])))
    result['exact_coefficients'] = {key: str(value) for key, value in exact.items()}
    motion = p['eta0'], p['velocity0']; pieces = []
    for left, right, boundary in hydraulic.segments(p, tau):
        local_left, local_right = left - p['command_exact'], right - p['command_exact']
        sl = -math.log(float(1 - local_left / tau))
        sr = settings['log_cutoff'] if local_right == tau else -math.log(float(1 - local_right / tau))
        pieces.append({'left_exact': left, 'right_exact': right, 'left_s': sl, 'right_s': sr,
                       'offset': float(local_left), 'width': float(right - left),
                       'motion': motion, 'boundary': boundary})
        motion = hydraulic.oscillator(motion, p, boundary, float(right - left))
    end_s = pieces[-1]['right_s']
    points = {0., end_s} | {piece['left_s'] for piece in pieces} | {piece['right_s'] for piece in pieces}
    points |= {end_s * j / settings['log_checkpoint_divisions'] for j in range(1, settings['log_checkpoint_divisions'])}
    for j in range(1, settings['physical_checkpoint_divisions']):
        s = -math.log1p(-j / settings['physical_checkpoint_divisions'])
        if s < end_s: points.add(s)
    result.update(pieces=pieces, checkpoints=sorted(points), hydraulic=hydraulic)
    return result


def motion(p, piece, s):
    elapsed = p['duration'] * -math.expm1(-s)
    offset = min(piece['width'], max(0., elapsed - piece['offset']))
    return p['hydraulic'].oscillator(piece['motion'], p, piece['boundary'], offset)


def coordinates(p, piece, s, y):
    u = math.exp(-s); eta, velocity = motion(p, piece, s)
    mass = p['mass0'] - y[1]
    h = 1 + p['am'] * (mass - p['mass0']) + p['ae'] * (eta - p['eta0'])
    q = p['q0'] * u * y[0]
    return u, eta, velocity, mass, h, q


def derivative(p, piece, s, y):
    u, eta, velocity, mass, h, q = coordinates(p, piece, s, y)
    if mass <= 0 or h <= 0 or y[0] <= 0 or not all(math.isfinite(v) for v in y):
        raise ValueError('positive finite admitted column domain lost')
    b = piece['boundary']; dt = p['duration'] * u
    heat = float(b['heat_W']) - float(p['config']['UA_W_K']) * (y[2] - float(b['ambient_temperature_K']))
    return [y[0] + (h - (p['kl'] * u * u + p['kv']) * y[0] ** 2) / p['r'],
            dt * q, dt * heat / (p['cp'] * mass), dt * min(q, float(b['demand_kg_s'])),
            dt * heat, dt * q * p['cp'] * y[2], dt * p['head0'] * h * q / p['rho'],
            dt * p['R'] * q ** 3 / p['rho'],
            p['duration'] * p['K'] * p['q0'] ** 3 * u * u * y[0] ** 3 / p['rho']]


def snapshot(p, piece, s, y):
    u, eta, velocity, mass, h, q = coordinates(p, piece, s, y)
    kinetic = p['inertance_m_inv'] * q * q / (2 * p['rho'])
    valve = p['backpressure'] + p['K'] * (p['q0'] * y[0]) ** 2
    margins = p['hydraulic'].sampled_margins(p, mass, y[2], eta, q)
    margins['resistance_only_pressure_budget_Pa'] = margins.pop('line_outlet_above_backpressure_Pa')
    margins['actual_valve_inlet_above_backpressure_Pa'] = valve - p['backpressure']
    margins['valve_pressure_low_Pa'] = valve - float(p['config']['fluid']['pressure_range_Pa_abs'][0])
    margins['valve_pressure_high_Pa'] = float(p['config']['fluid']['pressure_range_Pa_abs'][1]) - valve
    return {'log_opening': s, 'scaled_flow': y[0], 'relative_time_s': p['duration'] * -math.expm1(-s),
            'opening': u, 'mass_kg': mass, 'eta_m': eta, 'velocity_m_s': velocity,
            'flow_kg_s': q, 'head_Pa': p['head0'] * h, 'valve_inlet_pressure_Pa_abs': valve,
            'column_kinetic_J': kinetic, **dict(zip(STATE[1:], y[1:]))}, margins


def integrate(p, rate):
    if type(rate) is not int or rate <= 0: raise ValueError('positive integer log mesh required')
    y = [1., 0., p['temperature0']] + [0.] * 6
    checkpoints = []; minimum = {}; first_exit = None; steps = 0
    for piece in p['pieces']:
        points = [s for s in p['checkpoints'] if piece['left_s'] <= s <= piece['right_s']]
        for index, left in enumerate(points):
            if index:
                before = points[index - 1]; count = max(1, math.ceil(rate * (left - before))); step = (left - before) / count
                for j in range(count):
                    s = before + j * step
                    a = derivative(p, piece, s, y)
                    b = derivative(p, piece, s + step / 2, [v + step * d / 2 for v, d in zip(y, a)])
                    c = derivative(p, piece, s + step / 2, [v + step * d / 2 for v, d in zip(y, b)])
                    d = derivative(p, piece, s + step, [v + step * z for v, z in zip(y, c)])
                    y = [v + step * (w + 2 * x + 2 * z + k) / 6 for v, w, x, z, k in zip(y, a, b, c, d)]
                    steps += 1
            point, margins = snapshot(p, piece, left, y)
            if not checkpoints or left != checkpoints[-1]['log_opening']: checkpoints.append(point)
            for name, value in margins.items(): minimum[name] = min(minimum.get(name, value), value)
            domain = {name: value for name, value in margins.items() if name.startswith(('property_', 'valve_pressure_')) or name in ('inventory_fraction', 'linear_slosh_m')}
            failed = [name for name, value in domain.items() if value < 0]
            if failed and first_exit is None: first_exit = {'log_opening': left, 'failed': failed}
    end = checkpoints[-1]
    mass_residual = p['mass0'] - end['mass_kg'] - end['outflow_kg']
    thermal = end['net_heat_J'] - end['outflow_enthalpy_J'] - p['cp'] * (
        end['mass_kg'] * end['temperature_K'] - p['mass0'] * p['temperature0'])
    mechanical = end['head_work_J'] + p['kinetic0_J'] - end['line_dissipation_J'] - end['valve_dissipation_J'] - end['column_kinetic_J']
    return {'final': end, 'checkpoints': checkpoints, 'sampled_minimum_margins': minimum,
            'first_sampled_domain_exit': first_exit, 'mass_residual_kg': mass_residual,
            'thermal_residual_J': thermal, 'mechanical_residual_J': mechanical,
            'log_steps': steps, 'steps_per_log_unit': rate,
            'continuous_compliance_certified': False, 'full_horizon_readiness': False}


def differences(a, b, settings):
    fields = {'mass_kg': 'mass_kg', 'outflow_kg': 'outflow_kg', 'credited_mass_kg': 'outflow_kg',
              'temperature_K': 'temperature_K', 'flow_kg_s': 'flow_kg_s', 'eta_m': 'eta_m',
              'head_Pa': 'pressure_Pa', 'valve_inlet_pressure_Pa_abs': 'pressure_Pa',
              'column_kinetic_J': 'mechanical_energy_J', 'net_heat_J': 'thermal_energy_J',
              'outflow_enthalpy_J': 'thermal_energy_J', 'head_work_J': 'mechanical_energy_J',
              'line_dissipation_J': 'mechanical_energy_J', 'valve_dissipation_J': 'mechanical_energy_J'}
    result = {}
    for field, tolerance in fields.items():
        limit = settings['absolute_tolerances'][tolerance]
        if tolerance == 'pressure_Pa': limit += settings['pressure_relative_tolerance'] * max(abs(a[field]), abs(b[field]))
        if tolerance == 'outflow_kg': limit += settings['outflow_relative_tolerance'] * max(abs(a[field]), abs(b[field]))
        delta = abs(a[field] - b[field]); result[field] = {'absolute_difference': delta, 'tolerance': limit, 'pass': delta <= limit}
    return result
