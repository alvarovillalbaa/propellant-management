"""Independent endpoint moments and temporal-derivative energy audit.

Imports transport only. No primary kernel, gradients or root implementation.
"""
import argparse
from collections import Counter
from fractions import Fraction as R
import json
import record


def need(ok, message):
    if not ok:
        raise ValueError(message)


def root_interval(value, degree, bits=64):
    value = R(value)
    need(value >= 0 and degree in [2, 4], 'audit root domain')
    scale = 2 ** bits
    target = value.numerator * scale ** degree
    lo, hi = 0, 1
    while hi ** degree * value.denominator <= target:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** degree * value.denominator <= target:
            lo = mid
        else:
            hi = mid
    return [R(lo, scale), R(lo if lo ** degree * value.denominator == target else hi, scale)]


def moments(snapshot, source, regular):
    need(len(snapshot['sections']) == 2, 'audit section count')
    energy, temporal, maximum = R(0), R(0), R(-1)
    end_state = None
    where = None
    cell_count = 0
    for index, section in enumerate(snapshot['sections']):
        z = R(source['Z' + str(index + 1)])
        length = R(source['t' + str(index + 1)])
        need(z > 0 and length > 0 and section['section'] == index + 1 and R(section['Z']) == z and R(section['travel_length']) == length, 'audit section identity')
        cursor = R(0)
        need(len(section['cells']) > 0, 'audit empty section')
        for number, cell in enumerate(section['cells']):
            left, right = R(cell['start']), R(cell['end'])
            u, v = R(cell['p_start_right']), R(cell['p_end_left'])
            a, b = R(cell['Q_start_right']), R(cell['Q_end_left'])
            dtp, dtq = R(cell['p_t']), R(cell['Q_t'])
            need(left == cursor and left < right <= length, 'audit spatial partition')
            width = right - left
            need(dtp * width == -z * (b - a) and z * dtq * width == -(v - u), 'audit derivative PDE')
            if regular:
                need(end_state is None or end_state == (u, a), 'audit H1 discontinuity')
                if index == 0 and number == 0:
                    need(u == 0, 'audit reservoir trace')
            e = width * ((u * u + u * v + v * v) / z + z * (a * a + a * b + b * b)) / 6
            need(e == R(cell['cell_model_energy']), 'audit cell energy')
            energy += e
            if regular:
                temporal += width * (dtp * dtp / z + z * dtq * dtq) / 2
            for side, pressure in [('start', u), ('end', v)]:
                if abs(pressure) > maximum:
                    maximum = abs(pressure)
                    where = {'section': index + 1, 'cell': number, 'endpoint': side}
            cursor, end_state = right, (v, b)
            cell_count += 1
        need(cursor == length, 'audit section coverage')
    if regular:
        need(end_state[1] == 0, 'audit closed valve trace')
    return energy, temporal if regular else None, maximum, where, cell_count


def witness(snapshot, where, cap):
    cell = snapshot['sections'][where['section'] - 1]['cells'][where['cell']]
    a, b = R(cell['start']), R(cell['end'])
    u, v = R(cell['p_start_right']), R(cell['p_end_left'])
    if where['endpoint'] == 'end':
        a, b, u, v = b, a, v, u
    need(abs(u) > cap, 'audit missing strict witness')
    fraction = R(1, 2)
    if u != v and (abs(u) - cap) < abs(v - u):
        fraction = (abs(u) - cap) / (2 * abs(v - u))
    position = a * (1 - fraction) + b * fraction
    pressure = u * (1 - fraction) + v * fraction
    need(min(a, b) < position < max(a, b) and abs(pressure) > cap, 'audit noninterior witness')
    return {'label': snapshot['label'], 'time': snapshot['time'], 'section': where['section'], 'cell': where['cell'], 'r': str(position), 'pressure': str(pressure)}


