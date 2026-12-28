"""Separate rational ledgers and RK4 controls; cover reconstruction shares a kernel."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import study
from guard import initial, run
from control import replay

def check(report, protocol, equation_controls=True):
    errors = []; counts = Counter(); maxima = {}; convergence = []; statuses = Counter()
    def gate(ok, group, label):
        counts[group] += 1
        if not ok:
            errors.append(label)
    def equal(actual, expected, label):
        if isinstance(expected, dict):
            gate(isinstance(actual, dict) and set(actual) == set(expected), 'reconstruction_predicates', label + ':keys')
            if isinstance(actual, dict):
                for key in expected:
                    if key in actual:
                        equal(actual[key], expected[key], label + '/' + key)
        elif isinstance(expected, list):
            gate(isinstance(actual, list) and len(actual) == len(expected), 'reconstruction_predicates', label + ':length')
            if isinstance(actual, list):
                for j, (a, b) in enumerate(zip(actual, expected)):
                    equal(a, b, label + '/' + str(j))
        else:
            gate(type(actual) is type(expected) and actual == expected, 'reconstruction_predicates', label)
    expected_top = {'version': study.VERSION, 'freeze_sha256': study.sha((study.HERE / 'freeze.json').read_bytes()), 'source_contract_sha256': study.sha((study.HERE / 'source-contract.json').read_bytes()), 'new_controller_information': 'perfect model/state and held current-interval inputs', 'source_actions_recomputed': True, 'policy': 'prove prefix then latch zero flow', 'physical_validation': False, 'physical_delivery_validated': False, 'operational_readiness': 'not_established', 'formal_proof_checker': False, 'new_measurements': 0, 'independent_holdout': False, 'limits': protocol['limits']}
    gate(isinstance(report, dict) and set(report) == set(expected_top) | {'cases'}, 'frame_predicates', 'report fields')
    for key, value in expected_top.items():
        equal(report.get(key), value, key)
    slots = study.inputs(); expected_keys = [(s['slot_id'], depth) for s in slots for depth in protocol['guard_depths']]
    gate(protocol['registered_slots'] == [s['slot_id'] for s in slots], 'frame_predicates', 'registered source selection')
    rows = report.get('cases', [])
    gate(isinstance(rows, list) and [(r.get('slot_id'), r.get('guard_depth')) for r in rows] == expected_keys, 'frame_predicates', 'complete case/depth order')
    for row, (name, depth) in zip(rows, expected_keys):
        slot = next(s for s in slots if s['slot_id'] == name); label = name + '/' + str(depth)
        try:
            expected = run(slot, depth, protocol)
            equal(row, expected, label)
            case = slot['case']; dt = F(str(case['sample_period_s'])); initial_mass, _, _ = initial(case)
            scheduled = sum((F(str(b['demand_kg_s'])) * dt for b in case['boundary']), F(0))
            mass = initial_mass; delivered = time = F(0); closed_seen = False
            for j, segment in enumerate(row['segments']):
                a, b = map(F, segment['time_exact']); duration = F(segment['local_duration_exact']); q = F(segment['flow_kg_s_exact']); index = segment['interval_index']
                gate(a == time and b - a == duration > 0 and index * dt <= a < b <= (index + 1) * dt, 'rational_ledger_predicates', label + ':contiguous segment')
                gate(0 <= q <= F(str(case['boundary'][index]['demand_kg_s'])), 'rational_ledger_predicates', label + ':request bound')
                if row['closure'] and a >= F(row['closure']['time_exact']):
                    closed_seen = True
                gate(not closed_seen or q == 0, 'rational_ledger_predicates', label + ':permanent closure')
                gate(F(segment['mass_before_kg_exact']) == mass and F(segment['mass_after_kg_exact']) == mass - q * duration, 'rational_ledger_predicates', label + ':segment mass')
                if j:
                    gate(segment['state_before'] == row['segments'][j - 1]['state_after'] and segment['temperature_before_K'] == row['segments'][j - 1]['temperature_after_K'], 'rational_ledger_predicates', label + ':state continuity')
                covered = F(0)
                for cell in segment['proof']['accepted_cells']:
                    left, right = map(F, cell['local_time_exact'])
                    gate(left == covered and left < right <= duration, 'rational_ledger_predicates', label + ':prefix cover')
                    covered = right
                    for key, box in cell['margins']['domain'].items():
                        lo, hi = map(F, box); gate(0 <= lo <= hi, 'accepted_margin_predicates', label + ':domain:' + key)
                    for key, box in cell['margins']['consumer'].items():
                        lo, hi = map(F, box)
                        gate(lo <= hi and (not q or (lo > 0 if key == 'wetting' else lo >= 0)), 'accepted_margin_predicates', label + ':consumer:' + key)
                gate(covered == duration, 'rational_ledger_predicates', label + ':complete accepted cover')
                rlo, rhi = map(F, segment['energy_residual_J'])
                gate(rlo <= 0 <= rhi and max(abs(rlo), abs(rhi)) <= F(protocol['energy_balance_absolute_cap_J']), 'energy_balance_predicates', label + ':directed energy residual')
                cp = F(str(case['config']['fluid']['heat_capacity_J_kgK']))
                m1 = F(segment['mass_after_kg_exact']); T0 = list(map(F, segment['temperature_before_K'])); T1 = list(map(F, segment['temperature_after_K']))
                energy = [cp * (m1 * T1[0] - mass * T0[1]), cp * (m1 * T1[1] - mass * T0[0])]
                elo, ehi = map(F, segment['energy_change_J'])
                gate(elo <= energy[0] <= energy[1] <= ehi, 'energy_balance_predicates', label + ':separate rational endpoint energy')
                mass -= q * duration; delivered += q * duration; time = b
            gate(F(row['initial_mass_kg_exact']) == initial_mass and F(row['final_mass_kg_exact']) == mass == initial_mass - delivered, 'rational_ledger_predicates', label + ':closed tank mass')
            gate(F(row['scheduled_mass_kg_exact']) == scheduled and F(row['delivered_mass_kg_exact']) == delivered and F(row['unmet_mass_kg_exact']) == scheduled - delivered >= 0, 'rational_ledger_predicates', label + ':full scheduled service')
            gate(F(row['modeled_until_s_exact']) == time, 'rational_ledger_predicates', label + ':modeled time')
            complete = row['domain_halt'] is None and time == len(case['boundary']) * dt
            service = 'PASS' if scheduled - delivered <= F(protocol['delivery_tolerance_kg']) else 'FAIL'
            gate(row['domain_trajectory_complete'] == complete and row['domain_status'] == ('PASS' if complete else 'INDETERMINATE') and row['service_status'] == service and row['supply_status'] == (service if complete else 'INDETERMINATE'), 'rational_ledger_predicates', label + ':separate domain/service verdicts')
            for decision in row['decisions']:
                stop = decision['proof']['rejected_leaf']
                if stop:
                    a, b = map(F, stop['local_time_exact']); total = F(decision['duration_exact'])
                    gate(a == F(decision['admitted_duration_exact']) and 0 <= a < b <= total and b - a <= total / 2 ** depth, 'rational_ledger_predicates', label + ':unproved leaf resolution')
                    for point in stop['points']:
                        for witness in point['strict_counterfactual_witnesses']:
                            group, key = witness.split(':'); hi = F(point['margins'][group][key][1])
                            gate(hi <= 0 if key == 'wetting' else hi < 0, 'witness_predicates', label + ':' + witness)
            statuses[row['supply_status']] += 1
            if equation_controls:
                previous = None
                for steps in protocol['independent_RK4_substeps']:
                    values = replay(case, row['segments'], steps); worst = {}
                    gate(len(values) == len(row['segments']), 'RK4_equation_comparisons', label + ':control coverage')
                    for segment, value in zip(row['segments'], values):
                        boxes = {'mass': [segment['mass_after_kg_exact']] * 2, 'temperature': segment['temperature_after_K'], 'eta': segment['state_after'][0], 'velocity': segment['state_after'][1], 'heat': segment['net_heat_J'], 'outflow': segment['outflow_enthalpy_J']}
                        for key, box in boxes.items():
                            lo, hi = map(F, box); v = F(value[key]); distance = max(lo - v, v - hi, F(0)); tolerance = F(protocol['independent_RK4_tolerances'][key])
                            gate(distance <= tolerance, 'RK4_equation_comparisons', label + ':RK4:' + key + ':' + str(steps))
                            worst[key] = max(worst.get(key, F(0)), distance); maxima[key] = max(maxima.get(key, F(0)), distance)
                    if previous is not None:
                        for key, value in worst.items():
                            gate(value <= F(protocol['independent_RK4_tolerances'][key]), 'RK4_refinement_predicates', label + ':refined:' + key)
                        convergence.append({'slot_id': name, 'guard_depth': depth, 'substeps': protocol['independent_RK4_substeps'], 'coarse_maximum_distances_exact': {k: str(v) for k, v in previous.items()}, 'fine_maximum_distances_exact': {k: str(v) for k, v in worst.items()}})
                    previous = worst
        except Exception as exc:
            errors.append(label + ':' + type(exc).__name__ + ':' + str(exc))
    return {'status': 'FAIL' if errors else 'PASS', 'checks_by_kind': dict(counts), 'checks': sum(counts.values()), 'errors': errors, 'supply_outcomes_across_variants': dict(statuses), 'RK4_maximum_distance_from_analytic_boxes_exact': {k: str(v) for k, v in maxima.items()}, 'RK4_refinement': convergence, 'shared_interval_kernel_and_policy_reconstruction': True, 'independent_formal_checker': False, 'physical_validation': False}
