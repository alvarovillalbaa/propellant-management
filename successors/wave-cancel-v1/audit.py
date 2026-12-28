"""Scattering queue, independent interpolation/quadrature and continuous peak audit."""
import argparse
from fractions import Fraction as F
import heapq
import json
from pathlib import Path
import sys
import time
import record


def cohort():
    parents = record.parents()
    transient = parents['series-transient-v1']
    geos = []
    for c in transient['cases']:
        if F(c['gamma']) == 0:
            geos.append({'geometry_id': c['parent_card'] + ':' + c['orientation'],
                **{k: c[k] for k in ['parent_card', 'orientation', 'source_parameter_method', 'comparison_class', 't1', 't2', 'Z1', 'Z2']}})
    geos.append({'geometry_id': 'uniform', 'parent_card': 'uniform', 'orientation': 'AUTHORED_UNIFORM',
        'source_parameter_method': 'NONE', 'comparison_class': 'AUTHORED_UNIFORM_REFERENCE',
        **{k: transient['uniform'][0][k] for k in ['t1', 't2', 'Z1', 'Z2']}})
    by_case = {c['id']: c for c in transient['cases'] + transient['uniform']}
    ledger = []
    for c in parents['series-energy-v1']['cases']:
        t = by_case[c['id']]
        gid = t['parent_card'] + ':' + t['orientation'] if 'parent_card' in t else 'uniform'
        assert all(c[k] == t[k] for k in ['t1', 't2', 'Z1', 'Z2', 'gamma'])
        ledger.append({'parent_case_id': c['id'], 'geometry_id': gid, 'gamma': c['gamma'],
            'accepted_residual_energy': c['residual_model_energy'], 'accepted_finite_valve_peak': t['absolute_peak'],
            'field_binding': c['field_binding'], 'accepted_parent_proof_reused': True})
    assert len(geos) == 17 and len(ledger) == 85
    return geos, ledger


def evaluate(poly, x):
    return sum(F(v) * x**i for i, v in enumerate(poly))


def interpolate(xs, ys):
    x0, x1, x2 = xs
    y0, y1, y2 = ys
    c2 = ((y2 - y1) / (x2 - x1) - (y1 - y0) / (x1 - x0)) / (x2 - x0)
    c1 = (y1 - y0) / (x1 - x0) - c2 * (x0 + x1)
    return [y0 - c1 * x0 - c2 * x0*x0, c1, c2]


def nodes(a, b):
    return [a + (b - a) * F(i, 4) for i in [1, 2, 3]]


def boole(fn, a, b):
    return (b - a) * sum(w * fn(a + (b - a) * F(i, 4)) for i, w in enumerate([7, 32, 12, 32, 7])) / 90


def cdf(s, x, density=False):
    L = F(s['L'])
    if x <= 0:
        return F(0)
    if s['kind'] == 'BOX':
        return (1 / L if x < L else F(0)) if density else min(F(1), x / L)
    if x < L:
        return x / (L*L) if density else x*x / (2 * L*L)
    if x < 2 * L:
        return (2 * L - x) / (L*L) if density else 1 - (2 * L - x)**2 / (2 * L*L)
    return F(0) if density else F(1)


def merged(items):
    out = {}
    for t, w in items:
        out[t] = out.get(t, F(0)) + w
    return {t: w for t, w in out.items() if w}


