"""Weighted virial recurrence bounds in the unchanged lossless line."""
from fractions import Fraction as Q


def geometry(g):
    a, b, z1, z2 = [Q(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    if min(a, b, z1, z2) <= 0 or a*z1+b*z2 != 1:
        raise ValueError('positive normalized geometry')
    return {'pressure_weight_H': a/z1+b/z2,
            'primitive_Poincare_D': (a*a+b*b)/2+(z1/z2)*a*b}


def window_lower(energy, H, multiplier):
    energy, H, n = map(Q, (energy, H, multiplier))
    if energy < 0 or H <= 0 or n <= 0:
        raise ValueError('window bound domain')
    return energy/H*max(Q(0), 1-1/n)


def cap_window(energy, H, cap):
    energy, H, cap = map(Q, (energy, H, cap))
    if energy < 0 or H <= 0 or cap < 0:
        raise ValueError('cap bound domain')
    if energy == 0:
        return {'status': 'IDENTICALLY_ZERO', 'window_multiplier': None, 'window_pressure_squared_lower': Q(0)}
    gap = energy-H*cap*cap
    if gap <= 0:
        return {'status': 'NOT_DECIDED_BY_ENERGY', 'window_multiplier': None, 'window_pressure_squared_lower': None}
    threshold = energy/gap
    n = threshold.numerator//threshold.denominator+1
    value = window_lower(energy, H, n)
    if not n >= 2 or not value > cap*cap or (n > 2 and window_lower(energy, H, n-1) > cap*cap):
        raise ValueError('strict finite-window multiplier')
    return {'status': 'FORCED_IN_EVERY_CERTIFIED_WINDOW', 'window_multiplier': n,
            'window_pressure_squared_lower': value}


def box_decision(upper4, closure, recurrent2, cap):
    upper4, closure, recurrent2, cap = map(Q, (upper4, closure, recurrent2, cap))
    if min(upper4, closure, recurrent2, cap) < 0:
        raise ValueError('pressure domain')
    if closure**4 > upper4 or recurrent2**2 > upper4:
        raise ValueError('new lower contradicts accepted upper')
    if upper4 <= cap**4:
        return 'CERTIFIED_CONTINUOUS_BOX_ALL_TIME'
    if closure > cap:
        return 'REFUTED_AT_REGISTERED_CLOSURE'
    if recurrent2 > cap*cap:
        return 'REFUTED_BY_RECURRENT_ENERGY_BOUND'
    return 'UNRESOLVED'
