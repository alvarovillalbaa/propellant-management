"""Finite closing ramps at inherited command times; no controller retuning."""
from decimal import Decimal as D
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import json
from upstream import I, DOWN, UP, physics as ph


def atan_point(x):
    if not D(0) <= x <= D('0.25'):
        raise ValueError('registered arctangent domain exceeded')
    if not x:
        return I(0)
    v = I(x); power = v; total = v
    for j in range(1, 49):
        power *= -v.square()
        total += power / (2 * j + 1)
    error = (power.abs() * v.square() / 99).hi
    return total + I(error.copy_negate(), error)


@lru_cache(maxsize=32768)
def reciprocal_mass_integral(mass, flow, closing_rate, time):
    """Integral of 1/(m0-q0*t+r*t²/2); exact coefficients, directed bounds."""
    mass, flow, closing_rate, time = map(F, (mass, flow, closing_rate, time))
    if mass <= 0 or flow < 0 or closing_rate <= 0 or time < 0 or closing_rate * time > flow:
        raise ValueError('positive inventory/ramp rate and nonnegative closing flow required')
    removed = flow * time - closing_rate * time * time / 2
    if removed > mass / 20:
        raise ValueError('registered short-ramp depletion domain exceeded')
    if not time:
        return I(0)
    discriminant = 2 * mass * closing_rate - flow * flow
    if discriminant <= 0:
        raise ValueError('positive quadratic mass discriminant required')
    root = I(discriminant).sqrt()
    argument = time * root / (2 * mass - flow * time)
    angle = I(atan_point(argument.lo).lo, atan_point(argument.hi).hi)
    return 2 * angle / root


def ramp_temperature(mass, temperature, flow, closing_rate, heat, UA, ambient, cp, time):
    J = reciprocal_mass_integral(mass, flow, closing_rate, time)
    T0 = I(temperature); drive = I(heat) - UA * (T0 - ambient)
    if drive.lo == drive.hi == 0:
        return T0
    return T0 + heat * J / cp if not UA else T0 + drive / UA * (1 - (-UA * J / cp).exp())


def state_at(c, mass, temperature, state, coef, boundary, flow, closing_rate, time):
    n = ph.number; target = -n(c['geometry']['length_m']) * n(boundary['acceleration_x_m_s2']) / (2 * ph.G)
    final = ph.oscillate(state, coef, target, time)
    if closing_rate:
        temp = ramp_temperature(mass, temperature, flow, closing_rate, n(boundary['heat_W']), n(c['UA_W_K']), n(boundary['ambient_temperature_K']), n(c['fluid']['heat_capacity_J_kgK']), time)
        return mass - flow * time + closing_rate * time * time / 2, temp, final
    end = ph.thermal(mass, temperature, flow, n(boundary['heat_W']), n(c['UA_W_K']), n(boundary['ambient_temperature_K']), n(c['fluid']['heat_capacity_J_kgK']), time)
    return mass - flow * time, end['temperature'], final


def pack(values):
    return {key: value.dump() for key, value in values.items()}