def queue(g, s, limit):
    a, b, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    assert min(a, b, z1, z2) > 0 and a + b == 1 and z1 * a + z2 * b == 1
    R = (z1 - z2) / (z1 + z2)
    L = F(2) if s['kind'] == 'BOX' else max(F(2), a + z1 / z2 * b if b <= a else z1 / z2 * a + b)
    assert F(s['L']) == L and F(s['duration']) == (L if s['kind'] == 'BOX' else 2 * L) + 2
    assert s['kind'] in ['BOX', 'TRIANGLE'] and s['geometry_sha256'] == record.hashlib.sha256(record.encoded(g)).hexdigest()
    norm = 2 * (1 - R)
    expected = merged([(F(0), 1 / norm), (2 * a, -R / norm), (2 * b, -R / norm), (F(2), 1 / norm)])
    assert [(F(t), F(w)) for t, w in s['pulses']] == sorted(expected.items())
    pending, heap, scheduled = {}, [], set()
    def put(t, side, amplitude):
        if not amplitude:
            return
        if t not in pending:
            pending[t] = [F(0), F(0)]
        pending[t][side] += amplitude
        if t not in scheduled:
            heapq.heappush(heap, t)
            scheduled.add(t)
    for t, w in expected.items():
        put(t + b, 1, z2 * w)
    C, D, events = {}, {}, 0
    while heap:
        t = heapq.heappop(heap)
        scheduled.remove(t)
        ia, ib = pending.pop(t)
        events += 1
        assert events <= limit, 'queue must terminate within the frozen cap'
        if not ia and not ib:
            continue
        pressure = 2 * (z2 * ia + z1 * ib) / (z1 + z2)
        c, d = pressure - ia, pressure - ib
        assert ia + c == ib + d and (ia - c) / z1 == (d - ib) / z2
        assert ia*ia / z1 + ib*ib / z2 == c*c / z1 + d*d / z2
        if c:
            C[t] = C.get(t, F(0)) + c
            put(t + 2 * a, 0, -c)
        if d:
            D[t] = D.get(t, F(0)) + d
            put(t + 2 * b, 1, d)
    C, D = merged(C.items()), merged(D.items())
    # Complete finite delay dictionaries, with no time cutoff, prove the tail.
    A = merged((t + 2 * a, -v) for t, v in C.items())
    B = merged(list((t + 2 * b, v) for t, v in D.items()) + [(t + b, z2 * v) for t, v in expected.items()])
    assert C == merged(list((t, -R * v) for t, v in A.items()) + [(t, (1 + R) * v) for t, v in B.items()])
    assert D == merged(list((t, (1 - R) * v) for t, v in A.items()) + [(t, R * v) for t, v in B.items()])
    return C, D, expected, events


def terms(g, C, D, W):
    a, b, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    result = []
    for section in [1, 2]:
        if section == 1:
            u = [(t + a, F(1), -v) for t, v in C.items()]
            v = [(t + a, F(-1), v) for t, v in C.items()]
            z = z1
        else:
            u = [(t, F(1), v) for t, v in D.items()]
            v = [(t + 2 * b, F(-1), v) for t, v in D.items()] + [(t + b, F(-1), z2 * v) for t, v in W.items()]
            z = z2
        def collect(items):
            data = {}
            for d, m, c in items:
                data[d, m] = data.get((d, m), F(0)) + c
            return [(d, m, c) for (d, m), c in sorted(data.items()) if c]
        result.append((collect(u + v), collect([(d, m, c / z) for d, m, c in u] + [(d, m, -c / z) for d, m, c in v])))
    return result


def wave(items, s, t, x, density=False):
    return sum(c * cdf(s, t - d - m * x, density) for d, m, c in items)


def extremes(poly, a, b):
    p = list(map(F, poly))
    test = [a, b]
    if p[2]:
        x = -p[1] / (2 * p[2])
        if a < x < b:
            test.append(x)
    candidates = [(evaluate(p, x), x) for x in sorted(test)]
    return min(candidates, key=lambda q: q[0]), max(candidates, key=lambda q: q[0])


def partition(cells, length, required):
    assert cells and F(cells[0]['start']) == 0 and F(cells[-1]['end']) == length
    boundaries = {F(cells[0]['start'])}
    for i, c in enumerate(cells):
        a, b = F(c['start']), F(c['end'])
        assert a < b and (not i or a == F(cells[i - 1]['end']))
        boundaries.add(b)
    assert required <= boundaries, 'complete piecewise-polynomial partition'