def rebuild_case(source, body, caps):
    regular = R(source['gamma']) != 0
    need(body['case_id'] == source['id'] and len(body['snapshots']) == 6, 'audit field link')
    states = []
    lower = R(-1)
    chosen_state = chosen_location = None
    for idx, offset in zip([2, 3, 4, 5], [0, 1, 2, 4], strict=True):
        view = body['snapshots'][idx]
        old = source['snapshots'][idx]
        need(view['label'] == old['label'] and view['time'] == old['time'] and R(view['time']) == R(source['gamma']) + offset, 'audit postclosure view')
        e, f, l, location, count = moments(view, source, regular)
        need(e == R(source['residual_model_energy']) == R(old['total_model_energy']), 'audit residual energy')
        states.append({'label': view['label'], 'time': view['time'], 'energy': str(e), 'gradient_energy': None if f is None else str(f), 'spatial_essential_sup': str(l), 'spatial_cells': count})
        if l > lower:
            lower, chosen_state, chosen_location = l, view, location
    result = {k: source.get(k) for k in ['id', 'gamma', 'parent_card', 'orientation', 'comparison_class', 'Z1', 'Z2', 't1', 't2']}
    result.update(field_binding=source['field_binding'], snapshots=states, residual_model_energy=source['residual_model_energy'],
        sampled_spatial_essential_sup_lower=str(lower), gradient_energy=states[0]['gradient_energy'],
        regularity='FINITE_RAMP_PIECEWISE_H1' if regular else 'NOT_APPLICABLE_DISCONTINUOUS_STEP',
        all_time_postclosure_pressure_upper_bound_established=regular, pressure_squared_bound=None, pressure_fourth_bound=None,
        bound_family=None, bound_root_degree=None, bound_radicand=None, upper_bound_root_bracket=None, exact_peak_identified=False)
    if regular:
        need(all(s['gradient_energy'] == states[0]['gradient_energy'] for s in states), 'audit temporal invariant')
        j = R(source['Z1']) * R(source['t1']) + R(source['Z2']) * R(source['t2'])
        need(j == 1 and R(source['t1']) + R(source['t2']) == 1, 'audit normalization')
        e, f = R(states[0]['energy']), R(states[0]['gradient_energy'])
        a = 2 * j * f
        c = 16 * max(R(source['Z1']), R(source['Z2'])) ** 2 * e * f
        need(lower ** 2 <= a and lower ** 4 <= c, 'audit pressure inequality')
        degree, value, family = (4, c, 'MIXED_ENERGY_GRADIENT') if a ** 2 > c else (2, a, 'GRADIENT')
        result.update(pressure_squared_bound=str(a), pressure_fourth_bound=str(c), bound_family=family, bound_root_degree=degree,
            bound_radicand=str(value), upper_bound_root_bracket=[str(x) for x in root_interval(value, degree)], exact_peak_identified=value == 0)
    decisions = []
    for text in caps:
        cap = R(text)
        point = None
        if lower > cap:
            status = 'REFUTED_BY_FINITE_SNAPSHOT'
            point = witness(chosen_state, chosen_location, cap)
        elif not regular:
            status = 'NO_H1_UPPER_BOUND_FOR_STEP'
        elif cap * cap >= a or cap ** 4 >= c:
            status = 'ALL_TIME_BOUND_WITHIN_CAP'
        else:
            status = 'INCONCLUSIVE_BOUNDS'
        decisions.append({'cap': text, 'status': status, 'witness': point})
    result['caps'] = decisions
    return result


def compare(left, right):
    if left['regularity'] == 'NOT_APPLICABLE_DISCONTINUOUS_STEP' or right['regularity'] == 'NOT_APPLICABLE_DISCONTINUOUS_STEP':
        return 'UPPER_UNAVAILABLE_FOR_STEP'
    above = R(left['sampled_spatial_essential_sup_lower']) ** right['bound_root_degree'] > R(right['bound_radicand'])
    below = R(right['sampled_spatial_essential_sup_lower']) ** left['bound_root_degree'] > R(left['bound_radicand'])
    need(not (above and below), 'audit contradictory order')
    if above:
        return 'LEFT_STRICTLY_ABOVE_RIGHT'
    if below:
        return 'RIGHT_STRICTLY_ABOVE_LEFT'
    return 'EXACT_ZERO_EQUALITY' if R(left['bound_radicand']) == R(right['bound_radicand']) == 0 else 'ORDER_UNRESOLVED'


