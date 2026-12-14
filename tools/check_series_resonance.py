"""Whole-result corruption controls and honest normalized-source FND exports."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/series-resonance-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));import record;import audit
FREEZE='46413af8ad9d17f95cf6bd531d467cc977746f44901dfcc69314c8e2ee8e088a'


def negative(check=False):
    original=record.load(STAGE/'results/study.json');audit.verify(original,FREEZE)
    mutations=[('missing-card',lambda d:d['cases'].pop()),('duplicate-card',lambda d:d['cases'].__setitem__(1,copy.deepcopy(d['cases'][0]))),
        ('source-token',lambda d:d['source']['tables'][0][0]['tokens'].__setitem__(1,'0')),('signed-token-erasure',lambda d:d['source']['tables'][2][1]['tokens'].__setitem__(6,'0.15%')),
        ('query-loss',lambda d:d['cases'][0]['queries'].pop()),('calibration-reuse-erasure',lambda d:d['cases'][1].update(period_used_to_infer_source_card=False)),
        ('uniform-period',lambda d:d['cases'][0].update(uniform_travel_period_s='1')),('reflection-sign',lambda d:d['cases'][0].update(pressure_reflection_from2to1='1')),
        ('root-bracket',lambda d:d['cases'][0].update(omega_bracket_rad_s=['0','1'])),
        ('query-sign-enclosure',lambda d:d['cases'][0]['queries'][0].update(determinant_interval=['0','0'])),
        ('period-result',lambda d:d['cases'][0].update(period_interval_s=['1','1'])),('physical-promotion',lambda d:d.update(physical_validation=True))]
    checks=[]
    for label,change in mutations:
        fake=copy.deepcopy(original);change(fake)
        try:audit.verify(fake,FREEZE)
        except (AssertionError,ValueError,KeyError) as e:checks.append({'case':label,'rejected':True,'exception_type':type(e).__name__})
        else:raise AssertionError('forgery accepted:'+label)
    result={'status':'PASS','complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json')}
    path=OUT/'series-resonance-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'series-resonance-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat();prefix='successors/series-resonance-v1/'
    units={'length':'m','time':'s','speed':'m/s','angular_frequency':'rad/s','frequency':'Hz','ratio':'1','source_flow':'L/h','source_pressure_head':'m'}
    specs=[('normalized-tables',prefix+'source/tables-web-export.txt','literature'),('normalized-context',prefix+'source/context-web-export.txt','literature'),
        ('capture',prefix+'rendered-source-capture-v1.0.1.json','derived'),('freeze',prefix+'freeze.json','derived'),('source-binding',prefix+'source-binding.json','derived'),
        ('study',prefix+'results/study.json','derived'),('audit',prefix+'results/audit.json','derived'),('analysis','docs/results/2026/11-19/series-resonance-analysis.json','derived')]
    artifacts=[];checks=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'series_mode_unit_contract','path':'units'}]
        return found
    for label,path,evidence in specs:
        obj={'schema_version':'0.1.0','artifact_id':'AE-08:series-resonance:1.0.0:'+label,'project_id':'AE-08','artifact_type':'TwoSectionModeEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae08/series-resonance/'+label+'/1.0.0','payload_path':path,'payload_sha256':record.sha(OWNER/path),
            'units':units,'evidence_class':evidence,'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['https://doi.org/10.3390/app14167173','successors/series-resonance-v1/reference.md'],'parent_artifact_ids':[]},
            'limitations':['Normalized web text with one appended LF,not original HTTP/PDF bytes. Direct DNS failure and first receipt/correction remain. No raw wave series or independent transcription review.',
                'Attribution: Mariusz Lewandowski and Adam Adamkowski,Applied Sciences14(16),7173(2024),CC-BY-4.0 declared by article footer. New derived analysis,no endorsement. Source m-water-column head is retained without conversion toPa.',
                'Four runs/eight source parameter cards share an assumed wave-speed ratio. Four cards used the comparison period for calibration;they are not independent validation.',
                'First positive mode of ideal lossless sections with continuous pressure/volume flow. No identified friction,gas,wall,finite valve,sensor dynamics or physical uncertainty.',
                'No new primary observations,material parameters,native tank/valve/consumer admission,dimensional surge,cryogenic properties,hardware or operating authority.']}
        assert not errors(obj),errors(obj);out=OUT/('series-resonance-'+label+'.artifact.json')
        if check:assert out.read_bytes()==record.encoded(obj)
        else:record.write(out,obj)
        artifacts.append({'path':out.name,'sha256':record.sha(out)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['time']='h'
            found=errors(fake);assert found;checks.append({'id':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,'new_observation_dataset_claimed':False,
        'original_publisher_body_acquired':False,'independent_source_review_claimed':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
