"""Full shared reconstruction plus separate dimensional ODE and scalar balances."""

from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import math
import time

import admission
import column
import reference
import study


def verify_comparison(p, record, tail, final):
    am, ae, kl, kv, inertia = (F(p['exact_coefficients'][k]) for k in ('am', 'ae', 'kl', 'kv', 'inertance_m_inv'))
    q0, head0, rho, mass0, eta0 = map(F, (p['q0'], p['head0'], p['rho'], p['mass0'], p['eta0']))
    assert am == F(9.80665) / (F(p['area']) * head0) and ae == rho * F(9.80665) / head0
    assert kl == F(p['R']) * q0 * q0 / head0 and kv == F(p['K']) * q0 * q0 / head0
    assert inertia * q0 == p['ratio'] * p['tau'] * head0
    elo, ehi = map(F, record['eta_bounds_m']); hlo, hhi = map(F, record['normalized_head_bounds'])
    qbar, zbar, mlo = map(F, (record['mass_flow_upper_kg_s'], record['scaled_flow_upper'], record['positive_mass_lower_kg']))
    count = 3
    for piece in p['pieces']:
        e, v = map(F, piece['motion']); width = F(piece['width'])
        alpha = F(float(p['config']['damping_ratio']) * p['omega'])
        beta = F(p['omega'] * math.sqrt(1 - float(p['config']['damping_ratio']) ** 2))
        target = F(-float(p['config']['geometry']['length_m']) * float(piece['boundary']['acceleration_x_m_s2']) / (2 * 9.80665))
        variation = abs(v) * width + abs(alpha * v + (alpha * alpha + beta * beta) * (e - target)) * width * width / 2
        assert elo <= e - variation and e + variation <= ehi
        count += 1
    assert min(hlo, mlo) > 0 and hhi >= 1 + ae * (ehi - eta0)
    assert qbar >= q0 and (qbar / q0) ** 2 * (kl + kv) >= hhi
    assert mlo <= mass0 - qbar * p['known_duration']
    assert hlo <= 1 + am * (mlo - mass0) + ae * (elo - eta0)
    assert zbar >= 1 and kv * zbar * zbar - p['ratio'] * zbar - hhi >= 0
    count += 5
    if not p['complete']:
        assert tail == {'mode': 'KNOWN_HORIZON_TRUNCATED', 'new_future_forcing': False}
        return count + 1
    zbar = max(zbar, F(final['scaled_flow']))
    upper_u = F(tail['remaining_time_upper_s_exact']) / p['tau']
    term = total = F(1)
    for n in range(1, 129): term = term * F(final['log_opening']) / n; total += term
    assert upper_u > 0 and upper_u * total >= 1
    mass_tail = F(tail['additional_outflow_upper_kg_exact'])
    assert mass_tail >= p['tau'] * q0 * zbar * upper_u ** 2 / 2
    assert F(tail['remaining_kinetic_upper_J_exact']) >= inertia * q0 ** 2 * zbar ** 2 * upper_u ** 2 / (2 * rho)
    assert F(tail['remaining_head_work_upper_J_exact']) >= p['tau'] * q0 * head0 * hhi * zbar * upper_u ** 2 / (2 * rho)
    assert F(tail['remaining_line_dissipation_upper_J_exact']) >= p['tau'] * F(p['R']) * q0 ** 3 * zbar ** 3 * upper_u ** 4 / (4 * rho)
    assert F(tail['remaining_valve_dissipation_upper_J_exact']) >= p['tau'] * F(p['K']) * q0 ** 3 * zbar ** 3 * upper_u ** 2 / (2 * rho)
    thlo, thhi = map(F, tail['normalized_terminal_head_exact']); zlo, zhi = map(F, tail['terminal_scaled_flow_exact'])
    nominal_h = 1 + am * (F(final['mass_kg']) - mass0) + ae * (F(tail['terminal_eta_m']) - eta0)
    assert thlo <= nominal_h - am * mass_tail and nominal_h <= thhi
    assert zhi >= zlo >= p['ratio'] / (2 * kv)
    assert kv * zlo * zlo - p['ratio'] * zlo - thlo <= 0
    assert kv * zhi * zhi - p['ratio'] * zhi - thhi >= 0
    plo, phi = map(F, tail['valve_inlet_left_limit_Pa_abs_exact']); coefficient = F(p['K']) * q0 ** 2
    assert plo <= F(p['backpressure']) + coefficient * zlo ** 2
    assert F(p['backpressure']) + coefficient * zhi ** 2 <= phi
    assert tail['zero_flow_at_full_closure_limit_kg_s'] == 0 and tail['covers_accumulated_ODE_error'] is False
    return count + 13


def decimal_accounts(row, p, settings):
    end = row['response']['final']
    with localcontext() as context:
        context.prec = 80
        exact = lambda value: D.from_float(float(value))
        mass = exact(p['mass0']) - exact(end['mass_kg']) - exact(end['outflow_kg'])
        thermal = exact(end['net_heat_J']) - exact(end['outflow_enthalpy_J']) - exact(p['cp']) * (
            exact(end['mass_kg']) * exact(end['temperature_K']) - exact(p['mass0']) * exact(p['temperature0']))
        mechanical = exact(end['head_work_J']) + exact(p['kinetic0_J']) - exact(end['line_dissipation_J']) - exact(end['valve_dissipation_J']) - exact(end['column_kinetic_J'])
        assert abs(mass) <= D(str(settings['absolute_tolerances']['mass_kg']))
        assert abs(thermal) <= D(str(settings['absolute_tolerances']['thermal_energy_J']))
        assert abs(mechanical) <= D.from_float(row['mechanical_tolerance_J'])
        return {'mass_residual_kg': str(mass), 'thermal_residual_J': str(thermal), 'mechanical_residual_J': str(mechanical)}


def check(freeze, study_hash):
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
