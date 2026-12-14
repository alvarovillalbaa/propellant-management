"""Separate two-port event scattering and integrated-step reconstruction."""
import argparse
from fractions import Fraction as Q
import heapq
import record
import time


def impulses(t1, t2, z1, z2, horizon):
    if min(t1, t2, z1, z2, horizon) <= 0:
        raise ValueError('invalid acoustic event domain')
    arrivals, heap, jumps = {}, [], {Q(0): z2}
    counts = 0
    def add(when, port, value):
        if not value or when+t2 > horizon:
            return
        if when not in arrivals:
            arrivals[when] = [Q(0), Q(0)]; heapq.heappush(heap, when)
        arrivals[when][port] += value
    add(t2, 1, z2)
    while heap:
        when = heapq.heappop(heap); a, b = arrivals.pop(when)
        # Solve continuity directly,without the primary two-delay denominator.
        p = 2*(z2*a+z1*b)/(z1+z2)
        c, d = p-a, p-b
        if a+c != b+d or (a-c)/z1 != (d-b)/z2:
            raise ValueError('junction pressure/flow continuity')
        if a*a/z1+b*b/z2 != c*c/z1+d*d/z2:
            raise ValueError('junction scattering flux identity')
        counts += 1
        target = when+t2
        jumps[target] = jumps.get(target, Q(0))+2*d
        add(when+2*t1, 0, -c)  # zero-pressure reservoir reflection
        add(when+2*t2, 1, d)   # zero-perturbation-flow return after forcing
    return [(t, v) for t, v in sorted(jumps.items()) if v], counts


def reconstruct(t1, t2, z1, z2, gamma, horizon):
    if gamma < 0:
        raise ValueError('negative closure')
    terms, count = impulses(t1, t2, z1, z2, horizon)
    def at(t, left=False):
        if gamma == 0:
            return sum((v for s, v in terms if s < t or s == t and not left), Q(0))
        # Difference of integrated step responses,not a primary ramp evaluator.
        upper = sum((v*(t-s) for s, v in terms if s < t), Q(0))
        lower = sum((v*(t-gamma-s) for s, v in terms if s < t-gamma), Q(0))
        return (upper-lower)/gamma
    points = {Q(0), horizon}
    for t, _ in terms:
        points.add(t)
        if gamma and t+gamma <= horizon:
            points.add(t+gamma)
    points = sorted(points); cells, candidates = [], []
    for a, b in zip(points, points[1:]):
        x, y = at(a), at(b, True)
        cells.append({'start': str(a), 'end': str(b), 'start_right': str(x), 'end_left': str(y), 'slope': str((y-x)/(b-a))})
        candidates += [(x, a, 'RIGHT'), (y, b, 'LEFT')]
    last = at(horizon); candidates.append((last, horizon, 'RIGHT'))
    lo, hi = min(x[0] for x in candidates), max(x[0] for x in candidates)
    def witness(v):
        value, t, side = next(x for x in candidates if x[0] == v)
        return {'time': str(t), 'side': side, 'value': str(value)}
    return {'t1': str(t1), 't2': str(t2), 'Z1': str(z1), 'Z2': str(z2), 'gamma': str(gamma), 'horizon': str(horizon),
        'total_transit': str(t1+t2), 'inertance': str(z1*t1+z2*t2), 'reflection_from2': str((z1-z2)/(z1+z2)),
        'pressure_impulses': [[str(t), str(v)] for t, v in terms], 'cells': cells, 'horizon_right': str(last),
        'minimum': str(lo), 'maximum': str(hi), 'minimum_witness': witness(lo), 'maximum_witness': witness(hi),
        'absolute_peak': str(max(abs(lo), abs(hi)))}, count


