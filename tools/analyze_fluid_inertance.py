"""Descriptive readback of pinned accepted closure-tail results; no model fitting."""

import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/fluid-inertance-v1.0.2'
OUT = OWNER / 'docs/results/2026/11-18'
FREEZE = 'b826705761b1413437d42d3c458e4de45c7e380a4676fdbe809dbef7fb960b10'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def table(rows):
    text = io.StringIO(newline=''); writer = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    return text.getvalue().encode()


def analyze():
    if sha(STAGE / 'freeze.json') != FREEZE: raise ValueError('accepted freeze changed')
    sys.path.insert(0, str(STAGE)); import study
    settings = study.checked(FREEZE)
    report = study.admission.load(STAGE / 'results/study.json'); audit = study.admission.load(STAGE / 'results/independent.json')
    assert report['status'] == audit['status'] == 'PASS' and report['version'] == audit['version'] == study.VERSION
    assert audit['study_sha256'] == sha(STAGE / 'results/study.json') and audit['freeze_sha256'] == FREEZE
    slots, guards, closing, parents, h, ref = study.admission.checked()
    source = {(p['slot_id'], p['guard_depth'], p['closing_duration_s_exact']): p for p in parents}
    slot_index = {s['slot_id']: s for s in slots}
    rows = []; seeds = {}; groups = {r: [] for r in settings['inertia_time_over_closing_time_exact']}
    for item in report['rows']:
        old = source[item['slot_id'], item['guard_depth'], item['closing_duration_s_exact']]
        assert hashlib.sha256(study.encoded(old)).hexdigest() == item['source_row_sha256']
        active = item['mode'] == 'INERTIAL_COLUMN_TAIL'
        retained = old['response']['final']['outflow_kg'] if old['mode'] == 'PRESSURE_COUPLED_AREA_TAIL' else None
        row = {'slot_id': item['slot_id'], 'guard_depth': item['guard_depth'],
               'closing_duration_s_exact': item['closing_duration_s_exact'], 'inertia_time_over_closing_time_exact': item['inertia_time_over_closing_time_exact'],
               'mode': item['mode'], 'numerical_status': item.get('numerical_status', 'INHERITED_NOT_RECOMPUTED'),
               'historical_supply_status': old.get('source_status_not_promoted', old.get('inherited_parent_supply_status')),
               'retained_quasi_outflow_kg': retained, 'inertial_cutoff_outflow_kg': None,
               'inertial_cutoff_minus_quasi_kg': None, 'inertial_cutoff_over_quasi': None,
               'initial_column_kinetic_J': None, 'closure_complete_within_known_horizon': None,
               'sampled_proxy_domain_exit': None, 'maximum_sampled_valve_inlet_Pa_abs': None,
               'conditional_valve_inlet_left_limit_Pa_abs': None,
               'conditional_valve_drop_over_terminal_head': None,
               'conditional_limit_above_proxy_pressure_card': None,
               'remaining_outflow_upper_kg_exact': None,
               'unresolved_acoustic_applicability': True}
        if active:
            assert item['numerical_status'] == 'PASS' and all(item['checks'].values())
            end, tail, p = item['response']['final'], item['remainder'], item['parameters']
            row.update(inertial_cutoff_outflow_kg=end['outflow_kg'],
                       inertial_cutoff_minus_quasi_kg=end['outflow_kg'] - retained,
                       inertial_cutoff_over_quasi=end['outflow_kg'] / retained,
                       initial_column_kinetic_J=p['kinetic0_J'],
                       closure_complete_within_known_horizon=item['closure_complete_within_known_horizon'],
                       sampled_proxy_domain_exit=item['response']['first_sampled_domain_exit'] is not None,
                       maximum_sampled_valve_inlet_Pa_abs=max(point['valve_inlet_pressure_Pa_abs'] for point in item['response']['checkpoints']))
            seed = item['slot_id'], item['guard_depth']; kv = p['exact_coefficients']['kv']
            if seed in seeds: assert seeds[seed] == kv
            seeds[seed] = kv
            if tail['mode'] == 'CONDITIONAL_FULL_CLOSURE_LIMIT':
                lo, hi = map(F, tail['valve_inlet_left_limit_Pa_abs_exact']); a, b = map(F, tail['normalized_terminal_head_exact'])
                back = F(float(slot_index[seed[0]]['case']['config']['consumer']['minimum_pressure_Pa_abs']))
                amplitude = ((lo + hi) / 2 - back) / (F(p['head0']) * (a + b) / 2)
                upper_card = F(float(slot_index[seed[0]]['case']['config']['fluid']['pressure_range_Pa_abs'][1]))
                row.update(conditional_valve_inlet_left_limit_Pa_abs=float((lo + hi) / 2),
                           conditional_valve_drop_over_terminal_head=float(amplitude),
                           conditional_limit_above_proxy_pressure_card=lo > upper_card,
                           remaining_outflow_upper_kg_exact=tail['additional_outflow_upper_kg_exact'])
            else: assert tail['mode'] == 'KNOWN_HORIZON_TRUNCATED'
            groups[item['inertia_time_over_closing_time_exact']].append(row)
        rows.append(row)
    assert len(rows) == 258 and sum(len(v) for v in groups.values()) == 128 and len(seeds) == 8
    guard = settings['paired_mass_descriptive_guard_kg']; summary_rows = []
    for ratio, members in groups.items():
        assert len(members) == 32
        complete = [r for r in members if r['closure_complete_within_known_horizon']]
        summary_rows.append({'inertia_time_over_closing_time_exact': ratio, 'inertial_rows': len(members),
                             'complete_closures': len(complete), 'truncated_at_source_horizon': len(members) - len(complete),
                             'cutoff_mass_above_quasi_by_guard': sum(r['inertial_cutoff_minus_quasi_kg'] > guard for r in members),
                             'cutoff_mass_within_guard': sum(abs(r['inertial_cutoff_minus_quasi_kg']) <= guard for r in members),
                             'cutoff_mass_below_quasi_by_guard': sum(r['inertial_cutoff_minus_quasi_kg'] < -guard for r in members),
                             'minimum_cutoff_over_quasi_mass': min(r['inertial_cutoff_over_quasi'] for r in members),
                             'maximum_cutoff_over_quasi_mass': max(r['inertial_cutoff_over_quasi'] for r in members),
                             'sampled_proxy_domain_exits': sum(r['sampled_proxy_domain_exit'] for r in members),
                             'largest_conditional_valve_inlet_limit_Pa_abs': max(r['conditional_valve_inlet_left_limit_Pa_abs'] for r in complete),
                             'largest_conditional_valve_drop_over_terminal_head': max(r['conditional_valve_drop_over_terminal_head'] for r in complete),
                             'conditional_limits_above_proxy_pressure_card': sum(r['conditional_limit_above_proxy_pressure_card'] for r in complete)})
    cards = []
    for seed, coefficient in seeds.items():
        for epsilon in map(F, settings['analytic_constant_terminal_head_pressure_budgets_exact']):
            square = epsilon * epsilon * F(coefficient) / (1 + epsilon)
            lo, hi = study.original.remainder.root_interval(square)
            assert lo * lo <= square <= hi * hi
            cards.append({'slot_id': seed[0], 'guard_depth': seed[1], 'terminal_normalized_head': '1',
                          'relative_valve_head_error_budget_exact': str(epsilon), 'valve_coefficient_exact': coefficient,
                          'inertia_time_ratio_threshold_squared_exact': str(square),
                          'inertia_time_ratio_threshold_lower_exact': str(lo), 'inertia_time_ratio_threshold_upper_exact': str(hi),
                          'inertia_time_ratio_threshold_midpoint': float((lo + hi) / 2)})
    assert len(cards) == 24
    result = {'status': 'PASS', 'version': study.VERSION,
              'pins': {name: sha(STAGE / name) for name in ('freeze.json', 'results/study.json', 'results/independent.json')},
              'summary': {'all_rows': len(rows), 'inertial_rows': 128, 'retained_quasi_rows': 32, 'inherited_scalar_rows': 98,
                          'complete_inertial_closures': sum(r['closure_complete_within_known_horizon'] is True for r in rows),
                          'truncated_inertial_closures': sum(r['closure_complete_within_known_horizon'] is False for r in rows),
                          'analytic_constant_head_budget_cards': len(cards), 'paired_mass_descriptive_guard_kg': guard},
              'by_ratio': summary_rows, 'rows': rows, 'constant_terminal_head_budget_cards': cards,
              'independent_checkpoint_comparisons': audit['independent_checkpoint_comparisons'],
              'algebraic_and_Decimal_assertion_groups': audit['algebraic_and_Decimal_assertion_groups'],
              'physical_validation': False, 'new_measurements': 0, 'new_untouched_holdout': False, 'operating_authority': 'none',
              'interpretation': 'Source-sized hypothetical inertia sensitivities with separately counted initial kinetic resources. Finite-cutoff quantities and conditional closure limits are distinct. Remainder bounds do not enclose accumulated ODE error. All acoustic applicability is unresolved; no real pressure, readiness or control-benefit claim.'}
    return result, table(rows), table(cards)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    result, matrix, cards = analyze(); raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    for name, data in [('fluid-inertance-analysis.json', raw), ('fluid-inertance-matrix.csv', matrix), ('fluid-inertance-pressure-budget-cards.csv', cards)]:
        path = OUT / name
        if args.check: assert path.read_bytes() == data, path
        else:
            with path.open('xb') as handle: handle.write(data)
    print(json.dumps({'summary': result['summary'], 'by_ratio': result['by_ratio']}, sort_keys=True))
