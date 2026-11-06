"""FND-01 artifact/dataset/experiment/results with explicit simulation limits."""

import argparse
import hashlib
from common import ROOT, read, write, sha, encoded, check_freeze

LIMITS=['Authored water-surrogate and reduced-order numerical screening only; no independent physical validation.',
        'Assumed constant properties, damping, forcing and regulated plenum; no cryogenic, phase-change, launch or microgravity applicability.',
        'Readiness is a modeled consumer constraint assessment, never ignition, flight clearance or hardware authority.',
        'Sensitivity ranges and observer covariance do not establish statistical coverage or operational reliability.']


def build():
    freeze=check_freeze('main-v2'); protocol=read('experiments/main-v2-protocol.json'); cases=read('data/main-v2-cases.json.gz');analysis=read('reports/main-v2/analysis.json')
    docs={}
    def ref(name,path,scope='payload'):
        digest=hashlib.sha256(encoded(docs[path])).hexdigest() if path in docs else sha(path)
        return {'artifact_id':'ae08-'+name,'locator':path,'sha256':digest,'hash_scope':scope}
    paths={'cases':'data/main-v2-cases.json.gz','ledger':'results/main-v2/ledger.json.gz','analysis':'reports/main-v2/analysis.json',
           'figure':'reports/main-v2/tradeoff.svg','fluid':'fluid_cards/water-proxy-v1.json','geometry':'geometry_cards/rectangular-v1.json',
           'transient':'examples/transient.json','applicability':'model_cards/applicability-v1.json'}
    for name,path in paths.items():
        docs[f'results/contracts-v2/{name}.artifact.json']={'schema_version':'0.1.0','artifact_id':'ae08-'+name,'project_id':'AE-08',
            'artifact_type':'liquid-system-'+name,'producer_version':'0.1.1','payload_path':path,'payload_sha256':sha(path),
            'payload_schema':'urn:ae08:'+name+':v1','evidence_class':'synthetic_fixture',
            'units':{'time':'s','mass':'kg','flow':'kg/s','pressure':'Pa_abs','temperature':'K','length':'m','energy':'J'},
            'provenance':{'source_refs':['docs/sources/AE-08-propellant-management.md','docs/references/method.md'],
                          'created_at':freeze['frozen_at'],'producer_revision':freeze['code_revision'],'parent_artifact_ids':[]},'limitations':LIMITS}
    dataset={'schema_version':'0.1.0','dataset_id':'ae08-transients-v1','project_id':'AE-08','payload':ref('cases',paths['cases']),
        'source_url':'urn:ae08:authored:transients:v1','source_version':'1','accessed_on':'2026-11-06','evidence_class':'synthetic_fixture',
        'rights':{'status':'permission_confirmed','basis':'Author-created mathematical fixtures for authorized private research',
                  'allowed_uses':['private research','offline reproduction'],'redistribution':'requires_review'},'sensitivity':'synthetic_only',
        'row_count':len(cases),'splits':[{'name':'evaluation','record_ids':[c['case_id'] for c in cases]}],
        'split_policy':{'grouping_key':'complete transient family and geometry','time_policy':'observation timestamp and arrival at or before assessment',
                        'deduplication_policy':'unique IDs and frozen full-case hashes; pilot family and geometry excluded',
                        'holdout_access_policy':'no calibration or fitting; main protocol and inputs frozen before execution'},
        'parent_dataset_ids':[],'limitations':LIMITS}
    docs['results/contracts-v2/dataset.json']=dataset
    armids=[m+'-'+p for m,p in protocol['arms']]
    experiment={'schema_version':'0.1.0','experiment_id':'ae08-main-v2','project_id':'AE-08','study_stage':'fixture',
        'protocol_id':protocol['protocol_id'],'protocol_sha256':sha('experiments/main-v2-protocol.json'),'code_revision':freeze['code_revision'],
        'dependency_lock_sha256':sha('environment.json'),'input_artifacts':[ref('cases',paths['cases'])],
        'input_manifests':[ref('dataset','results/contracts-v2/dataset.json','manifest')],
        'arms':[{'arm_id':arm,'kind':'classical','configuration_ref':'experiments/main-v2-protocol.json','configuration_sha256':sha('experiments/main-v2-protocol.json'),
                 'budget':{'max_model_calls':0,'max_tool_calls':0,'max_input_tokens':0,'max_output_tokens':0,'max_wall_time_ms':120000,
                           'max_spend':{'amount':0,'currency':'EUR'}}} for arm in armids],
        'scenario_ids':[c['case_id'] for c in cases],'seed_policy':'deterministic joint uncertainty vertices and analytic noise sequence',
        'repetitions_per_scenario':1,'independent_unit':'complete transient family; factorial variants are correlated sensitivity cases',
        'split_policy':protocol['split_policy'],'metrics':[{'metric_id':'delivered-fraction','definition':'one minus unmet mass / all scheduled demand mass, including unexecuted failed intervals',
        'unit':'1','direction':'maximize','denominator':'all scheduled requested mass','aggregation':'ratio of summed mass; paired sensitivity analysis linked'}],
        'primary_metric_id':'delivered-fraction','failure_policy':protocol['failure_policy'],'analysis_plan':protocol['analysis'],
        'stopping_rule':protocol['stopping'],'limitations':LIMITS}
    docs['results/contracts-v2/experiment.json']=experiment
    for (model,policy),arm in zip(protocol['arms'],armids):
        s=analysis['arms'][model+'/'+policy];n=len(cases);failed=s['failed']
        docs[f'results/contracts-v2/{arm}.result.json']={'schema_version':'0.1.0','result_id':'ae08-'+arm,'project_id':'AE-08','experiment_id':'ae08-main-v2',
            'arm_id':arm,'metric_id':'delivered-fraction','evidence_class':'synthetic_fixture','scheduled_count':n,'attempted_count':n,
            'unattempted_count':0,'unattempted_reasons':[],'valid_count':n-failed,'failed_count':failed,'independent_unit_count':3,
            'estimate':{'status':'reported','value':s['delivered_fraction'],'unit':'1','method':'ratio of all scheduled mass; failures retain unmet demand'},
            'failures':[{'type':'simulation_failure','count':failed}] if failed else [],'analysis_artifact':ref('analysis',paths['analysis']),'limitations':LIMITS}
    docs['results/contracts-v2/bundle.json']={'dataset':dataset,'experiment':experiment,'result':docs['results/contracts-v2/reference-observer.result.json'],
        'bindings':{'protocol':{'locator':'experiments/main-v2-protocol.json','sha256':sha('experiments/main-v2-protocol.json')},
                    'dependency_lock':{'locator':'environment.json','sha256':sha('environment.json')}}}
    return docs


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    for path,obj in build().items():write(path,obj,a.check)
    print('FND-01 envelopes reproduced')
