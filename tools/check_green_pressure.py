"""Actual full-report refusals and derived acoustic-bound interchange."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]
STAGE=OWNER/'successors/green-pressure-v1'
OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_green_pressure import FREEZE,STUDY,AUDIT


def negative(check=False):
    report=record.load(STAGE/'results/study.json')
    baseline=audit.verify(report,FREEZE,STUDY)
    assert baseline==record.load(STAGE/'results/audit.json') and record.sha(STAGE/'results/audit.json')==AUDIT
    mutations=[('missing-case',lambda d:d['cases'].pop()),
        ('dimensional-surge-promotion',lambda d:d['limits'].update(dimensional_surge_or_Joules=True)),
        ('wrong-pressure-unit',lambda d:d['unit_roles'].update(pressure_normalized='Pa')),
        ('kernel-erased',lambda d:d['kernel_cards'][0].update(G_sup_bounds=['0','0'])),
        ('wrong-spectral-weight',lambda d:d['kernel_cards'][0].update(s='1')),
        ('point-grid-promoted-to-upper',lambda d:d['kernel_cards'][0].update(point_grid_is_upper_bound=True)),
        ('invalid-lower-witness',lambda d:d['kernel_cards'][0]['lower_witness'].update(local_coordinate='-1')),
        ('step-gradient-promoted',lambda d:d['cases'][0].update(gradient_energy='0')),
        ('zero-pressure-upper',lambda d:d['cases'][1].update(Green_pressure_squared_upper='0')),
        ('unsupported-step-cap-approved',lambda d:d['cases'][0]['caps'][0].update(status='ALL_TIME_BOUND_WITHIN_CAP'))]
    checks=[]
    for name,mutate in mutations:
        fake=copy.deepcopy(report);mutate(fake)
        try:audit.verify(fake,FREEZE,STUDY)
        except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError) as e:
            checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'Green_pressure_bound_refused','message':str(e)}]})
        else:raise AssertionError('whole report corruption admitted:'+name)
    result={'status':'PASS','positive_complete_independent_audit':True,'complete_report_corruptions_refused':len(checks),
        'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'audit_sha256':AUDIT}
    path=OUT/'green-pressure-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);path=OUT/'green-pressure-fnd.json'
    created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/green-pressure-v1/'
    payloads=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),
        ('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-20/green-pressure-analysis.json')]
    units=record.load(STAGE/'protocol.json')['unit_roles']
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found += [{'code':'normalized_acoustic_Green_units','path':'units'}]
        return found
    artifacts=[];checks=[]
    for label,payload in payloads:
        obj={'schema_version':'0.1.0','artifact_id':'AE-08:green-pressure:1.0.0:'+label,'project_id':'AE-08',
            'artifact_type':'ConditionalAcousticGreenPressureBound','producer_version':'sha256:'+FREEZE,
            'payload_schema':'ae08/green-pressure/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['Same exposed normalized lossless acoustic geometry,authored reversals and prescribed flow ramps. Publisher-body authentication,independent transcription and compatible pressure/flow/valve metrology remain pending.',
                'Continuous spatial Green covers and parent conserved E,F yield all-time postclosure mathematical upper bounds only for positive ramps. Steps remain outside H1;no pressure-during-closure bound.',
                'Nine fixed k values are a finite catalogue,not a continuous optimum or exact trajectory pressure maximum. Point samples alone never certify the continuous upper.',
                'All unit roles are normalized dimensionless model coordinates,not Pascals,Joules,physical uncertainty or calibrated coverage. No new measurement,new PDE trajectory or dimensional surge.',
                'Separate exp/transfer arithmetic shares the Green identity,parent acoustic theorem and source cards. No formal proof checker,physical valve calibration,native tank/consumer admission or operating authority.']}
        assert not errors(obj),errors(obj)
        target=OUT/('green-pressure-'+label+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['pressure_normalized']='Pa'
            found=errors(fake);assert found
            checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_dataset_issued':False,'new_measurements':0,'physical_validation':False,'FND_source_changed':False}
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['negative','contracts']);parser.add_argument('--check',action='store_true');args=parser.parse_args();globals()[args.mode](args.check)
