"""Independent bisection-root and continuous characteristic-enclosure audit."""
import argparse
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as Q
import sys
import time
import records

UNIT = 2**40


def need(value, reason):
    if not value:
        raise ValueError(reason)


def integer(value):
    value = Q(value)*UNIT; need(value.denominator == 1, 'dyadic input domain')
    return value.numerator


def solve(h, a, incoming, counts):
    need(h > 0 and 0 <= a <= UNIT, 'independent head/area domain')
    if not a:
        return [0, 0]
    need(h+incoming >= 0, 'independent forward root domain')
    def residual(k):
        return h*k*k+a*a*(k-h-incoming)
    left, right = 0, h+incoming
    need(residual(left) <= 0 <= residual(right), 'independent root initial bracket')
    while right-left > 1:
        mid = (left+right)//2
        if residual(mid) <= 0:
            left = mid
        else:
            right = mid
        counts['integer_bisections'] += 1
    if residual(right) == 0:
        left = right
    elif residual(left) == 0:
        right = left
    need(residual(left) <= 0 <= residual(right) and 0 <= right-left <= 1, 'independent root sign/width')
    counts['nonzero_area_root_brackets'] += 1
    return [left, right]


def cover(h, incoming, areas, counts):
    r0, r1 = incoming; a0, a1 = areas
    need(r0 <= r1 and 0 <= a0 <= a1 <= UNIT, 'independent interval ordering')
    need(not a1 or h+r0 >= 0, 'independent open-cell domain')
    roots = [solve(h, a, r, counts) for r, a in ((r0, a0), (r0, a1), (r1, a0), (r1, a1))]
    s_candidates = [r0-2*roots[1][1], r1-2*roots[3][1]]
    turning = Q(3*a1*a1, 4*h)-h
    if a1 and r0 <= turning <= r1:
        value = -h-Q(a1*a1, 4*h); s_candidates.append(value.numerator//value.denominator)
        counts['interior_convex_minimum_controls'] += 1
    counts['boundary_covers'] += 1
    return {'R': list(incoming), 'a': list(areas), 'corner_q': roots, 'q': [roots[0][0], roots[3][1]],
            'p': [r0-roots[1][1], r1-roots[2][0]], 'S': [min(s_candidates), max(r0-2*roots[0][0], r1-2*roots[2][0])]}


def aperture(t, duration):
    return 0 if not duration else integer(max(Q(0), (duration-t)/duration))


def squares(interval):
    lo, hi = interval
    return (0 if lo <= 0 <= hi else min(lo*lo, hi*hi), max(lo*lo, hi*hi))


def stored(cells, moment, resolution):
    sums = [0, 0]; end = int(moment*resolution)
    for i in range(end-2*resolution, end):
        pair = [-UNIT, -UNIT] if i < 0 else cells[i]['S']
        vals = squares(pair)
        sums = [sums[k]+vals[k] for k in (0, 1)]
    return [str(Q(v, 2*resolution*UNIT**2)) for v in sums]


def mesh(h, duration, resolution, counts):
    cells = []; end = int((duration+4)*resolution)
    for i in range(end):
        old = [-UNIT, -UNIT] if i < 2*resolution else cells[i-2*resolution]['S']
        incoming = [-old[1], -old[0]]
        areas = [aperture(Q(i+1, resolution), duration), aperture(Q(i, resolution), duration)]
        if areas[1] and h+incoming[0] < 0:
            return {'status': 'FORWARD_HEAD_NOT_CERTIFIED', 'N': resolution, 'completed_cells': i,
                    'first_unproved_cell': {'index': i, 'R': incoming, 'a': areas},
                    'all_time_peak_interval_exact': None, 'closure_energy_interval_exact': None,
                    'closure_work_interval_exact': None, 'energy_plus_work_interval_exact': None,
                    'peak_node_witness': None, 'postclosure_energy_enclosures_equal': None}, cells
        cells.append(cover(h, incoming, areas, counts))
    nodes = []
    for i in range(end+1):
        old = [-UNIT, -UNIT] if i < 2*resolution else nodes[i-2*resolution]['S']
        a = aperture(Q(i, resolution), duration)
        nodes.append(cover(h, [-old[1], -old[0]], [a, a], counts))
    witnesses = [(0 if c['p'][0] <= 0 <= c['p'][1] else min(abs(v) for v in c['p']), i) for i, c in enumerate(nodes)]
    lower, index = max(witnesses); upper = max(abs(v) for c in cells for v in c['p'])
    energy = stored(cells, duration, resolution); flux = [0, 0]
    for c in cells[:int(duration*resolution)]:
        corners = [p*q for p in c['p'] for q in c['q']]
        flux[0] += min(corners); flux[1] += max(corners)
    work = [str(Q(2*v, resolution*UNIT**2)) for v in flux]; balance = [str(Q(energy[k])+Q(work[k])) for k in (0, 1)]
    need(Q(balance[0]) <= 1 <= Q(balance[1]), 'independent continuous balance enclosure')
    equal = all(stored(cells, duration+k, resolution) == energy for k in (2, 4))
    need(equal, 'independent closed-energy period')
    counts['continuous_energy_work_balances'] += 1
    return {'status': 'CERTIFIED', 'N': resolution, 'completed_cells': end, 'first_unproved_cell': None,
            'all_time_peak_interval_exact': [str(Q(lower, UNIT)), str(Q(upper, UNIT))], 'closure_energy_interval_exact': energy,
            'closure_work_interval_exact': work, 'energy_plus_work_interval_exact': balance,
            'peak_node_witness': {'index': index, 'p': nodes[index]['p']}, 'postclosure_energy_enclosures_equal': equal}, cells


def interval_tail(h, duration, left, right, counts):
    if right < 0 or right == 0 and duration > 0:
        return [-UNIT, -UNIT]
    need(left >= 0, 'independent initial-cell split')
    old = interval_tail(h, duration, left-2, right-2, counts)
    return cover(h, [-old[1], -old[0]], [aperture(right, duration), aperture(left, duration)], counts)['S']


def tail(h, duration, maximum, counts):
    if duration != 4:
        return None
    for depth in range(maximum+1):
        delta = Q(1, 2**depth); pair = interval_tail(h, duration, duration-delta, duration, counts)
        if pair[0] > 0:
            counts['strict_positive_energy_tail_certificates'] += 1
            return {'status': 'STRICTLY_POSITIVE_MODEL_ENERGY', 'halvings': depth, 'tail_duration_exact': str(delta), 'S': pair,
                    'residual_energy_lower_bound_exact': str(delta*Q(pair[0], UNIT)**2/2)}
    return {'status': 'UNRESOLVED', 'halvings': maximum, 'tail_duration_exact': None, 'S': None, 'residual_energy_lower_bound_exact': None}


def decimal_node(h_exact, duration, moment, counts):
    times = []; t = moment
    while t >= 0:
        times.append(t); t -= 2
    with localcontext() as ctx:
        ctx.prec = 90
        def dec(q):
            q = Q(q); return Decimal(q.numerator)/Decimal(q.denominator)
        h = dec(h_exact); s = Decimal(-1); maximum = Decimal(0)
        for t in reversed(times):
            incoming = -s; a = dec(0 if duration == 0 else max(Q(0), 1-t/duration))
            if a == 0:
                q = Decimal(0)
            else:
                need(h+incoming >= 0, 'Decimal open-node domain')
                q = 2*a*a*(h+incoming)/(a*a+(a**4+4*h*a*a*(h+incoming)).sqrt())
                maximum = max(maximum, abs(h*q*q+a*a*q-a*a*(h+incoming)))
            p = incoming-q; s = p-q
        need(maximum <= Decimal('1e-70'), 'fixed Decimal90 quadratic residual gate')
        counts['Decimal90_node_paths'] += 1
        return p, s


def verify(report, inputs, protocol, freeze, study_sha):
    began = time.monotonic(); counts = Counter()
    metadata = {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': freeze,
                'source_binding_sha256': records.sha(records.HERE/'source-binding.json'), 'fixed_point_fraction_bits': 40, 'errors': [],
                'new_measurements': 0, 'new_untouched_empirical_holdout': False, 'old_sources_or_outcomes_changed': False,
                'coupled_old_tank_or_consumer_requalified': False, 'physical_validation': False, 'operating_authority': 'none'}
    need(set(report) == set(metadata)|{'rows', 'counts'}, 'complete report fields')
    for k, v in metadata.items():
        need(type(report[k]) is type(v) and report[k] == v, 'metadata: '+k)
    definitions = [(h, g) for h in inputs['head_over_impedance_flow_exact'] for g in inputs['closure_over_transit_exact']]
    need(len(report['rows']) == len(definitions) == protocol['cases'] == 20, 'complete case schedule')
    statuses = Counter(); finest_count = positives = 0
    for row, (h, g) in zip(report['rows'], definitions, strict=True):
        need(set(row) == {'head_ratio_exact', 'closure_ratio_exact', 'status', 'meshes', 'finest_cells', 'four_transit_positive_residual'}, 'case fields')
        need((row['head_ratio_exact'], row['closure_ratio_exact'], row['status']) == (h, g, 'PASS'), 'case identity/status')
        need(len(row['meshes']) == 3, 'complete mesh schedule')
        H, gamma = integer(h), Q(g)
        for supplied, resolution in zip(row['meshes'], inputs['cells_per_transit'], strict=True):
            expected, cells = mesh(H, gamma, resolution, counts)
            need(expected == supplied, 'complete continuous mesh summary')
            if resolution == inputs['cells_per_transit'][-1]:
                need(row['finest_cells'] == cells, 'every finest root/characteristic/cell enclosure')
                finest_count += len(cells)
                if supplied['status'] == 'CERTIFIED':
                    for index in (supplied['peak_node_witness']['index'], int(gamma*resolution)):
                        p, s = decimal_node(h, gamma, Q(index, resolution), counts)
                        with localcontext() as ctx:
                            ctx.prec = 90
                            node = interval_tail(H, gamma, Q(index, resolution), Q(index, resolution), counts)
                            # Node characteristic comparison is independent of interval energy quadrature.
                            need(Decimal(node[0])/UNIT-Decimal('1e-70') <= s <= Decimal(node[1])/UNIT+Decimal('1e-70'), 'Decimal node in exact enclosure')
            statuses[supplied['status']] += 1; counts['mesh_slots'] += 1
            need(time.monotonic()-began < protocol['phase_wall_seconds'], '300s independent phase cap')
        certificate = tail(H, gamma, inputs['positive_residual_tail_max_halvings'], counts)
        need(row['four_transit_positive_residual'] == certificate, 'positive residual local cover')
        if certificate and certificate['status'] == 'STRICTLY_POSITIVE_MODEL_ENERGY':
            positives += 1
        counts['cases'] += 1
    need(report['counts'] == {'cases': 20, 'mesh_slots': 60, 'mesh_statuses': dict(statuses), 'serialized_finest_cells': finest_count,
                             'strict_positive_four_transit_certificates': positives}, 'all summary counts')
    counts['serialized_finest_cells'] = finest_count
    need(not {'model', 'study'}.intersection(sys.modules), 'primary numerical imports')
    return {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'study_sha256': study_sha, 'counts': dict(counts),
            'primary_model_or_study_imported': False, 'shared_written_equations_and_extrema_logic': True,
            'integer_root_signs_and_continuous_covers_checked': True, 'formal_proof_assistant': False,
            'physical_validation': False, 'coupled_old_tank_or_consumer_requalified': False, 'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('capture', 'replay'))
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256', required=True); parser.add_argument('--audit-sha256')
    args = parser.parse_args(); protocol = records.checked(args.freeze_sha256); source = records.HERE/'results/study.json'; path = records.HERE/'results/audit.json'
    need(records.sha(source) == args.study_sha256, 'external study pin')
    need(args.mode != 'capture' or not path.exists(), 'preserve first audit')
    if args.mode == 'replay':
        need(records.sha(path) == args.audit_sha256, 'external audit pin')
    result = verify(records.load(source), records.load(records.HERE/'inputs.json'), protocol, args.freeze_sha256, args.study_sha256)
    if args.mode == 'capture':
        records.write(path, result)
    else:
        need(records.encoded(result) == path.read_bytes(), 'byte-exact audit replay')
    print({'mode': args.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': records.sha(path)})


if __name__ == '__main__':
    main()
