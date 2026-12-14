"""Identical audit body, with an explicit versioned runner dependency."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import math
import time
import shared
legacy = shared.module('_ae08_inertia_v1_scalar_auditor', shared.PARENT / 'audit.py')
admission, column, reference = legacy.admission, legacy.column, legacy.reference
verify_comparison, decimal_accounts = legacy.verify_comparison, legacy.decimal_accounts

def check(study, freeze, study_hash):
    settings = study.checked(freeze); path = study.HERE / 'results/study.json'
    if admission.sha(path) != study_hash: raise ValueError('external first-study digest differs')
    report = admission.load(path)
    if report['status'] != 'PASS': raise ValueError('complete numerically accepted first capture required')
    began = time.monotonic()
    if study.encoded(report) != study.encoded(study.capture(freeze)): raise AssertionError('complete shared-kernel reconstruction differs')
    slots, guards, closing, parents, hydraulic, reference_parameters = admission.checked()
    si = {s['slot_id']: s for s in slots}; gi = {(g['slot_id'], g['guard_depth']): g for g in guards}
    parent_index = {(r['slot_id'], r['guard_depth'], r['closing_duration_s_exact']): r for r in parents}
    results = []; failures = []; predicates = comparisons = points = roots = 0
    for row in report['rows']:
        if row['mode'] != 'INERTIAL_COLUMN_TAIL': continue
        if time.monotonic() - began > settings['phase_wall_limit_s']: raise TimeoutError('registered audit phase budget')
        key = row['slot_id'], row['guard_depth']; tau = F(row['closing_duration_s_exact']); ratio = F(row['inertia_time_over_closing_time_exact'])
        p = column.prepare(hydraulic.model(si[key[0]], gi[key]), tau, ratio, hydraulic, settings)
        predicates += verify_comparison(p, row['comparison'], row['remainder'], row['response']['final'])
        accounting = decimal_accounts(row, p, settings); predicates += 3
        coarse, fine = [reference.integrate(si[key[0]], gi[key], tau, ratio, settings, reference_parameters, rate)
                        for rate in settings['reference_log_steps_per_unit']]
        against = study.aggregate_differences(row['response'], fine, settings)
        refinement = study.aggregate_differences(coarse, fine, settings)
        comparisons += 2 * len(against) * len(fine['checkpoints']); points += len(fine['checkpoints'])
        if not all(v['pass'] for group in (against, refinement) for v in group.values()):
            failures.append({'slot_id': key[0], 'guard_depth': key[1], 'tau': str(tau), 'ratio': str(ratio), 'kind': 'independent dimensional ODE/refinement'})
        endpoint_difference = None
        if p['complete']:
            raw = reference.parameters(si[key[0]], gi[key], tau, ratio, reference_parameters)
            with localcontext() as context:
                context.prec = 80; exact = lambda x: D.from_float(float(x))
                H, J, K, duration = map(exact, (fine['final']['head_Pa'], raw['J'], raw['K'], float(tau)))
                scaled_flow = (J / duration + ((J / duration) ** 2 + 4 * K * H).sqrt()) / (2 * K)
                pressure = exact(raw['back']) + K * scaled_flow ** 2
                endpoint_difference = abs(float(pressure) - row['remainder']['valve_inlet_left_limit_Pa_abs_midpoint'])
                limit = settings['absolute_tolerances']['pressure_Pa'] + settings['pressure_relative_tolerance'] * abs(float(pressure))
                if endpoint_difference > limit: failures.append({'slot_id': key[0], 'depth': key[1], 'tau': str(tau), 'ratio': str(ratio), 'kind': 'independent terminal pressure root'})
                roots += 1
        results.append({'slot_id': key[0], 'guard_depth': key[1], 'tau': str(tau), 'ratio': str(ratio),
                        'against_primary': against, 'reference_refinement': refinement, 'Decimal80_accounting': accounting,
                        'terminal_pressure_root_difference_Pa': endpoint_difference})
        print(study.encoded({'audit_row': len(results), 'slot_id': key[0], 'ratio': str(ratio)}).decode().strip(), flush=True)
    if len(results) != settings['new_inertial_tails']: raise AssertionError('complete inertial matrix not audited')
    return {'status': 'FAIL' if failures else 'PASS', 'version': study.VERSION, 'freeze_sha256': freeze, 'study_sha256': study_hash,
            'shared_complete_rows_reconstructed': len(report['rows']), 'independent_inertial_tails': len(results),
            'independent_checkpoint_comparisons': comparisons, 'independent_checkpoints': points,
            'algebraic_and_Decimal_assertion_groups': predicates, 'independent_terminal_roots': roots,
            'independent_cases': results, 'failures': failures,
            'independent_reference_imports_primary_physics': False, 'full_reconstruction_and_comparison_helper_are_shared': True,
            'remainder_bounds_enclose_accumulated_ODE_error': False, 'physical_validation': False, 'operating_authority': 'none'}
