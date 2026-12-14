"""Postcapture readback, scoped malformed reports, interchange and CSV evidence."""
import argparse
from collections import Counter
from copy import deepcopy
import csv
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

O=Path(__file__).resolve().parents[4];E=Path(__file__).resolve().parent;S=O/'successors/interval-compliance-v1'
FREEZE='8dd90eb585b0b0fb2806674e71934804ffc99765cfdb86406d15d591289c814e'
STUDY='0d2d646763e59f3dffe4320494eb9a594d32693a511718193d7fc11135e03f8e'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):
    with (E/n).open('x') as f:json.dump(d,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def snapshot():return {str(p.relative_to(S)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)} for p in sorted(S.rglob('*')) if p.is_file()}
def tables(report):
    cases=[];intervals=[];witnesses=[]
    for c in report['cases']:
        cases.append({k:c[k] for k in ['slot_id','policy','source_sampled_supply_status','conditional_supply_status','continuous_consumer_status','continuous_domain_status','held_tape_delivery_status','source_tape_complete','audited_intervals','held_tape_unmet_mass_kg_exact']})
        for row in c['rows']:
            item={'slot_id':c['slot_id'],**{k:row[k] for k in ['interval_index','held_flow_kg_s_exact','demand_kg_s_exact','mass_before_kg_exact','mass_after_kg_exact','mass_balance_residual_exact','consumer_status','domain_status','exact_endpoint_status']}}
            item.update(temperature_K_lower=row['temperature_end_interval_K'][0],temperature_K_upper=row['temperature_end_interval_K'][1],energy_residual_J_lower=row['energy_residual_interval_J'][0],energy_residual_J_upper=row['energy_residual_interval_J'][1]);intervals.append(item)
            for proof in row['refinements']:
                for group in ['consumer','domain']:
                    for margin,w in proof[group+'_witnesses'].items():witnesses.append({'slot_id':c['slot_id'],'interval_index':row['interval_index'],'cells':proof['cells'],'group':group,'margin':margin,'time_from_interval_start_exact':w['time_from_interval_start_exact'],'time_s_exact':w['time_s_exact'],'margin_lower':w['margin_interval'][0],'margin_upper':w['margin_interval'][1],'exact_endpoint_status':row['exact_endpoint_status']})
    return cases,intervals,witnesses
