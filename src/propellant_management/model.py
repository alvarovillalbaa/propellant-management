"""Conserved mass/thermal ledger with lumped feed and reduced-order slosh."""

import math
from .slosh import G, frequency, advance
from .observer import Observer, supply

MODELS = ('quasi-static', 'dynamic', 'reference')
POLICIES = ('always', 'fixed', 'observer', 'never')


def validate_case(case):
    def finite_tree(obj):
        if isinstance(obj, float) and not math.isfinite(obj):
            raise ValueError('nonfinite number')
        if isinstance(obj, dict):
            for v in obj.values(): finite_tree(v)
        if isinstance(obj, list):
            for v in obj: finite_tree(v)
    finite_tree(case)
    if case['schema_version'] != 'ae08-case-v1': raise ValueError('case version')
    c = case['config']; g = c['geometry']; f = c['fluid']
    if c['units'] != {'time':'s', 'length':'m', 'mass':'kg', 'temperature':'K', 'pressure':'Pa_abs', 'flow':'kg/s', 'heat':'W', 'acceleration':'m/s2', 'angular_rate':'rad/s'}:
        raise ValueError('units')
    if c['frame'] != 'tank:x-forward,z-up' or c['gravity_convention'] != 'gravity=(0,0,-9.80665); acceleration excludes gravity':
        raise ValueError('frame/gravity')
    if f['phase'] != 'single_liquid_incompressible' or f['version'] != 'water-proxy-v1': raise ValueError('phase/fluid')
    if not (0.2 <= g['length_m'] <= 1. and 0.1 <= g['width_m'] <= .6 and .2 <= g['height_m'] <= .6): raise ValueError('geometry domain')
    if not (0 < g['pickup_height_m'] < g['height_m'] and 0.15 <= c['fill_fraction'] <= .85): raise ValueError('fill/pickup domain')
    if not (f['density_kg_m3'] > 0 and f['heat_capacity_J_kgK'] > 0 and c['resistance_Pa_s2_kg2'] > 0 and c['UA_W_K'] >= 0): raise ValueError('balance parameters')
    if not (.01 <= c['damping_ratio'] <= .15): raise ValueError('damping domain')
    if not (c['sensor_delay_s'] >= 0 and c['sensor_bias_bound_m'] >= abs(c['sensor_bias_m'])): raise ValueError('sensor bounds')
    req = c['consumer']
    if req['version'] != 'generic-consumer-v1' or req['max_observation_age_s'] <= 0: raise ValueError('consumer version/age')
    if req['temperature_range_K'][0] > req['temperature_range_K'][1]: raise ValueError('consumer temperature')
    for key in ('initial_temperature_K', 'plenum_pressure_Pa_abs', 'sensor_bias_m', 'sensor_delay_s', 'sensor_dropout'):
        if key not in c: raise ValueError('missing '+key)
    if not (0 < req['minimum_pressure_Pa_abs'] and 0 < c['plenum_pressure_Pa_abs']): raise ValueError('absolute pressure')
    for key in ('temperature_range_K', 'pressure_range_Pa_abs'):
        if len(f[key]) != 2 or f[key][0] <= 0 or f[key][0] >= f[key][1]: raise ValueError('property range')
    b = case['boundary']; dt = case['sample_period_s']
    if not b or not (0 < dt <= .1) or abs(b[0]['time_s']) > 1e-12 or len(b) > 10000: raise ValueError('history bounds')
    for i, row in enumerate(b):
        if abs(row['time_s']-i*dt) > 1e-8: raise ValueError('time alignment')
        if abs(row['acceleration_x_m_s2']) > .1 or row['angular_rate_rad_s'] != 0: raise ValueError('acceleration/rotation domain')
        if row['demand_kg_s'] < 0 or row['demand_kg_s'] > .02: raise ValueError('demand domain')
        if abs(row['heat_W']) > 100: raise ValueError('heat domain')
    return c


