"""Every accepted point field and complete unchanged continuous-box cap cohort."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import kernel
import record
import source


def run(pin, p):
    old_points, old_boxes, wave = source.accepted()
    rows, windows, caps = [], [], []
    for old in old_points['cases']:
        energy = Q(old['energy'])
        geom = kernel.geometry(old['actual_geometry'])
        lower = energy/geom['pressure_weight_H']
        if lower*lower > Q(old['pressure_fourth_upper']):
            raise ValueError('recurrent lower contradicts accepted point upper')
        rows.append({k: old[k] for k in ['state_id', 'profile_id', 'point_id', 'actual_geometry', 'field_binding', 'energy', 'gradient_energy', 'closure_pressure_max']}|
            {**geom, 'all_future_pressure_squared_lower': lower,
             'strictly_improves_closure_squared_lower': lower > Q(old['closure_pressure_max'])**2})
        for n in p['window_multipliers']:
            windows.append({'state_id': old['state_id'], 'window_multiplier': n,
                'duration_squared': Q(n)**2*geom['primitive_Poincare_D'],
                'pressure_squared_lower': kernel.window_lower(energy, geom['pressure_weight_H'], n)})
        for cap in p['pressure_caps']:
            proof = kernel.cap_window(energy, geom['pressure_weight_H'], cap)
            caps.append({'state_id': old['state_id'], 'cap': cap, **proof,
                'duration_squared': None if proof['window_multiplier'] is None else proof['window_multiplier']**2*geom['primitive_Poincare_D']})
    by_id = {r['state_id']: r for r in rows}
    point_offsets = {r['point_id']: r for r in wave['points']}
    by_profile = {pid: [r for r in rows if r['profile_id'] == pid] for pid in {r['profile_id'] for r in rows}}
    boxes, membership = [], 0
    for old in old_boxes['cases']:
        radii = list(map(Q, old['radii']))
        eligible = [r for r in by_profile[old['profile_id']] if all(abs(Q(point_offsets[r['point_id']][key])) <= limit
                    for key, limit in zip(['delta_T', 'delta_theta', 'delta_r'], radii, strict=True))]
        if len(eligible) != old['eligible_registered_points']:
            raise ValueError('complete inherited point-box membership')
        for point in eligible:
            if point['all_future_pressure_squared_lower']**2 > Q(old['pressure_fourth_upper']):
                raise ValueError('point recurrence contradicts box upper')
            membership += 1
        best = max(eligible, key=lambda r: r['all_future_pressure_squared_lower'])
        decisions = [kernel.box_decision(old['pressure_fourth_upper'], old['registered_closure_lower'], best['all_future_pressure_squared_lower'], cap) for cap in p['pressure_caps']]
        boxes.append({k: old[k] for k in ['box_id', 'profile_id', 'radii', 'pressure_fourth_upper', 'registered_closure_lower', 'registered_closure_lower_state_id']}|
            {'eligible_registered_points': len(eligible), 'recurrent_squared_lower': best['all_future_pressure_squared_lower'],
             'recurrent_witness_state_id': best['state_id'], 'old_cap_decisions': old['cap_decisions'], 'cap_decisions': decisions})
    pairs = []
    for old in old_points['pairs']:
        b, t = [by_id[old[k]] for k in ['BOX_state_id', 'TRIANGLE_state_id']]
        if b['actual_geometry'] != t['actual_geometry'] or t['all_future_pressure_squared_lower'] > b['all_future_pressure_squared_lower']:
            raise ValueError('matched smoothing lower-bound order')
        pairs.append({'BOX_state_id': b['state_id'], 'TRIANGLE_state_id': t['state_id'],
            'lower_squared_reduction': b['all_future_pressure_squared_lower']-t['all_future_pressure_squared_lower'],
            'strict_lower_bound_reduction': t['all_future_pressure_squared_lower'] < b['all_future_pressure_squared_lower'],
            'strict_actual_supremum_reduction_claimed': False})
    counts = {'source_fields': len(rows), 'positive_energy_states': sum(Q(r['energy']) > 0 for r in rows),
        'zero_states': sum(Q(r['energy']) == 0 for r in rows), 'fixed_window_roles': len(windows), 'point_cap_roles': len(caps),
        'point_cap_statuses': dict(Counter(c['status'] for c in caps)),
        'point_lower_improvements_over_closure': sum(r['strictly_improves_closure_squared_lower'] for r in rows),
        'boxes': len(boxes), 'box_cap_roles': 4*len(boxes),
        'box_cap_statuses': dict(Counter(v for b in boxes for v in b['cap_decisions'])),
        'new_box_refutations': sum(v == 'REFUTED_BY_RECURRENT_ENERGY_BOUND' for b in boxes for v in b['cap_decisions']),
        'point_box_memberships': membership, 'smoothing_pairs': len(pairs),
        'strict_smoothing_lower_bound_reductions': sum(p['strict_lower_bound_reduction'] for p in pairs)}
    if (len(rows), len(windows), len(caps), len(boxes), membership, len(pairs)) != (850, 2550, 3400, 4250, 55250, 425):
        raise ValueError('complete registered cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': source.PINS,
        'counts': counts, 'points': rows, 'windows': windows, 'point_caps': caps, 'boxes': boxes, 'pairs': pairs,
        'unit_roles': p['unit_roles'], 'limits': p['limits'], 'new_measurements': 0,
        'future_wave_histories_recomputed': False, 'exact_pressure_peak_or_attaining_time_identified': False,
        'pressure_during_command_bounded': False, 'old_energy_decisions_reclassified': False,
        'damped_or_physical_line_recurrence_claimed': False, 'native_admission': False,
        'physical_validation': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256')
    args = parser.parse_args()
    protocol = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256, protocol)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact study replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
