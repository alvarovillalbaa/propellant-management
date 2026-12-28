"""Portable documentation-only correction,bound to unchanged scientific bytes."""
import argparse
import copy
from datetime import datetime,timezone
from fractions import Fraction as F
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]
STAGE=OWNER/'successors/green-pressure-v1'
FIX=STAGE/'clarification-v1.0.1'
OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import record
from analyze_green_pressure import FREEZE,STUDY,AUDIT
FIX_PIN='8e8d1cd35b10403f3054d7a2cba5e973834898e30f188ca8975c4eec23d895ab'


def main(check):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);assert record.sha(FIX/'freeze.json')==FIX_PIN
    for name,h in record.load(FIX/'freeze.json')['files_sha256'].items():assert record.sha(FIX/name)==h
    deviation=record.load(FIX/'deviation.json')
    assert [deviation[k] for k in ['original_freeze_sha256','original_study_sha256','original_audit_sha256']]==[FREEZE,STUDY,AUDIT]
    assert deviation['inclusion']=='primary_lower <= audit_lower <= audit_upper <= primary_upper'
    assert not any(deviation[k] for k in ['scientific_source_code_or_input_changed','first_outcome_or_decision_changed','new_independent_confirmation','physical_validation'])
    study,audit=record.load(STAGE/'results/study.json'),record.load(STAGE/'results/audit.json')
    assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    for original,refined in zip(study['kernel_cards'],audit['kernel_refinements'],strict=True):
        a,b=map(F,original['G_sup_bounds']);c,d=map(F,refined['G_sup_bounds']);assert a<=c<=d<=b
    path=OUT/'green-pressure-clarification-fnd.json';created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    units={'dimensionless_Green_evaluation_enclosure':'1'}
    obj={'schema_version':'0.1.0','artifact_id':'AE-08:green-pressure-presentation:1.0.1:clarification','project_id':'AE-08',
        'artifact_type':'DerivedDocumentationClarification','producer_version':'sha256:'+FIX_PIN,
        'payload_schema':'ae08/green-pressure-presentation/clarification/1.0.1',
        'payload_path':'successors/green-pressure-v1/clarification-v1.0.1/deviation.json','payload_sha256':record.sha(FIX/'deviation.json'),
        'units':units,'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FIX_PIN,
            'source_refs':['urn:sha256:'+FIX_PIN,'urn:sha256:'+FREEZE,'urn:sha256:'+STUDY,'urn:sha256:'+AUDIT],'parent_artifact_ids':[]},
        'limitations':['Documentation-only correction after outcomes. The audit enclosure is contained in the primary enclosure;both cover the same global Green diagonal supremum.',
            'All original scientific code,input,first study/audit bytes,cap/order decisions and physical limitations remain unchanged. No new independent confirmation,physical validation or operating authority.']}
    def errors(x):
        found=validate(x,'artifact',root=OWNER)+verify_payloads(x,root=OWNER)
        if x['units']!=units:found += [{'code':'Green_enclosure_units','path':'units'}]
        return found
    assert not errors(obj)
    artifact=OUT/'green-pressure-clarification.artifact.json'
    if check:assert artifact.read_bytes()==record.encoded(obj)
    else:record.write(artifact,obj)
    refusals=[]
    for kind in ['hash','producer','units']:
        fake=copy.deepcopy(obj)
        if kind=='hash':fake['payload_sha256']='0'*64
        elif kind=='producer':fake['producer_version']='main'
        else:fake['units']['dimensionless_Green_evaluation_enclosure']='Pa'
        found=errors(fake);assert found
        refusals.append({'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'clarification_freeze_sha256':FIX_PIN,'artifact':{'path':artifact.name,'sha256':record.sha(artifact)},
        'kernel_inclusion_readbacks':153,'structured_tamper_refusals':3,'checks':refusals,'scientific_bytes_or_decisions_changed':False}
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','additional_FND_artifacts':1,'structured_tamper_refusals':3,'kernel_inclusion_readbacks':153})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args();main(args.check)
