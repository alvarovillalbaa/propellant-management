"""Reconstruct all rows, then use distinct ODE, pressure-root and Decimal checks."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F

import audit_reference as ref
import hydraulics as h
import study


def check(freeze, study_hash):
    settings, slots, guards, parents = study.checked(freeze)
    report = study.load(study.HERE / 'results/study.json')
    if report != study.capture(freeze):
        raise ValueError('full shared-kernel source-row reconstruction differs')
    slot_index = {s['slot_id']: s for s in slots}
    guard_index = {(g['slot_id'], g['guard_depth']): g for g in guards}
    independent = []; failures = []; comparisons = roots = predicates = 0
    for row in report['cases']:
        if row['mode'] != 'PRESSURE_COUPLED_AREA_TAIL':
            continue
        slot = slot_index[row['slot_id']]
        guard = guard_index[row['slot_id'], row['guard_depth']]
        tau = F(row['closing_duration_s_exact'])
        p = ref.parameters(slot, guard)
        for a, b in [('m0', 'mass0'), ('T0', 'temperature0'), ('eta0', 'eta0'),
                     ('v0', 'velocity0'), ('q0', 'q0'), ('K', 'K')]:
            assert abs(p[a] - row['initial'][b]) <= max(1e-12, abs(p[a]) * 1e-12)
            predicates += 1
        coarse, fine = [ref.integrate(slot, guard, tau, n)
                        for n in settings['reference_substeps_per_segment']]
        against_primary = h.difference(fine, row['response']['final'], settings['absolute_tolerances'])
        refinement = h.difference(coarse, fine, settings['absolute_tolerances'])
        comparisons += len(against_primary) + len(refinement)
        if not all(v['pass'] for group in (against_primary, refinement) for v in group.values()):
            failures.append([row['slot_id'], row['guard_depth'], str(tau), 'independent ODE'])
        for point in row['response']['checkpoints']:
            q = ref.pressure_root(point['head_Pa'], point['opening'], row['initial']['R'], p['K'])
            assert abs(q - point['flow_kg_s']) <= 1e-12
            roots += 1
        end = row['response']['final']
        with localcontext() as context:
            context.prec = 80
            d = lambda x: D.from_float(x)
            cp = d(float(slot['case']['config']['fluid']['heat_capacity_J_kgK']))
            mass_residual = d(p['m0']) - d(end['mass_kg']) - d(end['outflow_kg'])
            thermal = d(end['net_heat_J']) - d(end['outflow_enthalpy_J']) - cp * (
                d(end['mass_kg']) * d(end['temperature_K']) - d(p['m0']) * d(p['T0']))
            mechanical = d(end['head_work_J']) - d(end['line_dissipation_J']) - d(end['valve_dissipation_J'])
            passes = {'mass': abs(mass_residual) <= D(str(settings['absolute_tolerances']['mass_kg'])),
                      'thermal': abs(thermal) <= D(str(settings['absolute_tolerances']['thermal_energy_J'])),
                      'mechanical': abs(mechanical) <= D(str(settings['absolute_tolerances']['mechanical_energy_J'])),
                      'service': 0 <= end['credited_mass_kg'] <= end['outflow_kg'] + 1e-12}
            if not all(passes.values()):
                failures.append([row['slot_id'], row['guard_depth'], str(tau), 'Decimal accounting'])
            predicates += len(passes)
        independent.append({'slot_id': row['slot_id'], 'guard_depth': row['guard_depth'],
                            'closing_duration_s_exact': str(tau),
                            'against_primary': against_primary, 'reference_refinement': refinement,
                            'Decimal80_accounting': {**passes, 'mass_residual_kg': str(mass_residual),
                                'thermal_residual_J': str(thermal), 'mechanical_residual_J': str(mechanical)}})
    return {'version': study.VERSION, 'freeze_sha256': freeze, 'study_sha256': study_hash,
            'status': 'FAIL' if failures else 'PASS', 'failures': failures,
            'shared_kernel_complete_rows_reconstructed': len(report['cases']),
            'independent_numeric_comparisons': comparisons,
            'independent_pressure_root_controls': roots, 'independent_parameter_and_accounting_predicates': predicates,
            'independent_cases': independent, 'independent_ODE_imports_primary_code': False,
            'complete_row_reconstruction_uses_primary_code': True,
            'shared_written_model_and_binary64_library': True,
            'physical_validation': False, 'full_horizon_readiness': False,
            'operating_authority': 'none'}

