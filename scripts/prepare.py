"""Author bounded T2 fixtures and protocols before observing study outcomes."""

from copy import deepcopy
import itertools
import math
from common import ROOT, write
from propellant_management.slosh import frequency


def config(length, fill, vertex, delay, heat):
    return {'units':{'time':'s','length':'m','mass':'kg','temperature':'K','pressure':'Pa_abs','flow':'kg/s','heat':'W','acceleration':'m/s2','angular_rate':'rad/s'},
        'frame':'tank:x-forward,z-up', 'gravity_convention':'gravity=(0,0,-9.80665); acceleration excludes gravity',
        'geometry':{'version':'rectangular-v1','length_m':length,'width_m':.25,'height_m':.4,'pickup_height_m':.05,'orientation':'level'},
        'fluid':{'version':'water-proxy-v1','phase':'single_liquid_incompressible','density_kg_m3':997.,'heat_capacity_J_kgK':4180.,
                 'temperature_range_K':[288.,303.], 'pressure_range_Pa_abs':[90000.,130000.], 'property_source':'fluid_cards/water-proxy-v1.json'},
        'fill_fraction':fill+vertex*.003, 'initial_temperature_K':293.15, 'damping_ratio':.05+vertex*.02,
        'plenum_pressure_Pa_abs':101325., 'resistance_Pa_s2_kg2':3e7,'UA_W_K':2.,
        'sensor_delay_s':delay,'sensor_bias_m':vertex*.001,'sensor_bias_bound_m':.001,'sensor_dropout':False,
        'consumer':{'version':'generic-consumer-v1','minimum_pressure_Pa_abs':101200.,'temperature_range_K':[290.,300.],
                    'max_observation_age_s':.3}, 'thermal_boundary_label':'perturbed' if heat else 'nominal'}


def case(stage, index, family, fill, band, delay, heat, vertex):
    c = config(.5 if stage == 'pilot' else .6, fill, vertex, delay, heat)
    omega = frequency(c['geometry']['length_m'], .4*fill)
    rows = []
    for i in range(160):
        t = i/10
        acceleration = .025*math.sin(band*omega*t)
        demand = .0035
        if family == 'pause-resume' and 4 <= t < 7: demand = 0.
        if family == 'rapid-demand' and 6 <= t < 10: demand = .007
        if family == 'sensor-bias': c['sensor_dropout'] = True
        rows.append({'time_s':t, 'acceleration_x_m_s2':acceleration,'angular_rate_rad_s':0.,'heat_W':heat,
                     'demand_kg_s':demand,'ambient_temperature_K':293.15+(2 if heat else 0)})
    return {'schema_version':'ae08-case-v1','case_id':f'{stage}-{index:04d}','family':family,
            'evidence_class':'synthetic_fixture','sample_period_s':.1,'config':c,'boundary':rows,
            'factors':{'nominal_fill':fill,'frequency_ratio':band,'delay_s':delay,'heat_W':heat,'joint_vertex':vertex}}


