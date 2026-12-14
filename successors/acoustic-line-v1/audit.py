"""Delayed characteristics, sliding energy and exact Courant-one transport."""
import argparse
from decimal import Context,Decimal as D,localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import time
import common

CONTEXT=Context(prec=80)

def need(ok,message):
    if not ok:raise AssertionError(message)

def value(pair,x):return pair[0]*x+pair[1]

def flow_pair(u,gamma):
    if gamma and u<gamma:return -1/gamma,Q(1)
    return Q(0),Q(0)

def flow(u,gamma):
    if u<0:return Q(1)
    m,c=flow_pair(u,gamma);return m*u+c

def cuts(gamma,horizon):
    out={Q(0),horizon};t=Q(0)
    while t<=horizon:
        out.add(t)
        if t+gamma<=horizon:out.add(t+gamma)
        t+=2
    return sorted(out)

def coeff(table,u):
    if u<0:return Q(0),Q(-1)
    for row in table:
        if row['lo']<=u<row['hi']:return row['b']
    raise AssertionError('uncovered characteristic time')

def recurrence(gamma,horizon):
    table=[];points=cuts(gamma,horizon)
    for lo,hi in zip(points,points[1:]):
        mid=(lo+hi)/2;m,c=coeff(table,mid-2);f,g=flow_pair(mid,gamma)
        table.append({'lo':lo,'hi':hi,'b':(-m-2*f,-c+2*m-2*g)})
    return table

def backward(table,u,gamma):
    if u==table[-1]['hi']:return -value(coeff(table,u-2),u-2)-2*flow(u,gamma)
    return value(coeff(table,u),u)

def integrate_product(a,b,lo,hi):
    a0,a1=a;b0,b1=b
    primitive=lambda x:a0*b0*x**3/3+(a0*b1+a1*b0)*x*x/2+a1*b1*x
    return primitive(hi)-primitive(lo)

def sliding_energy(table,u):
    lo,hi=u-2,u;points=sorted({lo,hi}|{r[k] for r in table for k in ('lo','hi') if lo<r[k]<hi})
    total=Q(0)
    for a,b in zip(points,points[1:]):
        polynomial=coeff(table,(a+b)/2);total+=integrate_product(polynomial,polynomial,a,b)/2
    return total

def work(table,u,gamma):
    total=Q(0)
    for row in table:
        lo,hi=row['lo'],min(u,row['hi'])
        if hi<=lo:continue
        mid=(lo+hi)/2;b=row['b'];m,c=coeff(table,mid-2);prior=(m,c-2*m)
        pressure=((b[0]-prior[0])/2,(b[1]-prior[1])/2)
        total+=2*integrate_product(pressure,flow_pair(mid,gamma),lo,hi)
    return total

def spatial(table,u,gamma):
    points={Q(0),Q(1)}
    for r in table:
        for edge in (r['lo'],r['hi']):
            for x in (edge-u+1,u-1-edge):
                if 0<x<1:points.add(x)
    points=sorted(points);rows=[]
    for lo,hi in zip(points,points[1:]):
        mid=(lo+hi)/2;a,b=coeff(table,u-1+mid);c,d=coeff(table,u-1-mid)
        left=(a,a*(u-1)+b);right=(c,-c*(u-1)-d)
        rows.append({'lo':lo,'hi':hi,'pressure':[(left[i]+right[i])/2 for i in range(2)],
                     'flow':[(right[i]-left[i])/2 for i in range(2)]})
    return rows

def mesh(table,gamma,n):
    horizon=gamma+4;need((horizon*n).denominator==1,'aligned characteristic horizon')
    forward=[Q(1)]*(n+1);back=[Q(-1)]*(n+1);back[-1]=1-2*flow(Q(0),gamma);pairs=0
    for tick in range(int(horizon*n)+1):
        at=Q(tick,n)
        if tick:
            next_forward=[None]+forward[:-1];next_back=back[1:]+[None]
            next_forward[0]=-next_back[0];next_back[-1]=next_forward[-1]-2*flow(at,gamma)
            forward,back=next_forward,next_back
        for i,(f,b) in enumerate(zip(forward,back,strict=True)):
            x=Q(i,n);expected_f=-backward(table,at-1-x,gamma);expected_b=backward(table,at-1+x,gamma)
            need(f==expected_f and b==expected_b,'characteristic mesh node differs');pairs+=1
    return {'mesh_cells':n,'node_pairs_checked':pairs,'field_scalar_equalities':2*pairs}