def simulate(case, model='dynamic', policy='always', substeps=None, uncertainty_scale=3.):
    if model not in MODELS or policy not in POLICIES: raise ValueError('unknown model/policy')
    result = {'schema_version': 'ae08-supply-v1', 'case_id': case.get('case_id', 'invalid'),
              'model': model, 'policy': policy, 'status': 'failed', 'supply_status':'indeterminate', 'reasons': [], 'trace': []}
    try:
        c = validate_case(case)
    except (ValueError, KeyError, TypeError) as e:
        result['reasons'] = ['invalid_input: '+str(e)]
        return result
    g, f = c['geometry'], c['fluid']
    volume = g['length_m']*g['width_m']*g['height_m']
    mass = volume*c['fill_fraction']*f['density_kg_m3']
    initial_mass = mass
    temperature = c['initial_temperature_K']
    energy = mass*f['heat_capacity_J_kgK']*temperature
    omega = frequency(g['length_m'], g['height_m']*c['fill_fraction'])
    state = (0., 0.); observer = Observer(); measurements = []; latest = None; previous_target = 0.
    dt = case['sample_period_s']; nsub = substeps if substeps is not None else (16 if model == 'reference' else 8)
    if not isinstance(nsub, int) or not 1 <= nsub <= 128: raise ValueError('substeps')
    demand_total = unmet = interruption = 0.; confusion = {'false_ready':0, 'false_not_ready':0, 'indeterminate':0, 'ready':0}
    minimum = math.inf
    for i, b in enumerate(case['boundary']):
        now = b['time_s']; demand = b['demand_kg_s']
        target = -g['length_m']*b['acceleration_x_m_s2']/(2*G)
        if model == 'quasi-static': state = (target, 0.)
        current = supply(c, mass, temperature, state[0], demand)
        if current['status'] == 'indeterminate':
            result['reasons'] = current['reasons']; break
        h = mass/(f['density_kg_m3']*g['length_m']*g['width_m'])
        if abs(state[0]) > .15*min(h, g['height_m']-h) or abs(mass-initial_mass)/initial_mass > .02:
            result['reasons'] = ['linear_slosh_or_frozen_frequency_domain_exceeded']; break
        if i % 2 == 0 and not (c['sensor_dropout'] and 5 <= now < 8):
            measurements.append({'timestamp_s':now, 'arrival_s':now+c['sensor_delay_s'],
                                 'eta_m':state[0]+c['sensor_bias_m']+0.0005*math.sin(i*1.71)})
        fresh = None
        for m in measurements:
            if m['arrival_s'] <= now+1e-9 and (latest is None or m['timestamp_s'] > latest['timestamp_s']):
                latest = m
                if now-m['timestamp_s'] <= c['consumer']['max_observation_age_s']+1e-9: fresh = m
        observer.step(omega, .05, previous_target, dt if i else 0., fresh)
        previous_target = target
        missing = ['pickup_level'] if latest is None else []
        if policy == 'observer':
            assessment = observer.assess(c, mass, temperature, demand, now, missing, uncertainty_scale)
        elif policy == 'fixed':
            age = None if latest is None else now-latest['timestamp_s']
            if age is None or age > c['consumer']['max_observation_age_s']+1e-9:
                assessment = {'status':'indeterminate', 'reasons':['missing_or_stale_observation']}
            else:
                assessment = supply(c, mass, temperature, latest['eta_m'], demand)
        else:
            assessment = {'status':'feasible' if policy == 'always' else 'infeasible',
                          'reasons':['unconditional_comparator']}
        if policy != 'observer':
            assessment.update(consumer_version=c['consumer']['version'], estimated_eta_m=None if latest is None else latest['eta_m'],
                              covariance_mixed_SI=None, missing_measurements=missing,
                              measurement_age_s=None if latest is None else now-latest['timestamp_s'], valid_interval_s=[now, now])
        gate = assessment['status'] == 'feasible'
        flow = min(demand, current['flow_capacity_kg_s']) if gate else 0.
        if gate: confusion['ready'] += 1
        if gate and current['status'] != 'feasible': confusion['false_ready'] += 1
        if assessment['status'] == 'infeasible' and current['status'] == 'feasible': confusion['false_not_ready'] += 1
        if assessment['status'] == 'indeterminate': confusion['indeterminate'] += 1
        old_mass, old_energy, old_temp = mass, energy, temperature
        # Outflow enthalpy uses the old temperature; heat follows outflow in each substep.
        heat_net = 0.; enthalpy_out = 0.
        for _ in range(nsub):
            ds = dt/nsub
            qnet = b['heat_W']-c['UA_W_K']*(temperature-b['ambient_temperature_K'])
            enthalpy_out += flow*f['heat_capacity_J_kgK']*temperature*ds
            heat_net += qnet*ds
            mass -= flow*ds
            energy += (qnet-flow*f['heat_capacity_J_kgK']*temperature)*ds
            if mass <= 0: break
            temperature = energy/(mass*f['heat_capacity_J_kgK'])
            if model != 'quasi-static': state = advance(state, omega, c['damping_ratio'], target, ds)
            else: state = (target, 0.)
        demand_total += demand*dt; unmet += (demand-flow)*dt
        if flow+1e-12 < demand: interruption += dt
        minimum = min(minimum, current['pressure_margin_Pa'])
        result['trace'].append({'time_s':now, 'dt_s':dt, 'mass_before_kg':old_mass, 'mass_kg':mass,
            'energy_before_J':old_energy, 'energy_J':energy, 'temperature_before_K':old_temp, 'temperature_K':temperature,
            'heat_net_J':heat_net, 'outflow_enthalpy_J':enthalpy_out, 'flow_kg_s':flow, 'demand_kg_s':demand,
            'eta_before_m': current['wet_depth_m']-h+g['pickup_height_m'], 'eta_m':state[0], 'velocity_m_s':state[1],
            'pressure_Pa_abs':current['pressure_Pa_abs'], 'pressure_margin_Pa':current['pressure_margin_Pa'],
            'reference_readiness':current['status'], 'assessment':assessment, 'gate_open':gate})
        if not all(math.isfinite(v) for v in (mass, energy, temperature, *state)) or mass <= 0:
            result['reasons'] = ['invalid_numerical_or_inventory_state']; break
        post = supply(c, mass, temperature, state[0], demand)
        if post['status'] == 'indeterminate': result['reasons'] = post['reasons']; break
    else:
        result['status'] = 'completed'
    missing_demand = sum(b['demand_kg_s']*dt for b in case['boundary'][len(result['trace']):])
    unmet += missing_demand; demand_total += missing_demand
    result['supply_status'] = 'indeterminate' if result['status'] == 'failed' else ('infeasible' if unmet > 1e-12 else 'feasible')
    if result['supply_status'] == 'infeasible': result['reasons'] = ['requested_demand_not_fully_delivered']
    result['summary'] = {'demand_mass_kg':demand_total, 'unmet_mass_kg':unmet, 'interruption_s':interruption,
        'minimum_pressure_margin_Pa':None if minimum == math.inf else minimum,
        'confusion':confusion, 'completed_intervals':len(result['trace']), 'scheduled_intervals':len(case['boundary']),
        'unexecuted_demand_mass_kg':missing_demand,
        'numerical_convergence':'not_established_by_single_run', 'phase':'single_liquid_incompressible',
        'temperature_excursion_intervals':sum(not c['consumer']['temperature_range_K'][0] <= r['temperature_before_K'] <= c['consumer']['temperature_range_K'][1] for r in result['trace']),
        'pressure_excursion_intervals':sum(r['pressure_margin_Pa'] < 0 for r in result['trace'])}
    return result