def kernel_moments(items, x):
    jumps = merged((d + m * x - 1, c) for d, m, c in items)
    if not jumps:
        return F(0), F(0)
    points = sorted(jumps)
    assert set(points) == {-p for p in points} and sum(jumps.values()) == 0
    running, mass, moment = F(0), F(0), F(0)
    for left, right in zip(points, points[1:]):
        running += jumps[left]
        assert running >= 0, 'nonnegative pressure convolution kernel'
        mid = -(left + right) / 2
        mirror = sum(v for t, v in jumps.items() if t <= mid)
        assert mirror == running, 'even pressure convolution kernel'
        mass += running * (right - left)
        moment += running * (right * abs(right) - left * abs(left)) / 2
    return mass, moment


def pressure_proof(g, s, all_terms, cert):
    a, b = F(g['t1']), F(g['t2'])
    L = F(s['L'])
    assert L >= 2
    previous_end_bound, final_peak = None, None
    for section, length in [(1, a), (2, b)]:
        items = all_terms[section - 1][0]
        required = {F(0), length}
        for d, m, c in items:
            if m and 0 < (1 - d) / m < length:
                required.add((1 - d) / m)
            for e, n, w in items:
                if m != n and 0 < (e - d) / (m - n) < length:
                    required.add((e - d) / (m - n))
        regions = [r for r in cert['regions'] if r['section'] == section]
        partition(regions, length, required)
        for region in regions:
            lo, hi = F(region['start']), F(region['end'])
            xs = nodes(lo, hi)
            moments = [kernel_moments(items, x) for x in xs]
            mass = interpolate(xs, [v[0] for v in moments])
            first = interpolate(xs, [v[1] for v in moments])
            assert list(map(F, region['kernel_mass'])) == mass and mass[2] == 0
            assert list(map(F, region['kernel_first_absolute_moment'])) == first
            peak_poly = [v / L for v in mass]
            if s['kind'] == 'TRIANGLE':
                peak_poly = [v - q / (L*L) for v, q in zip(peak_poly, first)]
            assert list(map(F, region['point_time_maximum'])) == peak_poly
            lower = min(peak_poly[1] + 2 * peak_poly[2] * lo, peak_poly[1] + 2 * peak_poly[2] * hi)
            assert lower == F(region['radial_derivative_lower']) >= 0
            start_bound, end_bound = evaluate(peak_poly, lo), evaluate(peak_poly, hi)
            assert previous_end_bound is None or start_bound == previous_end_bound
            previous_end_bound = end_bound
            final_peak = end_bound
    assert F(cert['global_pressure_peak']) == final_peak
    assert cert['attaining_section'] == 2 and F(cert['attaining_coordinate']) == b
    assert F(cert['attaining_time']) == (L / 2 + 1 if s['kind'] == 'BOX' else L + 1)
    assert cert['all_time_and_whole_line'] is True and cert['nonnegative_pressure'] is True
    return final_peak


