"""Continuous L1 energy bounds and exact causal actual-geometry fields."""
from fractions import Fraction as F
from itertools import product as cartesian
import record
import sources

poly = sources.module('_mismatch_old_primary_poly', record.PARENT / 'kernel.py')
lattice = sources.module('_mismatch_old_primary_lattice', record.OWNER / 'successors/series-energy-v1/fields.py')


def shift_distance(kind, L, delta):
    assert L > 0 and delta >= 0
    if kind == 'BOX':
        return 2 * min(F(1), delta / L)
    assert kind == 'TRIANGLE'
    return 2 * delta / L - delta*delta / (2 * L*L) if delta < 2 * L else F(2)


def box_bound(g, shape, radii):
    eT, eTheta, er = map(F, radii)
    theta, r = F(g['t1']), F(g['Z1']) / F(g['Z2'])
    assert min(eT, eTheta, er) >= 0 and eT < 1 and er < 1 and 0 < theta - eTheta and theta + eTheta < 1
    da = theta * eT + eTheta * (1 + eT)
    db = (1 - theta) * eT + eTheta * (1 + eT)
    errors = [2 * da, 2 * db, 2 * eT]
    shifts = [shift_distance(shape['kind'], F(shape['L']), d) for d in errors]
    D = r * er + abs(1 - r) * (shifts[0] + shifts[1]) / 4 + (1 + r) * shifts[2] / 4
    return {'radii': list(map(str, radii)), 'component_delay_errors': errors, 'shift_L1_bounds': shifts,
        'rate_L1_upper': D, 'energy_ratio_upper': min(F(1), D*D)}


def aggregate(items):
    data = {}
    for key, v in items:
        data[key] = data.get(key, F(0)) + v
    return {k: v for k, v in sorted(data.items()) if v}


def histories(g, s, horizon):
    a, b, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    if not horizon:
        return {}, {}
    C, D = lattice.histories(a, b, z1, z2, horizon)
    W = [tuple(map(F, q)) for q in s['pulses']]
    return tuple(aggregate((t + delay, c * weight) for t, c in terms for delay, weight in W if t + delay <= horizon) for terms in [C, D])


def field_terms(g, s, C, D):
    a, b, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    W = [tuple(map(F, q)) for q in s['pulses']]
    pairs = []
    for section, z in [(1, z1), (2, z2)]:
        if section == 1:
            u, v = [((t + a, F(1)), -c) for t, c in C.items()], [((t + a, F(-1)), c) for t, c in C.items()]
        else:
            u = [((t, F(1)), c) for t, c in D.items()]
            v = [((t + 2 * b, F(-1)), c) for t, c in D.items()] + [((t + b, F(-1)), z2 * w) for t, w in W]
        pressure = aggregate(u + v)
        flow = aggregate([(key, c / z) for key, c in u] + [(key, -c / z) for key, c in v])
        pairs.append(([(d, m, c) for (d, m), c in pressure.items()], [(d, m, c) for (d, m), c in flow.items()]))
    return pairs


def sweep(items, s, extent, with_dt=False):
    """Sum shifted cumulative densities by exact polynomial coefficient events."""
    power = 1 if s['kind'] == 'BOX' else 2
    L = F(s['L'])
    base = [(F(0), 1 / L), (L, -1 / L)] if power == 1 else [(F(0), 1 / (2 * L*L)), (L, -1 / (L*L)), (2 * L, 1 / (2 * L*L))]
    initial, initial_dt = [F(0)] * 3, [F(0)] * 3
    events = {}
    for A, B, c in items:
        assert B
        for knot, weight in base:
            constant = A - knot
            basis = [F(0), F(1), F(0)] if power == 1 else [F(0), F(0), F(1)]
            term = poly.scale(poly.compose(basis, constant, B), c * weight)
            dt = poly.scale(poly.compose(poly.derivative(basis), constant, B), c * weight)
            if constant > 0 or constant == 0 and B > 0:
                initial, initial_dt = poly.add(initial, term), poly.add(initial_dt, dt)
            x = -constant / B
            if 0 < x < extent:
                if x not in events:
                    events[x] = ([F(0)] * 3, [F(0)] * 3)
                sign = F(1) if B > 0 else F(-1)
                events[x] = (poly.add(events[x][0], poly.scale(term, sign)), poly.add(events[x][1], poly.scale(dt, sign)))
    return initial, initial_dt, events


