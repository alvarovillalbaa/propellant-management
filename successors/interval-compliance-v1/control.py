"""Independent floating RK4 for the continuous held-tape equations."""
import math

def replay(case,trace,substeps):
    c=case['config'];g=c['geometry'];f=c['fluid'];cp=f['heat_capacity_J_kgK'];mass=g['length_m']*g['width_m']*g['height_m']*c['fill_fraction']*f['density_kg_m3'];depth=g['height_m']*c['fill_fraction'];omega=math.sqrt(9.80665*math.pi/g['length_m']*math.tanh(math.pi*depth/g['length_m']));z=c['damping_ratio'];temperature=c['initial_temperature_K'];eta=v=0.;dt=case['sample_period_s'];rows=[]
    for i,row in enumerate(trace):
        boundary=case['boundary'][i];flow=row['flow_kg_s'];target=-g['length_m']*boundary['acceleration_x_m_s2']/(2*9.80665);m0=mass;y=[temperature,eta,v,0.,0.];step=dt/substeps
        def rate(t,state):
            T,e,vel,_,_=state;m=m0-flow*t;heat=boundary['heat_W']-c['UA_W_K']*(T-boundary['ambient_temperature_K'])
            return [heat/(cp*m),vel,omega*omega*(target-e)-2*z*omega*vel,heat,flow*cp*T]
        for j in range(substeps):
            t=j*step;k1=rate(t,y);k2=rate(t+step/2,[a+step*b/2 for a,b in zip(y,k1)]);k3=rate(t+step/2,[a+step*b/2 for a,b in zip(y,k2)]);k4=rate(t+step,[a+step*b for a,b in zip(y,k3)])
            y=[math.fsum([a,step*(b+2*d+2*e+f0)/6]) for a,b,d,e,f0 in zip(y,k1,k2,k3,k4)]
        temperature,eta,v,Q,out=y;mass=m0-flow*dt
        rows.append({'interval_index':i,'mass_kg':format(mass,'.17g'),'temperature_K':format(temperature,'.17g'),'eta_m':format(eta,'.17g'),'velocity_m_s':format(v,'.17g'),'net_heat_J':format(Q,'.17g'),'outflow_enthalpy_J':format(out,'.17g')})
    return rows

