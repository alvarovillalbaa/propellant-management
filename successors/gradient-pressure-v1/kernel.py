"""Exact affine spatial moments, H1 guards and postclosure pressure bounds."""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
import record


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def root_box(value, degree, bits=64):
    value = F(value)
    require(value >= 0 and degree in (2, 4), 'root domain')
    scale = 1 << bits
    n = value.numerator * scale ** degree // value.denominator
    floor = isqrt(n) if degree == 2 else isqrt(isqrt(n))
    exact = floor ** degree * value.denominator == value.numerator * scale ** degree
    return [F(floor, scale), F(floor if exact else floor + 1, scale)]


def spatial(state, row, h1):
    sections = state['sections']
    require(len(sections) == 2, 'two sections required')
    energy = F(0)
    gradient = F(0)
    lower = F(-1)
    location = None
    previous = None
    cells = 0
    for i, section in enumerate(sections, 1):
        length, z = F(row['t' + str(i)]), F(row['Z' + str(i)])
        require(section['section'] == i and F(section['travel_length']) == length and F(section['Z']) == z and z > 0 and length > 0, 'section geometry differs')
        edge = F(0)
        require(bool(section['cells']), 'empty section')
        for j, cell in enumerate(section['cells']):
            a, b = F(cell['start']), F(cell['end'])
            p0, p1 = F(cell['p_start_right']), F(cell['p_end_left'])
            q0, q1 = F(cell['Q_start_right']), F(cell['Q_end_left'])
            require(a == edge and b > a and b <= length, 'spatial coverage differs')
            width = b - a
            pr, qr = (p1 - p0) / width, (q1 - q0) / width
            require(F(cell['p_t']) + z * qr == 0 and z * F(cell['Q_t']) + pr == 0, 'local PDE differs')
            if h1 and previous is not None:
                require(previous == (p0, q0), 'H1 pressure/flow discontinuity')
            if h1 and i == 1 and j == 0:
                require(p0 == 0, 'reservoir pressure trace differs')
            pm, qm = (p0 + p1) / 2, (q0 + q1) / 2
            e = width / 2 * ((pm * pm + (p1 - p0) ** 2 / 12) / z + z * (qm * qm + (q1 - q0) ** 2 / 12))
            require(e == F(cell['cell_model_energy']), 'old cell energy differs')
            energy += e
            if h1:
                gradient += width / 2 * (pr * pr / z + z * qr * qr)
            for endpoint, pressure in [('start', p0), ('end', p1)]:
                if abs(pressure) > lower:
                    lower = abs(pressure)
                    location = {'section': i, 'cell': j, 'endpoint': endpoint}
            edge, previous = b, (p1, q1)
            cells += 1
        require(edge == length, 'section ends before boundary')
    if h1:
        require(previous[1] == 0, 'postclosure valve flow trace differs')
    return energy, gradient if h1 else None, lower, location, cells


def powers(energy, gradient, row):
    j = sum(F(row['Z' + str(i)]) * F(row['t' + str(i)]) for i in (1, 2))
    zmax = max(F(row['Z1']), F(row['Z2']))
    require(j == 1 and energy >= 0 and gradient >= 0, 'normalized energy domain')
    a = 2 * j * gradient
    c = 16 * zmax * zmax * energy * gradient
    degree, value, family = (2, a, 'GRADIENT') if a * a <= c else (4, c, 'MIXED_ENERGY_GRADIENT')
    return a, c, degree, value, family


def interior_witness(state, location, cap):
    section = state['sections'][location['section'] - 1]
    cell = section['cells'][location['cell']]
    a, b = F(cell['start']), F(cell['end'])
    p0, p1 = F(cell['p_start_right']), F(cell['p_end_left'])
    x, y, v, w = (a, b, p0, p1) if location['endpoint'] == 'start' else (b, a, p1, p0)
    require(abs(v) > cap, 'no strict pressure witness')
    alpha = min(F(1, 2), (abs(v) - cap) / (2 * abs(w - v))) if w != v else F(1, 2)
    r, pressure = x + alpha * (y - x), v + alpha * (w - v)
    require(a < r < b and abs(pressure) > cap, 'interior pressure witness failed')
    return {'label': state['label'], 'time': state['time'], 'section': location['section'], 'cell': location['cell'], 'r': str(r), 'pressure': str(pressure)}


def cap_decision(case, cap, state, location):
    lower = F(case['sampled_spatial_essential_sup_lower'])
    if lower > cap:
        return 'REFUTED_BY_FINITE_SNAPSHOT', interior_witness(state, location, cap)
    if case['gradient_energy'] is None:
        return 'NO_H1_UPPER_BOUND_FOR_STEP', None
    if cap ** 2 >= F(case['pressure_squared_bound']) or cap ** 4 >= F(case['pressure_fourth_bound']):
        return 'ALL_TIME_BOUND_WITHIN_CAP', None
    return 'INCONCLUSIVE_BOUNDS', None


