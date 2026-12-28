"""Complete exact-geometry cancellation matrix; first fields remain immutable."""
import argparse
from fractions import Fraction as F
import json
import time
import kernel
import record
import sources


def execute(p, mode):
    began = time.monotonic()
    geos, ledger = sources.cohort()
    profiles, comparisons = [], []
    for g in geos:
        for kind in ['BOX', 'TRIANGLE']:
            report, payload = kernel.analyze(g, kernel.shape(g, kind), p)
            report['field_binding'] = record.field(len(profiles), payload, mode)
            profiles.append(report)
            if kind == 'BOX':
                old = next(c for c in ledger if c['geometry_id'] == g['geometry_id'] and F(c['gamma']) == 4)
                difference = report['global_pressure_peak'] - F(old['accepted_finite_valve_peak'])
                comparisons.append({'profile_id': report['profile_id'], 'parent_case_id': old['parent_case_id'], 'same_duration': True,
                    'new_all_time_peak': report['global_pressure_peak'], 'old_finite_valve_peak': old['accepted_finite_valve_peak'],
                    'new_minus_old_peak': difference, 'peak_relation': 'ABOVE' if difference > 0 else 'BELOW' if difference < 0 else 'EQUAL',
                    'new_residual_energy': F(0), 'accepted_old_residual_energy': old['accepted_residual_energy'], 'old_proof_reused': True})
            assert time.monotonic() - began < p['resources']['phase_wall_seconds']
            print(json.dumps({'profile': report['profile_id'], 'completed': len(profiles)}), flush=True)
    counts = {'geometries': len(geos), 'parent_roles': len(ledger), 'profiles': len(profiles),
        'nonreopening_profiles': sum(r['command']['nonreopening'] for r in profiles),
        'signed_rate_diagnostics': sum(not r['command']['nonreopening'] for r in profiles),
        'zero_residual_profiles': sum(r['residual_energy'] == 0 for r in profiles), 'snapshot_labels': sum(len(r['snapshots']) for r in profiles),
        'spatial_cells': sum(s['spatial_cells'] for r in profiles for s in r['snapshots']),
        'time_cells': sum(len(record.read_container(record.HERE, r['field_binding'])['time_cells']) for r in profiles),
        'pressure_roles': sum(len(r['pressure_caps']) for r in profiles),
        'within_model_pressure_caps': sum(c['within_model_cap'] for r in profiles for c in r['pressure_caps']),
        'matched_box_comparisons': len(comparisons), 'box_peak_above_old_finite': sum(c['peak_relation'] == 'ABOVE' for c in comparisons),
        'box_peak_below_old_finite': sum(c['peak_relation'] == 'BELOW' for c in comparisons),
        'box_peak_equal_old_finite': sum(c['peak_relation'] == 'EQUAL' for c in comparisons),
        'accepted_old_positive_residuals': sum(F(c['accepted_old_residual_energy']) > 0 for c in comparisons),
        'canonical_field_bytes': sum(r['field_binding']['canonical_bytes'] for r in profiles),
        'gzip_field_bytes': sum(r['field_binding']['gzip_bytes'] for r in profiles)}
    assert (len(geos), len(ledger), len(profiles), counts['snapshot_labels'], len(comparisons)) == (17, 85, 34, 238, 17)
    for key, limit in [('spatial_cells', 'maximum_spatial_cells'), ('canonical_field_bytes', 'maximum_total_canonical_field_bytes'),
            ('gzip_field_bytes', 'maximum_total_gzip_field_bytes')]:
        assert counts[key] <= p['resources'][limit]
    return {'status': 'PASS', 'version': record.VERSION, 'geometries': geos, 'parent_ledger': ledger,
        'parent_report_sha256': record.PINS, 'profiles': profiles, 'matched_box_comparisons': comparisons,
        'counts': counts, 'limits': p['limits']}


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
        assert target.read_bytes() == record.encoded(d), 'exact profile and field replay'
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(target), 'counts': d['counts']}))
