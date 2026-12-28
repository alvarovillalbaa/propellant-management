"""Prove each executed prefix; close permanently before any unproved leaf."""
from fractions import Fraction as F
from upstream import I, legacy, physics as ph

def initial(case):
    c = case['config']; g = c['geometry']; n = ph.number
    mass = n(g['length_m']) * n(g['width_m']) * n(g['height_m']) * n(c['fill_fraction']) * n(c['fluid']['density_kg_m3'])
    return mass, I(n(c['initial_temperature_K'])), (I(0), I(0))

def evaluate(c, initial_mass, mass, temperature, state, coef, boundary, flow, time):
    n = ph.number
    target = -n(c['geometry']['length_m']) * n(boundary['acceleration_x_m_s2']) / (2 * ph.G)
    thermal = ph.thermal(mass, temperature, flow, n(boundary['heat_W']), n(c['UA_W_K']), n(boundary['ambient_temperature_K']), n(c['fluid']['heat_capacity_J_kgK']), time)
    final = ph.oscillate(state, coef, target, time)
    return thermal, final

def bounds(c, initial_mass, mass, temperature, state, coef, boundary, flow, a, b):
    end, final = evaluate(c, initial_mass, mass, temperature, state, coef, boundary, flow, b)
    start, _ = evaluate(c, initial_mass, mass, temperature, state, coef, boundary, flow, a)
    target = -ph.number(c['geometry']['length_m']) * ph.number(boundary['acceleration_x_m_s2']) / (2 * ph.G)
    eta, _ = ph.oscillate(state, coef, target, I(a, b))
    whole_T = I(min(start['temperature'].lo, end['temperature'].lo), max(start['temperature'].hi, end['temperature'].hi))
    whole_m = I(mass) - flow * I(a, b)
    consumer, domain, _ = ph.margins(c, initial_mass, whole_m, whole_T, eta, flow, flow)
    return consumer, domain

def passing(consumer, domain, positive_flow):
    return all(v.lo >= 0 for v in domain.values()) and (not positive_flow or all(v.lo > 0 if k == 'wetting' else v.lo >= 0 for k, v in consumer.items()))

def pack(consumer, domain):
    return {'consumer': {k: v.dump() for k, v in consumer.items()}, 'domain': {k: v.dump() for k, v in domain.items()}}

def prefix(c, initial_mass, mass, temperature, state, coef, boundary, flow, duration, depth):
    if type(depth) is not int or not 0 <= depth <= 16 or duration <= 0 or flow < 0:
        raise ValueError('bounded guard depth, positive duration and nonnegative flow required')
    accepted = []; rejected = None; visited = 0
    def visit(a, b, level):
        nonlocal rejected, visited
        visited += 1
        co, do = bounds(c, initial_mass, mass, temperature, state, coef, boundary, flow, a, b)
        if passing(co, do, bool(flow)):
            accepted.append({'local_time_exact': [str(a), str(b)], 'margins': pack(co, do)})
            return b
        if level == depth:
            points = []
            for t in [(a + b) / 2, b]:
                pc, pd = bounds(c, initial_mass, mass, temperature, state, coef, boundary, flow, t, t)
                witnesses = ['domain:' + k for k, v in pd.items() if v.hi < 0]
                if flow:
                    witnesses += ['consumer:' + k for k, v in pc.items() if k == 'wetting' and v.hi <= 0]
                    witnesses += ['consumer:' + k for k, v in pc.items() if k != 'wetting' and v.hi < 0]
                points.append({'local_time_exact': str(t), 'margins': pack(pc, pd), 'strict_counterfactual_witnesses': witnesses})
            rejected = {'local_time_exact': [str(a), str(b)], 'margins': pack(co, do), 'points': points}
            return a
        mid = (a + b) / 2
        left = visit(a, mid, level + 1)
        return left if rejected is not None else visit(mid, b, level + 1)
    admitted = visit(F(0), duration, 0)
    return admitted, {'accepted_cells': accepted, 'rejected_leaf': rejected, 'visited_cells': visited}

