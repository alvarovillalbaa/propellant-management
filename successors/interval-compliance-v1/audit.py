"""Reconstruction, exact ledger predicates and separate RK4 equation controls."""
from collections import Counter
from fractions import Fraction as F
import control
import study
from fixtures import slots
from upstream import legacy

def check(report,protocol,numerical=True):
    errors=[];checks=0;intervals=0;refinements=0;witnesses=0;interior=0;comparisons=0
    def require(value,label):
        nonlocal checks
        checks+=1
        if not value:errors.append(label)
    expected=slots();require([s['slot_id'] for s in expected]==protocol['registered_slots']==[s.get('slot_id') for s in report['cases']],'complete ordered slot coverage')
    require(report['conditional_continuous_model'] and not report['new_controller_information'] and not report['source_actions_recomputed'],'conditional tape scope')
    require(report['operational_readiness']=='not_established' and not report['physical_validation'] and not report['formal_proof_checker'] and report['new_measurements']==0 and report['hardware_or_operating_authority']=='none','authority limits')
    outcomes=Counter();sampled_outcomes=Counter();retained=[]
    for slot,row in zip(expected,report['cases']):
        name=slot['slot_id'];require(row['case']==slot['case'],name+': registered input')
        if 'retained_failure' in row:
            retained.append({'slot_id':name,'failure':row['retained_failure']});require(False,name+': retained computation failure');continue
        require(study.analyse(slot,protocol)==row,name+': complete analytic reconstruction')
        require(row['case_sha256']==study.sha(study.encoded(slot['case'])),name+': input digest')
        require(row['new_controller_information'] is False and row['source_actions_recomputed'] is False and row['operational_readiness']=='not_established' and row['physical_validation'] is False,name+': no authority promotion')
        outcomes[row['conditional_supply_status']]+=1;sampled_outcomes[row['source_sampled_supply_status']]+=1
        source=legacy.simulate(slot['case'],model='reference',policy=slot['policy'],substeps=16)
        require(study.sha(study.encoded(source))==row['sampled_source_sha256'],name+': original sampled tape and verdict')
        require(len(row['rows'])==row['audited_intervals']==len(source['legacy_simulation']['trace']),name+': complete source trace')
        interior_here=False
        for index,item in enumerate(row['rows']):
            intervals+=1;dt=F(str(slot['case']['sample_period_s']));q=F(item['held_flow_kg_s_exact']);m0=F(item['mass_before_kg_exact']);m1=F(item['mass_after_kg_exact'])
            require(item['interval_index']==index and item['nominal_time_interval_exact']==[str(index*dt),str((index+1)*dt)],name+': nominal time coverage')
            require(m1-m0+q*dt==F(item['mass_balance_residual_exact'])==0,name+': exact mass balance')
            lo,hi=map(F,item['energy_residual_interval_J']);require(lo<=0<=hi and max(abs(lo),abs(hi))<=F(protocol['energy_balance_absolute_cap_J']),name+': directed energy balance')
            require([p['cells'] for p in item['refinements']]==protocol['proof_cells'],name+': all proof budgets retained')
            for proof in item['refinements']:
                refinements+=1;require(proof['time_interval_exact']==item['nominal_time_interval_exact'],name+': complete uniform cell cover')
                for group in ('consumer','domain'):
                    bounds=proof[group+'_margin_enclosures'];points=proof[group+'_witnesses'];valid=True
                    for key,box in bounds.items():
                        a,b=map(F,box);require(a<=b,name+': ordered '+key+' bounds')
                        valid=valid and (a>0 if group=='consumer' and key=='wetting' else a>=0)
                    status='FAIL' if points else 'PASS' if valid else 'INDETERMINATE'
                    require(status==proof[group+'_status'],name+': conservative '+group+' verdict')
                    for key,point in points.items():
                        witnesses+=1;t=F(point['time_from_interval_start_exact']);a,b=map(F,point['margin_interval'])
                        require(0<=t<=dt and F(point['time_s_exact'])==index*dt+t and a<=b and (b<=0 if group=='consumer' and key=='wetting' else b<0),name+': strict point witness')
                        if 0<t<dt and item['exact_endpoint_status']=='PASS':interior_here=True
                require(len(proof['endpoint_margins'])==2,name+': both continuous endpoints retained')
            for group in ('consumer','domain'):require(study.verdict(item['refinements'],group+'_status')==item[group+'_status'],name+': refinement merge')
        interior+=int(interior_here)
        if numerical:
            for budget in protocol['independent_RK4_substeps']:
                independent=control.replay(slot['case'],source['legacy_simulation']['trace'],budget)
                require(len(independent)==len(row['rows']),name+': RK4 full tape')
                for numeric,item in zip(independent,row['rows']):
                    mapping={'temperature_K':'temperature_end_interval_K','eta_m':'eta_end_interval_m','velocity_m_s':'velocity_end_interval_m_s','net_heat_J':'net_heat_interval_J','outflow_enthalpy_J':'outflow_enthalpy_interval_J'}
                    for field,bound in mapping.items():
                        value=F(numeric[field]);a,b=map(F,item[bound]);tol=F(protocol['independent_RK4_tolerances'][field]);comparisons+=1
                        require(a-tol<=value<=b+tol,name+': independent RK4 '+field)
                    comparisons+=1;require(abs(F(numeric['mass_kg'])-F(item['mass_after_kg_exact']))<=F(protocol['independent_RK4_tolerances']['mass_kg']),name+': independent RK4 mass')
    return {'status':'PASS' if not errors else 'FAIL','checks':checks,'case_count':len(report['cases']),'interval_count':intervals,'refinement_count':refinements,'strict_witness_count':witnesses,'endpoint_pass_with_interior_violation_cases':interior,'conditional_outcomes':dict(sorted(outcomes.items())),'source_sampled_outcomes':dict(sorted(sampled_outcomes.items())),'independent_RK4_comparisons':comparisons,'independent_RK4_substeps':protocol['independent_RK4_substeps'],'numerical_control_is_interval_proof':False,'shared_analytic_kernel_reconstruction_is_independent_formal_proof':False,'retained_failures':retained,'errors':errors,'operational_readiness':'not_established','physical_validation':False}