def verify_profile(report, body, g, protocol):
    s = report['shape']
    assert body['shape'] == s and body['geometry'] == g
    assert report['geometry_id'] == g['geometry_id'] and report['profile_id'] == g['geometry_id'] + ':' + s['kind'] == body['profile_id']
    C, D, W, events = queue(g, s, protocol['resources']['maximum_queue_events_per_profile'])
    assert body['finite_interface_kernels'] == record.pack({'C': sorted(C.items()), 'D': sorted(D.items())})
    all_terms = terms(g, C, D, W)
    lengths, zs = [F(g['t1']), F(g['t2'])], [F(g['Z1']), F(g['Z2'])]
    assert sum(W.values()) == 1
    for pp, qq in all_terms:
        assert sum(c for d, m, c in pp) == 0 and 1 + sum(c for d, m, c in qq) == 0
    def at_boundary(items, x):
        return merged((d + m * x, c) for d, m, c in items)
    assert at_boundary(all_terms[0][0], F(0)) == {}
    assert at_boundary(all_terms[0][0], lengths[0]) == at_boundary(all_terms[1][0], F(0))
    assert at_boundary(all_terms[0][1], lengths[0]) == at_boundary(all_terms[1][1], F(0))
    assert at_boundary(all_terms[1][1], lengths[1]) == {d: -w for d, w in W.items()}
    for length, terms_here in zip(lengths, all_terms):
        assert all(0 <= d + m * x <= 2 for item in terms_here for d, m, c in item for x in [F(0), length])
    H, L = F(s['duration']), F(s['L'])
    knots = [F(0), L] if s['kind'] == 'BOX' else [F(0), L, 2 * L]
    P, Q = all_terms[1]
    pv = lambda t: wave(P, s, t, lengths[1])
    qv = lambda t: 1 + wave(Q, s, t, lengths[1])
    rate_fn = lambda t: sum(w * cdf(s, t - d, True) for d, w in W.items())
    required = {F(0), H} | {d + k for d in W for k in knots if 0 < d + k < H}
    required |= {d + m * lengths[1] + k for d, m, c in P for k in knots if 0 < d + m * lengths[1] + k < H}
    partition(body['time_cells'], H, required)
    min_rate = max_rate = min_q = max_q = maximum_p = None
    work = F(0)
    for cell in body['time_cells']:
        lo, hi = F(cell['start']), F(cell['end'])
        xs = nodes(lo, hi)
        for key, fn in [('p', pv), ('Q', qv), ('closing_rate', rate_fn)]:
            poly = interpolate(xs, [fn(t) for t in xs])
            assert list(map(F, cell[key])) == poly
            small, large = extremes(poly, lo, hi)
            if key == 'p':
                assert small[0] >= 0
                maximum_p = large if maximum_p is None or large[0] > maximum_p[0] else maximum_p
            elif key == 'Q':
                min_q = small if min_q is None or small[0] < min_q[0] else min_q
                max_q = large if max_q is None or large[0] > max_q[0] else max_q
            else:
                min_rate = small if min_rate is None or small[0] < min_rate[0] else min_rate
                max_rate = large if max_rate is None or large[0] > max_rate[0] else max_rate
        increment = boole(lambda t: pv(t) * qv(t), lo, hi)
        assert F(cell['work_before']) == work and F(cell['work_increment']) == increment
        work += increment
    assert work == F(1, 2)
    admissible = min_rate[0] >= 0
    assert not admissible or min_q[0] == 0 and max_q[0] == 1
    command = {'minimum_closing_rate': min_rate[0], 'maximum_closing_rate': max_rate[0], 'minimum_flow': min_q[0],
        'maximum_flow': max_q[0], 'nonreopening': admissible,
        'status': 'NONREOPENING_MODEL_PROFILE' if admissible else 'SIGNED_RATE_REOPENING_DIAGNOSTIC',
        'valve_peak': maximum_p[0], 'valve_peak_time': maximum_p[1], 'complete_closure_work': work}
    assert report['command'] == record.pack(command)
    peak = pressure_proof(g, s, all_terms, body['pressure_certificate'])
    assert pv(F(body['pressure_certificate']['attaining_time'])) == peak == maximum_p[0]
    assert F(report['global_pressure_peak']) == peak and F(report['pressure_peak_time']) == F(body['pressure_certificate']['attaining_time'])
    assert report['all_time_whole_line_peak'] is True and report['all_later_fields_identically_zero'] is True and F(report['residual_energy']) == 0
    assert report['pressure_caps'] == [{'cap': cap, 'within_model_cap': peak <= F(cap), 'nonreopening_design_eligible': admissible} for cap in protocol['pressure_caps']]
    snapshots = body['snapshots']
    times = [F(0), H / 4, H / 2, 3 * H / 4, H, H + 1, H + 2]
    assert len(snapshots) == len(report['snapshots']) == 7
    count = 0
    for snap, summary, label, t in zip(snapshots, report['snapshots'], protocol['snapshots'], times, strict=True):
        assert snap['label'] == summary['label'] == label and F(snap['time']) == F(summary['time']) == t
        assert len(snap['sections']) == 2
        energy = F(0)
        for section, sec, length, z, (pp, qq) in zip([1, 2], snap['sections'], lengths, zs, all_terms, strict=True):
            assert sec['section'] == section and F(sec['length']) == length and F(sec['Z']) == z
            required = {F(0), length} | {(t - d - k) / m for d, m, c in pp + qq for k in knots if 0 < (t - d - k) / m < length}
            partition(sec['cells'], length, required)
            for cell in sec['cells']:
                lo, hi = F(cell['start']), F(cell['end'])
                xs = nodes(lo, hi)
                functions = {'p': lambda x: wave(pp, s, t, x), 'Q': lambda x: 1 + wave(qq, s, t, x),
                    'p_t': lambda x: wave(pp, s, t, x, True), 'Q_t': lambda x: wave(qq, s, t, x, True)}
                polynomials = {key: interpolate(xs, [fn(x) for x in xs]) for key, fn in functions.items()}
                for key, polynomial in polynomials.items():
                    assert list(map(F, cell[key])) == polynomial
                p, q, pt, qt = [polynomials[k] for k in ['p', 'Q', 'p_t', 'Q_t']]
                assert pt == [-z * q[1], -2 * z * q[2], F(0)] and qt == [-p[1] / z, -2 * p[2] / z, F(0)]
                e = boole(lambda x: (wave(pp, s, t, x)**2 / z + z * (1 + wave(qq, s, t, x))**2) / 2, lo, hi)
                assert F(cell['energy']) == e >= 0
                energy += e
                count += 1
                if t >= H:
                    assert not any(p + q)
        assert wave(all_terms[0][0], s, t, F(0)) == 0
        assert wave(all_terms[0][0], s, t, lengths[0]) == wave(all_terms[1][0], s, t, F(0))
        assert wave(all_terms[0][1], s, t, lengths[0]) == wave(all_terms[1][1], s, t, F(0))
        work_t = sum(boole(lambda x: pv(x) * qv(x), F(c['start']), min(t, F(c['end']))) for c in body['time_cells'] if t > F(c['start']))
        assert F(summary['energy']) == energy and F(summary['boundary_work']) == work_t and energy + work_t == F(1, 2)
        assert F(summary['energy_work_residual']) == 0 and summary['spatial_cells'] == sum(len(sec['cells']) for sec in snap['sections'])
        assert t < H or energy == 0
    return {'queue_events': events, 'spatial_cells': count, 'time_cells': len(body['time_cells'])}


