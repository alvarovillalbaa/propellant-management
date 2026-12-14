"""Separate density interpolation, derivative-area variation and binary roots."""
from fractions import Fraction as Q
from functools import lru_cache


def at(p, t):
    return sum(v*t**i for i, v in enumerate(p))


def command(shape):
    L, T = Q(shape['L']), Q(shape['duration'])
    pulses = [(Q(d), Q(w)) for d, w in shape['pulses']]
    kind = shape['kind']
    if kind not in ['BOX', 'TRIANGLE'] or L <= 0 or min(d for d, w in pulses) < 0:
        raise ValueError('secondary command domain')
    if max(d for d, w in pulses)+(L if kind == 'BOX' else 2*L) != T:
        raise ValueError('secondary command duration')
    knots = sorted({Q(0), T}|{d+j*L for d, w in pulses for j in range(2 if kind == 'BOX' else 3)})
    def density(t):
        return sum(w*((Q(1)/L if d < t < d+L else Q(0)) if kind == 'BOX' else
            max(Q(0), min(t-d, 2*L-(t-d)))/(L*L)) for d, w in pulses)
    cells = []
    flow, I, W = Q(1), Q(0), Q(0)
    for a, b in zip(knots, knots[1:]):
        x, y = (3*a+b)/4, (a+3*b)/4
        slope = (density(y)-density(x))/(y-x)
        intercept = density(x)-slope*x
        k = [intercept, slope]
        ka, kb = at(k, a), at(k, b)
        if min(ka, kb) < 0:
            raise ValueError('secondary command reopening')
        v = [flow+intercept*a+slope*a*a/2, -intercept, -slope/2]
        I += (b-a)*(at(v, a)+4*at(v, (a+b)/2)+at(v, b))/6
        W += abs(kb-ka)*(T-(a+b)/2)
        flow -= (b-a)*(ka+kb)/2
        cells.append({'left': a, 'right': b, 'density': k, 'valve_flow': v})
    if flow != 0:
        raise ValueError('secondary command unit mass')
    W += T*abs(at(cells[0]['density'], 0))
    jumps = []
    for left, right in zip(cells, cells[1:]):
        t = left['right']
        jump = at(right['density'], t)-at(left['density'], t)
        jumps.append((t, jump))
        W += abs(jump)*(T-t)
    return {'duration': T, 'flow_time_integral': I, 'weighted_density_variation': W, 'density_mass': Q(1),
        'cells': cells, 'density_jumps': jumps}


def variation(command, rate):
    rate = Q(rate)
    if rate < 0:
        raise ValueError('secondary nonnegative common friction')
    cells = command['cells']
    total = abs(at(cells[0]['density'], 0)-rate)+abs(at(cells[-1]['density'], command['duration']))
    total += sum(abs(jump) for t, jump in command['density_jumps'])
    for cell in cells:
        a, b, k = cell['left'], cell['right'], cell['density']
        da, db = k[1]+rate*at(k, a), k[1]+rate*at(k, b)
        if da*db >= 0:
            total += (b-a)*(abs(da)+abs(db))/2
        else:
            total += (b-a)*(da*da+db*db)/(2*(abs(da)+abs(db)))
    return total


@lru_cache(maxsize=4096)
def root(x):
    x = Q(x)
    if x < 0:
        raise ValueError('secondary nonnegative root')
    if not x:
        return [Q(0), Q(0)]
    scale = 2**112
    a, b = 0, scale
    while Q(b*b, scale*scale) < x:
        b *= 2
    while b-a > 1:
        m = (a+b)//2
        if Q(m*m, scale*scale) <= x:
            a = m
        else:
            b = m
    if Q(b*b, scale*scale) == x:
        a = b
    fine = Q(a, scale)
    lo = Q((fine*2**80).__floor__(), 2**80)
    hi = lo if lo*lo == x else lo+Q(1, 2**80)
    if not lo*lo <= x <= hi*hi:
        raise ValueError('secondary 80bit root containment')
    return [lo, hi]


def envelope(state, command, rates):
    lo, hi = map(Q, rates)
    E, F, D, J = [Q(state[n]) for n in ['energy', 'gradient_energy', 'primitive_Poincare_D', 'inertance_J']]
    if not 0 <= lo <= hi or min(E, F) < 0 or D <= 0 or J != 1:
        raise ValueError('secondary normalized source/rate domain')
    se, sg = root(2*E), root(2*F)
    values = command.get('forcing_variation_by_rate')
    vs = [Q(values[str(k)]) if values is not None else variation(command, k) for k in [lo, hi]]
    zero = Q(values['0']) if values is not None else variation(command, 0)
    if zero*zero < 2*F:
        raise ValueError('secondary lossless command-variation bound')
    error = hi*Q(command['duration'])
    graph_error = hi*(Q(command['weighted_density_variation'])+2)
    smin = max(Q(0), se[0]-error)
    smax = min(se[1]+error, 1+hi*Q(command['flow_time_integral']))
    gmin = max(Q(0), sg[0]-graph_error)
    gmax = min(sg[1]+graph_error, max(vs))
    energies = [smin*smin/2, smax*smax/2] if hi else [E, E]
    generators = [gmin*gmin/2, gmax*gmax/2] if hi else [F, F]
    rho = min(Q(2)*k/(3*(2+k*k*D)) for k in [lo, hi])
    return {'source_state_norm_interval': se, 'source_generator_norm_interval': sg,
        'state_difference_norm_upper': error, 'generator_difference_norm_upper': graph_error,
        'closure_energy_interval': energies, 'closure_generator_energy_interval': generators,
        'forcing_variation_endpoints': vs, 'energy_decay_rate_lower': rho,
        'pressure_squared_exponential_prefactor': 12*J*(generators[1]+hi*hi*energies[1]),
        'actual_closure_proven_nonzero_for_all_rates': energies[0] > 0 or generators[0] > 0,
        'actual_closure_proven_zero_for_all_rates': energies[1] == 0}


def tail(proof, cap):
    cap = Q(cap)
    B, rho = Q(proof['pressure_squared_exponential_prefactor']), Q(proof['energy_decay_rate_lower'])
    if cap < 0 or rho <= 0 or B < 0:
        raise ValueError('secondary positive pressure cap/rate')
    if proof['actual_closure_proven_zero_for_all_rates']:
        return {'status': 'IDENTICALLY_ZERO', 'sufficient_dyadic_step': 0, 'sufficient_elapsed_time': Q(0)}
    if cap == 0:
        return {'status': 'NO_IDENTICALLY_ZERO_FUTURE_TAIL' if proof['actual_closure_proven_nonzero_for_all_rates'] else 'ACTUAL_EXTINCTION_UNRESOLVED',
            'sufficient_dyadic_step': None, 'sufficient_elapsed_time': None}
    upper = 1
    while B >= 2**upper*cap*cap:
        upper *= 2
        if upper > 4096:
            raise ValueError('secondary dyadic cap')
    lower = 0
    if B < cap*cap:
        n = 0
    else:
        while upper-lower > 1:
            mid = (lower+upper)//2
            if B < 2**mid*cap*cap:
                upper = mid
            else:
                lower = mid
        n = upper
    return {'status': 'UNIFORM_EVENTUAL_CAP_CERTIFIED', 'sufficient_dyadic_step': n, 'sufficient_elapsed_time': Q(n)/rho}
