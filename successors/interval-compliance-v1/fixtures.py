"""Frozen analytic counterexample construction;no measured or held-out inputs."""
from copy import deepcopy
import math
from upstream import parent_fixtures

G=9.80665
def response(omega,zeta,target,t):
    a=zeta*omega;b=omega*math.sqrt(1-zeta*zeta)
    return target*(1-math.exp(-a*t)*(math.cos(b*t)+a/b*math.sin(b*t)))

def setup():
    c=parent_fixtures.example();c['family']='analytic-continuous-counterexample';g=c['config']['geometry'];g.update(length_m=.6,width_m=.25,height_m=.4,pickup_height_m=.05)
    c['config'].update(fill_fraction=.3,initial_temperature_K=295.,damping_ratio=.05,UA_W_K=0.,sensor_bias_m=0.,sensor_bias_bound_m=0.,sensor_delay_s=0.,sensor_dropout=False)
    c['factors'].update(nominal_fill=.3,heat_W=0.,joint_vertex=0)
    return c

def counterexample(kind):
    if kind not in ('pressure','wetting','linear_slosh'):raise ValueError('declared fixture kind required')
    case=setup();c=case['config'];g=c['geometry'];rho=c['fluid']['density_kg_m3'];z=c['damping_ratio'];dt=.1
    if kind=='linear_slosh':g.update(height_m=.2,pickup_height_m=.005);c['fill_fraction']=.15
    h=g['height_m']*c['fill_fraction'];omega=math.sqrt(G*math.pi/g['length_m']*math.tanh(math.pi*h/g['length_m']));b=omega*math.sqrt(1-z*z);peak=math.pi/b;j=int(peak/dt);left=j*dt;right=(j+1)*dt
    acceleration=.05
    if kind=='linear_slosh':
        per=-g['length_m']/(2*G);P=abs(response(omega,z,per,peak));E=max(abs(response(omega,z,per,left)),abs(response(omega,z,per,right)));acceleration=.15*min(h,g['height_m']-h)/((P+E)/2)
        if not 0<acceleration<.1:raise ValueError('authored acceleration construction outside source card')
    target=-g['length_m']*acceleration/(2*G);flow=.001 if kind!='linear_slosh' else 0.;rate=flow/(rho*g['length_m']*g['width_m'])
    levels=[h+response(omega,z,target,t)-rate*(t-left) for t in [left,peak,right]];middle=(levels[1]+min(levels[0],levels[2]))/2
    if kind=='pressure':c['consumer']['minimum_pressure_Pa_abs']=c['plenum_pressure_Pa_abs']+rho*G*(middle-g['pickup_height_m'])-c['resistance_Pa_s2_kg2']*flow*flow
    elif kind=='wetting':
        g['pickup_height_m']=middle;c['consumer']['minimum_pressure_Pa_abs']=c['plenum_pressure_Pa_abs']-c['resistance_Pa_s2_kg2']*flow*flow-100
    else:c['consumer']['minimum_pressure_Pa_abs']=100000.
    row=deepcopy(case['boundary'][0]);case['boundary']=[dict(row,time_s=i*dt,acceleration_x_m_s2=acceleration,heat_W=0.,demand_kg_s=flow if i==j else 0.,ambient_temperature_K=295.) for i in range(j+1)]
    case['factors'].update(nominal_fill=c['fill_fraction'],authored_peak_time_s=peak,critical_interval_index=j,construction=kind)
    case['case_id']='ae08-interval-'+kind
    return case

def slots():
    old=parent_fixtures.cases();mapping=[('nominal','nominal','always'),('warm-consumer','consumer_temperature','always'),('last-temperature-crossing','last_temperature_crossing','always'),('insufficient-pressure','insufficient_pressure','always'),('outside-fluid-domain','outside_fluid_domain','always'),('last-inventory-domain-exit','last_inventory_domain_exit','always'),('zero-delivery-comparator','nominal','never')]
    result=[{'slot_id':name,'case':old[key],'policy':policy,'selection':'Pinned prior exploratory slot,already exposed.'} for name,key,policy in mapping]
    for kind in ['pressure','wetting','linear_slosh']:
        case=counterexample(kind);relaxed=deepcopy(case);relaxed['case_id']+='-relaxed'
        if kind=='pressure':relaxed['config']['consumer']['minimum_pressure_Pa_abs']-=1.
        elif kind=='wetting':relaxed['config']['geometry']['pickup_height_m']-=.001
        else:
            for row in relaxed['boundary']:row['acceleration_x_m_s2']*=.9
        result.extend([{'slot_id':kind+'-interior','case':case,'policy':'always','selection':'Analytically constructed defect fixture;not a holdout or physical sample.'},{'slot_id':kind+'-relaxed','case':relaxed,'policy':'always','selection':'Matched authored control;not an independent asset or observation.'}])
    return result