def verify(d, p):
    forbidden = {record.HERE / 'kernel.py', record.HERE / 'sources.py', record.HERE / 'study.py'}
    assert all(not getattr(m, '__file__', None) or Path(m.__file__).resolve() not in forbidden for m in list(sys.modules.values()))
    began = time.monotonic()
    assert d['status'] == 'PASS' and d['version'] == record.VERSION and d['limits'] == p['limits']
    geos, ledger = cohort()
    assert d['geometries'] == geos and d['parent_ledger'] == ledger and d['parent_report_sha256'] == record.PINS
    assert len(d['profiles']) == 34
    rows, expected_comparisons = [], []
    for i, (report, (g, kind)) in enumerate(zip(d['profiles'], [(g, k) for g in geos for k in ['BOX', 'TRIANGLE']], strict=True)):
        assert report['shape']['kind'] == kind
        body = record.read_container(record.HERE, report['field_binding'])
        rows.append(verify_profile(report, body, g, p))
        if kind == 'BOX':
            old = next(c for c in ledger if c['geometry_id'] == g['geometry_id'] and F(c['gamma']) == 4)
            difference = F(report['global_pressure_peak']) - F(old['accepted_finite_valve_peak'])
            expected_comparisons.append({'profile_id': report['profile_id'], 'parent_case_id': old['parent_case_id'], 'same_duration': True,
                'new_all_time_peak': report['global_pressure_peak'], 'old_finite_valve_peak': old['accepted_finite_valve_peak'],
                'new_minus_old_peak': str(difference), 'peak_relation': 'ABOVE' if difference > 0 else 'BELOW' if difference < 0 else 'EQUAL',
                'new_residual_energy': '0', 'accepted_old_residual_energy': old['accepted_residual_energy'], 'old_proof_reused': True})
        assert time.monotonic() - began < p['resources']['phase_wall_seconds']
    assert d['matched_box_comparisons'] == expected_comparisons
    counts = counts_from(d, rows)
    assert d['counts'] == counts and counts['profiles'] == 34 and counts['geometries'] == 17 and counts['parent_roles'] == 85 and counts['snapshot_labels'] == 238
    return {'status': 'PASS', 'version': record.VERSION, 'study_sha256': record.hashlib.sha256(record.encoded(d)).hexdigest(),
        'counts': counts, 'queue_events': sum(r['queue_events'] for r in rows), 'all_time_finite_recurrences': 34,
        'spatial_cells_verified': counts['spatial_cells'], 'time_cells_verified': counts['time_cells'],
        'whole_line_peak_certificates': 34, 'primary_kernel_or_optimizer_imported': False, 'shared_fraction_library': True,
        'physical_validation': False, 'operating_authority': 'none'}