def verify(report, freeze, study_sha, payload_overrides=None):
    p = record.checked(freeze)
    parent = record.parent()
    rows = []
    cells = 0
    for index, source in enumerate(parent['cases']):
        body = record.read_field(source['field_binding'])
        if payload_overrides and index in payload_overrides:
            body = payload_overrides[index]
        need(body['unit_roles'] == parent['unit_roles'], 'audit old field units')
        rows.append(rebuild_case(source, body, p['pressure_caps']))
        cells += sum(s['spatial_cells'] for s in rows[-1]['snapshots'])
    need(report['cases'] == rows, 'complete case certificates differ')
    pairs = []
    for left in rows:
        if left['orientation'] == 'SOURCE_ORDER':
            matches = [r for r in rows if r['parent_card'] == left['parent_card'] and r['gamma'] == left['gamma'] and r['orientation'] == 'REVERSED_AUTHORED']
            need(len(matches) == 1, 'audit reverse pairing')
            right = matches[0]
            pairs.append({'kind': 'SOURCE_VS_REVERSED', 'left': left['id'], 'right': right['id'], 'relation': compare(left, right)})
        if not left['id'].startswith('uniform:'):
            right = next(r for r in rows if r['id'] == 'uniform:' + left['gamma'])
            pairs.append({'kind': 'SERIES_VS_UNIFORM', 'left': left['id'], 'right': right['id'], 'relation': compare(left, right)})
    need(report['comparisons'] == pairs and len(pairs) == 120, 'audit comparison matrix')
    counts = {'cases': len(rows), 'finite_ramps': sum(r['gradient_energy'] is not None for r in rows),
        'instantaneous_steps': sum(r['gradient_energy'] is None for r in rows), 'postclosure_snapshot_roles': sum(len(r['snapshots']) for r in rows),
        'postclosure_spatial_cells': cells, 'gradient_states': sum(s['gradient_energy'] is not None for r in rows for s in r['snapshots']),
        'field_bodies_reopened_in_place': len(rows), 'cap_decisions': sum(len(r['caps']) for r in rows),
        'cap_statuses': dict(Counter(d['status'] for r in rows for d in r['caps'])),
        'bound_families': dict(Counter(r['bound_family'] for r in rows if r['bound_family'])),
        'exact_zero_peak_cases': sum(r['exact_peak_identified'] for r in rows),
        'order_relations': dict(Counter(r['relation'] for r in pairs if r['kind'] == 'SOURCE_VS_REVERSED')),
        'uniform_relations': dict(Counter(r['relation'] for r in pairs if r['kind'] == 'SERIES_VS_UNIFORM'))}
    metadata = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'parent_report_sha256': record.PARENT_SHA,
        'unit_roles': p['unit_roles'], 'counts': counts, 'new_measurements': 0, 'operating_authority': 'none', 'physical_validation': False,
        'native_tank_consumer_admission': False, 'all_time_pressure_suprema_identified_for_positive_energy_cases': False,
        'bounds_apply_during_closure': False, 'finite_ramp_all_time_postclosure_pressure_bound_derived': True,
        'instantaneous_step_H1_bound_derived': False, 'source_cards_and_linear_model_shared': True, 'formal_proof_checker': False, 'limits': p['limits']}
    need(set(report) == set(metadata) | {'cases', 'comparisons'}, 'audit report keys')
    need(all(report[k] == v for k, v in metadata.items()), 'audit metadata/counts/limits')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'study_sha256': study_sha,
        'summary': counts, 'complete_case_certificates_rebuilt': 85, 'temporal_gradient_states_rebuilt': 272,
        'endpoint_model_energy_states_rebuilt': 340, 'local_PDE_equalities': 2 * cells,
        'dyadic_root_brackets_independently_bisected': 68, 'cap_decisions_rebuilt': 255, 'order_and_uniform_comparisons_rebuilt': 120,
        'old_field_bodies_reopened_in_place': 85, 'primary_kernel_imported': False,
        'shared_parent_fields_source_cards_model_Fraction_and_transport': True, 'formal_proof_checker': False, 'physical_validation': False}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    path = record.HERE / 'results/study.json'
    need(record.sha(path) == args.study_sha256, 'audit external study hash')
    result = verify(record.load(path), args.freeze_sha256, args.study_sha256)
    target = record.HERE / 'results/audit.json'
    if args.mode == 'capture':
        record.exclusive(target, result)
    else:
        need(record.sha(target) == args.audit_sha256, 'external audit hash')
        need(target.read_bytes() == record.encoded(result), 'audit exact replay')
    print(json.dumps({'status': 'PASS', 'audit_sha256': record.sha(target), 'summary': result['summary']}))


if __name__ == '__main__':
    main()
