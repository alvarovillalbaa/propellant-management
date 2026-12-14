"""Exact finite two-delay pressure transfer, with complete affine-cell extrema."""
from fractions import Fraction as F


def validate(t1, t2, z1, z2, gamma, horizon):
    if min(t1, t2, z1, z2) <= 0 or gamma < 0 or horizon <= 0:
        raise ValueError('positive transits/impedances/horizon and nonnegative closure required')


def normalize(t1, t2, ratio, reverse=False):
    if min(t1, t2, ratio) <= 0:
        raise ValueError('invalid source acoustic card')
    total = t1+t2; a, b = t1/total, t2/total
    z2 = 1/(ratio*a+b); z1 = ratio*z2
    return (b, a, z2, z1) if reverse else (a, b, z1, z2)


def kernel(t1, t2, z1, z2, horizon):
    validate(t1, t2, z1, z2, F(0), horizon)
    d1, d2 = 2*t1, 2*t2; r = (z1-z2)/(z1+z2)
    h, terms = {}, {}
    numerator = {(0, 0): F(1), (1, 0): -r, (0, 1): r, (1, 1): F(-1)}
    for n in range(int(horizon//d1)+1):
        for m in range(int((horizon-n*d1)//d2)+1):
            value = r*h.get((n-1, m), 0)+r*h.get((n, m-1), 0)-h.get((n-1, m-1), 0)+numerator.get((n, m), 0)
            h[n, m] = value
            when = n*d1+m*d2
            terms[when] = terms.get(when, F(0))+z2*value
    return [(t, v) for t, v in sorted(terms.items()) if v]


def closure(t, gamma, side='RIGHT'):
    if gamma == 0:
        return F(int(t > 0 or t == 0 and side == 'RIGHT'))
    return min(F(1), max(F(0), t/gamma))


def pressure(terms, t, gamma, side='RIGHT'):
    return sum((value*closure(t-when, gamma, side) for when, value in terms), F(0))


def trace(terms, gamma, horizon):
    if gamma < 0 or horizon <= 0 or not terms or terms[0][0] != 0:
        raise ValueError('trace domain')
    knots = {F(0), horizon}
    for when, value in terms:
        if 0 <= when <= horizon:
            knots.add(when)
        if gamma and 0 <= when+gamma <= horizon:
            knots.add(when+gamma)
    knots = sorted(knots); cells = []; candidates = []
    for a, b in zip(knots, knots[1:]):
        pa = pressure(terms, a, gamma); pb = pressure(terms, b, gamma, 'LEFT')
        slope = (pb-pa)/(b-a)
        cells.append({'start': str(a), 'end': str(b), 'start_right': str(pa), 'end_left': str(pb), 'slope': str(slope)})
        candidates += [(pa, a, 'RIGHT'), (pb, b, 'LEFT')]
    final = pressure(terms, horizon, gamma)
    candidates.append((final, horizon, 'RIGHT'))
    low = min(v[0] for v in candidates); high = max(v[0] for v in candidates)
    def witness(target):
        v, t, side = next(c for c in candidates if c[0] == target)
        return {'time': str(t), 'side': side, 'value': str(v)}
    return {'cells': cells, 'horizon_right': str(final), 'minimum': str(low), 'maximum': str(high),
            'minimum_witness': witness(low), 'maximum_witness': witness(high), 'absolute_peak': str(max(abs(low), abs(high)))}


def case(t1, t2, z1, z2, gamma, horizon):
    validate(t1, t2, z1, z2, gamma, horizon)
    terms = kernel(t1, t2, z1, z2, horizon)
    return {'t1': str(t1), 't2': str(t2), 'Z1': str(z1), 'Z2': str(z2), 'gamma': str(gamma), 'horizon': str(horizon),
            'total_transit': str(t1+t2), 'inertance': str(z1*t1+z2*t2), 'reflection_from2': str((z1-z2)/(z1+z2)),
            'pressure_impulses': [[str(t), str(v)] for t, v in terms], **trace(terms, gamma, horizon)}
