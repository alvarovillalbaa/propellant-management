"""Analytic held-flow oscillator/thermal evolution and whole-interval boxes."""
from fractions import Fraction as F
from arithmetic import I,pi,trig

G=F('9.80665')
def number(x):return F(str(x))

def coefficients(config):
    g=config['geometry'];L=number(g['length_m']);depth=number(g['height_m'])*number(config['fill_fraction']);x=pi()*depth/L;e=(2*x).exp()
    omega=(G*pi()/L*(e-1)/(e+1)).sqrt();z=number(config['damping_ratio']);alpha=z*omega;beta=omega*I(1-z*z).sqrt()
    return omega,alpha,beta

def oscillate(state,coef,target,time):
    eta,v=map(I,state);omega,alpha,beta=coef;t=I(time);target=I(target);A=eta-target
    if A.lo==A.hi==v.lo==v.hi==0:return eta,v
    decay=(-alpha*t).exp();cs=trig(beta*t,True);sn=trig(beta*t)
    displacement=target+decay*(A*cs+(v+alpha*A)*sn/beta)
    velocity=decay*(v*cs-(alpha*v+omega.square()*A)*sn/beta)
    return displacement,velocity

def thermal(mass,temperature,flow,heat,UA,ambient,cp,time):
    m0=I(mass);T0=I(temperature);q,H,U,Ta,c,t=map(I,[flow,heat,UA,ambient,cp,time]);m1=m0-q*t
    if m0.lo<=0 or m1.lo<=0 or q.lo<0 or U.lo<0 or c.lo<=0 or t.lo<0:raise ValueError('positive inventory/capacity and nonnegative outflow,conductance,time required')
    drive=H-U*(T0-Ta)
    if drive.lo==drive.hi==0:
        T1=T0;Q=I(0);outflow=c*T0*q*t
    elif not flow:
        if not UA:T1=T0+H*t/(c*m0);Q=H*t
        else:
            drive=H-U*(T0-Ta);gain=1-(-U*t/(c*m0)).exp();T1=T0+drive*gain/U;Q=c*m0*(T1-T0)
        outflow=I(0)
    else:
        log=(m1/m0).ln()
        if not UA:
            T1=T0-H*log/(c*q);Q=H*t;outflow=c*T0*(m0-m1)+H/q*((m0-m1)+m1*log)
        else:
            exponent=U/(c*q);drive=H-U*(T0-Ta);gain=1-(exponent*log).exp();T1=T0+drive*gain/U
            integral=m0/(exponent+1)*(1-((exponent+1)*log).exp())
            Q=drive*integral/q
            outflow=c*(T0*(m0-m1)+drive/U*((m0-m1)-integral))
    delta=c*(m1*T1-m0*T0);balance=Q-outflow-delta
    whole=I(min(T0.lo,T1.lo),max(T0.hi,T1.hi))
    return {'mass':m1,'temperature':T1,'temperature_range':whole,'net_heat':Q,'outflow_enthalpy':outflow,'energy_change':delta,'energy_residual':balance}

def margins(config,initial_mass,mass,temperature,eta,demand,flow):
    g,f,c=config['geometry'],config['fluid'],config['consumer'];rho=number(f['density_kg_m3']);area=number(g['length_m'])*number(g['width_m']);height=number(g['height_m']);h=I(mass)/(rho*area);d=h+eta-number(g['pickup_height_m']);pressure=number(config['plenum_pressure_Pa_abs'])+rho*G*d
    upper_depth=height-h;min_depth=I(min(h.lo,upper_depth.lo),min(h.hi,upper_depth.hi));T=I(temperature)
    cons={'pressure':pressure-number(c['minimum_pressure_Pa_abs'])-number(config['resistance_Pa_s2_kg2'])*demand*demand,'wetting':d,'temperature_low':T-number(c['temperature_range_K'][0]),'temperature_high':number(c['temperature_range_K'][1])-T}
    domain={'inventory':F(1,50)-(initial_mass-I(mass))/initial_mass,'linear_slosh':F(3,20)*min_depth-eta.abs(),'property_temperature_low':T-number(f['temperature_range_K'][0]),'property_temperature_high':number(f['temperature_range_K'][1])-T,'property_pressure_low':pressure-number(f['pressure_range_Pa_abs'][0]),'property_pressure_high':number(f['pressure_range_Pa_abs'][1])-pressure}
    executed=pressure-number(c['minimum_pressure_Pa_abs'])-number(config['resistance_Pa_s2_kg2'])*flow*flow
    return cons,domain,executed