def inspect_case(row,gamma,meshes):
    gamma=Q(gamma);horizon=gamma+4;table=recurrence(gamma,horizon)
    need(row['gamma']==gamma and row['horizon']==horizon,'case identity/horizon')
    cells=row['boundary_cells'];need(len(cells)==len(table),'complete time partition')
    flux=0;extrema=[];began=time.monotonic()
    for claim,ref in zip(cells,table,strict=True):
        lo,hi=ref['lo'],ref['hi'];mid=(lo+hi)/2;b=ref['b'];m,c=coeff(table,mid-2);prev=(m,c-2*m);f=flow_pair(mid,gamma)
        pressure=tuple((b[i]-prev[i])/2 for i in range(2))
        need((claim['lo'],claim['hi'],tuple(claim['backward']),tuple(claim['valve_flow']),tuple(claim['valve_pressure']))==(lo,hi,b,f,pressure),'boundary affine certificate')
        need(tuple(b[i]+prev[i]+2*f[i] for i in range(2))==(0,0),'delayed boundary identity')
        # Coefficients of b^2-prev^2+4*pi*f must vanish on the whole cell.
        square=lambda p:(p[0]**2,2*p[0]*p[1],p[1]**2)
        bc,pc=square(b),square(prev)
        product=(pressure[0]*f[0],pressure[0]*f[1]+pressure[1]*f[0],pressure[1]*f[1])
        need(tuple(x-y+4*z for x,y,z in zip(bc,pc,product,strict=True))==(0,0,0),'whole-cell energy flux identity');flux+=1
        extrema.extend(value(pressure,t) for t in (lo,hi))
    need(row['backward_right_at_horizon']==backward(table,horizon,gamma),'terminal right-continuous characteristic')
    need(row['closed_period']==4 and row['closed_sign_flip_time']==2,'registered closed recurrence')
    expected_times={Q(0),gamma,horizon}
    for r in table:expected_times.update(r['lo']+(r['hi']-r['lo'])*Q(i,4) for i in range(5))
    need([s['time'] for s in row['snapshots']]==sorted(expected_times),'all registered spatial snapshots')
    field_cells=decimal_checks=0
    for snapshot in row['snapshots']:
        t=snapshot['time'];expected=spatial(table,t,gamma)
        need(snapshot['spatial_cells']==expected,'complete spatial affine fields');field_cells+=len(expected)
        energy=sliding_energy(table,t);w=work(table,t,gamma)
        need(snapshot['energy_fraction']==energy and snapshot['boundary_work_fraction']==w and energy+w==1,'independent distributed energy/work')
        for x,key in ((Q(0),'reservoir'),(Q(1),'valve')):
            a=backward(table,t-1+x,gamma);b=-backward(table,t-1-x,gamma)
            need(snapshot[key]==[(a+b)/2,(b-a)/2],'boundary field convention')
        need(snapshot['reservoir'][0]==0 and snapshot['valve'][1]==flow(t,gamma),'pressure/flow boundaries')
        with localcontext(CONTEXT):
            decimal=lambda q:D(q.numerator)/D(q.denominator)
            need(abs(decimal(energy)+decimal(w)-1)<=D('1e-70'),'Decimal80 ledger parity');decimal_checks+=1
    residual=sliding_energy(table,gamma)
    need(row['residual_energy_fraction']==residual,'retained line energy')
    need(all(s['energy_fraction']==residual for s in row['snapshots'] if s['time']>=gamma),'closed-line energy constancy')
    peak=max(map(abs,extrema+[backward(table,horizon,gamma)]))
    need(row['peak_abs_valve_pressure']==peak==(Q(1) if gamma==0 else min(Q(1),2/gamma)),'continuous all-time valve peak')
    # b(t+2)=-b(t) on the registered first closed half-period, plus the
    # zero-flow recurrence, extends the reflected pattern for all later time.
    period_checks=0
    for r in table:
        lo,hi=max(gamma,r['lo']),min(gamma+2,r['hi'])
        if lo<hi:
            for t in ((2*lo+hi)/3,(lo+2*hi)/3):
                need(backward(table,t+2,gamma)==-backward(table,t,gamma),'closed sign reversal');period_checks+=1
    mesh_checks=[]
    for n in meshes:
        if time.monotonic()-began>120:raise TimeoutError('audit case120s budget')
        mesh_checks.append(mesh(table,gamma,n))
    return {'gamma':gamma,'boundary_flux_cells':flux,'spatial_snapshots':len(row['snapshots']),'spatial_affine_cells':field_cells,
            'Decimal80_balances':decimal_checks,'closed_sign_reversal_points':period_checks,'mesh_checks':mesh_checks,
            'peak_abs_valve_pressure':peak,'residual_energy_fraction':residual}

