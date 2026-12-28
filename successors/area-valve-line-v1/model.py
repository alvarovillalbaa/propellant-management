"""Integer-root enclosures for nonlinear area-valve characteristic reflection."""
from fractions import Fraction as Q
from math import isqrt

SCALE = 1 << 40


def fixed(value):
    value = Q(value)*SCALE
    if value.denominator != 1:
        raise ValueError('not on declared dyadic lattice')
    return value.numerator


def root(H, A, R):
    if H <= 0 or not 0 <= A <= SCALE:
        raise ValueError('head/area domain')
    if A == 0:
        return [0, 0]
    if H+R < 0:
        raise ValueError('no forward root')
    D = A**4+4*H*A*A*(H+R)
    lo = (isqrt(D)-A*A)//(2*H)
    residual = H*lo*lo+A*A*lo-A*A*(H+R)
    if lo < 0 or residual > 0:
        raise ValueError('integer quadratic root')
    hi = lo+int(residual != 0)
    if H*hi*hi+A*A*hi-A*A*(H+R) < 0:
        raise ValueError('upper root')
    return [lo, hi]


def boundary(H, area, incoming):
    L, U = incoming; B, A = area
    if L > U or B > A or not 0 <= B <= A <= SCALE:
        raise ValueError('interval domain')
    if A and H+L < 0:
        raise ValueError('forward head not certified')
    corners = [root(H, b, r) for r, b in ((L, B), (L, A), (U, B), (U, A))]
    c00, c01, c10, c11 = corners
    low = min(L-2*c01[1], U-2*c11[1])
    if A and 4*H*L <= 3*A*A-4*H*H <= 4*H*U:
        low = min(low, (-4*H*H-A*A)//(4*H))
    return {'R': list(incoming), 'a': list(area), 'corner_q': corners,
            'q': [c00[0], c11[1]], 'p': [L-c01[1], U-c10[0]],
            'S': [low, max(L-2*c00[0], U-2*c10[0])]}


def area_at(t, gamma):
    return 0 if gamma == 0 else fixed(max(Q(0), 1-Q(t)/gamma))


def segment(H, gamma, left, right):
    """Local non-grid cover used only for the declared residual certificate."""
    if right <= 0:
        return [-SCALE, -SCALE]
    if left < 0:
        raise ValueError('split at initial wavefront')
    previous = segment(H, gamma, left-2, right-2)
    return boundary(H, [area_at(right, gamma), area_at(left, gamma)], [-previous[1], -previous[0]])['S']


def square_interval(pair):
    lo, hi = pair
    return [0 if lo <= 0 <= hi else min(lo*lo, hi*hi), max(lo*lo, hi*hi)]


def energy(cells, at, N):
    end = int(Q(at)*N); total = [0, 0]
    for i in range(end-2*N, end):
        pair = [-SCALE, -SCALE] if i < 0 else cells[i]['S']
        squared = square_interval(pair)
        for k in (0, 1):
            total[k] += squared[k]
    return [str(Q(v, 2*N*SCALE*SCALE)) for v in total]


def work(cells, at, N):
    total = [0, 0]
    for c in cells[:int(Q(at)*N)]:
        products = [p*q for p in c['p'] for q in c['q']]
        total[0] += min(products); total[1] += max(products)
    return [str(Q(2*v, N*SCALE*SCALE)) for v in total]


def point_nodes(H, gamma, N, count):
    nodes = []
    for i in range(count+1):
        previous = [-SCALE, -SCALE] if i < 2*N else nodes[i-2*N]['S']
        a = area_at(Q(i, N), gamma)
        nodes.append(boundary(H, [a, a], [-previous[1], -previous[0]]))
    return nodes


def mesh(H, gamma, N):
    count = int((gamma+4)*N); cells = []
    for i in range(count):
        previous = [-SCALE, -SCALE] if i < 2*N else cells[i-2*N]['S']
        incoming = [-previous[1], -previous[0]]
        area = [area_at(Q(i+1, N), gamma), area_at(Q(i, N), gamma)]
        if area[1] and H+incoming[0] < 0:
            return {'status': 'FORWARD_HEAD_NOT_CERTIFIED', 'N': N, 'completed_cells': len(cells),
                    'first_unproved_cell': {'index': i, 'R': incoming, 'a': area},
                    'all_time_peak_interval_exact': None, 'closure_energy_interval_exact': None,
                    'closure_work_interval_exact': None, 'energy_plus_work_interval_exact': None,
                    'peak_node_witness': None, 'postclosure_energy_enclosures_equal': None}, cells
        cells.append(boundary(H, area, incoming))
    nodes = point_nodes(H, gamma, N, count)
    witnesses = [(min(square_interval(c['p'])) if c['p'][0] <= 0 <= c['p'][1] else min(abs(v) for v in c['p']), i) for i, c in enumerate(nodes)]
    lower, index = max(witnesses)
    upper = max(abs(v) for c in cells for v in c['p'])
    stored_energy = energy(cells, gamma, N); stored_work = work(cells, gamma, N)
    balance = [str(Q(stored_energy[i])+Q(stored_work[i])) for i in (0, 1)]
    if not Q(balance[0]) <= 1 <= Q(balance[1]):
        raise ValueError('continuous energy/work enclosure')
    equal = all(energy(cells, gamma+shift, N) == stored_energy for shift in (2, 4))
    if not equal:
        raise ValueError('closed lossless energy enclosure periodicity')
    return {'status': 'CERTIFIED', 'N': N, 'completed_cells': count, 'first_unproved_cell': None,
            'all_time_peak_interval_exact': [str(Q(lower, SCALE)), str(Q(upper, SCALE))],
            'closure_energy_interval_exact': stored_energy, 'closure_work_interval_exact': stored_work,
            'energy_plus_work_interval_exact': balance, 'peak_node_witness': {'index': index, 'p': nodes[index]['p']},
            'postclosure_energy_enclosures_equal': equal}, cells


def positive_tail(H, gamma, max_halvings):
    if gamma != 4:
        return None
    for depth in range(max_halvings+1):
        delta = Q(1, 2**depth)
        pair = segment(H, gamma, gamma-delta, gamma)
        if pair[0] > 0:
            return {'status': 'STRICTLY_POSITIVE_MODEL_ENERGY', 'halvings': depth, 'tail_duration_exact': str(delta),
                    'S': pair, 'residual_energy_lower_bound_exact': str(delta*Q(pair[0], SCALE)**2/2)}
    return {'status': 'UNRESOLVED', 'halvings': max_halvings, 'tail_duration_exact': None, 'S': None,
            'residual_energy_lower_bound_exact': None}
