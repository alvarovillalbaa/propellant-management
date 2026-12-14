"""Positive hyperbolic intervals and continuous two-section Green covers."""
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt


def rounded(lo,hi,bits):
    scale=1<<bits
    return F((lo*scale).__floor__(),scale),F((hi*scale).__ceil__(),scale)


def add(a,b):return a[0]+b[0],a[1]+b[1]
def mul(a,b):return a[0]*b[0],a[1]*b[1]
def scale(a,v):return a[0]*v,a[1]*v
def divide(a,b):
    if b[0]<=0:raise ValueError('positive denominator')
    return a[0]/b[1],a[1]/b[0]


@lru_cache(None)
def hyperbolic(x):
    x=F(x)
    if not 0<=x<=16:raise ValueError('registered hyperbolic domain')
    cterm=(F(1),F(1));sterm=(x,x);cs=cterm;ss=sterm
    for n in range(1,65):
        cr=x*x/(2*n*(2*n-1));sr=x*x/(2*n*(2*n+1))
        cterm=rounded(cterm[0]*cr,cterm[1]*cr,128)
        sterm=rounded(sterm[0]*sr,sterm[1]*sr,128)
        cs=add(cs,cterm);ss=add(ss,sterm)
    cr=x*x/(130*129);sr=x*x/(130*131)
    ctail=cterm[1]*cr/(1-x*x/(132*131))
    stail=sterm[1]*sr/(1-x*x/(132*133))
    return rounded(cs[0],cs[1]+ctail,128),rounded(ss[0],ss[1]+stail,128)


def geometry(row):return tuple(row[k] for k in ['t1','t2','Z1','Z2'])


def fundamentals(g,k,section,x):
    t1,t2,z1,z2=map(F,g);k=F(k);x=F(x)
    c1,s1=hyperbolic(k*t1);c2,s2=hyperbolic(k*t2)
    if section==1:
        cx,sx=hyperbolic(k*x);cw,sw=hyperbolic(k*(t1-x))
        left=sx;right=add(mul(c2,cw),scale(mul(s2,sw),z1/z2))
    else:
        cx,sx=hyperbolic(k*x);cw,sw=hyperbolic(k*(t2-x))
        left=add(mul(s1,cx),scale(mul(c1,sx),z2/z1));right=cw
    h0=add(mul(c1,c2),scale(mul(s1,s2),z1/z2))
    return left,right,scale(h0,1/(k*z1))


def green_card(g,k,cells=128):
    t1,t2,z1,z2=map(F,g)
    if min(t1,t2,z1,z2)<=0 or t1+t2!=1 or z1*t1+z2*t2!=1:raise ValueError('normalized two-section geometry')
    lower=upper=F(0);witness=None
    for section,length in [(1,t1),(2,t2)]:
        previous=None
        for i in range(cells+1):
            x=length*i/cells;left,right,w=fundamentals(g,k,section,x)
            point=divide(mul(left,right),w)
            if point[0]>lower:lower=point[0];witness={'section':section,'local_coordinate':str(x)}
            if previous is not None:
                upper=max(upper,divide(mul(left,previous[1]),w)[1])
            previous=(left,right)
    box=rounded(lower,upper,80)
    return {'geometry':list(g),'k':str(k),'s':str(1/F(k)**2),'G_sup_bounds':[str(v) for v in box],
            'lower_witness':witness,'continuous_cover_cells':2*cells,'point_grid_is_upper_bound':False}


def sqrt_box(value,bits=64):
    value=F(value);s=1<<bits
    n=isqrt(value.numerator*s*s//value.denominator)
    return [str(F(n,s)),str(F(n if n*n*value.denominator==value.numerator*s*s else n+1,s))]


def case_result(old,cards,caps):
    out={k:old[k] for k in ['id','gamma','parent_card','orientation','t1','t2','Z1','Z2','regularity','residual_model_energy','gradient_energy','sampled_spatial_essential_sup_lower','field_binding']}
    out['candidates']=[];out['selected_k']=None;out['Green_pressure_squared_upper']=None;out['Green_pressure_upper_root_bracket']=None
    out['strict_improvement_over_old_bound']=False
    if old['gradient_energy'] is not None:
        energy,gradient=map(F,[old['residual_model_energy'],old['gradient_energy']])
        for card in cards:
            value=2*(energy+F(card['s'])*gradient)*F(card['G_sup_bounds'][1])
            out['candidates'].append({'k':card['k'],'pressure_squared_upper':str(value)})
        selected=min(out['candidates'],key=lambda r:F(r['pressure_squared_upper']))
        best=F(selected['pressure_squared_upper'])
        out.update(selected_k=selected['k'],Green_pressure_squared_upper=str(best),Green_pressure_upper_root_bracket=sqrt_box(best),
                   strict_improvement_over_old_bound=best<F(old['upper_bound_root_bracket'][0])**2)
        if F(old['sampled_spatial_essential_sup_lower'])**2>best:raise ValueError('Green theorem contradicted by old lower')
    out['caps']=[]
    for oldcap,cap in zip(old['caps'],caps,strict=True):
        if oldcap['cap']!=cap:raise ValueError('old cap identity')
        status=oldcap['status']
        if status=='INCONCLUSIVE_BOUNDS' and F(out['Green_pressure_squared_upper'])<=F(cap)**2:status='ALL_TIME_BOUND_WITHIN_CAP'
        out['caps'].append({'cap':cap,'status':status,'old_status':oldcap['status'],'new_Green_certificate':status!=oldcap['status'],
                            'finite_snapshot_witness':oldcap['witness']})
    return out


def comparisons(cases,parent):
    by_id={r['id']:r for r in cases};olds={r['id']:r for r in parent['cases']};result=[]
    for c in parent['comparisons']:
        left,right=by_id[c['left']],by_id[c['right']];status=c['relation']
        if status=='ORDER_UNRESOLVED':
            if F(left['sampled_spatial_essential_sup_lower'])**2>F(right['Green_pressure_squared_upper']):status='LEFT_STRICTLY_ABOVE_RIGHT'
            elif F(right['sampled_spatial_essential_sup_lower'])**2>F(left['Green_pressure_squared_upper']):status='RIGHT_STRICTLY_ABOVE_LEFT'
        result.append({**c,'old_relation':c['relation'],'relation':status,'new_Green_order_certificate':status!=c['relation']})
    return result