def counts_from(d, rows):
    profiles = d['profiles']
    return {'geometries': len(d['geometries']), 'parent_roles': len(d['parent_ledger']), 'profiles': len(profiles),
        'nonreopening_profiles': sum(r['command']['nonreopening'] for r in profiles),
        'signed_rate_diagnostics': sum(not r['command']['nonreopening'] for r in profiles),
        'zero_residual_profiles': sum(F(r['residual_energy']) == 0 for r in profiles), 'snapshot_labels': sum(len(r['snapshots']) for r in profiles),
        'spatial_cells': sum(row['spatial_cells'] for row in rows), 'time_cells': sum(row['time_cells'] for row in rows),
        'pressure_roles': sum(len(r['pressure_caps']) for r in profiles),
        'within_model_pressure_caps': sum(c['within_model_cap'] for r in profiles for c in r['pressure_caps']),
        'matched_box_comparisons': len(d['matched_box_comparisons']),
        'box_peak_above_old_finite': sum(c['peak_relation'] == 'ABOVE' for c in d['matched_box_comparisons']),
        'box_peak_below_old_finite': sum(c['peak_relation'] == 'BELOW' for c in d['matched_box_comparisons']),
        'box_peak_equal_old_finite': sum(c['peak_relation'] == 'EQUAL' for c in d['matched_box_comparisons']),
        'accepted_old_positive_residuals': sum(F(c['accepted_old_residual_energy']) > 0 for c in d['matched_box_comparisons']),
        'canonical_field_bytes': sum(r['field_binding']['canonical_bytes'] for r in profiles),
        'gzip_field_bytes': sum(r['field_binding']['gzip_bytes'] for r in profiles)}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    assert record.sha(record.HERE / 'results/study.json') == a.study_sha256
    if a.mode == 'capture':
        record.write(record.HERE / 'results/first-audit-attempt.json', {'freeze_sha256': a.freeze_sha256, 'study_sha256': a.study_sha256, 'preserve_on_failure': True})
    d = verify(record.load(record.HERE / 'results/study.json'), p)
    target = record.HERE / 'results/audit.json'
    if a.mode == 'capture':
        record.write(target, d)
    else:
        assert record.sha(target) == a.audit_sha256 and target.read_bytes() == record.encoded(d)
    print(json.dumps({'status': 'PASS', 'audit_sha256': record.sha(target), 'counts': d['counts']}))
