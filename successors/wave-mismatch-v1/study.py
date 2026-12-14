"""Complete continuous error boxes and exact finite mismatch witnesses."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
import time
import kernel
import record
import sources


def execute(p, mode):
    began = time.monotonic()
    cohort = sources.cohort()
    points = sources.points(p)
    witnesses, pairs, rows = [], [], []
    for g in cohort['geometries']:
        nominal = {v['shape']['kind']: v for v in cohort['profiles'] if v['geometry_id'] == g['geometry_id']}
        assert nominal['BOX']['shape']['pulses'] == nominal['TRIANGLE']['shape']['pulses']
        for point in points:
            actual = sources.actual(g, point)
            pair = []
            for kind in ['BOX', 'TRIANGLE']:
                profile = nominal[kind]
                state_id = f'w{len(witnesses):04d}'
                body = kernel.field_state(actual, profile['shape'], F(profile['shape']['duration']))
                body.update({'state_id': state_id, 'profile_id': profile['profile_id'], 'point_id': point['point_id'], 'actual_geometry': actual})
                ratio = body['energy_fraction']
                assert 0 <= ratio <= 1
                if point['axis'] == 'MATCHED':
                    assert ratio == 0
                binding = record.field(len(witnesses), body, mode)
                row = {'state_id': state_id, 'profile_id': profile['profile_id'], 'point_id': point['point_id'], 'actual_geometry': actual,
                    'residual_energy_fraction': ratio, 'field_binding': binding, 'postclosure_energy_conserved': True, 'mismatch_pressure_bound': False}
                witnesses.append(row)
                pair.append(row)
                rows.append({'spatial_cells': sum(len(s['cells']) for s in body['sections']), 'time_cells': body['time_cell_count']})
                assert time.monotonic() - began < p['resources']['phase_wall_seconds']
            eb, et = [r['residual_energy_fraction'] for r in pair]
            assert et < eb if eb else et == 0
            pairs.append({'geometry_id': g['geometry_id'], 'point_id': point['point_id'], 'BOX_state_id': pair[0]['state_id'],
                'TRIANGLE_state_id': pair[1]['state_id'], 'BOX_minus_TRIANGLE_fraction': eb - et, 'strict_reduction': eb > et,
                'same_base_L': True, 'same_duration': False})
        print(json.dumps({'geometry_completed': g['geometry_id'], 'witnesses': len(witnesses)}), flush=True)
    point_map = {q['point_id']: q for q in points}
    gmap = {g['geometry_id']: g for g in cohort['geometries']}
    boxes = []
    for profile in cohort['profiles']:
        candidates = [r for r in witnesses if r['profile_id'] == profile['profile_id']]
        for radii in product(p['error_levels'], repeat=3):
            bound = kernel.box_bound(gmap[profile['geometry_id']], profile['shape'], radii)
            eligible = [r for r in candidates if all(abs(F(point_map[r['point_id']][key])) <= F(rad) for key, rad in zip(['delta_T', 'delta_theta', 'delta_r'], radii))]
            worst = max(eligible, key=lambda r: r['residual_energy_fraction'])
            states = kernel.decisions(bound['energy_ratio_upper'], worst['residual_energy_fraction'], p['energy_budgets_over_initial'])
            boxes.append({'box_id': f'b{len(boxes):04d}', 'profile_id': profile['profile_id'], **bound,
                'witness_lower_state_id': worst['state_id'], 'decisions': states})
    counts = {'geometries': len(cohort['geometries']), 'profiles': len(cohort['profiles']), 'old_roles': len(cohort['old_ledger']),
        'point_roles_per_geometry': len(points), 'witnesses': len(witnesses), 'zero_energy_witnesses': sum(r['residual_energy_fraction'] == 0 for r in witnesses),
        'positive_energy_witnesses': sum(r['residual_energy_fraction'] > 0 for r in witnesses), 'paired_roles': len(pairs),
        'strict_smoothing_reductions': sum(r['strict_reduction'] for r in pairs), 'equal_smoothing_roles': sum(not r['strict_reduction'] for r in pairs),
        'continuous_boxes': len(boxes), 'budget_roles': sum(len(b['decisions']) for b in boxes),
        'budget_statuses': dict(Counter(s for b in boxes for s in b['decisions'])),
        'spatial_cells': sum(v['spatial_cells'] for v in rows), 'time_cells': sum(v['time_cells'] for v in rows),
        'canonical_field_bytes': sum(r['field_binding']['canonical_bytes'] for r in witnesses), 'gzip_field_bytes': sum(r['field_binding']['gzip_bytes'] for r in witnesses)}
    assert (len(witnesses), len(boxes), len(pairs), counts['budget_roles']) == (850, 4250, 425, 17000)
    for key, cap in [('spatial_cells', 'maximum_spatial_cells'), ('time_cells', 'maximum_time_cells'),
            ('canonical_field_bytes', 'maximum_total_canonical_field_bytes'), ('gzip_field_bytes', 'maximum_total_gzip_field_bytes')]:
        assert counts[key] <= p['resources'][cap], (key, counts[key], p['resources'][cap])
    return {'status': 'PASS', 'version': record.VERSION, 'cohort': cohort, 'points': points, 'witnesses': witnesses, 'pairs': pairs,
        'boxes': boxes, 'counts': counts, 'limits': p['limits'], 'parent_study_sha256': record.PARENT_STUDY_SHA, 'parent_audit_sha256': record.PARENT_AUDIT_SHA}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    target = record.HERE / 'results/study.json'
    if a.mode == 'capture':
        record.write(record.HERE / 'results/first-study-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
    else:
        assert record.sha(target) == a.study_sha256
    d = execute(p, a.mode)
    if a.mode == 'capture':
        record.write(target, d)
    else:
        assert target.read_bytes() == record.encoded(d)
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(target), 'counts': d['counts']}))
