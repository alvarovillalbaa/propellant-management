"""Independent exp/flux kernel extrema, polynomial interpolation and quadrature."""
import argparse
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from functools import lru_cache
import time
import record


def require(ok,why):
    if not ok:raise ValueError(why)


def dyadic(lo,hi,bits=256):
    s=1<<bits;return F((lo*s).__floor__(),s),F((hi*s).__ceil__(),s)


def plus(a,b):return a[0]+b[0],a[1]+b[1]
def minus(a,b):return a[0]-b[1],a[1]-b[0]
def times(a,b):
    v=[x*y for x in a for y in b];return min(v),max(v)
def factor(a,c):return times(a,(c,c))
def quotient(a,b):
    require(b[0]>0,'positive audit denominator');return times(a,(1/b[1],1/b[0]))


@lru_cache(None)
def exponential(x):
    x=F(x);require(0<=x<=16,'audit exp domain');y=x;power=0
    while y>F(1,8):y/=2;power+=1
    term=total=F(1)
    for n in range(1,101):term*=y/n;total+=term
    lo,hi=dyadic(total,total+term*y/101/(1-y/102))
    for _ in range(power):lo,hi=dyadic(lo*lo,hi*hi)
    return lo,hi


@lru_cache(None)
def hyper(x):
    exp=exponential(x);inverse=(1/exp[1],1/exp[0])
    return factor(plus(exp,inverse),F(1,2)),factor(minus(exp,inverse),F(1,2))


def square_root(x):
    x=F(x);require(x>=0,'audit root domain');s=1<<256
    with localcontext() as c:
        c.prec=120;n=int((Decimal(x.numerator)/Decimal(x.denominator)).sqrt()*s)
    while n*n*x.denominator>x.numerator*s*s:n-=1
    while (n+1)**2*x.denominator<=x.numerator*s*s:n+=1
    require(n*n*x.denominator<=x.numerator*s*s<(n+1)**2*x.denominator,'audit exact root square certificate')
    return F(n,s),F(n if n*n*x.denominator==x.numerator*s*s else n+1,s)


def kernel_interval(g,kappa):
    a,b,z1,z2=map(F,g);require(min(a,b,z1,z2)>0 and a*z1+b*z2==1,'audit kernel geometry')
    k=F(kappa)/(a+b);r=z1/z2;c1,s1=hyper(k*a);c2,s2=hyper(k*b)
    h0=plus(times(c1,c2),factor(times(s1,s2),r))
    h1=plus(times(s1,c2),factor(times(c1,s2),r))
    D=minus(times(c1,c2),factor(times(s1,s2),r));W=factor(h0,1/(k*z1))
    if D[0]>=0:branch='INTERFACE_MAXIMUM';left=times(s1,c2)
    else:
        require(D[1]<0,'audit critical branch separation');branch='INTERIOR_MAXIMUM'
        rad=minus(times(h1,h1),times(h0,h0));require(rad[0]>0,'audit reservoir-flux radical')
        root=(square_root(rad[0])[0],square_root(rad[1])[1])
        left=quotient(times(h0,h0),factor(plus(h1,root),2))
    valve=plus(times(s1,c2),factor(times(c1,s2),1/r))
    result=quotient((max(left[0],valve[0]),max(left[1],valve[1])),W)
    return branch,dyadic(*result,128)


