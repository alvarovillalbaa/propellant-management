"""Independent junction queue, endpoint spatial moments and Simpson work identity."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import heapq
import json
import sys
import record

def need(value,label):
    if not value: raise ValueError(label)


def histories(t1,t2,z1,z2,horizon):
    heap=[]; incoming={}; cs={}; ds={}; checks=0
    def add(t,port,value):
        if t>horizon or not value: return
        if t not in incoming: incoming[t]=[Q(0),Q(0)]; heapq.heappush(heap,t)
        incoming[t][port]+=value
    add(t2,1,z2)
    while heap:
        t=heapq.heappop(heap); a,b=incoming.pop(t)
        pressure=2*(a/z1+b/z2)/(1/z1+1/z2); c,d=pressure-a,pressure-b
        need(a+c==b+d and (a-c)/z1==(d-b)/z2,'junction continuity differs')
        need(a*a/z1+b*b/z2==c*c/z1+d*d/z2,'junction energy flux differs'); checks+=1
        cs[t]=c; ds[t]=d
        add(t+2*t1,0,-c); add(t+2*t2,1,d)
    return [(t,v) for t,v in sorted(cs.items()) if v],[(t,v) for t,v in sorted(ds.items()) if v],checks


def response(terms,t,gamma):
    if not gamma: return sum((v for s,v in terms if s<=t),Q(0))
    return sum((v*(max(Q(0),t-s)-max(Q(0),t-s-gamma))/gamma for s,v in terms),Q(0))
def stop(t,gamma):
    if not gamma: return Q(int(t>=0))
    return max(Q(0),min(Q(1),t/gamma))
def state(section,r,time,t1,t2,z1,z2,gamma,c,d):
    if section==1:
        a=response(c,time-t1+r,gamma); b=response(c,time-t1-r,gamma)
        return a-b,1-(a+b)/z1
    a=response(d,time-r,gamma); b=response(d,time-2*t2+r,gamma)+z2*stop(time-t2+r,gamma)
    return a+b,1+(a-b)/z2


def spatial(t1,t2,z1,z2,gamma,c,d,time):
    sections=[]; kinetic=elastic=perturb=cross=Q(0); pde_checks=0
    for section,length,z in [(1,t1,z1),(2,t2,z2)]:
        arrangements=[(c,time-t1,1),(c,time-t1,-1)] if section==1 else [(d,time,-1),(d,time-2*t2,1),([(Q(0),z2)],time-t2,1)]
        points={Q(0),length}
        for terms,offset,direction in arrangements:
            for t,v in terms:
                for boundary in [t,t+gamma]:
                    x=direction*(boundary-offset)
                    if 0<x<length: points.add(x)
        cells=[]; points=sorted(points)
        for lo,hi in zip(points,points[1:]):
            width=hi-lo; r1=(2*lo+hi)/3; r2=(lo+2*hi)/3
            p1,q1=state(section,r1,time,t1,t2,z1,z2,gamma,c,d); p2,q2=state(section,r2,time,t1,t2,z1,z2,gamma,c,d)
            pa,pb=2*p1-p2,2*p2-p1; qa,qb=2*q1-q2,2*q2-q1
            middle=(lo+hi)/2; distances=[middle,length-middle,Q(1)]
            for terms,offset,direction in arrangements:
                argument=offset+direction*middle
                for t,v in terms:
                    for boundary in [t,t+gamma]:
                        need(argument!=boundary,'spatial partition misses characteristic corner')
                        distances.append(abs(argument-boundary))
            delta=min(distances)/3
            plus=state(section,middle,time+delta,t1,t2,z1,z2,gamma,c,d)
            minus=state(section,middle,time-delta,t1,t2,z1,z2,gamma,c,d)
            pt,qt=[(a-b)/(2*delta) for a,b in zip(plus,minus,strict=True)]
            pr,qr=(pb-pa)/width,(qb-qa)/width
            need(pt+z*qr==0 and z*qt+pr==0,'independent local PDE differs'); pde_checks+=2
            square=lambda a,b: width*(a*a+a*b+b*b)/3
            ek=z*square(qa,qb)/2; ep=square(pa,pb)/(2*z)
            kinetic+=ek; elastic+=ep; perturb+=ep+z*square(qa-1,qb-1)/2; cross+=z*width*((qa+qb)/2-1)
            cells.append({'start':str(lo),'end':str(hi),'p_start_right':str(pa),'p_end_left':str(pb),
                'Q_start_right':str(qa),'Q_end_left':str(qb),'p_t':str(pt),'Q_t':str(qt),'cell_model_energy':str(ek+ep)})
        sections.append({'section':section,'travel_length':str(length),'Z':str(z),'cells':cells})
    total=kinetic+elastic
    need(total==Q(1,2)+perturb+cross,'independent decomposition differs')
    return sections,{'kinetic_energy':str(kinetic),'elastic_energy':str(elastic),'perturbation_energy':str(perturb),
        'base_cross_term':str(cross),'total_model_energy':str(total),'energy_over_initial':str(2*total)},pde_checks


def valve(d,t2,z2,gamma,t): return 2*response(d,t-t2,gamma)+z2*stop(t,gamma)
def work(d,t2,z2,gamma,time):
    end=min(time,gamma)
    if not end: return Q(0)
    knots={Q(0),end}
    for t,v in [(Q(0),z2)]+[(s+t2,2*v) for s,v in d]:
        for x in [t,t+gamma]:
            if 0<x<end: knots.add(x)
    result=Q(0); knots=sorted(knots)
    f=lambda t: valve(d,t2,z2,gamma,t)*(1-stop(t,gamma))
    for a,b in zip(knots,knots[1:]): result+=(b-a)*(f(a)+4*f((a+b)/2)+f(b))/6
    return result


def verify(report,pin,study_sha,payload_overrides=None):
    p=record.checked(pin); parent=record.parent(p)
    need(report['version']==record.VERSION and report['status']=='PASS' and report['freeze_sha256']==pin,'header differs')
    need(report['parent_report_sha256']==record.sha(record.OWNER/p['parent_report']),'parent identity differs')
    need(report['unit_roles']==p['unit_roles'] and report['limits']==p['limits'],'units/limits differ')
    need(report['new_measurements']==0 and report['operating_authority']=='none','empirical/authority claim differs')
    for k in ['physical_validation','all_time_local_pressure_peak_certified','native_or_consumer_admission']: need(report[k] is False,'unsupported claim:'+k)
    need(report['full_spatial_model_energy_integrated'] is True and report['all_time_postclosure_model_energy_constant'] is True,'model energy claim differs')
    sources=parent['cases']+parent['uniform']; need([r['id'] for r in report['cases']]==[r['id'] for r in sources],'complete cohort differs')
    events=checks=snapshots=0; expected_rows=[]
    for index,(source,row) in enumerate(zip(sources,report['cases'],strict=True)):
        t1,t2,z1,z2,gamma,horizon=map(Q,[source[k] for k in ['t1','t2','Z1','Z2','gamma','horizon']])
        need(t1+t2==1 and z1*t1+z2*t2==1,'source normalization differs')
        c,d,n=histories(t1,t2,z1,z2,horizon); events+=n
        impulses={Q(0):z2}
        for t,v in d:
            if t+t2<=horizon: impulses[t+t2]=impulses.get(t+t2,Q(0))+2*v
        need([[str(t),str(v)] for t,v in sorted(impulses.items()) if v]==source['pressure_impulses'],'old valve impulses differ')
        # Boundary cell endpoint values follow the same impulse identities, with
        # strict left limits for step forcing. Check every retained parent cell.
        for cell in source['cells']:
            a,b=Q(cell['start']),Q(cell['end'])
            if gamma:
                va,vb=valve(d,t2,z2,gamma,a),valve(d,t2,z2,gamma,b)
            else:
                va=sum((v for t,v in impulses.items() if t<=a),Q(0)); vb=sum((v for t,v in impulses.items() if t<b),Q(0))
            need([str(va),str(vb),str((vb-va)/(b-a))]==[cell['start_right'],cell['end_left'],cell['slope']],'old boundary cell differs')
        binding=row['field_binding']; need(binding['case_index']==index and binding['path']==f'results/fields/{index:03d}.json.gz','field identity/order differs')
        supplied=record.read_field(binding)
        if payload_overrides and index in payload_overrides: supplied=payload_overrides[index]
        expected_payload={'case_id':source['id'],'unit_roles':p['unit_roles'],
            'interface_step_histories':{'leftgoing_c':[[str(t),str(v)] for t,v in c],'rightgoing_d':[[str(t),str(v)] for t,v in d]},'snapshots':[]}
        summaries=[]; times=[Q(0),gamma/2,gamma,gamma+1,gamma+2,gamma+4]
        for label,time in zip(p['snapshot_labels'],times,strict=True):
            sections,energies,n=spatial(t1,t2,z1,z2,gamma,c,d,time); checks+=n; snapshots+=1
            w=work(d,t2,z2,gamma,time); e=Q(energies['total_model_energy']); initial=label=='INITIAL_BEFORE_COMMAND'
            need(e+w==Q(1,2) and 0<=e<=Q(1,2),'global model energy/work differs')
            pv=Q(0) if initial else valve(d,t2,z2,gamma,time); q=Q(1) if initial else 1-stop(time,gamma)
            summaries.append({'label':label,'time':str(time),'command_side':'LEFT' if initial else 'RIGHT',**energies,
                'boundary_pressure':str(pv),'boundary_total_flow':str(q),'boundary_work_out':str(w),
                'energy_work_residual':'0','spatial_cells':sum(len(s['cells']) for s in sections)})
            expected_payload['snapshots'].append({'label':label,'time':str(time),'sections':sections})
        need(supplied==expected_payload,'complete spatial field/history payload differs')
        residual=Q(summaries[2]['total_model_energy']); need(all(Q(s['total_model_energy'])==residual for s in summaries[2:]),'postclosure conservation differs')
        expected={k:source[k] for k in ['id','t1','t2','Z1','Z2','gamma','horizon']}
        for k in ['parent_card','orientation','source_parameter_method','comparison_class']:
            if k in source: expected[k]=source[k]
        expected.update(snapshots=summaries,residual_model_energy=str(residual),residual_over_initial=str(2*residual),
            residual_status='EXACT_ZERO' if residual==0 else 'STRICTLY_POSITIVE',parent_absolute_pressure_peak=source['absolute_peak'],
            parent_boundary_cells_verified=len(source['cells']),field_binding=binding)
        need(row==expected,'complete energy/units/source row differs'); expected_rows.append(expected)
        print(json.dumps({'audited_field_case':index,'snapshots':snapshots}),flush=True)
    uniform={r['gamma']:r for r in expected_rows if r['id'].startswith('uniform:')}; series=[r for r in expected_rows if not r['id'].startswith('uniform:')]
    comparisons=[]; pairs=[]
    for r in series:
        gap=Q(r['residual_model_energy'])-Q(uniform[r['gamma']]['residual_model_energy'])
        comparisons.append({'case_id':r['id'],'uniform_id':uniform[r['gamma']]['id'],
            'series_minus_uniform_residual_energy':str(gap),'relation':'ABOVE_UNIFORM' if gap>0 else 'BELOW_UNIFORM' if gap<0 else 'EQUAL_UNIFORM'})
        if r['orientation']=='SOURCE_ORDER':
            other=next(v for v in series if v['parent_card']==r['parent_card'] and v['gamma']==r['gamma'] and v['orientation']=='REVERSED_AUTHORED')
            difference=Q(r['residual_model_energy'])-Q(other['residual_model_energy'])
            pairs.append({'parent_card':r['parent_card'],'gamma':r['gamma'],'source_order_id':r['id'],'reversed_id':other['id'],
                'source_minus_reversed_residual_energy':str(difference),'energy_equal':difference==0})
    need(report['comparisons']==comparisons and report['order_pairs']==pairs,'energy comparisons differ')
    counts={'series_cases':80,'uniform_comparators':5,'field_payloads':85,'snapshots':snapshots,'spatial_cells':checks//2,
        'parent_boundary_cells_verified':sum(r['parent_boundary_cells_verified'] for r in expected_rows),
        'residual_statuses':dict(Counter(r['residual_status'] for r in expected_rows)),
        'series_uniform_energy_relations':dict(Counter(r['relation'] for r in comparisons)),
        'order_pairs':40,'order_equal_residual_energies':sum(r['energy_equal'] for r in pairs),
        'total_canonical_field_bytes':sum(r['field_binding']['canonical_bytes'] for r in expected_rows),
        'total_gzip_field_bytes':sum(r['field_binding']['gzip_bytes'] for r in expected_rows)}
    need(report['counts']==counts,'complete counts differ')
    need(counts['total_canonical_field_bytes']<=p['maximum_total_canonical_field_bytes'] and counts['total_gzip_field_bytes']<=p['maximum_total_gzip_field_bytes'],'field budget exceeded')
    need(set((record.HERE/'results/fields').glob('*.json.gz'))=={record.HERE/r['field_binding']['path'] for r in expected_rows},'field file closure differs')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,
        'field_payloads':85,'snapshots':snapshots,'local_PDE_equalities':checks,'junction_events':events,'junction_exact_identities':3*events,
        'energy_work_and_decomposition_checks':2*snapshots,'parent_boundary_cells_verified':counts['parent_boundary_cells_verified'],
        'primary_model_imported':'fields' in sys.modules or 'study' in sys.modules,'shared_written_model_and_source_cards':True,
        'formal_proof_checker':False,'physical_validation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['capture','replay']); p.add_argument('--freeze-sha256',required=True); p.add_argument('--study-sha256',required=True); p.add_argument('--audit-sha256'); a=p.parse_args()
    need(record.sha(record.HERE/'results/study.json')==a.study_sha256,'external study differs')
    if a.mode=='capture': record.exclusive(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    result=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256,a.study_sha256); path=record.HERE/'results/audit.json'
    if a.mode=='capture': record.exclusive(path,result)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(result): raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'counts':result},sort_keys=True))
