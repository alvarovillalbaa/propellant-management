"""Exact density variation and whole-box pressure; no old wave solver import."""
from fractions import Fraction as Q
from itertools import product


def density(shape):
    L = Q(shape['L'])
    assert L > 0 and shape['kind'] in ['BOX', 'TRIANGLE']
    events = {}
    for delay, weight in shape['pulses']:
        d, w = Q(delay), Q(weight)
        assert d >= 0
        jumps = [(d, w/L), (d+L, -w/L)] if shape['kind'] == 'BOX' else [(d, w/L**2), (d+L, -2*w/L**2), (d+2*L, w/L**2)]
        for at, amount in jumps:
            events[at] = events.get(at, Q(0))+amount
    knots = sorted(events)
    assert knots[0] == 0 and knots[-1] == Q(shape['duration'])
    current = slope = mass = variation = Q(0)
    rows = []
    for i, at in enumerate(knots):
        if shape['kind'] == 'BOX':
            current += events[at]
            variation += abs(events[at])
        else:
            slope += events[at]
        if i == len(knots)-1:
            break
        end = knots[i+1]
        width = end-at
        assert min(current, current+slope*width) >= 0
        rows.append({'left': at, 'right': end, 'value_left': current, 'slope': slope})
        mass += current*width+slope*width**2/2
        if shape['kind'] == 'TRIANGLE':
            variation += abs(slope)*width
        current += slope*width
    assert current == slope == 0 and mass == 1
    return {'kind': shape['kind'], 'L': L, 'duration': Q(shape['duration']),
            'mass': mass, 'nonnegative': True, 'extended_derivative_TV': variation, 'segments': rows}


def translation(kind, derivative, distance, L):
    assert distance >= 0 and L > 0
    if derivative:
        return (Q(0) if distance == 0 else 4/L) if kind == 'BOX' else 4*min(distance, L)/L**2
    return 2*min(Q(1), distance/L) if kind == 'BOX' else (2*distance/L-distance**2/(2*L**2) if distance <= 2*L else Q(2))


def errors(geometry, radii):
    eT, etheta, er = map(Q, radii)
    theta = Q(geometry['t1'])
    ratio = Q(geometry['Z1'])/Q(geometry['Z2'])
    assert Q(geometry['t1'])+Q(geometry['t2']) == 1
    assert min(eT, etheta, er) >= 0 and eT < 1 and er < 1 and 0 < theta-etheta <= theta+etheta < 1
    return theta, ratio, [theta*eT+etheta*(1+eT), (1-theta)*eT+etheta*(1+eT), eT]


def mismatch(geometry, shape, radii, derivative=False):
    theta, ratio, shifts = errors(geometry, radii)
    L, er = Q(shape['L']), Q(radii[2])
    norms = [translation(shape['kind'], derivative, 2*x, L) for x in shifts]
    total = ratio*er*(2/L if derivative else 1)+abs(1-ratio)/4*(norms[0]+norms[1])+(1+ratio)/4*norms[2]
    return total, shifts, norms


def impedance(geometry, radii):
    theta, ratio, _ = errors(geometry, radii)
    eT, etheta, er = map(Q, radii)
    cards = []
    for T, t, r in product([1-eT, 1+eT], [theta-etheta, theta+etheta], [ratio*(1-er), ratio*(1+er)]):
        cards.append((max(r, Q(1))/(T*(r*t+1-t)), (T, t, r)))
    upper = max(value for value, _ in cards)
    corner = min(corner for value, corner in cards if value == upper)
    return upper, corner


def decision(upper4, lower, cap):
    if upper4 <= cap**4:
        return 'CERTIFIED_CONTINUOUS_BOX_ALL_TIME'
    if lower > cap:
        return 'REFUTED_AT_REGISTERED_CLOSURE'
    return 'UNRESOLVED'


def bound(geometry, shape, radii, variation):
    d0, deviations, shifts0 = mismatch(geometry, shape, radii)
    d1, _, shifts1 = mismatch(geometry, shape, radii, derivative=True)
    energy = min(Q(1), d0*d0)
    gradient = min(variation**2, d1*d1)
    zmax, corner = impedance(geometry, radii)
    candidate_gradient = gradient**2
    candidate_interpolation = 4*zmax*zmax*energy*gradient
    upper = min(candidate_gradient, candidate_interpolation)
    coarse = min(variation**4, 4*zmax*zmax*energy*variation**2)
    assert upper <= coarse
    return {'component_delay_errors': [2*x for x in deviations], 'ordinary_translation_bounds': shifts0,
            'derivative_translation_bounds': shifts1, 'density_L1_difference_upper': d0,
            'derivative_measure_difference_upper': d1, 'energy_ratio_upper': energy,
            'gradient_energy_ratio_upper': gradient, 'Zmax_box_upper': zmax,
            'Zmax_attaining_corner_T_theta_r': corner,
            'gradient_pressure_fourth_upper': candidate_gradient,
            'interpolation_pressure_fourth_upper': candidate_interpolation,
            'pressure_fourth_upper': upper, 'coarse_variation_pressure_fourth_upper': coarse,
            'strict_improvement_over_coarse_variation': upper < coarse}
