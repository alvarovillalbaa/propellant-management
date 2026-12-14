"""Two-delay interface waves and exact spatial affine-cell energy integrals."""
from fractions import Fraction as Q


def histories(t1,t2,z1,z2,horizon):
    if min(t1,t2,z1,z2,horizon)<=0: raise ValueError('positive acoustic card required')
    r=(z1-z2)/(z1+z2); h={}; c={}; d={}
    def add(target,when,v):
        if when<=horizon: target[when]=target.get(when,Q(0))+v
    for n in range(int((horizon-t2)//(2*t1))+1):
        for m in range(int((horizon-t2-2*n*t1)//(2*t2))+1):
            x=r*h.get((n-1,m),0)+r*h.get((n,m-1),0)-h.get((n-1,m-1),0)+int(n==m==0)
            h[n,m]=x; when=t2+2*n*t1+2*m*t2
            add(c,when,(1+r)*z2*x); add(d,when,r*z2*x); add(d,when+2*t1,-z2*x)
    return ([(t,v) for t,v in sorted(c.items()) if v],[(t,v) for t,v in sorted(d.items()) if v])


def closure(t,gamma,left=False):
    if gamma<0: raise ValueError('nonnegative closure duration required')
    if not gamma: return Q(int(t>0 or t==0 and not left)),Q(0)
    return min(Q(1),max(Q(0),t/gamma)),1/gamma if 0<t<gamma else Q(0)
def wave(terms,t,gamma):
    value=dt=Q(0)
    for when,amplitude in terms:
        x,y=closure(t-when,gamma); value+=amplitude*x; dt+=amplitude*y
    return value,dt


def spatial(t1,t2,z1,z2,gamma,c,d,time):
    payload=[]; totals={k:Q(0) for k in ['kinetic_energy','elastic_energy','perturbation_energy','base_cross_term']}
    for section,length,z in [(1,t1,z1),(2,t2,z2)]:
        components=[(c,time-t1,-1,-1),(c,time-t1,1,1)] if section==1 else [(d,time,-1,1),(d,time-2*t2,1,1),([(Q(0),z2)],time-t2,1,1)]
        cuts={Q(0),length}
        for terms,base,sign,amplitude_sign in components:
            for when,v in terms:
                for boundary in [when,when+gamma]:
                    point=(boundary-base)/sign
                    if 0<point<length: cuts.add(point)
        cells=[]; points=sorted(cuts)
        for lo,hi in zip(points,points[1:]):
            mid=(lo+hi)/2; width=hi-lo
            if section==1:
                u,ut=wave(c,time-t1-mid,gamma); u,ut=-u,-ut; ur=-ut
                v,vt=wave(c,time-t1+mid,gamma); vr=vt
            else:
                u,ut=wave(d,time-mid,gamma); ur=-ut
                v,vt=wave(d,time-2*t2+mid,gamma); g,gt=closure(time-t2+mid,gamma)
                v+=z2*g; vt+=z2*gt; vr=vt
            p=u+v; q=1+(u-v)/z; pr=ur+vr; qr=(ur-vr)/z; pt=ut+vt; qt=(ut-vt)/z
            if pt+z*qr or z*qt+pr: raise ValueError('local acoustic PDE differs')
            integral_square=lambda x,s: width*(x*x+s*s*width*width/12)
            kinetic=z*integral_square(q,qr)/2; elastic=integral_square(p,pr)/(2*z)
            perturb=elastic+z*integral_square(q-1,qr)/2; cross=z*(q-1)*width
            for key,value in [('kinetic_energy',kinetic),('elastic_energy',elastic),('perturbation_energy',perturb),('base_cross_term',cross)]: totals[key]+=value
            cells.append({'start':str(lo),'end':str(hi),'p_start_right':str(p-pr*width/2),'p_end_left':str(p+pr*width/2),
                'Q_start_right':str(q-qr*width/2),'Q_end_left':str(q+qr*width/2),'p_t':str(pt),'Q_t':str(qt),
                'cell_model_energy':str(kinetic+elastic)})
        payload.append({'section':section,'travel_length':str(length),'Z':str(z),'cells':cells})
    total=totals['kinetic_energy']+totals['elastic_energy']
    if total!=Q(1,2)+totals['base_cross_term']+totals['perturbation_energy']: raise ValueError('base/perturbation decomposition differs')
    return payload,{**{k:str(v) for k,v in totals.items()},'total_model_energy':str(total),'energy_over_initial':str(2*total)}


def valve_terms(d,t2,z2,horizon):
    values={Q(0):z2}
    for t,v in d:
        if t+t2<=horizon: values[t+t2]=values.get(t+t2,Q(0))+2*v
    return [[str(t),str(v)] for t,v in sorted(values.items()) if v]
def boundary_check(source,terms):
    gamma,horizon=Q(source['gamma']),Q(source['horizon']); terms=[tuple(map(Q,x)) for x in terms]
    def at(t,left=False): return sum((v*closure(t-s,gamma,left)[0] for s,v in terms),Q(0))
    knots={Q(0),horizon}
    for t,v in terms:
        knots.add(t)
        if gamma and t+gamma<=horizon: knots.add(t+gamma)
    points=sorted(knots); cells=[]
    for a,b in zip(points,points[1:]):
        low,high=at(a),at(b,True)
        cells.append({'start':str(a),'end':str(b),'start_right':str(low),'end_left':str(high),'slope':str((high-low)/(b-a))})
    if cells!=source['cells'] or at(horizon)!=Q(source['horizon_right']): raise ValueError('complete old pressure cells differ')
def work(parent,time):
    gamma=Q(parent['gamma']); upper=min(time,gamma)
    if not gamma or not upper: return Q(0)
    result=Q(0)
    for cell in parent['cells']:
        a,b=Q(cell['start']),min(Q(cell['end']),upper)
        if b<=a: continue
        h=b-a; p,s=Q(cell['start_right']),Q(cell['slope']); q=1-a/gamma
        result+=p*q*h+(s*q-p/gamma)*h*h/2-s*h**3/(3*gamma)
    return result


def case(source,protocol):
    t1,t2,z1,z2,gamma,horizon=map(Q,[source[k] for k in ['t1','t2','Z1','Z2','gamma','horizon']])
    if t1+t2!=1 or z1*t1+z2*t2!=1: raise ValueError('source normalization differs')
    c,d=histories(t1,t2,z1,z2,horizon)
    terms=valve_terms(d,t2,z2,horizon)
    if terms!=source['pressure_impulses']: raise ValueError('old boundary impulse tape differs')
    boundary_check(source,terms)
    times=[Q(0),gamma/2,gamma,gamma+1,gamma+2,gamma+4]; summaries=[]; snapshots=[]
    for label,time in zip(protocol['snapshot_labels'],times,strict=True):
        cells,energies=spatial(t1,t2,z1,z2,gamma,c,d,time); w=work(source,time); e=Q(energies['total_model_energy'])
        if e+w!=Q(1,2) or not 0<=e<=Q(1,2): raise ValueError('energy/work or ramp contraction differs')
        initial=label=='INITIAL_BEFORE_COMMAND'; g=Q(0) if initial else closure(time,gamma)[0]
        pv=Q(0) if initial else 2*wave(d,time-t2,gamma)[0]+z2*g
        summary={'label':label,'time':str(time),'command_side':'LEFT' if initial else 'RIGHT',**energies,
            'boundary_pressure':str(pv),'boundary_total_flow':str(1-g),'boundary_work_out':str(w),
            'energy_work_residual':'0','spatial_cells':sum(len(s['cells']) for s in cells)}
        summaries.append(summary); snapshots.append({'label':label,'time':str(time),'sections':cells})
    residual=Q(summaries[2]['total_model_energy'])
    if any(Q(s['total_model_energy'])!=residual for s in summaries[2:]): raise ValueError('postclosure energy changed')
    row={k:source[k] for k in ['id','t1','t2','Z1','Z2','gamma','horizon']}
    for k in ['parent_card','orientation','source_parameter_method','comparison_class']:
        if k in source: row[k]=source[k]
    row.update(snapshots=summaries,residual_model_energy=str(residual),residual_over_initial=str(2*residual),
        residual_status='EXACT_ZERO' if residual==0 else 'STRICTLY_POSITIVE',parent_absolute_pressure_peak=source['absolute_peak'],
        parent_boundary_cells_verified=len(source['cells']))
    payload={'case_id':source['id'],'unit_roles':protocol['unit_roles'],
        'interface_step_histories':{'leftgoing_c':[[str(t),str(v)] for t,v in c],'rightgoing_d':[[str(t),str(v)] for t,v in d]},'snapshots':snapshots}
    return row,payload
