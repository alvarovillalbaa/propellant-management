"""Whole inherited cohort, spatial field capture and exact immutable replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import record
import fields


def summary(rows):
    uniform={r['gamma']:r for r in rows if r['id'].startswith('uniform:')}; series=[r for r in rows if not r['id'].startswith('uniform:')]
    comparisons=[]
    for r in series:
        x,y=Q(r['residual_model_energy']),Q(uniform[r['gamma']]['residual_model_energy'])
        comparisons.append({'case_id':r['id'],'uniform_id':uniform[r['gamma']]['id'],
            'series_minus_uniform_residual_energy':str(x-y),
            'relation':'ABOVE_UNIFORM' if x>y else 'BELOW_UNIFORM' if x<y else 'EQUAL_UNIFORM'})
    pairs=[]
    for r in series:
        if r['orientation']!='SOURCE_ORDER': continue
        other=next(x for x in series if x['parent_card']==r['parent_card'] and x['gamma']==r['gamma'] and x['orientation']=='REVERSED_AUTHORED')
        gap=Q(r['residual_model_energy'])-Q(other['residual_model_energy'])
        pairs.append({'parent_card':r['parent_card'],'gamma':r['gamma'],'source_order_id':r['id'],'reversed_id':other['id'],
            'source_minus_reversed_residual_energy':str(gap),'energy_equal':gap==0})
    counts={'series_cases':len(series),'uniform_comparators':len(uniform),'field_payloads':len(rows),
        'snapshots':sum(len(r['snapshots']) for r in rows),'spatial_cells':sum(s['spatial_cells'] for r in rows for s in r['snapshots']),
        'parent_boundary_cells_verified':sum(r['parent_boundary_cells_verified'] for r in rows),
        'residual_statuses':dict(Counter(r['residual_status'] for r in rows)),
        'series_uniform_energy_relations':dict(Counter(r['relation'] for r in comparisons)),
        'order_pairs':len(pairs),'order_equal_residual_energies':sum(r['energy_equal'] for r in pairs),
        'total_canonical_field_bytes':sum(r['field_binding']['canonical_bytes'] for r in rows),
        'total_gzip_field_bytes':sum(r['field_binding']['gzip_bytes'] for r in rows)}
    return counts,comparisons,pairs


def execute(pin,protocol,mode):
    parent=record.parent(protocol); rows=[]
    for index,source in enumerate(parent['cases']+parent['uniform']):
        row,payload=fields.case(source,protocol); row['field_binding']=record.field_payload(index,payload,mode); rows.append(row)
        print(json.dumps({'field_case':index,'id':row['id'],'cells':sum(x['spatial_cells'] for x in row['snapshots']),
            'residual_model_energy':row['residual_model_energy']}),flush=True)
    counts,comparisons,pairs=summary(rows)
    if counts['total_canonical_field_bytes']>protocol['maximum_total_canonical_field_bytes'] or counts['total_gzip_field_bytes']>protocol['maximum_total_gzip_field_bytes']:
        raise ValueError('total field evidence cap exceeded')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'parent_report_sha256':record.sha(record.OWNER/protocol['parent_report']),
        'unit_roles':protocol['unit_roles'],'limits':protocol['limits'],'cases':rows,'counts':counts,'comparisons':comparisons,'order_pairs':pairs,
        'new_measurements':0,'physical_validation':False,'full_spatial_model_energy_integrated':True,
        'all_time_postclosure_model_energy_constant':True,'all_time_local_pressure_peak_certified':False,
        'native_or_consumer_admission':False,'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['capture','replay']); p.add_argument('--freeze-sha256',required=True); p.add_argument('--study-sha256'); a=p.parse_args()
    protocol=record.checked(a.freeze_sha256)
    if a.mode=='capture': record.exclusive(record.HERE/'results/first-study-attempt.json',{'freeze_sha256':a.freeze_sha256,'preserve_on_failure':True})
    result=execute(a.freeze_sha256,protocol,a.mode); path=record.HERE/'results/study.json'
    if a.mode=='capture': record.exclusive(path,result)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(result): raise ValueError('exact study replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'counts':result['counts']},sort_keys=True))