def inspect(settings,report):
    need(report['status']=='PASS' and report['version']==common.VERSION and report['freeze_sha256']==common.sha(common.HERE/'freeze.json'),'study binding')
    need(len(report['rows'])==len(settings['closure_ratios_exact'])==9,'all nine cases')
    rows=[];began=time.monotonic()
    for row,gamma in zip(report['rows'],settings['closure_ratios_exact'],strict=True):
        if time.monotonic()-began>120:raise TimeoutError('audit phase120s budget')
        rows.append(inspect_case(row,Q(gamma),settings['mesh_cells']))
    by={r['gamma']:r for r in rows};expected=[]
    for transit in settings['shared_inertance_witness']['transit_over_reference_exact']:
        transit=Q(transit);r=by[1/transit]
        expected.append({'transit_over_reference':transit,'gamma_at_same_closing_time':1/transit,
                         'instantaneous_peak_pressure_relative':1/transit,
                         'linear_closure_peak_pressure_relative':r['peak_abs_valve_pressure']/transit,
                         'linear_closure_residual_energy_fraction':r['residual_energy_fraction']})
    need(report['same_inertance_witnesses']==expected,'same-inertance dimensional witnesses')
    counts={'dimensionless_cases':9,'same_inertance_witnesses':3,'boundary_time_cells':sum(r['boundary_flux_cells'] for r in rows),
            'spatial_snapshots':sum(r['spatial_snapshots'] for r in rows),'spatial_affine_cells':sum(r['spatial_affine_cells'] for r in rows)}
    need(report['counts']==counts,'complete capture counts')
    return {'cases':rows,'same_inertance_witnesses':expected,'counts':{**counts,
            'characteristic_meshes':sum(len(r['mesh_checks']) for r in rows),
            'mesh_field_scalar_equalities':sum(c['field_scalar_equalities'] for r in rows for c in r['mesh_checks']),
            'Decimal80_balances':sum(r['Decimal80_balances'] for r in rows)},
            'all_time_peak_scope':'Complete affine cells through gamma+4 and the ideal closed-boundary recurrence;no physical forcing extension',
            'new_measurements':0,'physical_validation':False,'old_inertial_tails_recomputed':False,'operating_authority':'none'}

def independent_process():
    forbidden={common.HERE/'line.py',common.HERE/'study.py'}
    for module in list(sys.modules.values()):
        name=getattr(module,'__file__',None)
        if name and Path(name).resolve() in forbidden:raise AssertionError('primary module imported by audit')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('audit','audit-replay'))
    parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256');args=parser.parse_args()
    settings=common.checked(args.freeze_sha256);independent_process();target=common.HERE/'results/audit.json'
    try:
        need(common.sha(common.HERE/'results/study.json')==args.study_sha256,'external study mismatch')
        result=inspect(settings,common.load(common.HERE/'results/study.json'))
        result.update({'version':common.VERSION,'status':'PASS','freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256,
                       'primary_modules_imported':False,'shared_written_linear_PDE_and_boundaries':True})
        independent_process()
        if args.mode=='audit':common.write(target,result)
        else:
            need(common.sha(target)==args.audit_sha256,'external audit mismatch');need(target.read_bytes()==common.encoded(result),'exact audit replay differs')
        print({'mode':args.mode,'status':'PASS','sha256':common.sha(target),'counts':result['counts']})
    except Exception as exc:
        p=common.HERE/'results'/('first-failure-'+args.mode+'.json')
        if not p.exists():common.write(p,{'status':'FAIL','type':type(exc).__name__,'reason':str(exc),'freeze_sha256':args.freeze_sha256})
        raise

if __name__=='__main__':main()
