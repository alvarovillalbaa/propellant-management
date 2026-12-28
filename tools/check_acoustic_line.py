"""Complete-report corruption controls and separate FND metadata checks."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/acoustic-line-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import common
FREEZE='df35b0fb772f9846bdba83dcf399f9cb5b7cad4feeb9cbd18a77b71e5d462ceb'

def negatives(check):
    import audit
    audit.independent_process();settings=common.checked(FREEZE);original=common.load(STAGE/'results/study.json');controls=[]
    for label in ('missing_case','missing_cell','pressure','flow','backward','spatial','energy','work','negative_echo','terminal_front','residual','same_J_witness'):
        altered=deepcopy(original);r=altered['rows'][0]
        if label=='missing_case':altered['rows'].pop()
        elif label=='missing_cell':r['boundary_cells'].pop()
        elif label=='pressure':r['boundary_cells'][0]['valve_pressure'][1]+=1
        elif label=='flow':r['boundary_cells'][0]['valve_flow'][1]+=1
        elif label=='backward':r['boundary_cells'][0]['backward'][1]+=1
        elif label=='spatial':r['snapshots'][1]['spatial_cells'][0]['pressure'][1]+=1
        elif label=='energy':r['snapshots'][1]['energy_fraction']+=1
        elif label=='work':r['snapshots'][1]['boundary_work_fraction']+=1
        elif label=='negative_echo':r['boundary_cells'][1]['valve_pressure']=[common.Q(0),common.Q(0)]
        elif label=='terminal_front':r['backward_right_at_horizon']=-1
        elif label=='residual':r['residual_energy_fraction']=0
        elif label=='same_J_witness':altered['same_inertance_witnesses'][0]['linear_closure_peak_pressure_relative']+=1
        try:audit.inspect(settings,altered)
        except (ValueError,AssertionError) as exc:
            controls.append({'control':label,'rejected':True,'error_type':type(exc).__name__,'reason':str(exc)});continue
        raise AssertionError('forged full report accepted: '+label)
    audit.independent_process();result={'status':'PASS','complete_report_tamper_rejections':len(controls),'checks':controls,
        'control_source_sha256':common.sha(Path(__file__)),'primary_modules_imported':False}
    p=OUT/'acoustic-line-negative-reports.json'
    if check:assert p.read_bytes()==common.encoded(result)
    else:common.write(p,result)
    print({'status':'PASS','complete_report_tamper_rejections':len(controls)})

def contracts(check):
    common.checked(FREEZE);sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
              'audit':STAGE/'results/audit.json','analysis':OUT/'acoustic-line-analysis.json'};refused=[]
    for name,p in payloads.items():
        target=OUT/('acoustic-line-'+name+'.artifact.json')
        if check:record=common.load(target)
        else:
            record={'schema_version':'0.1.0','artifact_id':'AE-08:acoustic-line:1.0.0:'+name,'project_id':'AE-08',
                    'artifact_type':'AcousticLine'+name.title().replace('-',''),'producer_version':common.VERSION,
                    'payload_path':str(p.relative_to(OWNER)),'payload_sha256':common.sha(p),'payload_schema':'ae08/acoustic-line-'+name+'/1.0.0',
                    'evidence_class':'derived','units':{'normalized_pressure':'1','normalized_flow':'1','normalized_time':'1','energy_fraction':'1'},
                    'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+FREEZE,
                                  'source_refs':['urn:sha256:'+common.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
                    'limitations':['Ideal lossless linear uniform line with prescribed mass-flow closure and fixed reservoir perturbation pressure;authored dimensionless fixtures,not physical observations.',
                                   'Exact rational fields,energy and characteristic meshes verify the stated model only;no coupled old area-closing valve or tank-pressure correction.',
                                   'Gauge perturbations are not absolute pressure,cavitation,component ratings or consumer compliance. No geometry,wave-speed,thermal or hardware calibration.',
                                   'No new empirical holdout,operating authority or robust valve-control recommendation. Exact cancellations depend on ideal wave timing.',
                                   'FND checks metadata and raw integrity,not physics or source authenticity. Source export and fresh installation remain separate storage-gated checks.']}
            errors=validate(record,'artifact',root=OWNER)
            if errors:raise AssertionError(errors)
            common.write(target,record)
        errors=validate(record,'artifact',root=OWNER)
        if errors:raise AssertionError(errors)
        assert record['payload_sha256']==common.sha(p) and record['producer_version']==common.VERSION
        for field,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('producer_version','main')]:
            changed=deepcopy(record);changed[field]=value;errors=validate(changed,'artifact',root=OWNER);assert errors
            refused.append({'artifact':name,'field':field,'codes':sorted({e['code'] for e in errors})})
    result={'status':'PASS','envelopes':5,'tamper_rejections':len(refused),'checks':refused,'physical_validation':False,'fresh_installation':False}
    target=OUT/'acoustic-line-fnd.json'
    if check:assert target.read_bytes()==common.encoded(result)
    else:common.write(target,result)
    print({'status':'PASS','envelopes':5,'tamper_rejections':len(refused)})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('negative','contracts'));parser.add_argument('--check',action='store_true');args=parser.parse_args()
    (negatives if args.mode=='negative' else contracts)(args.check)
