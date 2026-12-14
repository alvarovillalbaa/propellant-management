"""Complete energy/work/comparison tables from the pinned accepted field study."""
import argparse
import csv
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1]; STAGE=OWNER/'successors/series-energy-v1'; OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE)); import record
FREEZE='60e18bc1f9bb99e059d7809e8eab46530fa6d4fa250f3327a828d77bdcc00f22'
STUDY='164d98e3f390dcca78ca294cb24ea95a4dc73a3f79e7cce99a5c1ba42046dd53'
AUDIT='23f548d196f579a1dddcf34268376a4e7a3755fd2e804e670f1a2a3640399e97'


def field_graph(report,protocol):
    rows=report['cases']; parent=record.parent(protocol); sources=parent['cases']+parent['uniform']; errors=[]
    if [r['id'] for r in rows]!=[r['id'] for r in sources]: errors.append({'code':'series_energy_case_linkset_differs'})
    paths=[]
    for index,row in enumerate(rows):
        b=row['field_binding']; paths.append(b['path'])
        if b['case_index']!=index or b['path']!=f'results/fields/{index:03d}.json.gz': errors.append({'code':'series_energy_payload_order_differs'})
        try:
            payload=record.read_field(b)
            if payload['case_id']!=row['id'] or payload['unit_roles']!=protocol['unit_roles'] or len(payload['snapshots'])!=6:
                raise ValueError('field identity/units/snapshot roles differ')
        except ValueError as exc: errors.append({'code':'series_energy_payload_refused','reason':str(exc)})
    if len(set(paths))!=len(rows) or set((STAGE/'results/fields').glob('*.json.gz'))!={STAGE/p for p in paths}:
        errors.append({'code':'series_energy_field_file_closure_differs'})
    return errors


def accepted():
    protocol=record.checked(FREEZE)
    if record.sha(STAGE/'results/study.json')!=STUDY or record.sha(STAGE/'results/audit.json')!=AUDIT: raise ValueError('external accepted result pins differ')
    report=record.load(STAGE/'results/study.json'); audit=record.load(STAGE/'results/audit.json')
    if audit['status']!='PASS' or audit['study_sha256']!=STUDY or audit['freeze_sha256']!=FREEZE: raise ValueError('accepted audit differs')
    errors=field_graph(report,protocol)
    if errors: raise ValueError(errors)
    return protocol,report,audit


def analyze():
    protocol,report,audit=accepted()
    case_columns=['id','parent_card','orientation','source_parameter_method','comparison_class','t1','t2','Z1','Z2','gamma',
        'residual_model_energy','residual_over_initial','residual_status','parent_absolute_pressure_peak']
    tables={'series-energy-cases.csv':[{k:r.get(k,'') for k in case_columns} for r in report['cases']],
        'series-energy-snapshots.csv':[{'case_id':r['id'],**s} for r in report['cases'] for s in r['snapshots']],
        'series-energy-comparisons.csv':report['comparisons'],'series-energy-order-pairs.csv':report['order_pairs'],
        'series-energy-fields.csv':[{'case_id':r['id'],**r['field_binding']} for r in report['cases']]}
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline=''); writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); payloads[name]=stream.getvalue().encode()
    worked=[{'gamma':r['gamma'],'residual_over_initial':r['residual_over_initial'],'residual_model_energy':r['residual_model_energy']}
        for r in report['cases'] if r['id'].startswith('uniform:')]
    example=next(s for r in report['cases'] if r['id']=='uniform:0' for s in r['snapshots'] if s['label']=='CLOSURE_PLUS_TWO_TRANSITS')
    assert (example['total_model_energy'],example['base_cross_term'],example['perturbation_energy'])==('1/2','-2','2')
    result={'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':report['counts'],'audit_counts':audit,
        'worked_uniform_residuals':worked,'worked_uniform_step_at_two_transits':example,
        'series_four_transit_ramps_with_positive_residual':sum(r['gamma']=='4' and r['residual_status']=='STRICTLY_POSITIVE' for r in report['cases'] if not r['id'].startswith('uniform:')),
        'CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(sum(len(r) for r in v) for v in tables.values()),
        'new_measurements':0,'physical_validation':False,'parent_pressure_peaks_changed':False,'limits':protocol['limits']}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--check',action='store_true'); a=p.parse_args()
    result,tables,payloads=analyze(); outputs={OUT/n:v for n,v in payloads.items()}|{OUT/'series-energy-analysis.json':record.encoded(result)}
    for path,raw in outputs.items():
        if a.check: assert path.read_bytes()==raw,path
        else:
            with path.open('xb') as stream: stream.write(raw)
    for name,wanted in tables.items():
        actual=list(csv.DictReader(io.StringIO((OUT/name).read_text(),newline='')))
        assert actual==[{k:str(v) for k,v in row.items()} for row in wanted]
    print({'status':'PASS','counts':result['counts'],'CSV_rows':result['CSV_rows'],'CSV_cells':result['CSV_cells'],
        'worked_uniform_residuals':result['worked_uniform_residuals']})
