"""Exact report views and deterministic outward display; no new wave fields."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import io
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/gradient-pressure-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
import audit
import record

FREEZE = '458f7d0c680c4cc34cbd1c72b8b1694d2b5d505361dee05e1b93b41eee02a352'
STUDY = '474a62edcd57b9b89162837899bfd7e4e8dadb84a918c912c030a2d5260fa15b'
AUDIT = 'f3b86aa1f41fe903b1b2a5f73a3b598c4c9b2ff483e61152d65c3c14555e0987'


def accepted():
    p = record.checked(FREEZE)
    if record.sha(STAGE / 'results/study.json') != STUDY or record.sha(STAGE / 'results/audit.json') != AUDIT:
        raise ValueError('accepted result identity differs')
    report = record.load(STAGE / 'results/study.json')
    independent = record.load(STAGE / 'results/audit.json')
    if audit.verify(report, FREEZE, STUDY) != independent:
        raise ValueError('independent accepted result differs')
    return p, report, independent


def field_graph(report, protocol):
    errors = []
    try:
        parent = record.parent()
        if len(report['cases']) != 85 or report['unit_roles'] != protocol['unit_roles']:
            raise ValueError('case count or unit roles differ')
        paths = set()
        for row, source in zip(report['cases'], parent['cases'], strict=True):
            binding = row['field_binding']
            if row['id'] != source['id'] or binding != source['field_binding'] or binding['path'] in paths:
                raise ValueError('case/parent field graph differs')
            paths.add(binding['path'])
            body = record.read_field(binding)
            if body['case_id'] != row['id'] or body['unit_roles'] != parent['unit_roles']:
                raise ValueError('canonical body link/units differ')
    except ValueError as exc:
        errors.append({'code': 'gradient_pressure_field_graph_refused', 'reason': str(exc)})
    return errors


def decimal_out(value, upper=False):
    value = F(value)
    scale = 10 ** 9
    n = -((-value.numerator * scale) // value.denominator) if upper else value.numerator * scale // value.denominator
    sign = '-' if n < 0 else ''
    n = abs(n)
    return sign + str(n // scale) + '.' + str(n % scale).zfill(9)


def table_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    p, report, independent = accepted()
    if field_graph(report, p):
        raise ValueError('transitive field graph failed')
    tables = {}
    cases, snapshots, caps, fields = [], [], [], []
    for c in report['cases']:
        bracket = c['upper_bound_root_bracket']
        cases.append({'case_id': c['id'], 'gamma': c['gamma'], 'regularity': c['regularity'], 'energy': c['residual_model_energy'],
            'derivative_energy': c['gradient_energy'], 'lower_exact': c['sampled_spatial_essential_sup_lower'],
            'lower_downward_9dp': decimal_out(c['sampled_spatial_essential_sup_lower']), 'upper_root_lo': None if bracket is None else bracket[0],
            'upper_root_hi': None if bracket is None else bracket[1], 'upper_upward_9dp': None if bracket is None else decimal_out(bracket[1], True),
            'pressure_squared_bound': c['pressure_squared_bound'], 'pressure_fourth_bound': c['pressure_fourth_bound'], 'bound_family': c['bound_family'],
            'root_degree': c['bound_root_degree'], 'radicand': c['bound_radicand'], 'exact_zero_peak': c['exact_peak_identified']})
        for s in c['snapshots']:
            snapshots.append({'case_id': c['id'], 'gamma': c['gamma'], **s})
        for d in c['caps']:
            point = d['witness'] or {}
            caps.append({'case_id': c['id'], 'gamma': c['gamma'], 'cap': d['cap'], 'status': d['status'],
                **{'witness_' + k: point.get(k) for k in ['label', 'time', 'section', 'cell', 'r', 'pressure']}})
        fields.append({'case_id': c['id'], 'parent_stage': 'successors/series-energy-v1', **c['field_binding']})
    contrasts = [dict(c) for c in report['comparisons']]
    strata = []
    statuses = ['ALL_TIME_BOUND_WITHIN_CAP', 'REFUTED_BY_FINITE_SNAPSHOT', 'INCONCLUSIVE_BOUNDS', 'NO_H1_UPPER_BOUND_FOR_STEP']
    for gamma in ['0', '1/4', '1', '2', '4']:
        for cap in p['pressure_caps']:
            grouped = [d for c in report['cases'] if c['gamma'] == gamma for d in c['caps'] if d['cap'] == cap]
            counts = Counter(d['status'] for d in grouped)
            strata.append({'gamma': gamma, 'cap': cap, 'cases': len(grouped), **{k: counts[k] for k in statuses}})
    for name, rows in [('cases', cases), ('snapshots', snapshots), ('caps', caps), ('comparisons', contrasts), ('fields', fields), ('cap-strata', strata)]:
        tables['gradient-pressure-' + name + '.csv'] = rows
    payloads = {name: table_bytes(rows) for name, rows in tables.items()}
    import hashlib
    result = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'summary': report['counts'], 'CSV': {name: {'sha256': hashlib.sha256(payloads[name]).hexdigest(), 'bytes': len(payloads[name]), 'rows': len(rows), 'cells': sum(len(r) for r in rows)} for name, rows in tables.items()},
        'CSV_rows': sum(len(rows) for rows in tables.values()), 'CSV_cells': sum(len(row) for rows in tables.values() for row in rows),
        'outward_case_intervals': [{k: row[k] for k in ['case_id', 'lower_downward_9dp', 'upper_upward_9dp']} for row in cases],
        'finite_ramp_all_time_postclosure_bound': True, 'exact_positive_energy_peak': False, 'all_time_bound_for_steps': False,
        'preclosure_pressure_certificate': False, 'new_measurements': 0, 'physical_validation': False, 'operating_authority': 'none', 'limits': p['limits']}
    return result, tables, payloads


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    analysis, _, payloads = analyze()
    for name, raw in payloads.items():
        path = OUT / name
        if args.check:
            if path.read_bytes() != raw:
                raise ValueError('CSV differs:' + name)
        else:
            with path.open('xb') as stream:
                stream.write(raw)
    target = OUT / 'gradient-pressure-analysis.json'
    if args.check:
        if target.read_bytes() != record.encoded(analysis):
            raise ValueError('analysis differs')
    else:
        record.exclusive(target, analysis)
    print({'status': 'PASS', 'CSV_rows': analysis['CSV_rows'], 'CSV_cells': analysis['CSV_cells']})


if __name__ == '__main__':
    main()