def field_values(old,body):
    require(body['actual_geometry']==old['actual_geometry'] and all(body[k]==old[k] for k in ['state_id','profile_id','point_id']),'field identities')
    g=old['actual_geometry'];a,b,z1,z2=[F(g[k]) for k in ['t1','t2','Z1','Z2']]
    require(min(a,b,z1,z2)>0 and a*z1+b*z2==1 and F(g['total_transit'])==a+b,'field actual geometry')
    require(len(body['sections'])==2,'two complete sections')
    E=H=F(0);peak=F(-1);witness=None;previous=None;cells=0
    for sec,section in enumerate(body['sections'],1):
        z,length=[z1,z2][sec-1],[a,b][sec-1];edge=F(0)
        require(section['section']==sec and F(section['length'])==length and F(section['Z'])==z,'section geometry')
        for cell in section['cells']:
            lo,hi=map(F,[cell['start'],cell['end']]);w=hi-lo
            require(lo==edge and w>0,'complete cell partition');polys=[list(map(F,cell[k])) for k in ['p','Q']]
            require(all(len(p)==3 for p in polys),'bounded polynomial degrees')
            def evaluate(p,u):
                x=lo+w*u;return p[0]+x*(p[1]+x*p[2])
            triples=[[evaluate(p,u) for u in [F(0),F(1,2),F(1)]] for p in polys]
            start=tuple(v[0] for v in triples);end=tuple(v[-1] for v in triples)
            require(start[0]==0 if previous is None else start==previous,'H1 trace continuity/reservoir')
            B=[4*v[1]-3*v[0]-v[2] for v in triples];C=[2*(v[0]+v[2]-2*v[1]) for v in triples]
            def quadratic(i,u):return triples[i][0]+B[i]*u+C[i]*u*u
            def derivative(i,u):return (B[i]+2*C[i]*u)/w
            density=lambda u:quadratic(0,u)**2/z+z*quadratic(1,u)**2
            gradient=lambda u:derivative(0,u)**2/z+z*derivative(1,u)**2
            E+=w/F(180)*sum(weight*density(u) for weight,u in zip([7,32,12,32,7],[F(0),F(1,4),F(1,2),F(3,4),F(1)],strict=True))
            H+=w/F(12)*(gradient(F(0))+4*gradient(F(1,2))+gradient(F(1)))
            points=[F(0),F(1)]
            if C[0]:
                u=-B[0]/(2*C[0])
                if 0<u<1:points.append(u)
            u=max(points,key=lambda u:abs(quadratic(0,u)));m=abs(quadratic(0,u))
            if m>peak:peak=m;witness={'section':sec,'local_coordinate':str(lo+w*u),'closure_time':body['time']}
            previous=end;edge=hi;cells+=1
        require(edge==length,'full section coverage')
    require(previous[1]==0 and E==F(body['energy']) and 2*E==F(body['energy_fraction'])==F(old['residual_energy_fraction']),'boundary/energy source consistency')
    require(F(body['actual_inertance'])==1 and (E==0)==(H==0),'inertance and stationary-state guard')
    return {'energy':str(E),'gradient_energy':str(H),'closure_pressure_max':str(peak),'closure_witness':witness,'spatial_cells':cells}


