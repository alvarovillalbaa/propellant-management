"""Complete secondary-reconstruction refusals and derived FND interchange."""
import argparse
import copy
from datetime import datetime,timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
from analyze_damped_tail import OWNER,STAGE,OUT,FREEZE,STUDY,AUDIT

sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record
import source


def emit(name,value,check):
    path=OUT/('damped-tail-'+name+'.json')
    if check:
        assert path.read_bytes()==record.encoded(value)
    else:
        record.write(path,value)


def negative(check=False):
    assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    original=record.load(STAGE/'results/study.json')
    expected,work=domain.reconstruct(FREEZE)
    domain.compare(original,expected)
    accepted=record.load(STAGE/'results/audit.json')
    assert work==accepted['independent_checks']and expected['counts']==accepted['counts']
    i=next(i for i,r in enumerate(original['states'])if Q(r['energy'])>0)
    j=next(i for i,r in enumerate(original['rates'])if Q(r['energy_decay_rate_lower'])>0 and Q(r['pressure_squared_exponential_prefactor'])>0)
    k=next(i for i,r in enumerate(original['caps'])if r['status']=='UNIFORM_EVENTUAL_CAP_CERTIFIED'and r['sufficient_dyadic_step']>0)
    changes=[
        ('physical-friction',lambda d:d.update(physical_friction_identified=True)),
        ('damped-closure',lambda d:d.update(damped_closure_process_computed=True)),
        ('future-time-grid',lambda d:d.update(future_wave_time_grid_computed=True)),
        ('sharp-settling',lambda d:d.update(sharp_decay_or_minimum_settling_time_identified=True)),
        ('old-box-reclassification',lambda d:d.update(old_lossless_results_or_boxes_reclassified=True)),
        ('copied-source-bodies',lambda d:d.update(source_fields_copied=True)),
        ('measurement',lambda d:d.update(new_measurements=1)),
        ('empirical-body',lambda d:d.update(new_empirical_source_bodies=1)),
        ('native-admission',lambda d:d.update(native_or_consumer_admission=True)),
        ('physical-validation',lambda d:d.update(physical_validation=True)),
        ('authority',lambda d:d.update(operating_authority='hardware')),
        ('wrong-clock-unit',lambda d:d['unit_roles'].update(normalized_time='s')),
        ('parent-pin',lambda d:d['parent_pins']['recurrent-pressure-v1'].__setitem__('results/study.json','0'*64)),
        ('energy-forged',lambda d:d['states'][i].update(energy='0')),
        ('oriented-D',lambda d:d['states'][i].update(primitive_Poincare_D='0')),
        ('cross-integral',lambda d:d['states'][i].update(pressure_flow_cross=str(Q(d['states'][i]['pressure_flow_cross'])+1))),
        ('rate-lower',lambda d:d['rates'][j].update(energy_decay_rate_lower='1000000')),
        ('generator-endpoint',lambda d:d['rates'][j]['initial_generator_energy_endpoints'].__setitem__(0,'0')),
        ('pressure-prefactor',lambda d:d['rates'][j].update(pressure_squared_exponential_prefactor='0')),
        ('time-forged',lambda d:d['caps'][k].update(sufficient_elapsed_time='0')),
        ('dyadic-step-forged',lambda d:d['caps'][k].update(sufficient_dyadic_step=0)),
        ('parent-cap-join',lambda d:d['caps'][k].update(parent_cap_index=-1)),
        ('status-forged',lambda d:d['caps'][k].update(status='IDENTICALLY_ZERO')),
        ('state-omitted',lambda d:d['states'].pop()),
        ('rate-omitted',lambda d:d['rates'].pop()),
        ('cap-omitted',lambda d:d['caps'].pop()),
        ('count-forged',lambda d:d['counts'].update(pressure_cap_roles=0)),
        ('nested-integer-boolean',lambda d:d['rates'][0].update(rate_row_id=False)),
        ('unknown-field',lambda d:d.update(invented=True))]
    checks=[]
    for name,mutate in changes:
        fake=copy.deepcopy(original)
        mutate(fake)
        assert record.encoded(fake)!=record.encoded(original)
        try:
            domain.compare(fake,expected)
        except ValueError as e:
            checks.append({'case':name,'rejected':True,'scope':'complete_record_against_one_reused_full_secondary_reconstruction',
                'structured_errors':[{'code':'damped_tail_domain_rejection','message':str(e)}]})
        else:
            raise AssertionError('corruption admitted:'+name)
    value={'status':'PASS','positive_complete_secondary_reconstruction_recomputed':True,'reconstruction_reused_for_mutations':True,
        'whole_record_refusals':len(checks),'checks':checks,'independent_checks':work,'checker_sha256':record.sha(Path(__file__)),
        'study_sha256':STUDY,'audit_sha256':AUDIT,'exceptions_counted':['ValueError'],'physical_validation':False}
    emit('negative',value,check)
    print({'status':'PASS','whole_record_refusals':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    p=record.checked(FREEZE)
    source.accepted()
    path=OUT/'damped-tail-fnd.json'
    created=record.load(path)['created_at']if check else datetime.now(timezone.utc).isoformat()
    parent=record.load(OWNER/'docs/results/2026/11-21/recurrent-pressure-study.artifact.json')['artifact_id']
    refs=['urn:sha256:'+source.PINS[s]['results/study.json']for s in source.PINS]+['urn:sha256:'+record.sha(STAGE/'source-binding.json')]
    specs=[('freeze',STAGE/'freeze.json'),('study',STAGE/'results/study.json'),('audit',STAGE/'results/audit.json'),
        ('analysis',OUT/'damped-tail-analysis.json'),('states',OUT/'damped-tail-states.csv'),('rates',OUT/'damped-tail-rates.csv'),
        ('caps',OUT/'damped-tail-caps.csv'),('source-binding',STAGE/'source-binding.json')]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        for key,value in [('units',p['unit_roles']),('producer_version','sha256:'+FREEZE),('evidence_class','derived')]:
            if obj[key]!=value:
                found.append({'code':'damped_tail_'+key,'path':key})
        if obj['provenance']['source_refs']!=refs or obj['provenance']['parent_artifact_ids']!=[parent]:
            found.append({'code':'damped_tail_source_graph','path':'provenance'})
        return found
    artifacts,checks,graph=[],[],[]
    for name,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'AE-08:damped-tail:1.0.0:'+name,'project_id':'AE-08',
            'artifact_type':'AuthoredMatchedStateFrictionPressureEvidence','producer_version':'sha256:'+FREEZE,
            'payload_schema':'ae08/damped-tail/'+name+'/1.0.0','payload_path':str(payload.relative_to(OWNER)),
            'payload_sha256':record.sha(payload),'units':p['unit_roles'],'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':refs,'parent_artifact_ids':[parent]},'limitations':p['limits']}
        assert not errors(obj),errors(obj)
        target=OUT/('damped-tail-'+name+'.artifact.json')
        if check:
            assert target.read_bytes()==record.encoded(obj)
        else:
            record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':
                fake['payload_sha256']='0'*64
            elif kind=='producer':
                fake['producer_version']='main'
            else:
                fake['units']['normalized_time']='s'
            found=errors(fake)
            assert found
            checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
        if name=='study':
            for kind in ['source','parent','evidence-class']:
                fake=copy.deepcopy(obj)
                if kind=='source':
                    fake['provenance']['source_refs'][0]='urn:sha256:'+'0'*64
                elif kind=='parent':
                    fake['provenance']['parent_artifact_ids']=[]
                else:
                    fake['evidence_class']='empirical'
                found=errors(fake)
                assert found
                graph.append({'tamper':kind,'rejected':True,'structured_errors':found})
    value={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),
        'checks':checks,'source_graph_refusals':graph,'source_bindings_reopened':len(record.load(STAGE/'source-binding.json')['owner_files']),
        'FND_source_changed':False,'new_measurements':0,'native_or_consumer_admission':False,'physical_validation':False}
    emit('fnd',value,check)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks),'source_graph_refusals':len(graph)})


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('mode',choices=['negative','contracts'])
    cli.add_argument('--check',action='store_true')
    args=cli.parse_args()
    globals()[args.mode](args.check)