def prepare():
    for stage in ('pilot','main'):
        if (ROOT/f'data/{stage}-cases.json.gz').exists(): raise ValueError('never overwrite study inputs')
    pilot = [case('pilot',i,'sine',fill,band,0.,0.,0) for i,(fill,band) in enumerate(itertools.product((.2,.5,.8),(.5,1.)))]
    main = [case('main',i,family,fill,band,delay,heat,vertex) for i,(family,fill,band,delay,heat,vertex) in enumerate(
        itertools.product(('pause-resume','rapid-demand','sensor-bias'),(.2,.5,.8),(.5,1.,1.5),(0.,.6),(0.,50.),(-1,1)))]
    ood = []
    for i, kind in enumerate(('thermal','acceleration','phase','frame','stale')):
        c = deepcopy(main[i]); c['case_id'] = 'ood-'+kind; c['family'] = 'out-of-domain'
        if kind == 'thermal': c['config']['initial_temperature_K'] = 330.
        if kind == 'acceleration': c['boundary'][0]['acceleration_x_m_s2'] = .8
        if kind == 'phase': c['config']['fluid']['phase'] = 'two_phase'
        if kind == 'frame': c['config']['frame'] = 'unresolved'
        if kind == 'stale': c['config']['sensor_delay_s'] = 20.
        ood.append(c)
    for stage,cases in (('pilot',pilot),('main',main)):
        write(f'data/{stage}-cases.json.gz',cases)
        protocol = {'protocol_id':f'ae08-{stage}-v1','evidence_class':'synthetic_fixture',
            'question':'Does dynamic slosh change supply margins, and does bounded state estimation improve readiness on a matched plant?',
            'primary_hypothesis':'Observer reduces false-ready rate by >=0.01 absolute versus fixed rules with delivered-mass loss <=0.02 of demand.',
            'null':'Threshold not met, or model validity insufficient; preserve that outcome.',
            'numerical':'dynamic 4 internal substeps; reference 16; convergence 4/8/16 against 32; 0.1 s boundary sampling',
            'secondary':'Quasi-static versus dynamic pressure-margin and unmet-flow sensitivity; numerical frequency/damping verification.',
            'cases':len(cases),'scheduled_runs':len(cases)*6,'unit':'complete authored transient case; factorial variants are correlated sensitivity cases',
            'split_policy':'pilot sine family and 0.5 m geometry excluded from main; main holds out pause/resume, demand step and biased/dropout sensing at 0.6 m',
            'arms':[['quasi-static','always'],['dynamic','always'],['reference','always'],['reference','fixed'],['reference','observer'],['reference','never']],
            'information':'Only released level measurements at or before now, current boundary input, metered mass and temperature; no future samples or reference labels.',
            'uncertainty':'Paired deterministic joint vertices in fill/damping/bias; report ranges, not confidence intervals. Covariance radius is uncalibrated.',
            'tolerances':{'mass_energy_normalized':1e-10,'analytic_mass_energy':.001,'frequency_relative':.05,'damping_relative':.05,
                          'eta_convergence_m':2e-6,'temperature_convergence_K':1e-5,'unmet_mass_convergence_kg':2e-6},
            'sample_size':'Exhaustive bounded screening grid: 3 fills x 3 frequency bands x 2 delays x 2 thermal x 2 joint vertices x 3 held-out families. No population power claim.',
            'failure_policy':'Every scheduled slot retained. Invalid/failed simulation is indeterminate and missing demand counts as unmet. No dropping failed traces.',
            'stopping':'Run all frozen slots once; no adaptive thresholds or tuning. Hard ceiling 3000 study runs, 0 providers, EUR 0 purchased spend.',
            'analysis':'Matched differences and joint-vertex sensitivity ranges; denominators include all scheduled time boundaries. Never-ready exposes overconservatism.',
            'physical_validation':False,'cryogenic_extension':'deferred; H2 untested','calibration':'none; damping and properties are declared synthetic assumptions'}
        write(f'experiments/{stage}-protocol.json',protocol)
    write('data/out-of-domain-cases.json',ood)
    write('examples/case.json',main[0])
    write('fluid_cards/water-proxy-v1.json',{'version':'water-proxy-v1','evidence_class':'synthetic_fixture',
        'density_kg_m3':997.,'heat_capacity_J_kgK':4180.,'temperature_range_K':[288.,303.],'pressure_range_Pa_abs':[90000.,130000.],
        'phase':'single_liquid_incompressible','source':'Authored approximate constant-property proxy, not an audited water property correlation.',
        'uncertainty':'No fitted uncertainty distribution; model discrepancy unquantified.',
        'exclusions':['boiling','cavitation','cryogenics','hydrogen','compressible or two-phase flow']})
    write('geometry_cards/rectangular-v1.json',{'version':'rectangular-v1','evidence_class':'synthetic_fixture',
        'geometry':'rigid level rectangular tank; width < length; one lateral mode',
        'domain':{'length_m':[.2,1.],'width_m':[.1,.6],'height_m':[.2,.6],'fill_fraction':[.15,.85],
                  'acceleration_x_m_s2':[-.1,.1],'angular_rate_rad_s':0.,'max_eta_to_min_depth_freeboard':.15,'max_inventory_fraction_change':.02},
        'source':'First-mode frequency from NASA SP-106 section 2.2; forcing gain, damping and feed pickup coupling are authored assumptions.'})
    write('data_cards/fixtures-v1.json',{'version':'fixtures-v1','tier':'T2','source':'Authored mathematical/synthetic cases; no people, aircraft or measured fluid data.',
        'rights':{'basis':'Author-created fixtures for this authorized private study','allowed_uses':['private research','offline reproduction'],'redistribution':'requires_review'},
        'splits':{'pilot':len(pilot),'main':len(main),'out_of_domain':len(ood)},'retention':'Versioned immutable inputs; no personal data to erase.',
        'deduplication':'Unique case IDs and complete parameter/history hashes; families and geometry disjoint across pilot/main.',
        'limitations':['No physical validation data','No probability distribution of operational events','No public redistribution license assigned']})


if __name__ == '__main__': prepare()
