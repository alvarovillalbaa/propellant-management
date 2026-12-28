"""Exact polynomial invariants and closed-form spatial Green maximum intervals."""
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt


def rnd(lo,hi,bits=192):
    s=1<<bits;return F((lo*s).__floor__(),s),F((hi*s).__ceil__(),s)


def add(a,b):return a[0]+b[0],a[1]+b[1]
def sub(a,b):return a[0]-b[1],a[1]-b[0]
def mul(a,b):
    v=[x*y for x in a for y in b];return min(v),max(v)
def scale(a,c):return mul(a,(c,c))
def div(a,b):
    assert b[0]>0
    return mul(a,(1/b[1],1/b[0]))


def root(x,power=2,bits=192):
    x=F(x);assert x>=0 and power in [2,4];s=1<<bits
    q=x.numerator*s**power//x.denominator;n=isqrt(q)
    if power==4:n=isqrt(n)
    assert n**power*x.denominator<=x.numerator*s**power<(n+1)**power*x.denominator
    return F(n,s),F(n if n**power*x.denominator==x.numerator*s**power else n+1,s)


@lru_cache(None)
def cs(x):
    x=F(x);assert 0<=x<=16
    ct=(F(1),F(1));st=(x,x);c=ct;s=st
    for n in range(1,97):
        ct=rnd(ct[0]*x*x/(2*n*(2*n-1)),ct[1]*x*x/(2*n*(2*n-1)))
        st=rnd(st[0]*x*x/(2*n*(2*n+1)),st[1]*x*x/(2*n*(2*n+1)))
        c=add(c,ct);s=add(s,st)
    ctail=ct[1]*x*x/(194*193)/(1-x*x/(196*195));stail=st[1]*x*x/(194*195)/(1-x*x/(196*197))
    return rnd(c[0],c[1]+ctail),rnd(s[0],s[1]+stail)


def green(g,kappa):
    a,b,z1,z2=map(F,g);assert min(a,b,z1,z2)>0 and a*z1+b*z2==1
    k=F(kappa)/(a+b);r=z1/z2;c1,s1=cs(k*a);c2,s2=cs(k*b)
    A=scale(s2,r);B=c2;derivative=sub(mul(B,c1),mul(A,s1))
    W=scale(add(mul(c1,c2),mul(A,s1)),1/(k*z1))
    valve=add(mul(s1,c2),scale(mul(c1,s2),1/r))
    if derivative[0]>=0:
        branch='INTERFACE_MAXIMUM';left=mul(s1,c2)
    else:
        assert derivative[1]<0,'kernel critical branch unresolved'
        branch='INTERIOR_MAXIMUM';radicand=sub(mul(A,A),mul(B,B));assert radicand[0]>0
        radical=(root(radicand[0])[0],root(radicand[1])[1])
        left=scale(sub(add(mul(B,s1),mul(A,c1)),radical),F(1,2))
    lo,hi=div((max(left[0],valve[0]),max(left[1],valve[1])),W)
    lo,hi=rnd(lo,hi,96);assert 0<lo<=hi and hi-lo<F(1,10**24)
    return {'geometry':list(map(str,g)),'kappa':str(kappa),'k':str(k),'left_branch':branch,'G_sup_bounds':[str(lo),str(hi)],
        'spatial_maximum_is_analytic':True,'spatial_point_grid_is_upper_proof':False}


def value(p,x):return sum(c*x**i for i,c in enumerate(p))
def derivative(p):return [i*c for i,c in enumerate(p)][1:]


def square_integral(p,a,b):
    return sum(c*d*(b**(i+j+1)-a**(i+j+1))/F(i+j+1) for i,c in enumerate(p) for j,d in enumerate(p))


def maximum(p,a,b):
    points=[a,b]
    if len(p)==3 and p[2]:
        t=-p[1]/(2*p[2])
        if a<t<b:points.append(t)
    x=max(points,key=lambda x:abs(value(p,x)))
    return abs(value(p,x)),x


def field_state(row,body):
    g=row['actual_geometry'];a,b,z1,z2=[F(g[k]) for k in ['t1','t2','Z1','Z2']]
    assert min(a,b,z1,z2)>0 and a*z1+b*z2==1 and F(g['total_transit'])==a+b
    assert body['actual_geometry']==g and all(body[k]==row[k] for k in ['state_id','profile_id','point_id'])
    assert len(body['sections'])==2
    E=H=F(0);peak=F(-1);witness=None;last=None;cells=0
    for section,length,z in zip(body['sections'],[a,b],[z1,z2],strict=True):
        assert F(section['length'])==length and F(section['Z'])==z
        edge=F(0)
        for cell in section['cells']:
            lo,hi=map(F,[cell['start'],cell['end']]);p,q=[list(map(F,cell[k])) for k in ['p','Q']]
            assert len(p)==len(q)==3 and lo==edge and hi>lo
            begin=(value(p,lo),value(q,lo))
            assert begin[0]==0 if last is None else begin==last
            E+=(square_integral(p,lo,hi)/z+z*square_integral(q,lo,hi))/2
            H+=(square_integral(derivative(p),lo,hi)/z+z*square_integral(derivative(q),lo,hi))/2
            m,x=maximum(p,lo,hi)
            if m>peak:peak=m;witness={'section':section['section'],'local_coordinate':str(x),'closure_time':body['time']}
            last=(value(p,hi),value(q,hi));edge=hi;cells+=1
        assert edge==length
    assert last[1]==0 and E==F(body['energy']) and 2*E==F(row['residual_energy_fraction'])==F(body['energy_fraction'])
    assert F(body['actual_inertance'])==1 and (E==0)==(H==0)
    return {'energy':str(E),'gradient_energy':str(H),'closure_pressure_max':str(peak),'closure_witness':witness,'spatial_cells':cells}


def pressure(row,state,cards,caps):
    g=row['actual_geometry'];zmax=max(F(g['Z1']),F(g['Z2']));E,H=map(F,[state['energy'],state['gradient_energy']])
    invariant=min((2*H)**2,16*zmax*zmax*E*H)
    candidates=[(2*(E+H/F(c['k'])**2)*F(c['G_sup_bounds'][1]))**2 for c in cards]
    best=min([invariant]+candidates);kind='INVARIANT' if invariant<=min(candidates) else cards[candidates.index(min(candidates))]['kappa']
    lo=F(state['closure_pressure_max']);assert lo**4<=best
    decisions=['CERTIFIED_ALL_TIME_AFTER_CLOSURE' if best<=F(cap)**4 else 'REFUTED_AT_CLOSURE' if lo>F(cap) else 'UNRESOLVED' for cap in caps]
    return {**{k:row[k] for k in ['state_id','profile_id','point_id','actual_geometry','residual_energy_fraction','field_binding']},**state,
        'invariant_pressure_fourth_upper':str(invariant),'Green_pressure_fourth_candidates':list(map(str,candidates)),
        'pressure_fourth_upper':str(best),'selected_bound':kind,'pressure_upper_root_bounds':list(map(str,root(best,4,64))),
        'Green_strictly_improves_invariant':best<invariant,'exact_zero_after_closure':E==0,'pressure_caps':list(caps),'cap_decisions':decisions,
        'parent_mismatch_pressure_bound':row['mismatch_pressure_bound'],'all_time_after_closure':True,'continuous_geometry_box_certificate':False}
