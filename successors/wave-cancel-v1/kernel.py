"""Finite cancellation waves and exact polynomial pressure/energy certificates."""
from fractions import Fraction as F
import record


def add(*items):
    return [sum((p[i] if i < len(p) else F(0)) for p in items) for i in range(max(map(len, items)))]


def scale(p, x):
    return [v * x for v in p]


def derivative(p):
    return [i * p[i] if i < len(p) else F(0) for i in range(1, 4)]


def value(p, x):
    return sum(v * x**i for i, v in enumerate(p))


def product(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def integral(p, a, b):
    return sum(v * (b**(i + 1) - a**(i + 1)) / (i + 1) for i, v in enumerate(p))


def compose(p, a, b):
    p = list(p) + [F(0)] * (3 - len(p))
    return [p[0] + p[1] * a + p[2] * a*a, b * (p[1] + 2 * p[2] * a), p[2] * b*b]


def parameters(g):
    t1, t2, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    assert min(t1, t2, z1, z2) > 0 and t1 + t2 == 1 and z1 * t1 + z2 * t2 == 1
    return t1, t2, z1, z2


def shape(g, kind):
    t1, t2, z1, z2 = parameters(g)
    r = z1 / z2
    L = F(2) if kind == 'BOX' else max(F(2), 1 + max(F(0), r - 1) * min(t1, t2))
    assert kind in ['BOX', 'TRIANGLE']
    weights = {}
    for delay, weight in [(F(0), (1 + r) / 4), (2 * t1, (1 - r) / 4), (2 * t2, (1 - r) / 4), (F(2), (1 + r) / 4)]:
        weights[delay] = weights.get(delay, F(0)) + weight
    return {'kind': kind, 'L': L, 'duration': (L if kind == 'BOX' else 2 * L) + 2,
        'geometry_sha256': record.hashlib.sha256(record.encoded(g)).hexdigest(),
        'pulses': [[t, w] for t, w in sorted(weights.items()) if w]}


def base_polynomial(s, x):
    L = F(s['L'])
    if x <= 0:
        return [F(0)] * 3
    if s['kind'] == 'BOX':
        return [F(0), 1 / L, F(0)] if x < L else [F(1), F(0), F(0)]
    if x < L:
        return [F(0), F(0), 1 / (2 * L*L)]
    if x < 2 * L:
        return [F(-1), 2 / L, -1 / (2 * L*L)]
    return [F(1), F(0), F(0)]


def base_knots(s):
    L = F(s['L'])
    return [F(0), L] if s['kind'] == 'BOX' else [F(0), L, 2 * L]


def signal(terms, s, mid):
    out = [F(0)] * 3
    for delay, coefficient in terms:
        delay, coefficient = F(delay), F(coefficient)
        out = add(out, scale(compose(base_polynomial(s, mid - delay), -delay, F(1)), coefficient))
    return out


def field_terms(g):
    a, b, z1, z2 = parameters(g)
    R = (z1 - z2) / (z1 + z2)
    K = z2 / (2 * (1 - R))
    p1 = [(F(1), F(-1), z1 / 2), (F(1), F(1), -z1 / 2)]
    q1 = [(F(1), F(-1), F(-1, 2)), (F(1), F(1), F(-1, 2))]
    u = [(b, F(1), K * R), (2 * a + b, F(1), -K)]
    v = [(b, F(-1), K), (2 * a + b, F(-1), -K * R)]
    return [(p1, q1), (u + v, [(d, m, c / z2) for d, m, c in u] + [(d, m, -c / z2) for d, m, c in v])]


def spatial_polynomial(terms, s, t, mid):
    poly, dt = [F(0)] * 3, [F(0)] * 3
    for delay, slope, coefficient in terms:
        base = base_polynomial(s, t - delay - slope * mid)
        poly = add(poly, scale(compose(base, t - delay, -slope), coefficient))
        dt = add(dt, scale(compose(derivative(base), t - delay, -slope), coefficient))
    return poly, dt


def extrema(p, a, b):
    points = [a, b]
    if len(p) > 2 and p[2]:
        root = -p[1] / (2 * p[2])
        if a < root < b:
            points.append(root)
    values = [(value(p, t), t) for t in sorted(points)]
    return min(values, key=lambda x: x[0]), max(values, key=lambda x: x[0])


def time_cells(g, s):
    t1, t2, z1, z2 = parameters(g)
    H = F(s['duration'])
    fixed = [(d + m * t2, c) for d, m, c in field_terms(g)[1][0]]
    pulses = [tuple(map(F, item)) for item in s['pulses']]
    cuts = sorted({F(0), H} | {d + k for d, c in pulses + fixed for k in base_knots(s) if 0 < d + k < H})
    result, work = [], F(0)
    min_rate, max_rate, min_flow, max_flow, maximum_p = None, None, None, None, None
    for a, b in zip(cuts, cuts[1:]):
        mid = (a + b) / 2
        fraction, p = signal(pulses, s, mid), signal(fixed, s, mid)
        q = add([F(1), F(0), F(0)], scale(fraction, F(-1)))
        rate = derivative(fraction)
        low, high = extrema(rate, a, b)
        min_rate = low if min_rate is None or low[0] < min_rate[0] else min_rate
        max_rate = high if max_rate is None or high[0] > max_rate[0] else max_rate
        low, high = extrema(q, a, b)
        min_flow = low if min_flow is None or low[0] < min_flow[0] else min_flow
        max_flow = high if max_flow is None or high[0] > max_flow[0] else max_flow
        low, high = extrema(p, a, b)
        assert low[0] >= 0
        maximum_p = high if maximum_p is None or high[0] > maximum_p[0] else maximum_p
        increment = integral(product(p, q), a, b)
        result.append({'start': a, 'end': b, 'p': p, 'Q': q, 'closing_rate': rate,
            'work_before': work, 'work_increment': increment})
        work += increment
    assert work == F(1, 2)
    admissible = min_rate[0] >= 0
    assert not admissible or min_flow[0] == 0 and max_flow[0] == 1
    return result, {'minimum_closing_rate': min_rate[0], 'maximum_closing_rate': max_rate[0],
        'minimum_flow': min_flow[0], 'maximum_flow': max_flow[0], 'nonreopening': admissible,
        'status': 'NONREOPENING_MODEL_PROFILE' if admissible else 'SIGNED_RATE_REOPENING_DIAGNOSTIC',
        'valve_peak': maximum_p[0], 'valve_peak_time': maximum_p[1], 'complete_closure_work': work}


def work_at(cells, t):
    return sum(integral(product(c['p'], c['Q']), c['start'], min(t, c['end'])) for c in cells if t > c['start'])


def pressure_certificate(g, s):
    a, b, z1, z2 = parameters(g)
    R, L = (z1 - z2) / (z1 + z2), F(s['L'])
    K = z2 / (2 * (1 - R))
    regions = []
    parts = [(1, F(0), a, [F(0), z1, F(0)], [F(0), F(0), z1 / 2])]
    cuts = sorted({F(0), b} | ({a} if a < b else set()))
    for low, high in zip(cuts, cuts[1:]):
        sign = F(1) if (low + high) / 2 <= a else F(-1)
        moment = [K * a*a * (1 + sign * R), 2 * K * a * (1 - sign * R), K * (1 + sign * R)]
        parts.append((2, low, high, [z1 * a, z2, F(0)], moment))
    for section, low, high, mass, moment in parts:
        bound = scale(mass, 1 / L)
        if s['kind'] == 'TRIANGLE':
            bound = add(bound, scale(moment, -1 / (L*L)))
        derivative_lower = min(value(derivative(bound), low), value(derivative(bound), high))
        assert derivative_lower >= 0
        regions.append({'section': section, 'start': low, 'end': high, 'kernel_mass': mass,
            'kernel_first_absolute_moment': moment, 'point_time_maximum': bound, 'radial_derivative_lower': derivative_lower})
    peak = value(regions[-1]['point_time_maximum'], b)
    time = L / 2 + 1 if s['kind'] == 'BOX' else L + 1
    return {'regions': regions, 'global_pressure_peak': peak, 'attaining_time': time, 'attaining_section': 2,
        'attaining_coordinate': b, 'all_time_and_whole_line': True, 'nonnegative_pressure': True}


def snapshot(g, s, t, label, cells):
    a, b, z1, z2 = parameters(g)
    energy, sections = F(0), []
    for j, (length, z, terms) in enumerate(zip([a, b], [z1, z2], field_terms(g), strict=True), 1):
        pp, qq = terms
        cuts = {F(0), length}
        for d, m, c in pp + qq:
            for k in base_knots(s):
                x = (t - d - k) / m
                if 0 < x < length:
                    cuts.add(x)
        cuts = sorted(cuts)
        parts = []
        for low, high in zip(cuts, cuts[1:]):
            mid = (low + high) / 2
            p, pt = spatial_polynomial(pp, s, t, mid)
            q, qt = spatial_polynomial(qq, s, t, mid)
            q = add(q, [F(1), F(0), F(0)])
            assert not any(add(pt, scale(derivative(q), z))) and not any(add(scale(qt, z), derivative(p)))
            e = (integral(product(p, p), low, high) / z + z * integral(product(q, q), low, high)) / 2
            energy += e
            parts.append({'start': low, 'end': high, 'p': p, 'Q': q, 'p_t': pt, 'Q_t': qt, 'energy': e})
        sections.append({'section': j, 'length': length, 'Z': z, 'cells': parts})
    work = work_at(cells, t)
    assert energy + work == F(1, 2)
    if t >= F(s['duration']):
        assert energy == 0 and all(not any(c['p'] + c['Q']) for sec in sections for c in sec['cells'])
    return {'label': label, 'time': t, 'sections': sections}, {'label': label, 'time': t, 'energy': energy,
        'boundary_work': work, 'energy_work_residual': F(0), 'spatial_cells': sum(len(sec['cells']) for sec in sections)}


def analyze(g, s, protocol):
    parameters(g)
    assert s['geometry_sha256'] == record.hashlib.sha256(record.encoded(g)).hexdigest(), 'matched geometry required'
    assert record.encoded(s) == record.encoded(shape(g, s['kind'])), 'registered shape recipe'
    cells, command = time_cells(g, s)
    certificate = pressure_certificate(g, s)
    assert command['valve_peak'] == certificate['global_pressure_peak']
    t = F(certificate['attaining_time'])
    witness = next(c for c in cells if c['start'] <= t <= c['end'])
    assert value(witness['p'], t) == certificate['global_pressure_peak']
    H = F(s['duration'])
    bodies, summaries = [], []
    for label, time in zip(protocol['snapshots'], [F(0), H / 4, H / 2, 3 * H / 4, H, H + 1, H + 2], strict=True):
        body, summary = snapshot(g, s, time, label, cells)
        bodies.append(body)
        summaries.append(summary)
    t1, t2, z1, z2 = parameters(g)
    R, K = (z1 - z2) / (z1 + z2), z2 / (2 * (1 - (z1 - z2) / (z1 + z2)))
    kernels = {'C': [[t2, z1 / 2]], 'D': [[t2, K * R], [t2 + 2 * t1, -K]]}
    kernels = {k: [p for p in v if p[1]] for k, v in kernels.items()}
    profile_id = g['geometry_id'] + ':' + s['kind']
    payload = {'profile_id': profile_id, 'geometry': g, 'shape': s, 'finite_interface_kernels': kernels,
        'time_cells': cells, 'pressure_certificate': certificate, 'snapshots': bodies}
    report = {'profile_id': profile_id, 'geometry_id': g['geometry_id'], 'shape': s, 'command': command,
        'global_pressure_peak': certificate['global_pressure_peak'], 'pressure_peak_time': certificate['attaining_time'],
        'all_time_whole_line_peak': True, 'snapshots': summaries, 'residual_energy': F(0),
        'all_later_fields_identically_zero': True, 'pressure_caps': [{'cap': v, 'within_model_cap': certificate['global_pressure_peak'] <= F(v),
            'nonreopening_design_eligible': command['nonreopening']} for v in protocol['pressure_caps']]}
    return report, payload
