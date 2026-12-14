"""Exact command variation, closure norm bounds and uniform pressure tails."""
from fractions import Fraction as Q
from math import isqrt
from functools import lru_cache


def val(p, t):
    return sum(a*t**i for i, a in enumerate(p))


def integ(p, a, b):
    return sum(v*(b**(i+1)-a**(i+1))/(i+1) for i, v in enumerate(p))


def command(shape):
    L, T = Q(shape['L']), Q(shape['duration'])
    pulses = [(Q(d), Q(w)) for d, w in shape['pulses']]
    span = L if shape['kind'] == 'BOX' else 2*L if shape['kind'] == 'TRIANGLE' else None
    if span is None or L <= 0 or not pulses or min(d for d, w in pulses) < 0 or max(d for d, w in pulses)+span != T:
        raise ValueError('complete prescribed command domain')
    knots = sorted({Q(0), T}|{d+j*L for d, w in pulses for j in range(2 if shape['kind'] == 'BOX' else 3)})
    cells = []
    mass = moment = W = Q(0)
    for a, b in zip(knots, knots[1:]):
        mid = (a+b)/2
        k = [Q(0), Q(0)]
        for d, w in pulses:
            if shape['kind'] == 'BOX':
                if d < mid < d+L:
                    k[0] += w/L
            else:
                for j, weight in enumerate([1, -2, 1]):
                    if mid > d+j*L:
                        k[0] -= w*weight*(d+j*L)/(L*L)
                        k[1] += w*weight/(L*L)
        if min(val(k, a), val(k, b)) < 0:
            raise ValueError('command reopens')
        flow = [1-mass+k[0]*a+k[1]*a*a/2, -k[0], -k[1]/2]
        cells.append({'left': a, 'right': b, 'density': k, 'valve_flow': flow})
        mass += integ(k, a, b)
        moment += integ([0, *k], a, b)
        W += abs(k[1])*(T*(b-a)-(b*b-a*a)/2)
    if mass != 1 or not cells or val(cells[-1]['valve_flow'], T) != 0:
        raise ValueError('unit closing density and zero final flow')
    first = val(cells[0]['density'], 0)
    W += T*abs(first)
    jumps = []
    for left, right in zip(cells, cells[1:]):
        t = left['right']
        jump = val(right['density'], t)-val(left['density'], t)
        jumps.append((t, jump))
        W += (T-t)*abs(jump)
    return {'duration': T, 'flow_time_integral': moment, 'weighted_density_variation': W, 'density_mass': mass,
        'cells': cells, 'density_jumps': jumps}


def variation(command, kappa):
    kappa = Q(kappa)
    if kappa < 0:
        raise ValueError('nonnegative common friction')
    cells, T = command['cells'], Q(command['duration'])
    first = val(cells[0]['density'], 0)-kappa
    last = val(cells[-1]['density'], T)
    total = abs(first)+abs(last)+sum(abs(jump) for t, jump in command['density_jumps'])
    for cell in cells:
        a, b = cell['left'], cell['right']
        density, flow = cell['density'], cell['valve_flow']
        f = [density[0]-kappa*flow[0], density[1]-kappa*flow[1], -kappa*flow[2]]
        points = [a, b]
        if f[2]:
            root = -f[1]/(2*f[2])
            if a < root < b:
                points.insert(1, root)
        total += sum(abs(val(f, y)-val(f, x)) for x, y in zip(points, points[1:]))
    return total


@lru_cache(maxsize=4096)
def root(x):
    x = Q(x)
    if x < 0:
        raise ValueError('nonnegative norm square')
    scale = 2**80
    n = isqrt(x.numerator*scale*scale//x.denominator)
    lo = Q(n, scale)
    return [lo, lo if lo*lo == x else Q(n+1, scale)]


def envelope(state, command, rates):
    a, b = map(Q, rates)
    E, F, D, J = [Q(state[n]) for n in ['energy', 'gradient_energy', 'primitive_Poincare_D', 'inertance_J']]
    if not 0 <= a <= b or min(E, F) < 0 or min(D, J) <= 0 or J != 1:
        raise ValueError('normalized source/rate domain')
    T, I, W = [Q(command[n]) for n in ['duration', 'flow_time_integral', 'weighted_density_variation']]
    se, sg = root(2*E), root(2*F)
    values = command.get('forcing_variation_by_rate')
    get_variation = (lambda x: Q(values[str(x)])) if values is not None else (lambda x: variation(command, x))
    vs = [get_variation(x) for x in [a, b]]
    if get_variation(Q(0))**2 < 2*F:
        raise ValueError('old generator exceeds command-variation premise')
    state_error, graph_error = b*T, b*(W+2)
    slo, shi = max(Q(0), se[0]-state_error), min(se[1]+state_error, 1+b*I)
    glo, ghi = max(Q(0), sg[0]-graph_error), min(sg[1]+graph_error, max(vs))
    if b == 0:
        Elow = Ehigh = E
        Glow = Ghigh = F
    else:
        Elow, Ehigh, Glow, Ghigh = slo*slo/2, shi*shi/2, glo*glo/2, ghi*ghi/2
    delta = min(x/(2+x*x*D) for x in [a, b])
    return {'source_state_norm_interval': se, 'source_generator_norm_interval': sg,
        'state_difference_norm_upper': state_error, 'generator_difference_norm_upper': graph_error,
        'closure_energy_interval': [Elow, Ehigh], 'closure_generator_energy_interval': [Glow, Ghigh],
        'forcing_variation_endpoints': vs, 'energy_decay_rate_lower': 2*delta/3,
        'pressure_squared_exponential_prefactor': 12*J*(Ghigh+b*b*Ehigh),
        'actual_closure_proven_nonzero_for_all_rates': Elow > 0 or Glow > 0,
        'actual_closure_proven_zero_for_all_rates': Ehigh == 0}


def tail(proof, cap):
    cap = Q(cap)
    B, rho = Q(proof['pressure_squared_exponential_prefactor']), Q(proof['energy_decay_rate_lower'])
    if cap < 0 or B < 0 or rho <= 0:
        raise ValueError('positive-rate pressure-tail domain')
    if proof['actual_closure_proven_zero_for_all_rates']:
        return {'status': 'IDENTICALLY_ZERO', 'sufficient_dyadic_step': 0, 'sufficient_elapsed_time': Q(0)}
    if cap == 0:
        return {'status': 'NO_IDENTICALLY_ZERO_FUTURE_TAIL' if proof['actual_closure_proven_nonzero_for_all_rates'] else 'ACTUAL_EXTINCTION_UNRESOLVED',
            'sufficient_dyadic_step': None, 'sufficient_elapsed_time': None}
    n = max(0, (B/(cap*cap)).numerator.bit_length()-(B/(cap*cap)).denominator.bit_length())
    while B >= 2**n*cap*cap:
        n += 1
        if n > 4096:
            raise ValueError('dyadic horizon cap')
    return {'status': 'UNIFORM_EVENTUAL_CAP_CERTIFIED', 'sufficient_dyadic_step': n, 'sufficient_elapsed_time': Q(n)/rho}
