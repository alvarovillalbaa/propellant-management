"""Independent balances, analytic benchmark and step convergence; T2 only."""

import argparse
from decimal import Decimal, localcontext
import math
import xml.etree.ElementTree as ET
from common import ROOT, read, write, check_freeze
from propellant_management import simulate
from propellant_management.slosh import frequency, advance, exact_free
from propellant_management.contracts import validate_result


def benchmarks():
    rows=[]
    for length,depth in ((.5,.08),(.6,.2),(.7,.32)):
        w=frequency(length,depth); z=.05; dt=.005; state=(.001,0.)
        trace=[]
        for i in range(6000):
            trace.append(state[0]); state=advance(state,w,z,0.,dt)
        crossings=[]; peaks=[]
        for i in range(1,len(trace)-1):
            if trace[i]>=0 and trace[i+1]<0: crossings.append((i+trace[i]/(trace[i]-trace[i+1]))*dt)
            if trace[i]>trace[i-1] and trace[i]>=trace[i+1] and trace[i]>0: peaks.append((i*dt,trace[i]))
        period=(crossings[-1]-crossings[0])/(len(crossings)-1)
        measured_w=2*math.pi/period/math.sqrt(1-z*z)
        measured_decay=math.log(peaks[0][1]/peaks[-1][1])/(peaks[-1][0]-peaks[0][0])
        freq_error=abs(measured_w/w-1); damping_error=abs(measured_decay/(z*w)-1)
        exact=exact_free(30.,.001,0.,w,z)
        assert freq_error<.05 and damping_error<.05 and abs(state[0]-exact)<1e-10
        rows.append({'length_m':length,'depth_m':depth,'analytic_omega_rad_s':w,'measured_omega_rad_s':measured_w,
                     'frequency_relative_error':freq_error,'damping_relative_error':damping_error,'end_eta_error_m':abs(state[0]-exact),
                     'comparison':'closed-form damped oscillator; assumed damping, not observed liquid damping'})
    return rows


def verify(stage):
    freeze=check_freeze(stage); protocol=read(f'experiments/{stage}-protocol.json')
    cases=read(f'data/{stage}-cases.json.gz'); ledger=read(f'results/{stage}/ledger.json.gz')
    expected={(c['case_id'],m,p) for c in cases for m,p in protocol['arms']}
    keys=[(r['case_id'],r['model'],r['policy']) for r in ledger['runs']]
    assert len(keys)==len(expected)==len(set(keys)) and set(keys)==expected
    maximum_mass=maximum_energy=0.; intervals=0
    with localcontext() as ctx:
        ctx.prec=40; D=lambda x:Decimal(str(x))
        for r in ledger['runs']:
            validate_result(r)
            for b in r['trace']:
                mass=abs(D(b['mass_kg'])-D(b['mass_before_kg'])+D(b['flow_kg_s'])*D(b['dt_s']))/max(D(1),D(b['mass_before_kg']))
                energy=abs(D(b['energy_J'])-D(b['energy_before_J'])-D(b['heat_net_J'])+D(b['outflow_enthalpy_J']))/max(D(1),abs(D(b['energy_before_J'])))
                maximum_mass=max(maximum_mass,float(mass)); maximum_energy=max(maximum_energy,float(energy)); intervals+=1
                if r['policy'] in ('fixed','observer') and b['assessment']['status']=='feasible':
                    assert b['assessment']['measurement_age_s'] is not None and b['assessment']['measurement_age_s']<=.3+1e-9
    assert maximum_mass<1e-10 and maximum_energy<1e-10
    domain={r['case_id']:r for r in ledger['out_of_domain']}
    for name in ('thermal','acceleration','phase','frame'):
        r=domain['ood-'+name]; validate_result(r)
        assert r['status']=='failed' and r['supply_status']=='indeterminate' and not r['trace']
    stale=domain['ood-stale']; validate_result(stale)
    assert all(r['assessment']['status']=='indeterminate' and not r['gate_open'] for r in stale['trace'])
    convergence=[]
    # A preregistered representative from every held-out family/fill/band combination.
    chosen=[c for c in cases if c['factors']['delay_s']==0 and c['factors']['heat_W']==50 and c['factors']['joint_vertex']==1]
    if stage=='pilot': chosen=cases
    for c in chosen:
        runs=[simulate(c,'dynamic','always',substeps=n) for n in (4,8,16,32)]
        assert all(r['status']=='completed' for r in runs),c['case_id']
        reference=runs[-1]; errors=[]
        for r in runs[:-1]:
            eta=max(abs(a['eta_m']-b['eta_m']) for a,b in zip(r['trace'],reference['trace']))
            temp=max(abs(a['temperature_K']-b['temperature_K']) for a,b in zip(r['trace'],reference['trace']))
            unmet=abs(r['summary']['unmet_mass_kg']-reference['summary']['unmet_mass_kg'])
            errors.append({'eta_m':eta,'temperature_K':temp,'unmet_mass_kg':unmet})
        tol=protocol['tolerances']
        assert errors[0]['eta_m']<tol['eta_convergence_m'] and errors[0]['temperature_K']<tol['temperature_convergence_K'] and errors[0]['unmet_mass_kg']<tol['unmet_mass_convergence_kg'],(c['case_id'],errors)
        convergence.append({'case_id':c['case_id'],'substeps':[4,8,16],'reference_substeps':32,'errors':errors})
    if stage=='main':
        pilot=read('data/pilot-cases.json.gz')
        assert not {c['family'] for c in cases}&{c['family'] for c in pilot}
        assert not {c['config']['geometry']['length_m'] for c in cases}&{c['config']['geometry']['length_m'] for c in pilot}
        assert not {c['case_id'] for c in cases}&{c['case_id'] for c in pilot}
    ET.parse(ROOT/f'reports/{stage}/tradeoff.svg')
    return {'scheduled_runs':len(expected),'intervals_independently_accounted':intervals,
            'maximum_normalized_mass_residual':maximum_mass,'maximum_normalized_energy_residual':maximum_energy,
            'analytic_benchmarks':benchmarks(),'convergence_cases':convergence,'domain_probes':len(domain),
            'input_freeze_verified':True,'split_verified':True,'physical_validation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['pilot','main']);p.add_argument('--output');a=p.parse_args()
    r=verify(a.stage)
    if a.output: write(a.output,r)
    print({k:v for k,v in r.items() if k not in ('convergence_cases','analytic_benchmarks')})
