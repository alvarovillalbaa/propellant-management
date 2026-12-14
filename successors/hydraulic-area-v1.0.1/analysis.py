"""Postcapture claim/readback checks and exclusive descriptive table export."""
import argparse
import copy
import csv
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
import sys

import audit_reference as ref
import source
import study

FREEZE = 'a73b2755588dcc7a239ad2412854f9ef444e70af4cfb6e0abc3d1faca43ef1f5'
FIRST = 'f2cf96b8c5f32c0171aa0f08eef3fdbd262f09317cd4d0f0a9ee44a6ad8e51f4'
AUDIT = '4db18b4328e386d81693813b50fef7df5a7915c5b6e3f30c7d21ab1b1498203a'
OUT = study.HERE.parents[1] / 'docs/results/2026/11-18'


def validate(report):
    settings, slots, guards, parents = study.checked(FREEZE)
    assert report['version'] == study.VERSION and report['freeze_sha256'] == FREEZE
    assert report['status'] == 'PASS' and report['new_measurements'] == 0
    assert report['new_untouched_holdout'] is False
    for flag in ['physical_validation', 'full_horizon_readiness', 'continuous_compliance_certified']:
        assert report[flag] is False
    assert report['operating_authority'] == 'none'
    rows = report['cases']; assert len(rows) == 130
    slots = {s['slot_id']: s for s in slots}
    guards = {(g['slot_id'], g['guard_depth']): g for g in guards}
    rows_out = []; inherited = 0; checks = 0
    expected_keys = [(p['slot_id'], p['guard_depth'], p['closing_duration_s_exact']) for p in parents]
    assert [(r['slot_id'], r['guard_depth'], r['closing_duration_s_exact']) for r in rows] == expected_keys
    for row, parent in zip(rows, parents):
        guard = guards[row['slot_id'], row['guard_depth']]
        assert row['source_guard_row_sha256'] == hashlib.sha256(study.encoded(guard)).hexdigest()
        assert row['source_closing_row_sha256'] == hashlib.sha256(study.encoded(parent)).hexdigest()
        for flag in ['physical_validation', 'full_horizon_readiness', 'continuous_compliance_certified']:
            assert row[flag] is False
        checks += 5
        if row['mode'] == 'INHERITED_PARENT_SCALARS':
            assert row['inherited_parent_supply_status'] == parent['supply_status']
            assert row['new_hydraulic_tail_computed'] is False
            inherited += 1
            continue
        assert row['mode'] == 'PRESSURE_COUPLED_AREA_TAIL'
        slot = slots[row['slot_id']]; p = ref.parameters(slot, guard)
        assert row['initial']['K'] > 0 and abs(row['initial']['K'] - p['K']) <= max(1e-12, abs(p['K']) * 1e-12)
        assert row['source_status_not_promoted'] == parent['supply_status']
        tau = F(row['closing_duration_s_exact']); command = F(row['command_time_s_exact'])
        horizon = F(str(slot['case']['sample_period_s'])) * len(slot['case']['boundary'])
        assert F(row['computed_until_s_exact']) == min(command + tau, horizon)
        assert row['closure_complete_within_known_horizon'] == (command + tau <= horizon)
        assert row['numerical_status'] == 'PASS' and all(row['numerical_checks'].values())
        final = row['response']['final']; mass = final['outflow_kg']
        baseline = float(F(parent['additional_outflow_kg_exact']))
        assert abs(F(str(mass)) - F(str(baseline)) * F(str(row['area_over_prescribed_tail_outflow']))) <= F('1e-12')
        assert abs(F(str(mass)) - F(str(baseline)) - F(str(row['area_minus_prescribed_tail_outflow_kg']))) <= F('1e-12')
        assert row['response']['continuous_compliance_certified'] is False
        assert row['response']['full_horizon_readiness'] is False
        wetting = []
        c = slot['case']['config']; rho = float(c['fluid']['density_kg_m3'])
        area = float(c['geometry']['length_m']) * float(c['geometry']['width_m'])
        for point in row['response']['checkpoints']:
            if point['flow_kg_s'] > 0:
                wetting.append(point['mass_kg'] / (rho * area) + point['eta_m'] - float(c['geometry']['pickup_height_m']))
        rows_out.append({'slot_id': row['slot_id'], 'guard_depth': row['guard_depth'],
            'closing_duration_s_exact': str(tau), 'closure_complete': row['closure_complete_within_known_horizon'],
            'prescribed_tail_kg': baseline, 'area_tail_kg': mass,
            'area_over_prescribed': row['area_over_prescribed_tail_outflow'],
            'additional_outflow_kg': row['area_minus_prescribed_tail_outflow_kg'],
            'K_Pa_s2_kg2': p['K'], 'K_fraction_at_open': p['K'] / (p['K'] + row['initial']['R']),
            'credited_tail_kg': final['credited_mass_kg'],
            'sampled_domain_exit': row['response']['first_sampled_domain_exit'] is not None,
            'sampled_positive_flow_wetting_violation': min(wetting) <= 0 if wetting else False,
            'minimum_sampled_positive_flow_wetting_m': min(wetting) if wetting else None,
            'head_work_J': final['head_work_J'], 'line_dissipation_J': final['line_dissipation_J'],
            'valve_dissipation_J': final['valve_dissipation_J'], 'continuous_compliance_certified': False,
            'physical_validation': False})
        checks += 10
    assert inherited == 98 and len(rows_out) == 32
    return rows_out, checks


