"""Exact reflection series, full spatial fields and a boundary-work ledger."""
from fractions import Fraction as Q

def removed(u,gamma):
    u,gamma=Q(u),Q(gamma)
    if gamma<0:raise ValueError('nonnegative closing time required')
    if u<0:return Q(0)
    if gamma==0:return Q(1)
    return min(Q(1),u/gamma)

def backward(u,gamma):
    u=Q(u)
    if u<0:return Q(-1)
    return Q(-1)+2*sum(((-1)**k*removed(u-2*k,gamma) for k in range(int(u//2)+1)),Q(0))

def fields(u,x,gamma):
    u,x=Q(u),Q(x)
    if u<0 or not 0<=x<=1:raise ValueError('nonnegative time and unit line required')
    left=backward(u-1+x,gamma);right=-backward(u-1-x,gamma)
    return (left+right)/2,(right-left)/2

def knots(gamma,horizon):
    gamma,horizon=Q(gamma),Q(horizon)
    points={Q(0),horizon}
    for k in range(int(horizon//2)+1):
        for t in (Q(2*k),Q(2*k)+gamma):
            if 0<=t<=horizon:points.add(t)
    return sorted(points)

def affine(function,lo,hi):
    a,b=(2*lo+hi)/3,(lo+2*hi)/3;fa,fb=function(a),function(b)
    m=(fb-fa)/(b-a);return m,fa-m*a

def product_integral(a,b,lo,hi):
    m,c=a;n,d=b
    return m*n*(hi**3-lo**3)/3+(m*d+n*c)*(hi**2-lo**2)/2+c*d*(hi-lo)

def boundary_cells(gamma,horizon):
    points=knots(gamma,horizon);rows=[]
    for lo,hi in zip(points,points[1:]):
        b=affine(lambda t:backward(t,gamma),lo,hi)
        q=affine(lambda t:1-removed(t,gamma),lo,hi)
        p=(b[0]+q[0],b[1]+q[1])
        rows.append({'lo':lo,'hi':hi,'backward':b,'valve_pressure':p,'valve_flow':q})
    return rows

def work(cells,u):
    return 2*sum((product_integral(c['valve_pressure'],c['valve_flow'],c['lo'],min(c['hi'],u))
                  for c in cells if c['lo']<u),Q(0))

def spatial(u,gamma):
    u,gamma=Q(u),Q(gamma);points={Q(0),Q(1)}
    for t in knots(gamma,max(Q(0),u)):
        for x in (t-u+1,u-1-t):
            if 0<x<1:points.add(x)
    points=sorted(points);rows=[];energy=Q(0)
    for lo,hi in zip(points,points[1:]):
        p=affine(lambda x:fields(u,x,gamma)[0],lo,hi)
        q=affine(lambda x:fields(u,x,gamma)[1],lo,hi)
        energy+=product_integral(p,p,lo,hi)+product_integral(q,q,lo,hi)
        rows.append({'lo':lo,'hi':hi,'pressure':p,'flow':q})
    return rows,energy

def solve(gamma):
    gamma=Q(gamma)
    if gamma<0 or gamma>16:raise ValueError('registered nonnegative bounded gamma')
    horizon=gamma+4;cells=boundary_cells(gamma,horizon)
    times={Q(0),gamma,horizon}
    for c in cells:
        times.update(c['lo']+(c['hi']-c['lo'])*Q(i,4) for i in range(5))
    snapshots=[]
    for t in sorted(times):
        spatial_cells,energy=spatial(t,gamma);boundary_work=work(cells,t)
        if energy+boundary_work!=1:raise AssertionError('exact distributed energy balance')
        snapshots.append({'time':t,'spatial_cells':spatial_cells,'energy_fraction':energy,
                          'boundary_work_fraction':boundary_work,'reservoir':fields(t,0,gamma),'valve':fields(t,1,gamma)})
    extrema=[m*t+b for c in cells for m,b in [c['valve_pressure']] for t in (c['lo'],c['hi'])]
    peak=max(map(abs,extrema+[fields(horizon,1,gamma)[0]]))
    expected=Q(1) if gamma==0 else min(Q(1),2/gamma)
    if peak!=expected:raise AssertionError('continuous boundary peak differs')
    _,residual=spatial(gamma,gamma)
    if any(s['time']>=gamma and s['energy_fraction']!=residual for s in snapshots):raise AssertionError('closed-line energy not constant')
    return {'gamma':gamma,'horizon':horizon,'boundary_cells':cells,'backward_right_at_horizon':backward(horizon,gamma),
            'snapshots':snapshots,'peak_abs_valve_pressure':peak,'residual_energy_fraction':residual,
            'closed_period':Q(4),'closed_sign_flip_time':Q(2)}