def run(slot, depth, protocol):
    case = slot['case']; c = case['config']; n = ph.number; dt = n(case['sample_period_s'])
    legacy._validate(case)
    if slot['policy'] not in ('always', 'never'):
        raise ValueError('only registered always/never comparators are supported')
    if len(case['boundary']) > protocol['maximum_intervals']:
        raise ValueError('too many registered intervals')
    mass, temperature, state = initial(case); initial_mass = mass; coef = ph.coefficients(c)
    scheduled = sum((n(row['demand_kg_s']) * dt for row in case['boundary']), F(0))
    delivered = F(0); time = F(0); latched = False; closure = None; halt = None; segments = []; decisions = []
    def execute(index, offset, duration, flow, proof):
        nonlocal mass, temperature, state, delivered, time
        if not duration:
            return
        before_mass, before_T, before_state = mass, temperature, state
        thermal, final = evaluate(c, initial_mass, mass, temperature, state, coef, case['boundary'][index], flow, duration)
        if not thermal['energy_residual'].contains(0) or thermal['energy_residual'].abs().hi > F(protocol['energy_balance_absolute_cap_J']):
            raise ArithmeticError('thermal accounting enclosure failed')
        mass -= flow * duration; delivered += flow * duration; temperature = thermal['temperature']; state = final; time = index * dt + offset + duration
        segments.append({'interval_index': index, 'time_exact': [str(index * dt + offset), str(time)], 'local_duration_exact': str(duration), 'flow_kg_s_exact': str(flow), 'mass_before_kg_exact': str(before_mass), 'mass_after_kg_exact': str(mass), 'temperature_before_K': before_T.dump(), 'state_before': [v.dump() for v in before_state], 'temperature_after_K': temperature.dump(), 'state_after': [v.dump() for v in state], 'net_heat_J': thermal['net_heat'].dump(), 'outflow_enthalpy_J': thermal['outflow_enthalpy'].dump(), 'energy_change_J': thermal['energy_change'].dump(), 'energy_residual_J': thermal['energy_residual'].dump(), 'proof': proof})
    for index, boundary in enumerate(case['boundary']):
        if n(boundary['demand_kg_s']) < 0 or abs(n(boundary['time_s']) - index * dt) > F('1e-8'):
            raise ValueError('nonnegative demand on the registered clock required')
        co, do = bounds(c, initial_mass, mass, temperature, state, coef, boundary, F(0), F(0), F(0))
        if not passing(co, do, False):
            halt = {'time_exact': str(index * dt), 'reason': 'initial_domain_not_proved', 'margins': pack(co, do)}
            break
        flow = F(0) if latched or slot['policy'] == 'never' else n(boundary['demand_kg_s'])
        admitted, proof = prefix(c, initial_mass, mass, temperature, state, coef, boundary, flow, dt, depth)
        decisions.append({'interval_index': index, 'phase': 'proposed', 'flow_kg_s_exact': str(flow), 'duration_exact': str(dt), 'admitted_duration_exact': str(admitted), 'proof': proof})
        execute(index, F(0), admitted, flow, {'accepted_cells': proof['accepted_cells']})
        if admitted == dt:
            continue
        if not flow:
            halt = {'time_exact': str(index * dt + admitted), 'reason': 'zero_flow_domain_prefix_exhausted', 'rejected_leaf': proof['rejected_leaf']}
            break
        latched = True
        closure = {'time_exact': str(index * dt + admitted), 'interval_index': index, 'reason': 'proposed_positive_flow_not_proved', 'counterfactual_rejected_leaf': proof['rejected_leaf']}
        remaining = dt - admitted
        off, off_proof = prefix(c, initial_mass, mass, temperature, state, coef, boundary, F(0), remaining, depth)
        decisions.append({'interval_index': index, 'phase': 'latched_zero', 'flow_kg_s_exact': '0', 'duration_exact': str(remaining), 'admitted_duration_exact': str(off), 'proof': off_proof})
        execute(index, admitted, off, F(0), {'accepted_cells': off_proof['accepted_cells']})
        if off != remaining:
            halt = {'time_exact': str(index * dt + admitted + off), 'reason': 'zero_flow_domain_prefix_exhausted', 'rejected_leaf': off_proof['rejected_leaf']}
            break
    complete = halt is None and time == len(case['boundary']) * dt
    unmet = scheduled - delivered
    if unmet < 0 or mass != initial_mass - delivered:
        raise ArithmeticError('closed scheduled/outflow ledger failed')
    service = 'PASS' if unmet <= F(protocol['delivery_tolerance_kg']) else 'FAIL'
    return {'slot_id': slot['slot_id'], 'guard_depth': depth, 'policy': slot['policy'], 'scheduled_mass_kg_exact': str(scheduled), 'delivered_mass_kg_exact': str(delivered), 'unmet_mass_kg_exact': str(unmet), 'initial_mass_kg_exact': str(initial_mass), 'final_mass_kg_exact': str(mass), 'modeled_until_s_exact': str(time), 'scheduled_until_s_exact': str(len(case['boundary']) * dt), 'domain_trajectory_complete': complete, 'domain_status': 'PASS' if complete else 'INDETERMINATE', 'service_status': service, 'supply_status': service if complete else 'INDETERMINATE', 'closure': closure, 'domain_halt': halt, 'segments': segments, 'decisions': decisions, 'executed_constraint_violations': 0, 'physical_delivery_validated': False, 'physical_validation': False}