def segment(c, initial_mass, mass, temperature, state, coef, boundary, flow, rate, duration, start, settings):
    n = ph.number; cells = settings['constraint_cells']; heat_cells = settings['energy_cells']
    if flow < 0 or rate < 0 or duration <= 0 or rate * duration > flow:
        raise ValueError('nonnegative ramp on positive bounded segment required')
    end_mass, end_T, final = state_at(c, mass, temperature, state, coef, boundary, flow, rate, duration)
    target = -n(c['geometry']['length_m']) * n(boundary['acceleration_x_m_s2']) / (2 * ph.G)
    consumer = {}; domain = {}; co_witness = {}; do_witness = {}

    @lru_cache(None)
    def point(t):
        return state_at(c, mass, temperature, state, coef, boundary, flow, rate, t)

    def merge(aggregate, values):
        for key, v in values.items():
            aggregate[key] = I(min(aggregate[key].lo, v.lo), max(aggregate[key].hi, v.hi)) if key in aggregate else v

    for j in range(cells):
        a, b = duration * F(j, cells), duration * F(j + 1, cells)
        ma, Ta, _ = point(a); mb, Tb, _ = point(b)
        mi = I(mb, ma); Ti = I(min(Ta.lo, Tb.lo), max(Ta.hi, Tb.hi))
        eta, _ = ph.oscillate(state, coef, target, I(a, b))
        q = I(flow - rate * b, flow - rate * a)
        co, do, _ = ph.margins(c, initial_mass, mi, Ti, eta, q, q)
        if flow:
            merge(consumer, co)
        merge(domain, do)
    for j in range(2 * cells + 1):
        t = duration * F(j, 2 * cells); m, T, st = point(t); q = flow - rate * t
        co, do, _ = ph.margins(c, initial_mass, m, T, st[0], q, q)
        for key, v in do.items():
            if v.hi < 0 and key not in do_witness:
                do_witness[key] = {'global_time_exact': str(start + t), 'local_time_exact': str(t), 'margin': v.dump()}
        if q > 0:
            for key, v in co.items():
                if (v.hi <= 0 if key == 'wetting' else v.hi < 0) and key not in co_witness:
                    co_witness[key] = {'global_time_exact': str(start + t), 'local_time_exact': str(t), 'flow_kg_s_exact': str(q), 'margin': v.dump()}
    cp = n(c['fluid']['heat_capacity_J_kgK']); UA = n(c['UA_W_K']); heat = n(boundary['heat_W']); ambient = n(boundary['ambient_temperature_K'])
    Q = I(0); out = I(0)
    for j in range(heat_cells):
        a, b = duration * F(j, heat_cells), duration * F(j + 1, heat_cells)
        ma, Ta, _ = point(a); mb, Tb, _ = point(b)
        hull = I(min(Ta.lo, Tb.lo), max(Ta.hi, Tb.hi))
        Q += (heat - UA * (hull - ambient)) * (b - a)
        out += cp * hull * (ma - mb)
    delta = cp * (end_mass * end_T - mass * I(temperature)); residual = Q - out - delta
    width = UP.subtract(residual.hi, residual.lo)
    energy = 'RESOLVED' if residual.contains(0) and width <= D(settings['energy_residual_width_J']) else 'UNRESOLVED'
    return {'time_exact': [str(start), str(start + duration)], 'duration_exact': str(duration),
            'flow_start_kg_s_exact': str(flow), 'closing_rate_kg_s2_exact': str(rate),
            'flow_end_kg_s_exact': str(flow - rate * duration), 'mass_before_kg_exact': str(mass),
            'mass_after_kg_exact': str(end_mass), 'temperature_before_K': I(temperature).dump(),
            'temperature_after_K': end_T.dump(), 'state_before': [v.dump() for v in state],
            'state_after': [v.dump() for v in final], 'consumer_status': ph.classify(consumer, co_witness, ('wetting',)) if flow else 'NOT_APPLICABLE_ZERO_FLOW',
            'domain_status': ph.classify(domain, do_witness), 'consumer_bounds': pack(consumer),
            'domain_bounds': pack(domain), 'consumer_witnesses': co_witness, 'domain_witnesses': do_witness,
            'net_heat_J': Q.dump(), 'outflow_enthalpy_J': out.dump(), 'energy_change_J': delta.dump(),
            'energy_residual_J': residual.dump(), 'energy_width_diagnostic': energy,
            'constraint_cells': cells, 'energy_cells': heat_cells}, (end_mass, end_T, final)


def active_seed(source):
    if source['closure'] is None:
        return None
    time = F(source['closure']['time_exact'])
    previous = [r for r in source['segments'] if F(r['time_exact'][1]) == time and F(r['flow_kg_s_exact']) > 0]
    return previous[-1] if previous else None


def credited_mass(flow, rate, demand, duration):
    """Exact integral min(actual positive flow, current requested flow)."""
    if min(flow, rate, demand, duration) < 0 or rate * duration > flow:
        raise ValueError('nonnegative bounded service segment required')
    actual = flow * duration - rate * duration * duration / 2
    if not rate:
        return min(flow, demand) * duration
    cut = min(duration, max(F(0), (flow - demand) / rate))
    return demand * cut + actual - flow * cut + rate * cut * cut / 2


def status(values):
    return 'FAIL' if 'FAIL' in values else 'INDETERMINATE' if 'INDETERMINATE' in values else 'PASS'