def verify(report, freeze, study_pin):
    began = time.monotonic(); protocol = record.checked(freeze)
    parent = record.load(record.OWNER / protocol['parent_report']); gammas = list(map(Q, protocol['closing_time_over_total_transit']))
    uniform, cases, comparisons = [], [], []; scatterings = 0
    for gamma in gammas:
        row, count = reconstruct(Q(1, 2), Q(1, 2), Q(1), Q(1), gamma, gamma+4)
        uniform.append({'id': 'uniform:'+str(gamma), **row}); scatterings += count
    for source in parent['cases']:
        a, b, ratio = map(Q, [source['tau1_s'], source['tau2_s'], source['impedance_ratio_Z1_over_Z2']])
        divisor = ratio*a+b; total = a+b
        values = (a/total, b/total, ratio*total/divisor, total/divisor)
        for orientation in protocol['orientations']:
            t1, t2, z1, z2 = values if orientation == 'SOURCE_ORDER' else (values[1], values[0], values[3], values[2])
            for gamma, comparator in zip(gammas, uniform, strict=True):
                row, count = reconstruct(t1, t2, z1, z2, gamma, gamma+4); scatterings += count
                cid = source['case_id']+':'+orientation+':'+str(gamma)
                cases.append({'id': cid, 'parent_card': source['case_id'], 'orientation': orientation,
                    'source_parameter_method': source['source_parameter_method'], 'comparison_class': source['comparison_class'], **row})
                x, y = Q(row['absolute_peak']), Q(comparator['absolute_peak'])
                comparisons.append({'case_id': cid, 'uniform_id': comparator['id'], 'series_peak': str(x), 'uniform_peak': str(y),
                    'series_minus_uniform_peak': str(x-y), 'series_over_uniform_peak': str(x/y) if y else None,
                    'peak_relation': 'ABOVE_UNIFORM' if x > y else 'BELOW_UNIFORM' if x < y else 'EQUAL_UNIFORM'})
                if time.monotonic()-began > protocol['phase_wall_seconds']:
                    raise ValueError('audit wall cap')
    index = {(c['parent_card'], c['orientation'], c['gamma']): c for c in cases}; pairs = []
    for source in parent['cases']:
        for gamma in gammas:
            a, b = [index[source['case_id'], o, str(gamma)] for o in protocol['orientations']]
            difference = Q(a['absolute_peak'])-Q(b['absolute_peak'])
            pairs.append({'parent_card': source['case_id'], 'gamma': str(gamma), 'source_order_id': a['id'], 'reversed_order_id': b['id'],
                'source_minus_reversed_peak': str(difference), 'peak_equal': difference == 0})
    summary = {'source_cards': 8, 'series_cases': len(cases), 'uniform_comparators': len(uniform), 'order_pairs': len(pairs),
        'affine_cells': sum(len(c['cells']) for c in cases+uniform), 'pressure_impulses': sum(len(c['pressure_impulses']) for c in cases+uniform),
        'above_uniform': sum(c['peak_relation'] == 'ABOVE_UNIFORM' for c in comparisons),
        'below_uniform': sum(c['peak_relation'] == 'BELOW_UNIFORM' for c in comparisons),
        'equal_uniform': sum(c['peak_relation'] == 'EQUAL_UNIFORM' for c in comparisons),
        'order_peak_differences': sum(not p['peak_equal'] for p in pairs), 'new_measurements': 0}
    expected = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': freeze,
        'parent_report_sha256': record.sha(record.OWNER / protocol['parent_report']), 'limits': protocol['limits'],
        'uniform': uniform, 'cases': cases, 'comparisons': comparisons, 'order_pairs': pairs, 'summary': summary}
    if report != expected:
        different = [k for k in set(expected) | set(report) if expected.get(k) != report.get(k)]
        raise ValueError('complete transient reconstruction mismatch: '+','.join(sorted(different)))
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': freeze, 'study_sha256': study_pin,
        'summary': summary, 'junction_events_checked': scatterings, 'junction_exact_identities': 3*scatterings,
        'independent_event_queue': True, 'primary_kernel_imported': False, 'physical_validation': False,
        'shared_theory_and_parent_cards': True, 'formal_proof_checker': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256'); args = parser.parse_args()
    path = record.STAGE / 'results/audit.json'; study = record.STAGE / 'results/study.json'
    if record.sha(study) != args.study_sha256:
        raise ValueError('external study pin mismatch')
    if args.action == 'replay' and (not args.audit_sha256 or record.sha(path) != args.audit_sha256):
        raise ValueError('external audit pin mismatch')
    result = verify(record.load(study), args.freeze_sha256, args.study_sha256)
    if args.action == 'capture':
        record.write(path, result)
    elif path.read_bytes() != record.encoded(result):
        raise ValueError('exact independent audit replay mismatch')
    print({'status': 'PASS', 'audit_sha256': record.sha(path), 'summary': result['summary']})
