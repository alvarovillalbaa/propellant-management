"""Actual full-domain corruptions and transitive, unit-bound field transport."""
import argparse
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime,timezone
import io
from pathlib import Path
import sys
from analyze_series_energy import record,OWNER,STAGE,OUT,FREEZE,STUDY,AUDIT,accepted,field_graph
import audit as domain


def negative(check):
    _,base,_=accepted(); first=record.read_field(base['cases'][0]['field_binding'])
    with redirect_stdout(io.StringIO()): domain.verify(base,FREEZE,STUDY)
    def cell(t): return t['snapshots'][0]['sections'][0]['cells'][0]
    mutations=[
        ('drop_case',lambda r,t:r['cases'].pop()),
        ('false_units',lambda r,t:r['unit_roles'].update(energy_over_JvQ0_squared='J')),
        ('claim_all_time_local_peak',lambda r,t:r.update(all_time_local_pressure_peak_certified=True)),
        ('erase_initial_energy',lambda r,t:r['cases'][0]['snapshots'][0].update(total_model_energy='0')),
        ('replace_total_with_perturbation',lambda r,t:r['cases'][0]['snapshots'][4].update(total_model_energy=r['cases'][0]['snapshots'][4]['perturbation_energy'])),
        ('wrong_valve_work',lambda r,t:r['cases'][0]['snapshots'][1].update(boundary_work_out='-1')),
        ('erase_residual_energy',lambda r,t:r['cases'][0].update(residual_model_energy='0')),
        ('false_balance_zero',lambda r,t:r['cases'][0]['snapshots'][0].update(energy_work_residual='1')),
        ('false_spatial_pressure',lambda r,t:cell(t).update(p_start_right='1')),
        ('erase_initial_base_flow',lambda r,t:cell(t).update(Q_start_right='0')),
        ('drop_interface_event',lambda r,t:t['interface_step_histories']['leftgoing_c'].pop()),
        ('false_spatial_cell_energy',lambda r,t:cell(t).update(cell_model_energy='999'))]
    checks=[]
    for name,mutate in mutations:
        changed,payload=deepcopy(base),deepcopy(first); mutate(changed,payload)
        try:
            with redirect_stdout(io.StringIO()): domain.verify(changed,FREEZE,STUDY,payload_overrides={0:payload})
        except ValueError as exc:
            checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'series_energy_domain_refused','reason':str(exc)}]})
        else: raise ValueError('forged report/field payload accepted:'+name)
    result={'status':'PASS','positive_baseline_recomputed':True,'accepted_audit_sha256':AUDIT,'study_sha256':STUDY,
        'complete_report_or_field_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),
        'scope':'In-memory report/first-case payload mutations after trusted original identity checks;all on-disk scientific bytes preserved.'}
    path=OUT/'series-energy-negative.json'
    if check: assert path.read_bytes()==record.encoded(result)
    else: record.exclusive(path,result)
    print({'status':'PASS','domain_refusals':len(checks)})


def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate,verify_payloads
    protocol,report,_=accepted(); target=OUT/'series-energy-fnd.json'
    created=record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
        'audit':STAGE/'results/audit.json','analysis':OUT/'series-energy-analysis.json',
        'cases':OUT/'series-energy-cases.csv','snapshots':OUT/'series-energy-snapshots.csv'}
    units=dict(protocol['unit_roles'])
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units: found.append({'code':'series_energy_units_differ'})
        if obj['payload_schema']=='ae08/series-energy/study/1.0.0': found+=field_graph(report,protocol)
        return found
    artifacts=[]; checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-08:series-energy:1.0.0:'+name,'project_id':'AE-08',
            'artifact_type':'ConditionalTwoSectionSpatialEnergy','producer_version':'sha256:'+FREEZE,
            'payload_schema':'ae08/series-energy/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),
            'payload_sha256':record.sha(path),'units':dict(units),'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':[
                'Same8exposed source cards,80authored series closures and5uniform comparators;no new measured waveform,parameter fit or holdout. Source-method2reuses period calibration;publisher/transcription review remains pending.',
                '510snapshot labels integrate2497spatial affine cells. Six times per case include coincident labels for instantaneous closure;not independent observations. Continuous energy/work and postclosure conservation are separately derived model identities.',
                'Energy convention is E/(JvQ0^2),initial1/2;ratio to initial energy is twice this value. No dimensional pressure,flow,time or Joule scale is supplied.',
                'Total-flow model energy differs from perturbation energy by the base cross term. Boundary work uses total valve flow;no physical nonlinear valve or thermodynamic installation budget is inferred.',
                'Residual energy is positive in84cases and exactly0only for uniform gamma4. Series/uniform relations are40above,24below,16equal;8instantaneous order pairs have equal residual energy although all40parent pressure-peak pairs differ.',
                'The study transitively binds85compressed/canonical field payloads. Generic FND payload hashing alone does not verify that graph;the adapter additionally validates every path,hash,length,unit and case link.',
                'Primary and audit share written acoustic model,source cards and Fraction library;different interface-wave construction and moment/work algorithms do not constitute a formal proof checker or physical validation.',
                'No all-time local pressure maximum,dimensional surge,friction,convection,reverse-flow/cavitation,wall/thermal/phase,hardware,native tank/consumer,publication or operating authority.',
                'All earlier code,outcomes,failed versions,negative observer finding and source limitations remain unchanged. No new environment,dependency,source body or recovered-laptop merge;archived-source replay/export/fresh install remain storage-gated.']}
        found=errors(obj)
        if found: raise ValueError(found)
        artifact=OUT/('series-energy-'+name+'.artifact.json')
        if check: assert artifact.read_bytes()==record.encoded(obj)
        else: record.exclusive(artifact,obj)
        artifacts.append({'path':artifact.name,'sha256':record.sha(artifact)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload': fake['payload_sha256']='0'*64
            elif kind=='producer': fake['producer_version']='main'
            else: fake['units']['energy_over_JvQ0_squared']='J'
            found=errors(fake)
            if not found: raise ValueError('FND tamper accepted')
            checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    for kind in ['drop_case_binding','duplicate_path','canonical_hash']:
        fake=deepcopy(report)
        if kind=='drop_case_binding': fake['cases'].pop()
        elif kind=='duplicate_path': fake['cases'][1]['field_binding']['path']=fake['cases'][0]['field_binding']['path']
        else: fake['cases'][0]['field_binding']['canonical_sha256']='0'*64
        found=field_graph(fake,protocol)
        if not found: raise ValueError('field graph tamper accepted')
        checks.append({'artifact':'study','tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),
        'generic_FND_refusals':21,'transitive_graph_refusals':3,'transitively_verified_field_payloads':85,'checks':checks,
        'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check: assert target.read_bytes()==record.encoded(result)
    else: record.exclusive(target,result)
    print({'status':'PASS','FND_artifacts':len(artifacts),'tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['negative','contracts']); p.add_argument('--check',action='store_true'); a=p.parse_args()
    globals()[a.mode](a.check)