def run(slot, source, tau, settings):
    seed = active_seed(source); n = ph.number; c = slot['case']['config']; case = slot['case']; dt = n(case['sample_period_s'])
    if tau < 0:
        raise ValueError('nonnegative authored closing duration required')
    base = {'slot_id': source['slot_id'], 'guard_depth': source['guard_depth'], 'closing_duration_s_exact': str(tau),
            'source_guard_row_sha256': hashlib.sha256((json.dumps(source,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()).hexdigest(),
            'source_supply_status': source['supply_status'], 'physical_validation': False, 'operating_authority': 'none'}
    if seed is None or not tau:
        return {**base, 'mode': 'INHERITED_NO_ACTIVE_CLOSURE' if seed is None else 'INHERITED_INSTANTANEOUS',
                'source_scalars_inherited': True, 'supply_status': source['supply_status'],
                'inherited_delivered_mass_kg_exact': source['delivered_mass_kg_exact'],
                'inherited_unmet_mass_kg_exact': source['unmet_mass_kg_exact'], 'new_tail_segments': []}
    start = F(source['closure']['time_exact']); end = len(case['boundary']) * dt; deadline = start + tau
    flow0 = F(seed['flow_kg_s_exact']); rate0 = flow0 / tau; mass = F(seed['mass_after_kg_exact'])
    temperature = I(*seed['temperature_after_K']); state = tuple(I(*v) for v in seed['state_after'])
    initial_mass = F(source['initial_mass_kg_exact']); coef = ph.coefficients(c); segments = []; actual_tail = credited_tail = F(0)
    boundaries = {start, end}
    boundaries.update(i * dt for i in range(len(case['boundary']) + 1) if start < i * dt < end)
    if start < deadline < end:
        boundaries.add(deadline)
    times = sorted(boundaries)
    for a, b in zip(times, times[1:]):
        index = min(len(case['boundary']) - 1, int(a // dt)); boundary = case['boundary'][index]
        flow = max(F(0), flow0 - rate0 * (a - start)); rate = rate0 if a < deadline else F(0)
        row, final = segment(c, initial_mass, mass, temperature, state, coef, boundary, flow, rate, b - a, a, settings)
        actual = mass - final[0]; credit = credited_mass(flow, rate, n(boundary['demand_kg_s']), b - a)
        row.update(interval_index=index, actual_outflow_kg_exact=str(actual), credited_service_mass_kg_exact=str(credit))
        actual_tail += actual; credited_tail += credit; segments.append(row); mass, temperature, state = final
    before = F(source['delivered_mass_kg_exact']); credited = before + credited_tail; unmet = F(source['scheduled_mass_kg_exact']) - credited
    if unmet < 0 or mass != initial_mass - before - actual_tail:
        raise ArithmeticError('ramped mass/service ledger differs')
    domain = status([r['domain_status'] for r in segments]); consumer = status([r['consumer_status'] for r in segments if r['consumer_status'] != 'NOT_APPLICABLE_ZERO_FLOW'])
    service = 'PASS' if unmet <= F(settings['delivery_tolerance_kg']) else 'FAIL'
    supply = 'INDETERMINATE' if domain != 'PASS' else 'FAIL' if consumer == 'FAIL' or service == 'FAIL' else consumer
    return {**base, 'mode': 'PRESCRIBED_FINITE_RAMP', 'source_scalars_inherited': False,
            'command_time_s_exact': str(start), 'closing_deadline_s_exact': str(deadline), 'known_horizon_s_exact': str(end),
            'closing_complete_within_known_horizon': deadline <= end, 'final_flow_kg_s_exact': str(max(F(0), flow0 - rate0 * (end - start))),
            'inherited_precommand_outflow_kg_exact': str(before), 'additional_outflow_kg_exact': str(actual_tail),
            'credited_tail_service_mass_kg_exact': str(credited_tail), 'credited_total_service_mass_kg_exact': str(credited),
            'unmet_mass_kg_exact': str(unmet), 'uncredited_outflow_kg_exact': str(actual_tail - credited_tail),
            'final_mass_kg_exact': str(mass), 'consumer_status': consumer, 'domain_status': domain, 'service_status': service,
            'supply_status': supply, 'mathematical_continuation_not_admitted_when_domain_not_PASS': domain != 'PASS',
            'energy_width_diagnostic': 'RESOLVED' if all(r['energy_width_diagnostic'] == 'RESOLVED' for r in segments) else 'UNRESOLVED',
            'new_tail_segments': segments}
