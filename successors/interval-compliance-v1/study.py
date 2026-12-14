"""Exclusive source-tape interval proof capture and byte-exact read-only replay."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae08/interval-compliance/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json','arithmetic.py','physics.py','upstream.py','fixtures.py','control.py','study.py','audit.py','tests/unit/test_interval.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    def fail(x):raise ValueError('nonfinite JSON:'+x)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=fail)
def encoded(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(path,d):
    path.parent.mkdir(parents=True,exist_ok=True);raw=encoded(d)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    for name,meta in load((HERE/'source-contract.json').read_bytes())['files'].items():
        rel=Path(name);path=(OWNER/rel).resolve()
        if rel.is_absolute() or '..' in rel.parts or not path.is_relative_to(OWNER):raise ValueError('unconfined source')
        raw=path.read_bytes()
        if len(raw)!=meta['bytes'] or sha(raw)!=meta['sha256']:raise ValueError('upstream drift:'+name)
    from upstream import legacy
    legacy._source_binding()
    return load((HERE/'protocol.json').read_bytes())
def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for n,h in f['files'].items():
        if sha((HERE/n).read_bytes())!=h:raise ValueError('local frozen drift:'+n)
    return sources()
def verdict(proofs,field):
    values=[p[field] for p in proofs]
    return 'FAIL' if 'FAIL' in values else 'PASS' if 'PASS' in values else 'INDETERMINATE'
def endpoint_status(proof):
    for item in proof['endpoint_margins']:
        if any(F(v[0])<0 for v in item['domain'].values()):return 'INDETERMINATE'
    for item in proof['endpoint_margins']:
        if any(F(v[0])<=0 if k=='wetting' else F(v[0])<0 for k,v in item['consumer'].items()):return 'FAIL'
    return 'PASS'
def analyse(slot,protocol):
    from arithmetic import I
    import physics as ph
    from upstream import legacy
    case=slot['case'];legacy._validate(case)
    if len(case['boundary'])>protocol['maximum_intervals']:raise ValueError('bounded interval contract exceeded')
    sampled=legacy.simulate(case,model='reference',policy=slot['policy'],substeps=16);plant=sampled['legacy_simulation'];c=case['config'];g=c['geometry'];f=c['fluid'];n=ph.number;dt=n(case['sample_period_s'])
    initial=n(g['length_m'])*n(g['width_m'])*n(g['height_m'])*n(c['fill_fraction'])*n(f['density_kg_m3']);mass=initial;temperature=I(n(c['initial_temperature_K']));state=(I(0),I(0));coef=ph.coefficients(c);rows=[];unmet=F(0);offset=F(0)
    for i,source in enumerate(plant['trace']):
        q=n(source['flow_kg_s']);demand=n(case['boundary'][i]['demand_kg_s'])
        if not 0<=q<=demand or abs(n(source['dt_s'])-dt)>F('1e-12'):raise ValueError('source held-flow contract differs')
        offset=max(offset,abs(n(source['time_s'])-i*dt))
        if offset>F('1e-8'):raise ValueError('source timestamp is outside its declared nominal grid')
        before=mass;proofs=[]
        for cells in protocol['proof_cells']:
            proof,end,final=ph.interval(c,initial,mass,temperature,state,coef,case['boundary'][i],source['flow_kg_s'],dt,cells,i);proofs.append(proof)
        mass=before-q*dt;temperature=end['temperature'];state=final;unmet+=(demand-q)*dt
        if not end['energy_residual'].contains(0) or end['energy_residual'].abs().hi>F(protocol['energy_balance_absolute_cap_J']):raise ArithmeticError('analytic thermal balance not enclosed')
        rows.append({'interval_index':i,'source_time_s':source['time_s'],'nominal_time_interval_exact':[str(i*dt),str((i+1)*dt)],'held_flow_kg_s_exact':str(q),'demand_kg_s_exact':str(demand),'mass_before_kg_exact':str(before),'mass_after_kg_exact':str(mass),'mass_balance_residual_exact':str(mass-before+q*dt),'eta_end_interval_m':state[0].dump(),'velocity_end_interval_m_s':state[1].dump(),'temperature_end_interval_K':temperature.dump(),'net_heat_interval_J':end['net_heat'].dump(),'outflow_enthalpy_interval_J':end['outflow_enthalpy'].dump(),'energy_change_interval_J':end['energy_change'].dump(),'energy_residual_interval_J':end['energy_residual'].dump(),'refinements':proofs,'consumer_status':verdict(proofs,'consumer_status'),'domain_status':verdict(proofs,'domain_status'),'exact_endpoint_status':endpoint_status(proofs[-1]),'source_boundary_statuses':[sampled['rows'][i]['start']['status'],sampled['rows'][i]['end']['status']]})
    complete=plant['status']=='completed' and len(rows)==len(case['boundary']);domain=verdict(rows,'domain_status') if rows else 'INDETERMINATE';consumer=verdict(rows,'consumer_status') if rows else 'INDETERMINATE'
    # Across time,all intervals must pass;one proved violation is retained.
    def history(field):
        values=[row[field] for row in rows]
        return 'FAIL' if 'FAIL' in values else 'PASS' if values and all(v=='PASS' for v in values) else 'INDETERMINATE'
    domain,consumer=history('domain_status'),history('consumer_status');delivery='INDETERMINATE' if not complete else 'FAIL' if unmet>F(protocol['delivery_tolerance_kg']) else 'PASS'
    combined='INDETERMINATE' if not complete or domain!='PASS' else 'FAIL' if 'FAIL' in (consumer,delivery) else 'PASS' if consumer==delivery=='PASS' else 'INDETERMINATE'
    return {'slot_id':slot['slot_id'],'case':case,'case_sha256':sha(encoded(case)),'policy':slot['policy'],'selection':slot['selection'],'sampled_source_sha256':sha(encoded(sampled)),'source_simulation_status':plant['status'],'source_sampled_supply_status':sampled['supply_status'],'source_delivered_mass_status':sampled['delivered_mass_status'],'scheduled_intervals':len(case['boundary']),'audited_intervals':len(rows),'source_tape_complete':complete,'source_timestamp_max_offset_s_exact':str(offset),'frozen_omega_interval_rad_s':coef[0].dump(),'held_tape_unmet_mass_kg_exact':str(unmet),'continuous_consumer_status':consumer,'continuous_domain_status':domain,'held_tape_delivery_status':delivery,'conditional_supply_status':combined,'rows':rows,'new_controller_information':False,'source_actions_recomputed':False,'operational_readiness':'not_established','physical_validation':False,'source_scope':'Conditional continuous trajectory under the unchanged legacy16-substep reference controller/flow tape. No event-driven flow replanning or actual delivered mass claim.'}
def build(digest):
    from fixtures import slots
    p=checked(digest);cases=[]
    for slot in slots():
        try:row=analyse(slot,p)
        except Exception as exc:row={'slot_id':slot['slot_id'],'retained_failure':type(exc).__name__+':'+str(exc),'case':slot['case']}
        cases.append(row);print(row['slot_id'],row.get('conditional_supply_status',row.get('retained_failure')),file=sys.stderr,flush=True)
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),'cases':cases,'conditional_continuous_model':True,'new_controller_information':False,'source_actions_recomputed':False,'operational_readiness':'not_established','physical_validation':False,'formal_proof_checker':False,'new_measurements':0,'hardware_or_operating_authority':'none','proof_limits':p['limits']}
def audit(digest,study_sha):
    import audit as checker
    p=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study differs')
    d=load(raw)
    if d['version']!=VERSION or d['freeze_sha256']!=digest or d['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report binding differs')
    result=checker.check(d,p,True);checked(digest);return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**result}
def main():
    args=argparse.ArgumentParser();args.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for k in ['freeze','study','audit']:args.add_argument('--'+k+'-sha256')
    a=args.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha((HERE/n).read_bytes()) for n in FILES}}))
    elif a.action in ('capture','audit'):
        p=checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),{'action':a.action,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        d=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256);print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),d))
        if len(encoded(d))>p['maximum_report_bytes']:raise ValueError('registered report budget exceeded;first output retained')
        return int(a.action=='audit' and d['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output differs')
        d=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(d):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' '+sha(raw))
    return 0
if __name__=='__main__':raise SystemExit(main())

