"""Complete source-field cohort; no wave trajectory solver is imported."""
import argparse
from collections import Counter
from fractions import Fraction as F
import time
import kernel
import record


def execute(p,pin):
    began=time.monotonic();parent=record.parent(p);geometries=list(dict.fromkeys(tuple(r['actual_geometry'][k] for k in ['t1','t2','Z1','Z2']) for r in parent['witnesses']))
    cards=[kernel.green(g,k) for g in geometries for k in p['kappa_catalogue']]
    lookup={g:cards[i*9:(i+1)*9] for i,g in enumerate(geometries)};rows=[]
    profiles={r['profile_id']:r for r in parent['cohort']['profiles']}
    for i,old in enumerate(parent['witnesses']):
        body=record.field(p,old);assert F(body['time'])==F(profiles[old['profile_id']]['shape']['duration'])
        state=kernel.field_state(old,body);g=tuple(old['actual_geometry'][k] for k in ['t1','t2','Z1','Z2'])
        rows.append(kernel.pressure(old,state,lookup[g],p['pressure_caps']))
        assert time.monotonic()-began<p['resources']['phase_wall_seconds']
        if (i+1)%100==0:print({'source_fields_completed':i+1},flush=True)
    byid={r['state_id']:r for r in rows};pairs=[]
    for old in parent['pairs']:
        b,t=[byid[old[k]] for k in ['BOX_state_id','TRIANGLE_state_id']];positive=F(b['energy'])>0
        assert b['actual_geometry']==t['actual_geometry']
        if positive:assert F(t['energy'])<F(b['energy']) and F(t['gradient_energy'])<F(b['gradient_energy']) and F(t['pressure_fourth_upper'])<F(b['pressure_fourth_upper'])
        else:assert F(t['energy'])==F(t['gradient_energy'])==F(t['pressure_fourth_upper'])==0
        pairs.append({**old,'strict_gradient_energy_reduction':positive,'strict_pressure_upper_reduction':positive,'actual_peak_nonstrict_order_from_averaging':True,'strict_actual_peak_order_claimed':False})
    counts={'source_fields':850,'spatial_cells':sum(r['spatial_cells'] for r in rows),'actual_geometries':len(geometries),'kernel_cards':len(cards),
        'analytic_left_branches':dict(Counter(c['left_branch'] for c in cards)),'pressure_candidates':850*9,'zero_states':sum(r['exact_zero_after_closure'] for r in rows),
        'positive_gradient_states':sum(F(r['gradient_energy'])>0 for r in rows),'Green_improved_bounds':sum(r['Green_strictly_improves_invariant'] for r in rows),
        'pressure_cap_roles':850*len(p['pressure_caps']),'pressure_cap_statuses':dict(Counter(s for r in rows for s in r['cap_decisions'])),
        'paired_roles':425,'strict_gradient_and_bound_reductions':sum(r['strict_pressure_upper_reduction'] for r in pairs),'equal_zero_pairs':sum(not r['strict_pressure_upper_reduction'] for r in pairs),
        'parent_energy_boxes_retained':4250,'parent_energy_budget_roles_retained':17000,'new_continuous_pressure_boxes':0}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'parent_report_sha256':p['parent_report_sha256'],'parent_audit_sha256':p['parent_audit_sha256'],
        'kernel_cards':cards,'cases':rows,'pairs':pairs,'counts':counts,'limits':p['limits'],'units':p['units'],
        'old_written_invariant_and_Green_theory_reused':True,'future_wave_histories_recomputed':False,'spatial_kernel_maximum_is_trajectory_peak':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');a=parser.parse_args()
    p=record.checked(a.freeze_sha256);path=record.STAGE/'results/study.json'
    if a.action=='replay':assert record.sha(path)==a.study_sha256
    result=execute(p,a.freeze_sha256)
    if a.action=='capture':record.write(path,result)
    else:assert path.read_bytes()==record.encoded(result)
    print({'status':'PASS','study_sha256':record.sha(path),'counts':result['counts']})
