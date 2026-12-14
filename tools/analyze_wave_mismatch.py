"""Bounded tables for every registered mismatch, box and paired comparison."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/wave-mismatch-v1'
OUT = OWNER / 'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record

FREEZE = '57b18ff8e49efcc59f56a78a8d689fcde4d7c45b8d3cb74083be2bb026cbb0d9'
STUDY = 'fb5ff1d798650edd78c71220030471b9098fc3b7adf72066c316eb4b4e4de688'
AUDIT = '77f3b9a3a48a86bc7de9de3c31ea4a1173cd50d1b4fb3696d428a0ef9e393f25'
UNITS = {'residual_energy_over_actual_initial_energy': '1', 'actual_total_transit_over_nominal': '1',
    'section_transit_over_nominal_total_transit': '1', 'section_fraction_error_absolute': '1',
    'impedance_ratio_relative_error': '1', 'pressure_over_actual_JQ0_over_nominal_transit': '1', 'flow_over_Q0': '1'}


def outward(q):
    scale = 10**6
    x = F(q)*scale
    def fixed(n):
        return ('-' if n < 0 else '') + f'{abs(n)//scale}.{abs(n)%scale:06d}'
    return [fixed(x.__floor__()), fixed(x.__ceil__())]


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    d = record.load(STAGE / 'results/study.json')
    assert outward(F(-1, 3)) == ['-0.333334', '-0.333333']
    profiles = {r['profile_id']: r for r in d['cohort']['profiles']}
    points = {r['point_id']: r for r in d['points']}
    states = {r['state_id']: r for r in d['witnesses']}
    tables = {'points': d['points'], 'witnesses': [], 'pairs': d['pairs'], 'boxes': []}
    catalogue = {'version': 'ae08/wave-mismatch/field-catalogue/1.0.0', 'units': UNITS, 'study_sha256': STUDY,
        'new_fields': [], 'accepted_nominal_fields': [], 'accepted_older_fields': []}
    for r in d['cohort']['profiles']:
        catalogue['accepted_nominal_fields'].append({'profile_id': r['profile_id'], **r['parent_field_binding']})
    for r in d['cohort']['old_ledger']:
        catalogue['accepted_older_fields'].append({'parent_case_id': r['parent_case_id'], **r['field_binding']})
    for r in d['witnesses']:
        body = record.read_container(STAGE, r['field_binding'])
        assert body['state_id'] == r['state_id'] and body['energy_fraction'] == r['residual_energy_fraction']
        catalogue['new_fields'].append({'state_id': r['state_id'], **r['field_binding']})
        tables['witnesses'].append({k: r[k] for k in ['state_id', 'profile_id', 'point_id', 'residual_energy_fraction']} |
            {k: r['actual_geometry'][k] for k in ['total_transit', 'split', 'ratio']} |
            {'spatial_cells': sum(len(s['cells']) for s in body['sections']), 'time_cells': body['time_cell_count'],
                'work_tape_sha256': body['time_coefficients_and_work_sha256'], 'pressure_bound_under_mismatch': False})
    for r in d['boxes']:
        lower = states[r['witness_lower_state_id']]['residual_energy_fraction']
        tables['boxes'].append({'box_id': r['box_id'], 'profile_id': r['profile_id'],
            **{k: v for k, v in zip(['eT', 'eTheta_absolute', 'er'], r['radii'])},
            'closing_density_L1_upper': r['rate_L1_upper'], 'energy_ratio_upper': r['energy_ratio_upper'],
            'largest_registered_point_energy': lower, 'witness_state_id': r['witness_lower_state_id'],
            **{'budget_' + str(i): v for i, v in enumerate(r['decisions'])}})
    raw = {}
    for name, rows in tables.items():
        f = io.StringIO(newline='')
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['wave-mismatch-' + name + '.csv'] = f.getvalue().encode()
    maxima = {}
    for kind in ['BOX', 'TRIANGLE']:
        candidates = [r for r in d['witnesses'] if profiles[r['profile_id']]['shape']['kind'] == kind]
        worst = max(candidates, key=lambda r: F(r['residual_energy_fraction']))
        maxima[kind] = {'state_id': worst['state_id'], 'point': points[worst['point_id']],
            'energy_fraction': worst['residual_energy_fraction'], 'outward': outward(worst['residual_energy_fraction']),
            'scope': 'largest registered point only, not continuous supremum'}
    budget_counts = {cap: dict(Counter(r['decisions'][i] for r in d['boxes'])) for i, cap in enumerate(p['energy_budgets_over_initial'])}
    zeros_by_axis = dict(Counter(points[r['point_id']]['axis'] for r in d['witnesses'] if not F(r['residual_energy_fraction'])))
    summary = {'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT, 'counts': d['counts'],
        'budget_status_counts': budget_counts, 'zero_energy_points_by_axis': zeros_by_axis, 'largest_registered_points': maxima,
        'catalogue_sha256': record.hashlib.sha256(record.encoded(catalogue)).hexdigest(),
        'CSV_sha256': {n: record.hashlib.sha256(v).hexdigest() for n, v in raw.items()},
        'CSV_rows': {'wave-mismatch-' + n + '.csv': len(v) for n, v in tables.items()},
        'CSV_cells': sum(len(v)*len(v[0]) for v in tables.values()), 'physical_validation': False,
        'continuous_bounds_are_conservative': True, 'all_time_local_pressure_bound_under_mismatch': False,
        'same_duration_smoothing_comparison': False, 'new_source_body_or_measurement': False}
    return summary, tables, raw, catalogue


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    summary, _, raw, catalogue = analyze()
    for name, obj in [('wave-mismatch-analysis.json', summary), ('wave-mismatch-field-catalogue.json', catalogue)]:
        if a.check:
            assert (OUT / name).read_bytes() == record.encoded(obj)
        else:
            record.write(OUT / name, obj)
    for name, data in raw.items():
        if a.check:
            assert (OUT / name).read_bytes() == data
        else:
            with (OUT / name).open('xb') as f:
                f.write(data)
    print({'status': 'PASS', 'counts': summary['counts'], 'CSV_rows': summary['CSV_rows'], 'CSV_cells': summary['CSV_cells']})