def build():
    assert study.sha(study.HERE / 'results/study.json') == FIRST
    assert study.sha(study.HERE / 'results/independent.json') == AUDIT
    report = study.load(study.HERE / 'results/study.json')
    audit = study.load(study.HERE / 'results/independent.json')
    assert audit['status'] == 'PASS' and audit['study_sha256'] == FIRST
    old = study.load(study.HERE.parent / 'hydraulic-area-v1/results/study.json')
    old_failures = [r for r in old['cases'] if r.get('numerical_status') == 'FAIL']
    assert old['status'] == 'FAIL' and len(old_failures) == 2
    rows, checks = validate(report)
    ratios = [r['area_over_prescribed'] for r in rows]
    summary = {'version': study.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': FIRST,
        'independent_sha256': AUDIT, 'status': 'PASS', 'scheduled_rows': 130,
        'new_hydraulic_tails': 32, 'inherited_parent_rows': 98,
        'primary_numerical_status': report['status'], 'first_1_0_0_primary_failures_retained': 2,
        'all32_area_outflow_exceeds_prescribed': all(r['additional_outflow_kg'] > 0 for r in rows),
        'area_over_prescribed_tail_range': [min(ratios), max(ratios)],
        'incomplete_closures_at_known_horizon': sum(not r['closure_complete'] for r in rows),
        'tails_with_sampled_domain_exit': sum(r['sampled_domain_exit'] for r in rows),
        'tails_with_positive_flow_sampled_wetting_violation': sum(r['sampled_positive_flow_wetting_violation'] for r in rows),
        'grouped_readback_checks': checks, 'table_fields_read_back': len(rows) * len(rows[0]),
        'independent_numeric_comparisons': audit['independent_numeric_comparisons'],
        'independent_pressure_root_controls': audit['independent_pressure_root_controls'],
        'independent_parameter_and_accounting_predicates': audit['independent_parameter_and_accounting_predicates'],
        'new_measurements': 0, 'new_untouched_holdout': False, 'physical_validation': False,
        'continuous_compliance_certified': False, 'full_horizon_readiness': False,
        'operating_authority': 'none',
        'limits': 'Conditional quasi-steady constant-coefficient circuit; sampled diagnostics, no fluid inertia, cavitation, Reynolds transition, measured backpressure or real valve identification.'}
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    parsed = list(csv.DictReader(io.StringIO(stream.getvalue())))
    assert len(parsed) == 32
    for raw, row in zip(rows, parsed):
        for key, value in raw.items():
            assert row[key] == str(value)
    return summary, stream.getvalue().encode(), report


def refusals(report):
    active = next(i for i, r in enumerate(report['cases']) if r['mode'] == 'PRESSURE_COUPLED_AREA_TAIL')
    mutations = [lambda r: r['cases'].pop(),
        lambda r: r['cases'].__setitem__(0, copy.deepcopy(r['cases'][1])),
        lambda r: r.__setitem__('physical_validation', True),
        lambda r: r.__setitem__('full_horizon_readiness', True),
        lambda r: r['cases'][active].__setitem__('continuous_compliance_certified', True),
        lambda r: r['cases'][active].__setitem__('source_guard_row_sha256', '0' * 64),
        lambda r: r['cases'][active].__setitem__('area_over_prescribed_tail_outflow', 100.),
        lambda r: r['cases'][active].__setitem__('source_status_not_promoted', 'FORGED'),
        lambda r: r['cases'][active]['initial'].__setitem__('K', -1.),
        lambda r: r['cases'][active].__setitem__('computed_until_s_exact', '999')]
    for mutate in mutations:
        forged = copy.deepcopy(report); mutate(forged)
        try:
            validate(forged)
        except (AssertionError, ValueError, KeyError):
            continue
        raise ValueError('forged source/use claim admitted')
    return len(mutations)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true')
    parser.add_argument('--refusals', action='store_true'); args = parser.parse_args()
    summary, table, report = build()
    if args.refusals:
        print(json.dumps({'status': 'PASS', 'in_memory_claim_refusals': refusals(report)}))
        return
    for path, data in [(OUT / 'hydraulic-area-analysis.json', study.encoded(summary)),
                       (OUT / 'hydraulic-area-tails.csv', table)]:
        if args.check:
            assert path.read_bytes() == data
        else:
            with path.open('xb') as stream:
                stream.write(data)
    print(json.dumps(summary))


if __name__ == '__main__':
    main()