def classify(bounds,witnesses,strict=()):
    if witnesses:return 'FAIL'
    if all(v.lo>0 if k in strict else v.lo>=0 for k,v in bounds.items()):return 'PASS'
    return 'INDETERMINATE'

def interval(config,initial_mass,mass,temperature,state,coef,boundary,flow,dt,cells,index):
    if type(cells) is not int or cells<1 or dt<=0 or number(flow)<0:raise ValueError('positive proof grid,time and nonnegative held flow required')
    q=number(flow);demand=number(boundary['demand_kg_s']);target=-number(config['geometry']['length_m'])*number(boundary['acceleration_x_m_s2'])/(2*G);heat=number(boundary['heat_W']);UA=number(config['UA_W_K']);ambient=number(boundary['ambient_temperature_K']);cp=number(config['fluid']['heat_capacity_J_kgK'])
    end=thermal(mass,temperature,q,heat,UA,ambient,cp,dt);final=oscillate(state,coef,target,dt);aggregate_cons={};aggregate_domain={};cons_witness={};domain_witness={};executed=I(0);executed_witness=None
    def hull(current,values):
        for k,v in values.items():current[k]=I(min(current[k].lo,v.lo),max(current[k].hi,v.hi)) if k in current else v
    def point(t):
        st=oscillate(state,coef,target,t);thermal_point=thermal(mass,temperature,q,heat,UA,ambient,cp,t)
        co,do,ex=margins(config,initial_mass,thermal_point['mass'],thermal_point['temperature'],st[0],demand,q)
        return co,do,ex
    for j in range(cells):
        a,b=F(j,cells)*dt,F(j+1,cells)*dt;t=I(a,b);eta,_=oscillate(state,coef,target,t);mi=I(mass)-q*t;co,do,ex=margins(config,initial_mass,mi,end['temperature_range'],eta,demand,q)
        hull(aggregate_cons,co);hull(aggregate_domain,do);executed=I(min(executed.lo,ex.lo),max(executed.hi,ex.hi)) if j else ex
    endpoints=[]
    for j in range(2*cells+1):
        t=F(j,2*cells)*dt;co,do,ex=point(t)
        if j in (0,2*cells):endpoints.append({'consumer':{k:v.dump() for k,v in co.items()},'domain':{k:v.dump() for k,v in do.items()}})
        for group,out in [(co,cons_witness),(do,domain_witness)]:
            for k,v in group.items():
                failed=v.hi<=0 if group is co and k=='wetting' else v.hi<0
                if failed and k not in out:out[k]={'time_from_interval_start_exact':str(t),'time_s_exact':str(index*dt+t),'margin_interval':v.dump()}
        if q and ex.hi<0 and executed_witness is None:executed_witness={'time_from_interval_start_exact':str(t),'margin_interval':ex.dump()}
    cons_status=classify(aggregate_cons,cons_witness,('wetting',));domain_status=classify(aggregate_domain,domain_witness)
    return {'cells':cells,'time_interval_exact':[str(index*dt),str((index+1)*dt)],'consumer_status':cons_status,'domain_status':domain_status,'consumer_margin_enclosures':{k:v.dump() for k,v in aggregate_cons.items()},'domain_margin_enclosures':{k:v.dump() for k,v in aggregate_domain.items()},'consumer_witnesses':cons_witness,'domain_witnesses':domain_witness,'endpoint_margins':endpoints,'executed_flow_pressure_margin_enclosure':executed.dump(),'executed_flow_pressure_witness':executed_witness},end,final

