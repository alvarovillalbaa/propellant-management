"""Exact field integrals and conservative uniform pressure-settling bounds."""
from fractions import Fraction as Q


def product(a, b):
    out = [Q(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def integral(poly, a, b):
    return sum((v*(b**(i+1)-a**(i+1))/(i+1) for i, v in enumerate(poly)), Q(0))


def at(poly, x):
    return sum((v*x**i for i, v in enumerate(poly)), Q(0))


def field_state(row, body):
    for key in ['state_id', 'profile_id', 'point_id', 'actual_geometry']:
        if body[key] != row[key]:
            raise ValueError('field identity:'+key)
    g = row['actual_geometry']
    a, b, z1, z2 = [Q(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    if min(a, b, z1, z2) <= 0 or a*z1+b*z2 != 1 or len(body['sections']) != 2 or Q(body['actual_inertance']) != 1:
        raise ValueError('positive normalized geometry')
    Ep = Eq = F = cross = Q(0)
    last = None
    cells = 0
    for j, (section, length, z) in enumerate(zip(body['sections'], [a, b], [z1, z2], strict=True), 1):
        if section['section'] != j or Q(section['length']) != length or Q(section['Z']) != z:
            raise ValueError('complete section identity')
        cursor = Q(0)
        for cell in section['cells']:
            lo, hi = map(Q, [cell['start'], cell['end']])
            p, flow = [list(map(Q, cell[k])) for k in ['p', 'Q']]
            if lo != cursor or hi <= lo or len(p) != 3 or len(flow) != 3:
                raise ValueError('complete quadratic partition')
            begin = at(p, lo), at(flow, lo)
            if (last is None and begin[0] != 0) or (last is not None and begin != last):
                raise ValueError('reservoir/interface/H1 traces')
            dp, dq = [p[1], 2*p[2]], [flow[1], 2*flow[2]]
            Ep += integral(product(p, p), lo, hi)/(2*z)
            Eq += z*integral(product(flow, flow), lo, hi)/2
            F += integral(product(dp, dp), lo, hi)/(2*z)+z*integral(product(dq, dq), lo, hi)/2
            cross += integral(product(dp, flow), lo, hi)
            last = at(p, hi), at(flow, hi)
            cursor = hi
            cells += 1
        if cursor != length:
            raise ValueError('whole section coverage')
    E = Ep+Eq
    if last is None or last[1] != 0 or E != Q(row['energy']) or E != Q(body['energy']) or 2*E != Q(body['energy_fraction']) or F != Q(row['gradient_energy']):
        raise ValueError('closed valve/old energy and gradient')
    if Q(body['time']) != Q(row['closure_witness']['closure_time']) or cross*cross > 4*F*Eq:
        raise ValueError('source origin/cross Cauchy bound')
    return {'energy': E, 'pressure_energy_at_closure': Ep, 'flow_energy_at_closure': Eq,
        'gradient_energy': F, 'pressure_flow_cross': cross, 'inertance_J': Q(1),
        'pressure_weight_H': a/z1+b/z2, 'primitive_Poincare_D': (a*a+b*b)/2+(z1/z2)*a*b, 'field_cells': cells}


def envelope(state, rates):
    low, high = map(Q, rates)
    E, F, cross, Eq, J, D = [Q(state[k]) for k in ['energy', 'gradient_energy', 'pressure_flow_cross', 'flow_energy_at_closure', 'inertance_J', 'primitive_Poincare_D']]
    if not 0 <= low <= high or min(E, F, Eq) < 0 or min(J, D) <= 0 or cross*cross > 4*F*Eq:
        raise ValueError('friction/state domain')
    gs = [F+k*cross+k*k*Eq for k in [low, high]]
    if min(gs) < 0:
        raise ValueError('initial damped-generator energy')
    delta = min(k/(2+k*k*D) for k in [low, high])
    return {'rate_family': 'LOSSLESS' if high == 0 else 'STRICTLY_DAMPED' if low > 0 else 'INCLUDES_ZERO',
        'delta_lower': delta, 'energy_decay_rate_lower': 2*delta/3,
        'initial_generator_energy_endpoints': gs, 'initial_generator_energy_upper': max(gs),
        'pressure_squared_exponential_prefactor': 12*J*(max(gs)+high*high*E), 'energy_prefactor': 3}


def tail(state, proof, cap, old_upper4):
    E, H, c, B, rho, upper = map(Q, [state['energy'], state['pressure_weight_H'], cap,
        proof['pressure_squared_exponential_prefactor'], proof['energy_decay_rate_lower'], old_upper4])
    if min(E, c, B, rho, upper) < 0 or H <= 0:
        raise ValueError('tail-cap domain')
    out = {'status': None, 'sufficient_dyadic_step': None, 'sufficient_elapsed_time': None, 'tail_pressure_squared_upper': None}
    if E == 0:
        out.update(status='IDENTICALLY_ZERO', sufficient_dyadic_step=0, sufficient_elapsed_time=Q(0), tail_pressure_squared_upper=Q(0))
    elif c == 0:
        out['status'] = 'NO_IDENTICALLY_ZERO_FUTURE_TAIL'
    elif rho > 0:
        ratio = B/(c*c)
        n = max(0, ratio.numerator.bit_length()-ratio.denominator.bit_length())
        while B >= (1 << n)*c*c:
            n += 1
            if n > 4096:
                raise ValueError('dyadic search cap')
        if n > 0 and B < (1 << (n-1))*c*c:
            raise ValueError('least sufficient dyadic step')
        out.update(status='UNIFORM_EVENTUAL_CAP_CERTIFIED', sufficient_dyadic_step=n,
            sufficient_elapsed_time=Q(n)/rho, tail_pressure_squared_upper=B/(1 << n))
    elif proof['rate_family'] == 'INCLUDES_ZERO':
        out['status'] = 'MIXED_RATE_EVENTUAL_CAP_REFUTED_BY_LOSSLESS_MEMBER' if E/H > c*c else 'MIXED_RATE_EVENTUAL_CAP_UNRESOLVED'
    elif upper <= c**4:
        out.update(status='LOSSLESS_ALL_TIME_CAP_CERTIFIED', sufficient_elapsed_time=Q(0))
    elif E/H > c*c:
        out['status'] = 'LOSSLESS_RECURRENT_CAP_VIOLATION'
    else:
        out['status'] = 'LOSSLESS_EVENTUAL_CAP_UNRESOLVED'
    return out