def cells_from(pp, qq, s, extent, flow_initial=F(1)):
    p, pt, pevents = sweep(pp, s, extent, True)
    q, qt, qevents = sweep(qq, s, extent, True)
    q = poly.add(q, [flow_initial, F(0), F(0)])
    cuts = sorted({F(0), extent} | set(pevents) | set(qevents))
    result = []
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if i:
            if a in pevents:
                p, pt = poly.add(p, pevents[a][0]), poly.add(pt, pevents[a][1])
            if a in qevents:
                q, qt = poly.add(q, qevents[a][0]), poly.add(qt, qevents[a][1])
        result.append({'start': a, 'end': b, 'p': list(p), 'Q': list(q), 'p_t': list(pt), 'Q_t': list(qt)})
    return result


def field_state(g, s, time):
    a, b, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    assert min(a, b, z1, z2) > 0 and time >= 0
    J = z1 * a + z2 * b
    C, D = histories(g, s, time)
    terms = field_terms(g, s, C, D)
    sections, energy = [], F(0)
    for section, length, z, (pp, qq) in zip([1, 2], [a, b], [z1, z2], terms, strict=True):
        cells = cells_from([(time - d, -m, c) for d, m, c in pp], [(time - d, -m, c) for d, m, c in qq], s, length)
        for cell in cells:
            lo, hi, p, q = cell['start'], cell['end'], cell['p'], cell['Q']
            assert not any(poly.add(cell['p_t'], poly.scale(poly.derivative(q), z)))
            assert not any(poly.add(poly.scale(cell['Q_t'], z), poly.derivative(p)))
            e = (poly.integral(poly.product(p, p), lo, hi) / z + z * poly.integral(poly.product(q, q), lo, hi)) / 2
            cell['energy'] = e
            energy += e
            del cell['p_t'], cell['Q_t'], cell['energy']
        sections.append({'section': section, 'length': length, 'Z': z, 'cells': cells})
    fixed_p = aggregate([(t + b, 2 * c) for t, c in D.items()] + [(F(t), z2 * F(w)) for t, w in s['pulses']])
    W = aggregate((F(t), F(w)) for t, w in s['pulses'])
    time_cells = cells_from([(-d, F(1), c) for d, c in fixed_p.items()], [(-d, F(1), -w) for d, w in W.items()], s, time) if time else []
    work, tape = F(0), record.hashlib.sha256()
    for cell in time_cells:
        increment = poly.integral(poly.product(cell['p'], cell['Q']), cell['start'], cell['end'])
        tape.update(record.encoded({k: cell[k] for k in ['start', 'end', 'p', 'Q']} | {'work_before': work, 'work_increment': increment}))
        work += increment
    assert energy >= 0 and energy + work == J / 2
    return {'time': time, 'actual_inertance': J, 'sections': sections, 'time_cell_count': len(time_cells),
        'time_coefficients_and_work_sha256': tape.hexdigest(),
        'interface_histories_through_time': {'C': list(C.items()), 'D': list(D.items())},
        'energy': energy, 'boundary_work': work, 'energy_fraction': 2 * energy / J}


def decisions(upper, lower, budgets):
    assert 0 <= lower <= upper <= 1
    return ['CERTIFIED_CONTINUOUS_BOX' if upper <= F(cap) else 'REFUTED_BY_POINT_WITNESS' if lower > F(cap) else 'UNRESOLVED' for cap in budgets]
