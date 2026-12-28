"""Shared trajectory reconstruction, rational ledgers and distinct ODE checks."""
from fractions import Fraction as F
from upstream import I
import valve
import reference


def distance(token, box):
    value = F(token); lo, hi = map(F, box)
    return max(F(0), lo-value, value-hi)


def check(report, protocol, slots, sources):
    if report['physical_validation'] is not False or report['operating_authority'] != 'none' or report['controller_reoptimized'] is not False:
        raise ValueError('physical or control promotion')
    expected_keys = [(r['slot_id'],r['guard_depth'],str(F(t))) for r in sources for t in protocol['closing_durations_s_exact']]
    keys = [(r['slot_id'],r['guard_depth'],r['closing_duration_s_exact']) for r in report['cases']]
    if keys != expected_keys:
        raise ValueError('registered finite-response matrix differs')
    index = {r['slot_id']:r for r in slots};counts = {'shared_complete_row_reconstructions':0,'rational_mass_service_predicates':0,'distinct_reciprocal_mass_enclosures':0,'RK4_endpoint_comparisons':0,'RK4_refinement_comparisons':0}
    for actual, (slot_id, depth, tau), source in zip(report['cases'],expected_keys,[s for s in sources for _ in protocol['closing_durations_s_exact']]):
        rebuilt = valve.run(index[slot_id],source,F(tau),protocol)
        if actual != rebuilt:
            raise ValueError('trajectory,source inheritance,margins or ledger differs')
        counts['shared_complete_row_reconstructions'] += 1
        if actual['mode'] != 'PRESCRIBED_FINITE_RAMP':
            continue
        mass = F(valve.active_seed(source)['mass_after_kg_exact']);outflow = credit = F(0)
        for row in actual['new_tail_segments']:
            t = F(row['duration_exact']);q = F(row['flow_start_kg_s_exact']);r = F(row['closing_rate_kg_s2_exact'])
            removed = q*t-r*t*t/2; mass -= removed; outflow += removed
            if F(row['mass_after_kg_exact']) != mass or F(row['actual_outflow_kg_exact']) != removed or F(row['flow_end_kg_s_exact']) != q-r*t:
                raise ValueError('exact closing mass or flow differs')
            demand = F(str(index[slot_id]['case']['boundary'][row['interval_index']]['demand_kg_s']))
            # Integrate the two polynomial pieces literally,without calling the production helper.
            cut = min(t,max(F(0),(q-demand)/r)) if r else (t if q>demand else F(0))
            service = demand*cut + q*(t-cut)-r*(t*t-cut*cut)/2
            if F(row['credited_service_mass_kg_exact']) != service:
                raise ValueError('credited service differs')
            credit += service;counts['rational_mass_service_predicates'] += 4
            if r:
                for point in [t/2,t]:
                    lower,upper = reference.integral(F(row['mass_before_kg_exact']),q,r,point)
                    box = valve.reciprocal_mass_integral(F(row['mass_before_kg_exact']),q,r,point)
                    if F(box.hi)<lower or F(box.lo)>upper or upper-lower>F(protocol['reciprocal_mass_reference_width_s_per_kg']) or F(box.hi)-F(box.lo)>F(protocol['reciprocal_mass_reference_width_s_per_kg']):
                        raise ValueError('independent reciprocal-mass enclosure differs')
                    counts['distinct_reciprocal_mass_enclosures'] += 1
            residual = I(*row['energy_residual_J'])
            if not residual.contains(0) or row['energy_width_diagnostic']!='RESOLVED':
                raise ValueError('energy enclosure diagnostic unresolved')
        if F(actual['additional_outflow_kg_exact'])!=outflow or F(actual['credited_tail_service_mass_kg_exact'])!=credit or F(actual['final_mass_kg_exact'])!=mass:
            raise ValueError('complete outflow/service ledger differs')
        counts['rational_mass_service_predicates'] += 3
        controls = [reference.replay(index[slot_id]['case'],valve.active_seed(source),actual['new_tail_segments'],n) for n in protocol['RK4_substeps']]
        for i,row in enumerate(actual['new_tail_segments']):
            expected = {'mass':[row['mass_after_kg_exact']]*2,'temperature':row['temperature_after_K'],'eta':row['state_after'][0],'velocity':row['state_after'][1],'heat':row['net_heat_J'],'outflow':row['outflow_enthalpy_J']}
            for name,box in expected.items():
                tolerance = F(protocol['RK4_tolerances'][name])
                for control in controls:
                    if distance(control[i][name],box)>tolerance:
                        raise ValueError('RK4 equation control differs:'+name)
                    counts['RK4_endpoint_comparisons'] += 1
                if abs(F(controls[0][i][name])-F(controls[1][i][name]))>tolerance:
                    raise ValueError('RK4 refinement differs:'+name)
                counts['RK4_refinement_comparisons'] += 1
    return {'status':'PASS',**counts,'distinct_rational_integral_and_RK4_controls':True,
            'shared_primary_interval_kernel_derivation_and_trajectory_reconstruction':True,
            'independent_formal_proof_checker':False,'physical_validation':False}

