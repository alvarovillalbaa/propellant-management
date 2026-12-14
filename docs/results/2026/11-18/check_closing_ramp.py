"""Postcapture scoped refusals, interchange and exact presentation readback."""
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

OWNER=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
STAGE=OWNER/'successors/closing-ramp-v1'
FREEZE='e4d252b53abe81fafa4f4d2821c5a85f0c80c498a2cb0c8ee9c38c5cfc4f5419'
STUDY='c05e37cc806b45707555849e59776048b1b363da12c152299ea6e6ebacf9a855'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(name,value):
    with (OUT/name).open('x') as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write('\n')
def table(name,rows):
    with (OUT/name).open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    with (OUT/name).open(newline='') as f:readback=list(csv.DictReader(f))
    assert readback==[{k:str(v) for k,v in row.items()} for row in rows]
    return {'rows':len(rows),'cells_reopened':sum(map(len,rows)),'sha256':sha(OUT/name)}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['refusals','fnd','presentation']);args=parser.parse_args()
    sys.path.insert(0,str(STAGE));import study
    assert sha(STAGE/'freeze.json')==FREEZE and sha(STAGE/'results/study.json')==STUDY
    p,slots,sources=study.checked(FREEZE);report=study.load(STAGE/'results/study.json');independent=study.load(STAGE/'results/independent.json')
    assert independent['status']=='PASS' and independent['study_sha256']==STUDY
    before={str(f.relative_to(STAGE)):(sha(f),str(f.stat().st_mtime_ns)) for f in STAGE.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
    if args.mode=='refusals':
        import audit
        checks=[]
        def change(name,fn):
            bad=deepcopy(report);fn(bad)
            try:audit.check(bad,p,slots,sources)
            except ValueError as exc:checks.append({'mutation':name,'denied':True,'reason':str(exc)})
            else:raise AssertionError('not refused:'+name)
        first=next(i for i,r in enumerate(report['cases']) if r['mode']=='PRESCRIBED_FINITE_RAMP')
        censored=next(i for i,r in enumerate(report['cases']) if r.get('closing_complete_within_known_horizon') is False)
        change('matrix_row_removed',lambda v:v['cases'].pop())
        change('physical_validation_promoted',lambda v:v.__setitem__('physical_validation',True))
        change('controller_optimization_invented',lambda v:v.__setitem__('controller_reoptimized',True))
        change('inherited_source_hash_forged',lambda v:v['cases'][0].__setitem__('source_guard_row_sha256','0'*64))
        change('inherited_mass_invented',lambda v:v['cases'][0].__setitem__('inherited_delivered_mass_kg_exact','1'))
        change('finite_ramp_service_invented',lambda v:v['cases'][first].__setitem__('credited_tail_service_mass_kg_exact','1'))
        change('consumer_failure_erased',lambda v:v['cases'][first].__setitem__('consumer_status','PASS'))
        change('right_censoring_erased',lambda v:v['cases'][censored].__setitem__('closing_complete_within_known_horizon',True))
        write('closing-ramp-refusals.json',{'status':'PASS','scoped_refusals':len(checks),'checks':checks,
              'scope':'Eight complete-report admission/shared-reconstruction failures;first full audit separately checks all130 rows and distinct numerical controls. Frozen source bytes unchanged.'})
    elif args.mode=='fnd':
        sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate
        envelopes=[]
        for kind,name,schema in [('study','study.json','ae08/closing-ramp-study/1.0.0'),('audit','independent.json','ae08/closing-ramp-audit/1.0.0')]:
            obj={'schema_version':'0.1.0','artifact_id':'ae08-closing-ramp-v1-'+kind,'artifact_type':'FiniteClosingResponse'+kind.title(),'project_id':'AE-08','producer_version':'1.0.0','evidence_class':'derived',
                 'payload_path':'successors/closing-ramp-v1/results/'+name,'payload_sha256':sha(STAGE/'results'/name),'payload_schema':schema,
                 'units':{'time':'s','mass':'kg','flow':'kg/s','closing_rate':'kg/s2','energy':'J','temperature':'K','pressure':'Pa'},
                 'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+sha(STAGE/'study.py'),'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+sha(STAGE/'source-contract.json')],'parent_artifact_ids':['ae08-guarded-feed-v1']},
                 'limitations':['Same exposed source inputs and commands;only32finite response tails are newly calculated,98rows inherit scalar outcomes. No new observation or held-out validation.',
                                'Linear outflow ramp is an authored response assumption,not an identified hydraulic valve. Inputs beyond source horizon are unknown;positive final flow is right censored.',
                                'Mathematical continuation after domain failure is unadmitted. Service credit,actual outflow and excess outflow are distinct.',
                                'Shared slosh/interval/trajectory reconstruction coexists with exact rational integral/accounting and separate RK4 controls. No independent formal checker or physical qualification.',
                                'No hardware,controller optimization,operating authority,new installation,source export,fresh-install proof,publication or recovered-data merge.',
                                'FND verifies structure/integrity,not source authenticity,physical truth or readiness.']}
            assert not validate(obj,'artifact',root=OWNER)
            path='closing-ramp-'+kind+'.artifact.json';write(path,obj);envelopes.append({'path':path,'sha256':sha(OUT/path)})
        checks=[]
        for key,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','99')]:
            bad=deepcopy(obj);bad[key]=value;errors=validate(bad,'artifact',root=OWNER);assert errors;checks.append({'field':key,'denied':True,'errors':errors})
        write('closing-ramp-fnd.json',{'status':'PASS','envelopes':envelopes,'tamper_denials':checks,'runtime':sys.version,'base_python311_FND_executed':False,'new_dependencies_or_environments':0})
    else:
        parents={(r['slot_id'],r['guard_depth']):r for r in sources};rows=[];segments=[]
        for r in report['cases']:
            source=parents[r['slot_id'],r['guard_depth']]
            expected_hash=hashlib.sha256(study.encoded(source)).hexdigest();assert r['source_guard_row_sha256']==expected_hash
            actual=r['mode']=='PRESCRIBED_FINITE_RAMP'
            row={k:r[k] for k in ['slot_id','guard_depth','closing_duration_s_exact','mode','source_guard_row_sha256','source_supply_status','supply_status']}
            row.update(consumer_status=r.get('consumer_status','NOT_RECOMPUTED'),domain_status=r.get('domain_status',source['domain_status']),
                       additional_outflow_kg_exact=r.get('additional_outflow_kg_exact','NOT_RECOMPUTED'),
                       credited_total_service_mass_kg_exact=r.get('credited_total_service_mass_kg_exact',r.get('inherited_delivered_mass_kg_exact')),
                       unmet_mass_kg_exact=r.get('unmet_mass_kg_exact',r.get('inherited_unmet_mass_kg_exact')),
                       closing_complete_within_known_horizon=r.get('closing_complete_within_known_horizon','NOT_RECOMPUTED'),
                       final_flow_kg_s_exact=r.get('final_flow_kg_s_exact','NOT_RECOMPUTED'),
                       energy_width_diagnostic=r.get('energy_width_diagnostic','NOT_RECOMPUTED'))
            rows.append(row)
            for i,s in enumerate(r['new_tail_segments']):
                seg={k:r[k] for k in ['slot_id','guard_depth','closing_duration_s_exact']};seg.update(segment_index=i,interval_index=s['interval_index'],time_start_exact=s['time_exact'][0],time_end_exact=s['time_exact'][1])
                for key in ['flow_start_kg_s_exact','closing_rate_kg_s2_exact','flow_end_kg_s_exact','mass_before_kg_exact','mass_after_kg_exact','actual_outflow_kg_exact','credited_service_mass_kg_exact','consumer_status','domain_status','energy_width_diagnostic']:seg[key]=s[key]
                for key in ['temperature_after_K','net_heat_J','outflow_enthalpy_J','energy_change_J','energy_residual_J']:seg[key+'_lower'],seg[key+'_upper']=s[key]
                seg['consumer_witness_types']=json.dumps(sorted(s['consumer_witnesses']));seg['domain_witness_types']=json.dumps(sorted(s['domain_witnesses']));segments.append(seg)
        tables={name:table(name,data) for name,data in [('closing-ramp-cases.csv',rows),('closing-ramp-segments.csv',segments)]}
        display=[]
        for tau in p['closing_durations_s_exact']:
            selected=[r for r in report['cases'] if r['closing_duration_s_exact']==str(F(tau))];finite=[r for r in selected if r['mode']=='PRESCRIBED_FINITE_RAMP']
            display.append({'closing_duration_s_exact':str(F(tau)),'scheduled_rows':len(selected),'all_supply_status':dict(Counter(r['supply_status'] for r in selected)),
                            'new_tail_rows':len(finite),'new_consumer_status':dict(Counter(r['consumer_status'] for r in finite)),
                            'new_domain_status':dict(Counter(r['domain_status'] for r in finite)),
                            'right_censored_rows':sum(not r['closing_complete_within_known_horizon'] for r in finite)})
        finite=[r for r in report['cases'] if r['mode']=='PRESCRIBED_FINITE_RAMP'];widths=[F(s['energy_residual_J'][1])-F(s['energy_residual_J'][0]) for r in finite for s in r['new_tail_segments']]
        write('closing-ramp-numerical-summary.json',{'status':'PASS','study_sha256':STUDY,'independent_sha256':sha(STAGE/'results/independent.json'),
              'modes':dict(Counter(r['mode'] for r in report['cases'])),'display_rows':display,'new_tail_consumer_status':dict(Counter(r['consumer_status'] for r in finite)),
              'new_tail_domain_status':dict(Counter(r['domain_status'] for r in finite)),'right_censored_rows':sum(not r['closing_complete_within_known_horizon'] for r in finite),
              'all_energy_widths_resolved':all(r['energy_width_diagnostic']=='RESOLVED' for r in finite),
              'maximum_energy_residual_width_J_exact':str(max(widths)),'maximum_energy_residual_width_J_display':float(max(widths)),
              'all_uncredited_outflow_zero_in_these_inputs':all(F(r['uncredited_outflow_kg_exact'])==0 for r in finite),
              'complete_new_tail_segments':len(segments),'source_row_hashes_reopened':len(rows),'CSV_tables':tables,
              'new_measurements':0,'physical_validation':False,'closing_response_identified':False,'new_holdout':False})
    assert before=={str(f.relative_to(STAGE)):(sha(f),str(f.stat().st_mtime_ns)) for f in STAGE.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
    print('PASS',args.mode,flush=True)


if __name__=='__main__':main()
