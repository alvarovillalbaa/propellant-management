"""Fixed Green-scale catalogue on the full retained85case cohort."""
import argparse
from collections import Counter
import time
import kernel
import record


def run(p,pin):
    began=time.monotonic();parent=record.load(record.OWNER/p['parent_report'])
    geometries=list(dict.fromkeys(kernel.geometry(r) for r in parent['cases']))
    if len(geometries)!=p['geometries']:raise ValueError('geometry denominator')
    cards=[];by_geometry={}
    for g in geometries:
        group=[kernel.green_card(g,k,p['primary']['cells_per_section']) for k in p['k_catalogue']]
        cards+=group;by_geometry[g]=group
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('primary wall cap')
    rows=[]
    for old in parent['cases']:
        record.field(old['field_binding'])
        rows.append(kernel.case_result(old,by_geometry[kernel.geometry(old)],p['pressure_caps']))
    contrasts=kernel.comparisons(rows,parent)
    counts={'cases':len(rows),'finite_ramps':sum(r['gradient_energy'] is not None for r in rows),'steps':sum(r['gradient_energy'] is None for r in rows),
        'geometries':len(geometries),'kernel_cards':len(cards),'continuous_kernel_cover_cells':sum(c['continuous_cover_cells'] for c in cards),
        'candidate_bounds':sum(len(r['candidates']) for r in rows),'strictly_improved_pressure_upper_bounds':sum(r['strict_improvement_over_old_bound'] for r in rows),
        'cap_decisions':sum(len(r['caps']) for r in rows),'cap_statuses':dict(Counter(c['status'] for r in rows for c in r['caps'])),
        'new_Green_cap_certificates':sum(c['new_Green_certificate'] for r in rows for c in r['caps']),
        'new_Green_order_certificates':sum(c['new_Green_order_certificate'] for c in contrasts),
        'order_relations':dict(Counter(c['relation'] for c in contrasts if c['kind']=='SOURCE_VS_REVERSED')),
        'uniform_relations':dict(Counter(c['relation'] for c in contrasts if c['kind']=='SERIES_VS_UNIFORM')),'field_bodies_reopened_in_place':len(rows)}
    if (counts['cases'],counts['finite_ramps'],counts['steps'],counts['kernel_cards'],counts['candidate_bounds'])!=(85,68,17,153,612):raise ValueError('complete matrix denominator')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'parent_report_sha256':record.sha(record.OWNER/p['parent_report']),
            'unit_roles':p['unit_roles'],'kernel_cards':cards,'cases':rows,'comparisons':contrasts,'counts':counts,'limits':p['limits']}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');args=parser.parse_args()
    p=record.checked(args.freeze_sha256);path=record.STAGE/'results/study.json';result=run(p,args.freeze_sha256)
    if args.action=='capture':record.write(path,result)
    elif record.sha(path)!=args.study_sha256 or path.read_bytes()!=record.encoded(result):raise ValueError('strict primary replay mismatch')
    print({'status':'PASS','study_sha256':record.sha(path),'counts':result['counts']})
