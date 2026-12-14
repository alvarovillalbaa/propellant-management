"""Conditional algebraic comparison/remainder bounds, not a global ODE enclosure."""

from fractions import Fraction as F
from functools import lru_cache
import math


def root_interval(value, bits=80):
    if value < 0: raise ValueError('nonnegative radical required')
    denominator = 1 << bits
    floor = math.isqrt((value.numerator << (2 * bits)) // value.denominator)
    lo, hi = F(floor, denominator), F(floor + 1, denominator)
    if lo * lo == value: hi = lo
    if not lo * lo <= value <= hi * hi: raise AssertionError('radical enclosure failed')
    return lo, hi


@lru_cache(maxsize=4)
def exponential_upper(s):
    if s < 0: raise ValueError('nonnegative logarithmic coordinate required')
    term = total = F(1)
    for n in range(1, 129):
        term = term * F(s) / n; total += term
    return 1 / total


def comparison(p):
    spans = []
    for piece in p['pieces']:
        e, v = map(F, piece['motion']); width = F(piece['width'])
        c = p['config']; omega = F(p['omega']); alpha = F(float(c['damping_ratio']) * p['omega'])
        beta = F(p['omega'] * math.sqrt(1 - float(c['damping_ratio']) ** 2))
        target = F(-float(c['geometry']['length_m']) * float(piece['boundary']['acceleration_x_m_s2']) / (2 * 9.80665))
        acceleration = alpha * v + (alpha * alpha + beta * beta) * (e - target)
        variation = abs(v) * width + abs(acceleration) * width * width / 2
        spans.append((e - variation, e + variation))
    eta_lo, eta_hi = min(a for a, b in spans), max(b for a, b in spans)
    am, ae = (F(p['exact_coefficients'][name]) for name in ('am', 'ae'))
    m0, eta0 = map(F, (p['mass0'], p['eta0']))
    h_hi = 1 + ae * (eta_hi - eta0)
    kl, kv = (F(p['exact_coefficients'][name]) for name in ('kl', 'kv')); ratio = p['ratio']
    _, qbar = root_interval(h_hi / (kl + kv)); qbar = max(F(1), qbar) * F(p['q0'])
    m_lo = m0 - qbar * p['known_duration']
    h_lo = 1 + am * (m_lo - m0) + ae * (eta_lo - eta0)
    if min(h_lo, m_lo) <= 0: raise ValueError('positive all-tail head/mass comparison not established')
    _, radical = root_interval(ratio * ratio + 4 * kv * h_hi)
    zbar = max(F(1), (ratio + radical) / (2 * kv))
    return {'eta_bounds_m': [str(eta_lo), str(eta_hi)], 'normalized_head_bounds': [str(h_lo), str(h_hi)],
            'positive_mass_lower_kg': str(m_lo), 'mass_flow_upper_kg_s': str(qbar),
            'scaled_flow_upper': str(zbar), 'covers': 'Declared real-extension source motion pieces and positive passive column ODE; conditional on its initial seed, not empirical coverage.'}


def tail(p, final, bounds):
    if not p['complete']: return {'mode': 'KNOWN_HORIZON_TRUNCATED', 'new_future_forcing': False}
    s = final['log_opening']; upper_u = exponential_upper(F(s))
    duration, q0, rho = p['tau'], F(p['q0']), F(p['rho'])
    zbar = max(F(bounds['scaled_flow_upper']), F(final['scaled_flow'])); h_hi = F(bounds['normalized_head_bounds'][1])
    time = duration * upper_u
    mass = duration * q0 * zbar * upper_u ** 2 / 2
    kinetic = F(p['exact_coefficients']['inertance_m_inv']) * q0 ** 2 * zbar ** 2 * upper_u ** 2 / (2 * rho)
    head_work = duration * q0 * F(p['head0']) * h_hi * zbar * upper_u ** 2 / (2 * rho)
    line = duration * F(p['R']) * q0 ** 3 * zbar ** 3 * upper_u ** 4 / (4 * rho)
    valve = duration * F(p['K']) * q0 ** 3 * zbar ** 3 * upper_u ** 2 / (2 * rho)
    eta, _ = p['hydraulic'].oscillator(p['pieces'][-1]['motion'], p, p['pieces'][-1]['boundary'], p['pieces'][-1]['width'])
    am, ae, kv = (F(p['exact_coefficients'][name]) for name in ('am', 'ae', 'kv'))
    normalized = 1 + am * (F(final['mass_kg']) - F(p['mass0'])) + ae * (F(eta) - F(p['eta0']))
    hlo, hhi = normalized - am * mass, normalized
    ratio = p['ratio']
    lower_root = root_interval(ratio * ratio + 4 * kv * hlo)[0]
    upper_root = root_interval(ratio * ratio + 4 * kv * hhi)[1]
    zlo, zhi = (ratio + lower_root) / (2 * kv), (ratio + upper_root) / (2 * kv)
    coefficient = F(p['K']) * F(p['q0']) ** 2; back = F(p['backpressure'])
    plo, phi = back + coefficient * zlo ** 2, back + coefficient * zhi ** 2
    return {'mode': 'CONDITIONAL_FULL_CLOSURE_LIMIT', 'remaining_time_upper_s_exact': str(time),
            'additional_outflow_upper_kg_exact': str(mass), 'remaining_kinetic_upper_J_exact': str(kinetic),
            'remaining_head_work_upper_J_exact': str(head_work),
            'remaining_line_dissipation_upper_J_exact': str(line),
            'remaining_valve_dissipation_upper_J_exact': str(valve),
            'zero_flow_at_full_closure_limit_kg_s': 0,
            'valve_inlet_left_limit_Pa_abs_exact': [str(plo), str(phi)],
            'valve_inlet_left_limit_Pa_abs_midpoint': float((plo + phi) / 2),
            'terminal_scaled_flow_exact': [str(zlo), str(zhi)], 'terminal_eta_m': eta,
            'normalized_terminal_head_exact': [str(hlo), str(hhi)],
            'covers_accumulated_ODE_error': False,
            'interpretation': 'Comparison bounds after the reported numerical cutoff state. Endpoint pressure is a rigid-column left limit; it is not an acoustic peak, consumer pressure or component rating.'}