def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['exact','forgeries','fnd','presentation']);a=parser.parse_args()
    assert sha(S/'freeze.json')==FREEZE and sha(S/'results/study.json')==STUDY
    sys.path.insert(0,str(S));import study
    p=study.checked(FREEZE);report=study.load((S/'results/study.json').read_bytes());before=snapshot()
    audit=study.load((S/'results/independent.json').read_bytes());assert audit['status']=='PASS' and audit['study_sha256']==STUDY
    if a.mode=='exact':
        predicates=0;witnesses=0;endpoints=0;counts=Counter();interior=[]
        def gate(ok):
            nonlocal predicates
            predicates+=1;assert ok,'exact predicate '+str(predicates)
        for c in report['cases']:
            counts[c['conditional_supply_status']]+=1
            for index,row in enumerate(c['rows']):
                dt=F(str(c['case']['sample_period_s']));q=F(row['held_flow_kg_s_exact']);m0=F(row['mass_before_kg_exact']);m1=F(row['mass_after_kg_exact'])
                gate(m1-m0+q*dt==F(row['mass_balance_residual_exact'])==0)
                lo,hi=map(F,row['energy_residual_interval_J']);gate(lo<=0<=hi and max(abs(lo),abs(hi))<=F(p['energy_balance_absolute_cap_J']))
                gate(row['nominal_time_interval_exact']==[str(index*dt),str((index+1)*dt)])
                for proof in row['refinements']:
                    gate(proof['time_interval_exact']==row['nominal_time_interval_exact']);gate(proof['cells'] in p['proof_cells'])
                    for group in ['consumer','domain']:
                        for box in proof[group+'_margin_enclosures'].values():gate(F(box[0])<=F(box[1]))
                        for key,w in proof[group+'_witnesses'].items():
                            witnesses+=1;t=F(w['time_from_interval_start_exact']);gate(0<=t<=dt and F(w['time_s_exact'])==index*dt+t)
                            gate(F(w['margin_interval'][1])<=0 if group=='consumer' and key=='wetting' else F(w['margin_interval'][1])<0)
                            if c['slot_id'].endswith('-interior') and 0<t<dt and row['exact_endpoint_status']=='PASS':interior.append((c['slot_id'],group,key,w))
                    for endpoint in proof['endpoint_margins']:
                        endpoints+=1
                        for group in ['consumer','domain']:
                            for box in endpoint[group].values():gate(F(box[0])<=F(box[1]))
        write('interval-compliance-exact-readback.json',{'status':'PASS','exact_rational_predicates':predicates,'strict_witnesses':witnesses,'endpoint_records':endpoints,'conditional_outcomes':dict(counts),'interior_defect_slots':sorted(set(x[0] for x in interior)),'scope':'Exact serialized ledger,time,ordered bound and signed witness readback;full equation reconstruction and separate numerical controls belong to frozen independent.json. No formal checker or physical validity.'})
    elif a.mode=='forgeries':
        import audit as checker
        from fixtures import slots
        slot=next(s for s in slots() if s['slot_id']=='nominal');mini=deepcopy(report);mini['cases']=[deepcopy(report['cases'][0])];proto=deepcopy(p);proto['registered_slots']=['nominal']
        # Narrow only the registration provider to one exposed slot;the frozen
        # checker and all its reconstruction/predicate code remain unchanged.
        original=checker.slots;checker.slots=lambda:[slot]
        try:
            baseline=checker.check(mini,proto,False);assert baseline['status']=='PASS',baseline['errors'];variants=[]
            def change(name,fn):
                bad=deepcopy(mini);fn(bad);variants.append((name,bad))
            def row(b):return b['cases'][0]['rows'][0]
            change('source_tape_digest_forged',lambda b:b['cases'][0].__setitem__('sampled_source_sha256','0'*64))
            change('mass_balance_forged',lambda b:row(b).__setitem__('mass_after_kg_exact','1'))
            change('time_coverage_forged',lambda b:row(b).__setitem__('nominal_time_interval_exact',['1','2']))
            change('energy_zero_excluded',lambda b:row(b).__setitem__('energy_residual_interval_J',['1','2']))
            change('proof_budget_erased',lambda b:row(b)['refinements'].pop())
            change('consumer_verdict_forged',lambda b:row(b).__setitem__('consumer_status','FAIL'))
            change('domain_verdict_forged',lambda b:row(b).__setitem__('domain_status','FAIL'))
            change('positive_failure_witness',lambda b:row(b)['refinements'][0]['consumer_witnesses'].__setitem__('pressure',{'time_from_interval_start_exact':'1/20','time_s_exact':'1/20','margin_interval':['1','2']}))
            change('physical_validation_promoted',lambda b:b.__setitem__('physical_validation',True))
            change('readiness_promoted',lambda b:b.__setitem__('operational_readiness','ready'))
            change('new_information_promoted',lambda b:b.__setitem__('new_controller_information',True))
            change('formal_proof_promoted',lambda b:b.__setitem__('formal_proof_checker',True))
            result=[]
            for name,bad in variants:
                out=checker.check(bad,proto,False);assert out['status']=='FAIL' and out['errors'],name;result.append({'forgery':name,'denied':True,'structured_errors':out['errors']})
        finally:checker.slots=original
        write('interval-compliance-forgeries.json',{'status':'PASS','negative_payloads':len(result),'checks':result,'pristine_selected_case_checks':baseline['checks'],'scope':'One previously exposed nominal slot with its registration provider narrowed in memory. Frozen audit implementation/reconstruction/predicates unchanged;independent RK4 disabled only for these structural negatives. Separate complete13-slot audit includes all controls. Canonical inputs and outputs untouched.'})
    elif a.mode=='fnd':
        sys.path.insert(0,str(O.parent/'research-contracts/src'));from research_contracts import validate
        obj={'schema_version':'0.1.0','artifact_id':'ae08-interval-compliance-v1','artifact_type':'ConditionalHeldTapeIntervalCompliance','project_id':'AE-08','producer_version':'1.0.0','evidence_class':'derived','payload_path':'successors/interval-compliance-v1/results/independent.json','payload_sha256':sha(S/'results/independent.json'),'payload_schema':'ae08/interval-compliance-audit/1.0.0','units':{'pressure':'Pa','wetting':'m','temperature':'K','mass':'kg','energy':'J','time':'s'},'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+sha(S/'study.py'),'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+STUDY],'parent_artifact_ids':['ae08-consumer-compliance-v2']},'limitations':p['limits']+['FND checks integrity and structure;it does not validate the mathematics,water model or operating authority.']}
        assert not validate(obj,'artifact',root=O);rows=[]
        for key,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','99')]:
            bad=deepcopy(obj);bad[key]=value;errors=validate(bad,'artifact',root=O);assert errors;rows.append({'field':key,'denied':True,'errors':errors})
        write('interval-compliance-v1.artifact.json',obj);write('interval-compliance-fnd.json',{'status':'PASS','envelopes':1,'tamper_denials':3,'checks':rows,'runtime':'existing Python3.12 only','base3_11_FND_executed':False,'new_dependencies_or_environments':0,'physics_or_authority_validated':False})
    else:
        groups=tables(report);names=['interval-compliance-cases.csv','interval-compliance-intervals.csv','interval-compliance-witnesses.csv']
        for name,rows in zip(names,groups):
            with (E/name).open('x',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        examples=[]
        for name,margin,unit in [('pressure-interior','pressure','Pa'),('wetting-interior','wetting','m'),('linear_slosh-interior','linear_slosh','m')]:
            case=next(c for c in report['cases'] if c['slot_id']==name);r=next(r for r in reversed(case['rows']) if r['exact_endpoint_status']=='PASS' and any(margin in p[g+'_witnesses'] for p in r['refinements'] for g in ['consumer','domain']))
            proof=r['refinements'][-1];group='domain' if margin=='linear_slosh' else 'consumer';w=proof[group+'_witnesses'][margin]
            examples.append({'slot_id':name,'margin':margin,'unit':unit,'source_sampled_status':case['source_sampled_supply_status'],'continuous_exact_endpoint_status':r['exact_endpoint_status'],'conditional_supply_status':case['conditional_supply_status'],'time_s_exact':w['time_s_exact'],'margin_interval_exact':w['margin_interval'],'illustrative_time_s':format(float(F(w['time_s_exact'])),'.8f'),'illustrative_margin_upper':format(float(F(w['margin_interval'][1])),'.8g')})
        write('interval-compliance-numerical-summary.json',{'status':'PASS','CSV_rows':dict(zip(names,map(len,groups))),'CSV_sha256':{n:sha(E/n) for n in names},'conditional_outcomes':dict(Counter(c['conditional_supply_status'] for c in report['cases'])),'examples':examples,'units_are_model_units':True,'new_observations':0,'operational_readiness':'not_established'})
    assert snapshot()==before
    print('PASS',a.mode,flush=True)
if __name__=='__main__':main()