def case_result(row, body, caps):
    require(body['case_id'] == row['id'] and len(body['snapshots']) == 6, 'field case link differs')
    h1 = F(row['gamma']) > 0
    post = []
    best = F(-1)
    best_state = best_location = None
    for index in (2, 3, 4, 5):
        state, old = body['snapshots'][index], row['snapshots'][index]
        require(state['label'] == old['label'] and state['time'] == old['time'], 'snapshot label/time differs')
        require(F(state['time']) == F(row['gamma']) + [0, 1, 2, 4][index - 2], 'postclosure time differs')
        energy, gradient, lower, location, cells = spatial(state, row, h1)
        require(energy == F(old['total_model_energy']) == F(row['residual_model_energy']), 'postclosure energy differs')
        post.append({'label': state['label'], 'time': state['time'], 'energy': str(energy),
            'gradient_energy': None if gradient is None else str(gradient), 'spatial_essential_sup': str(lower), 'spatial_cells': cells})
        if lower > best:
            best, best_state, best_location = lower, state, location
    result = {k: row.get(k) for k in ['id', 'gamma', 'parent_card', 'orientation', 'comparison_class', 'Z1', 'Z2', 't1', 't2']}
    result.update(field_binding=row['field_binding'], snapshots=post, residual_model_energy=row['residual_model_energy'],
        sampled_spatial_essential_sup_lower=str(best), gradient_energy=post[0]['gradient_energy'],
        regularity='FINITE_RAMP_PIECEWISE_H1' if h1 else 'NOT_APPLICABLE_DISCONTINUOUS_STEP',
        all_time_postclosure_pressure_upper_bound_established=h1, pressure_squared_bound=None, pressure_fourth_bound=None,
        bound_family=None, bound_root_degree=None, bound_radicand=None, upper_bound_root_bracket=None, exact_peak_identified=False)
    if h1:
        require(len({s['gradient_energy'] for s in post}) == 1, 'derivative energy is not constant')
        a, c, degree, value, family = powers(F(result['residual_model_energy']), F(result['gradient_energy']), row)
        require(best ** 2 <= a and best ** 4 <= c, 'observed pressure exceeds theorem')
        result.update(pressure_squared_bound=str(a), pressure_fourth_bound=str(c), bound_family=family,
            bound_root_degree=degree, bound_radicand=str(value), upper_bound_root_bracket=list(map(str, root_box(value, degree))),
            exact_peak_identified=value == 0)
    result['caps'] = []
    for cap in caps:
        status, witness = cap_decision(result, F(cap), best_state, best_location)
        result['caps'].append({'cap': cap, 'status': status, 'witness': witness})
    return result


def relation(left, right):
    if left['gradient_energy'] is None or right['gradient_energy'] is None:
        return 'UPPER_UNAVAILABLE_FOR_STEP'
    if F(left['sampled_spatial_essential_sup_lower']) ** right['bound_root_degree'] > F(right['bound_radicand']):
        return 'LEFT_STRICTLY_ABOVE_RIGHT'
    if F(right['sampled_spatial_essential_sup_lower']) ** left['bound_root_degree'] > F(left['bound_radicand']):
        return 'RIGHT_STRICTLY_ABOVE_LEFT'
    if F(left['bound_radicand']) == F(right['bound_radicand']) == 0:
        return 'EXACT_ZERO_EQUALITY'
    return 'ORDER_UNRESOLVED'


def comparisons(cases):
    by_id = {c['id']: c for c in cases}
    result = []
    for c in cases:
        if c['orientation'] == 'SOURCE_ORDER':
            other = next(x for x in cases if x['parent_card'] == c['parent_card'] and x['gamma'] == c['gamma'] and x['orientation'] == 'REVERSED_AUTHORED')
            result.append({'kind': 'SOURCE_VS_REVERSED', 'left': c['id'], 'right': other['id'], 'relation': relation(c, other)})
        if not c['id'].startswith('uniform:'):
            other = by_id['uniform:' + c['gamma']]
            result.append({'kind': 'SERIES_VS_UNIFORM', 'left': c['id'], 'right': other['id'], 'relation': relation(c, other)})
    return result


def compute(protocol, freeze):
    parent = record.parent()
    cases = []
    for row in parent['cases']:
        body = record.read_field(row['field_binding'])
        require(body['unit_roles'] == parent['unit_roles'], 'old field units differ')
        cases.append(case_result(row, body, protocol['pressure_caps']))
    contrasts = comparisons(cases)
    counts = {'cases': len(cases), 'finite_ramps': sum(c['gradient_energy'] is not None for c in cases),
        'instantaneous_steps': sum(c['gradient_energy'] is None for c in cases), 'postclosure_snapshot_roles': sum(len(c['snapshots']) for c in cases),
        'postclosure_spatial_cells': sum(s['spatial_cells'] for c in cases for s in c['snapshots']),
        'gradient_states': sum(s['gradient_energy'] is not None for c in cases for s in c['snapshots']),
        'field_bodies_reopened_in_place': len(cases), 'cap_decisions': sum(len(c['caps']) for c in cases),
        'cap_statuses': dict(Counter(d['status'] for c in cases for d in c['caps'])),
        'bound_families': dict(Counter(c['bound_family'] for c in cases if c['bound_family'])),
        'exact_zero_peak_cases': sum(c['exact_peak_identified'] for c in cases),
        'order_relations': dict(Counter(c['relation'] for c in contrasts if c['kind'] == 'SOURCE_VS_REVERSED')),
        'uniform_relations': dict(Counter(c['relation'] for c in contrasts if c['kind'] == 'SERIES_VS_UNIFORM'))}
    require((counts['cases'], counts['finite_ramps'], counts['instantaneous_steps'], counts['postclosure_snapshot_roles']) == (85, 68, 17, 340), 'cohort changed')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'parent_report_sha256': record.PARENT_SHA,
        'unit_roles': protocol['unit_roles'], 'cases': cases, 'comparisons': contrasts, 'counts': counts,
        'new_measurements': 0, 'operating_authority': 'none', 'physical_validation': False, 'native_tank_consumer_admission': False,
        'all_time_pressure_suprema_identified_for_positive_energy_cases': False, 'bounds_apply_during_closure': False,
        'finite_ramp_all_time_postclosure_pressure_bound_derived': True, 'instantaneous_step_H1_bound_derived': False,
        'source_cards_and_linear_model_shared': True, 'formal_proof_checker': False, 'limits': protocol['limits']}
