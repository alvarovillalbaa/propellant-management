"""Whole-report/field refusals and derived FND01 pressure interchange."""
import argparse
from collections import Counter
import copy
from datetime import datetime,timezone
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/mismatch-pressure-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_mismatch_pressure import FREEZE,STUDY,AUDIT


def positive(d):return next(r for r in d['cases'] if F(r['energy'])>0)


def false_kernel(d):
    target=positive(d);g=[target['actual_geometry'][k] for k in ['t1','t2','Z1','Z2']]
    cards=[r for r in d['kernel_cards'] if r['geometry']==g]
    for c in cards:c['G_sup_bounds']=list(map(str,[F(v)/2 for v in c['G_sup_bounds']]))
    for r in d['cases']:
        if [r['actual_geometry'][k] for k in ['t1','t2','Z1','Z2']]!=g:continue
        E,H=map(F,[r['energy'],r['gradient_energy']]);values=[(2*(E+H/F(c['k'])**2)*F(c['G_sup_bounds'][1]))**2 for c in cards]
        invariant=F(r['invariant_pressure_fourth_upper']);best=min([invariant]+values);s=1<<64;n=isqrt(isqrt(best.numerator*s**4//best.denominator))
        r.update(Green_pressure_fourth_candidates=list(map(str,values)),pressure_fourth_upper=str(best),selected_bound='INVARIANT' if invariant<=min(values) else cards[values.index(min(values))]['kappa'],
            pressure_upper_root_bounds=[str(F(n,s)),str(F(n if n**4*best.denominator==best.numerator*s**4 else n+1,s))],Green_strictly_improves_invariant=best<invariant,
            cap_decisions=['CERTIFIED_ALL_TIME_AFTER_CLOSURE' if best<=F(c)**4 else 'REFUTED_AT_CLOSURE' if F(r['closure_pressure_max'])>F(c) else 'UNRESOLVED' for c in r['pressure_caps']])
    d['counts']['Green_improved_bounds']=sum(r['Green_strictly_improves_invariant'] for r in d['cases'])
    d['counts']['pressure_cap_statuses']=dict(Counter(s for r in d['cases'] for s in r['cap_decisions']))


def negative(check=False):
    original=record.load(STAGE/'results/study.json');assert audit.verify(original,FREEZE,STUDY)==record.load(STAGE/'results/audit.json')
    corruptions=[('missing-case',lambda d:d['cases'].pop()),('missing-kernel',lambda d:d['kernel_cards'].pop()),('missing-pair',lambda d:d['pairs'].pop()),
        ('missing-cap',lambda d:d['cases'][0]['cap_decisions'].pop()),('wrong-critical-branch',lambda d:d['kernel_cards'][0].update(left_branch='INTERIOR_MAXIMUM')),
        ('self-consistent-false-kernel',false_kernel),('gradient-erasure',lambda d:positive(d).update(gradient_energy='0')),
        ('closure-lower-erasure',lambda d:positive(d).update(closure_pressure_max='0')),
        ('false-zero-upper',lambda d:positive(d).update(pressure_fourth_upper='0',pressure_upper_root_bounds=['0','0'])),
        ('false-cap-certificate',lambda d:next(r for r in d['cases'] if 'UNRESOLVED' in r['cap_decisions'])['cap_decisions'].__setitem__(next(r for r in d['cases'] if 'UNRESOLVED' in r['cap_decisions'])['cap_decisions'].index('UNRESOLVED'),'CERTIFIED_ALL_TIME_AFTER_CLOSURE')),
        ('continuous-box-promotion',lambda d:positive(d).update(continuous_geometry_box_certificate=True)),
        ('future-history-promotion',lambda d:d.update(future_wave_histories_recomputed=True)),('physical-promotion',lambda d:d['limits'].update(physical_validation=True)),
        ('strict-actual-peak-promotion',lambda d:d['pairs'][0].update(strict_actual_peak_order_claimed=True)),
        ('old-energy-label-change',lambda d:d['cases'][0].update(residual_energy_fraction='1')),
        ('point-grid-as-upper',lambda d:d['kernel_cards'][0].update(spatial_point_grid_is_upper_proof=True))]
    checks=[]
    for name,mutate in corruptions:
        fake=copy.deepcopy(original);mutate(fake);assert fake!=original
        try:audit.verify(fake,FREEZE,STUDY)
        except (ValueError,AssertionError,KeyError,TypeError,IndexError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'mismatch_pressure_refused','message':str(e)}]})
        else:raise AssertionError('whole-report corruption admitted:'+name)
    p=record.load(STAGE/'protocol.json');parent=record.parent(p);old=next(r for r in parent['witnesses'] if F(r['residual_energy_fraction'])>0);body=record.field(p,old)
    fields=[('missing-section',lambda b:b['sections'].pop()),('partition-gap',lambda b:b['sections'][0]['cells'][0].update(start='1/1000000')),
        ('pressure-jump',lambda b:b['sections'][1]['cells'][0]['p'].__setitem__(0,'100')),
        ('wrong-inertance',lambda b:b.update(actual_inertance='2')),('energy-forgery',lambda b:b.update(energy='100')),
        ('valve-flow-forgery',lambda b:b['sections'][1]['cells'][-1]['Q'].__setitem__(0,'100'))]
    for name,mutate in fields:
        fake=copy.deepcopy(body);mutate(fake)
        try:audit.field_values(old,fake)
        except (ValueError,AssertionError,KeyError,TypeError,IndexError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'closure_field_refused','message':str(e)}]})
        else:raise AssertionError('field corruption admitted:'+name)
    result={'status':'PASS','whole_report_refusals':len(corruptions),'field_refusals':len(fields),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'audit_sha256':AUDIT}
    path=OUT/'mismatch-pressure-negative.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','whole_report_refusals':len(corruptions),'field_refusals':len(fields)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'mismatch-pressure-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/mismatch-pressure-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('source-review',prefix+'source-review.json'),
        ('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-21/mismatch-pressure-analysis.json')]
    units={k:'1' for k in ['normalized_pressure','normalized_total_flow','nominal_transit_time','actual_inertance','model_energy','derivative_energy','Green_evaluation_norm']}
    def errors(obj):
        result=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:result+=[{'code':'mismatch_pressure_units','path':'units'}]
        return result
    artifacts=[];checks=[]
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'AE-08:mismatch-pressure:1.0.0:'+label,'project_id':'AE-08','artifact_type':'ConditionalAllTimePressureBound',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae08/mismatch-pressure/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['All850authored point geometries and425smoothing pairs retained. Pressure certificates hold everywhere for all time after closure in the same positive lossless prescribed-flow model;not during closure or over4250continuous geometry-error boxes.',
                'Actual inertance and initial flow are1,time is in nominal transit units. Pressure is normalized by actual inertance times initial flow divided by nominal transit. No dimensional pressure tolerance,calibrated error distribution or physical valve/material qualification.',
                'Analytic spatial Green diagonal maximum is an evaluation norm,not a sharp pressure trajectory peak. Nine fixed kappa values are not a continuous-k optimum. Closure maxima are lower witnesses only.',
                'Longer TRIANGLE smoothing strictly reduces E,Fand the common-catalogue upper in400positive pairs;actual postclosure pressure supremum is only proved nonincreasing. Duration rises from4to6. No strict actual-peak or same-duration physical superiority claim.',
                'Primary hyperbolic/algebraic/integral arithmetic and separate exp/flux/interpolation quadrature share Fraction,source IO,written invariants/Green/extremum theory. No old wave-solver regeneration,formal proof assistant,independent physical observation or native consumer/operating authority.']}
        assert not errors(obj),errors(obj);path=OUT/('mismatch-pressure-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)})
        for tamper in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if tamper=='hash':fake['payload_sha256']='0'*64
            elif tamper=='producer':fake['producer_version']='main'
            else:fake['units']['normalized_pressure']='Pa'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':tamper,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'tamper_refusals':len(checks),'checks':checks,'physical_validation':False,'new_dataset_issued':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'tamper_refusals':len(checks)})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['negative','contracts']);parser.add_argument('--check',action='store_true');a=parser.parse_args();globals()[a.mode](a.check)