def verify(d,pin,study_pin):
    began=time.monotonic();p=record.checked(pin);parent=record.parent(p)
    require(d['status']=='PASS' and d['version']==record.VERSION and d['freeze_sha256']==pin,'report header')
    require(d['limits']==p['limits'] and d['units']==p['units'],'scope/units')
    require(d['parent_report_sha256']==p['parent_report_sha256'] and d['parent_audit_sha256']==p['parent_audit_sha256'],'parent pins')
    require(d['old_written_invariant_and_Green_theory_reused'] and not d['future_wave_histories_recomputed'] and not d['spatial_kernel_maximum_is_trajectory_peak'],'proof limits')
    require(len(d['cases'])==850 and len(d['pairs'])==425,'complete pressure denominator')
    geometries=list(dict.fromkeys(tuple(r['actual_geometry'][k] for k in ['t1','t2','Z1','Z2']) for r in parent['witnesses']))
    require(len(d['kernel_cards'])==len(geometries)*9,'complete kernel catalogue');lookup={};branches=[]
    for g in geometries:
        lookup[g]=[]
        for kappa in p['kappa_catalogue']:
            card=d['kernel_cards'][len(branches)];branch,box=kernel_interval(g,kappa)
            require(card['geometry']==list(g) and card['kappa']==kappa and F(card['k'])==F(kappa)/sum(map(F,g[:2])),'kernel identity')
            lo,hi=map(F,card['G_sup_bounds']);require(0<lo<=box[0]<=box[1]<=hi and hi-lo<F(p['arithmetic']['maximum_kernel_width']),'independent analytic maximum enclosure')
            require(card['left_branch']==branch and card['spatial_maximum_is_analytic'] and not card['spatial_point_grid_is_upper_proof'],'whole spatial maximum semantics')
            lookup[g].append(card);branches.append(branch)
    profiles={r['profile_id']:r for r in parent['cohort']['profiles']};rows=[]
    for old,row in zip(parent['witnesses'],d['cases'],strict=True):
        body=record.field(p,old);require(F(body['time'])==F(profiles[old['profile_id']]['shape']['duration']),'closure time identity')
        state=field_values(old,body);g=tuple(old['actual_geometry'][k] for k in ['t1','t2','Z1','Z2']);E,H=map(F,[state['energy'],state['gradient_energy']]);z=max(map(F,g[2:]))
        invariant=min(4*H*H,16*z*z*E*H);values=[4*(E+H/F(c['k'])**2)**2*F(c['G_sup_bounds'][1])**2 for c in lookup[g]]
        best=min([invariant]+values);selected='INVARIANT' if invariant<=min(values) else lookup[g][values.index(min(values))]['kappa']
        lower=F(state['closure_pressure_max']);require(lower**4<=best,'closure witness contradicts upper')
        expected={**{k:old[k] for k in ['state_id','profile_id','point_id','actual_geometry','residual_energy_fraction','field_binding']},**state,
            'invariant_pressure_fourth_upper':str(invariant),'Green_pressure_fourth_candidates':list(map(str,values)),'pressure_fourth_upper':str(best),'selected_bound':selected,
            'pressure_upper_root_bounds':row['pressure_upper_root_bounds'],'Green_strictly_improves_invariant':best<invariant,'exact_zero_after_closure':E==0,
            'pressure_caps':p['pressure_caps'],'cap_decisions':['CERTIFIED_ALL_TIME_AFTER_CLOSURE' if best<=F(c)**4 else 'REFUTED_AT_CLOSURE' if lower>F(c) else 'UNRESOLVED' for c in p['pressure_caps']],
            'parent_mismatch_pressure_bound':old['mismatch_pressure_bound'],'all_time_after_closure':True,'continuous_geometry_box_certificate':False}
        require(row==expected,'whole case arithmetic/source/decision')
        lo,hi=map(F,row['pressure_upper_root_bounds']);require(0<=lo<=hi and lo**4<=best<=hi**4 and hi-lo<=F(1,1<<64),'fourth-root presentation')
        rows.append(row);require(time.monotonic()-began<p['resources']['phase_wall_seconds'],'audit phase cap')
    byid={r['state_id']:r for r in rows};pairs=[]
    for old,row in zip(parent['pairs'],d['pairs'],strict=True):
        b,t=[byid[old[k]] for k in ['BOX_state_id','TRIANGLE_state_id']];positive=F(b['energy'])>0
        require(b['actual_geometry']==t['actual_geometry'],'paired actual geometry')
        if positive:require(F(t['energy'])<F(b['energy']) and F(t['gradient_energy'])<F(b['gradient_energy']) and F(t['pressure_fourth_upper'])<F(b['pressure_fourth_upper']),'strict smoothing invariants/upper')
        else:require(F(t['energy'])==F(t['gradient_energy'])==F(t['pressure_fourth_upper'])==0,'equal zero pair')
        expected={**old,'strict_gradient_energy_reduction':positive,'strict_pressure_upper_reduction':positive,'actual_peak_nonstrict_order_from_averaging':True,'strict_actual_peak_order_claimed':False}
        require(row==expected,'pair relation');pairs.append(row)
    counts={'source_fields':850,'spatial_cells':sum(r['spatial_cells'] for r in rows),'actual_geometries':len(geometries),'kernel_cards':len(branches),
        'analytic_left_branches':dict(Counter(branches)),'pressure_candidates':850*9,'zero_states':sum(r['exact_zero_after_closure'] for r in rows),
        'positive_gradient_states':sum(F(r['gradient_energy'])>0 for r in rows),'Green_improved_bounds':sum(r['Green_strictly_improves_invariant'] for r in rows),
        'pressure_cap_roles':850*len(p['pressure_caps']),'pressure_cap_statuses':dict(Counter(s for r in rows for s in r['cap_decisions'])),
        'paired_roles':425,'strict_gradient_and_bound_reductions':sum(r['strict_pressure_upper_reduction'] for r in pairs),'equal_zero_pairs':sum(not r['strict_pressure_upper_reduction'] for r in pairs),
        'parent_energy_boxes_retained':4250,'parent_energy_budget_roles_retained':17000,'new_continuous_pressure_boxes':0}
    require(d['counts']==counts,'complete summary')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_pin,'counts':counts,'primary_kernel_or_study_imported':False,
        'independent_exp_flux_maximum_cards':len(branches),'independent_Boole_Simpson_cells':counts['spatial_cells'],'complete_source_fields_reopened':850,
        'written_invariant_Green_and_extremum_theory_shared':True,'physical_validation':False,'limits':p['limits']}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256');a=parser.parse_args()
    source=record.STAGE/'results/study.json';path=record.STAGE/'results/audit.json';require(record.sha(source)==a.study_sha256,'external study pin')
    result=verify(record.load(source),a.freeze_sha256,a.study_sha256)
    if a.action=='capture':record.write(path,result)
    else:require(record.sha(path)==a.audit_sha256 and path.read_bytes()==record.encoded(result),'exact audit replay')
    print({'status':'PASS','audit_sha256':record.sha(path),'counts':result['counts']})
