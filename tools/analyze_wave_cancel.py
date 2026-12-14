"""Complete wave-cancellation tables, field catalogue and signed outward displays."""
import argparse
import csv
from fractions import Fraction as F
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/wave-cancel-v1'
OUT = OWNER / 'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record

FREEZE = '59121d53f91ea02eeb57200c4b8b61600d33fb58c0f4c65b4c4147c2b79b9cbd'
STUDY = '219c2077ec854b30d3d3883c82100aeedff94569391a0e41e9177df7b9041058'
AUDIT = '386aebb1616775509ca73dac3aded3ec6dd3bdedb982e266844efbe148300230'
UNITS = {'pressure_over_JvQ0_over_T': '1', 'flow_over_Q0': '1', 'time_over_T': '1',
    'travel_coordinate_over_T': '1', 'impedance_over_Jv_over_T': '1', 'energy_over_JvQ0_squared': '1'}


def outward(q):
    scale = 10**6
    x = F(q) * scale
    def fixed(n):
        return ('-' if n < 0 else '') + f'{abs(n) // scale}.{abs(n) % scale:06d}'
    return [fixed(x.__floor__()), fixed(x.__ceil__())]


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    assert outward(F(-1, 3)) == ['-0.333334', '-0.333333']
    d = record.load(STAGE / 'results/study.json')
    tables = {key: [] for key in ['parents', 'profiles', 'pulses', 'time-cells', 'snapshots', 'spatial-cells', 'pressure-regions', 'comparisons', 'caps']}
    for row in d['parent_ledger']:
        tables['parents'].append({k: row[k] for k in ['parent_case_id', 'geometry_id', 'gamma', 'accepted_residual_energy', 'accepted_finite_valve_peak', 'accepted_parent_proof_reused']} | row['field_binding'])
    catalogue = {'version': 'ae08/wave-cancel/field-catalogue/1.0.0', 'units': UNITS,
        'study_sha256': STUDY, 'new_fields': [], 'accepted_old_fields': []}
    for r in d['parent_ledger']:
        catalogue['accepted_old_fields'].append({'parent_case_id': r['parent_case_id'], **r['field_binding']})
    triangles = []
    for r in d['profiles']:
        pid, s, cmd = r['profile_id'], r['shape'], r['command']
        body = record.read_container(STAGE, r['field_binding'])
        catalogue['new_fields'].append({'profile_id': pid, **r['field_binding']})
        display = outward(r['global_pressure_peak'])
        tables['profiles'].append({'profile_id': pid, 'geometry_id': r['geometry_id'], 'base': s['kind'], 'L': s['L'], 'duration': s['duration'],
            **{k: cmd[k] for k in ['nonreopening', 'minimum_closing_rate', 'maximum_closing_rate', 'minimum_flow', 'maximum_flow']},
            'all_time_whole_line_peak': r['global_pressure_peak'], 'peak_display_lower': display[0], 'peak_display_upper': display[1],
            'attaining_time': r['pressure_peak_time'], 'residual_energy': r['residual_energy'], 'complete_closure_work': cmd['complete_closure_work'],
            'physical_validation': False})
        if s['kind'] == 'TRIANGLE' and r['geometry_id'] != 'uniform':
            triangles.append(F(r['global_pressure_peak']))
        for delay, weight in s['pulses']:
            tables['pulses'].append({'profile_id': pid, 'delay': delay, 'weight': weight})
        for c in body['time_cells']:
            row = {'profile_id': pid, 'start': c['start'], 'end': c['end']}
            for key in ['p', 'Q', 'closing_rate']:
                row.update({key + str(j): q for j, q in enumerate(c[key])})
            row.update(work_before=c['work_before'], work_increment=c['work_increment'])
            tables['time-cells'].append(row)
        for snap in r['snapshots']:
            tables['snapshots'].append({'profile_id': pid, **snap})
        for snap in body['snapshots']:
            for sec in snap['sections']:
                for c in sec['cells']:
                    row = {'profile_id': pid, 'snapshot': snap['label'], 'time': snap['time'], 'section': sec['section'], 'Z': sec['Z'], 'start': c['start'], 'end': c['end']}
                    for key in ['p', 'Q', 'p_t', 'Q_t']:
                        row.update({key + str(j): q for j, q in enumerate(c[key])})
                    row['energy'] = c['energy']
                    tables['spatial-cells'].append(row)
        for c in body['pressure_certificate']['regions']:
            row = {'profile_id': pid, **{k: c[k] for k in ['section', 'start', 'end', 'radial_derivative_lower']}}
            for key in ['kernel_mass', 'kernel_first_absolute_moment', 'point_time_maximum']:
                row.update({key + str(j): q for j, q in enumerate(c[key])})
            tables['pressure-regions'].append(row)
        for cap in r['pressure_caps']:
            tables['caps'].append({'profile_id': pid, **cap, 'global_pressure_peak': r['global_pressure_peak'],
                'normalized_model_margin': str(F(cap['cap']) - F(r['global_pressure_peak'])), 'physical_limit': False})
    for c in d['matched_box_comparisons']:
        lo, hi = outward(c['new_minus_old_peak'])
        tables['comparisons'].append({**c, 'difference_display_lower': lo, 'difference_display_upper': hi, 'old_peak_all_time': False})
    raw = {}
    for label, rows in tables.items():
        f = io.StringIO(newline='')
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['wave-cancel-' + label + '.csv'] = f.getvalue().encode()
    summary = {'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT, 'counts': d['counts'],
        'triangle_series_peak_range_outward': [outward(min(triangles))[0], outward(max(triangles))[1]],
        'BOX_peak': '1/2', 'uniform_TRIANGLE_peak': '3/8',
        'zero_model_margin_at_half_cap': sum(F(r['global_pressure_peak']) == F(1, 2) for r in d['profiles']),
        'catalogue_sha256': record.hashlib.sha256(record.encoded(catalogue)).hexdigest(),
        'CSV_sha256': {n: record.hashlib.sha256(v).hexdigest() for n, v in raw.items()},
        'CSV_rows': {'wave-cancel-' + n + '.csv': len(v) for n, v in tables.items()},
        'CSV_cells': sum(len(v) * len(v[0]) for v in tables.values()), 'physical_validation': False, 'waveform_optimality': False,
        'same_time_old_peak_comparison_is_finite_horizon_only': True}
    return summary, tables, raw, catalogue


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    summary, _, raw, catalogue = analyze()
    path = OUT / 'wave-cancel-analysis.json'
    cat_path = OUT / 'wave-cancel-field-catalogue.json'
    if a.check:
        assert path.read_bytes() == record.encoded(summary) and cat_path.read_bytes() == record.encoded(catalogue)
        for name, body in raw.items():
            assert (OUT / name).read_bytes() == body
    else:
        for name, body in raw.items():
            with (OUT / name).open('xb') as f:
                f.write(body)
        record.write(cat_path, catalogue)
        record.write(path, summary)
    print(summary)
