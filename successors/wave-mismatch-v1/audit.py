"""Independent causal queue, prefix moments and continuous error-box audit."""
from bisect import bisect_right
from fractions import Fraction as F
from functools import lru_cache
import argparse
import importlib.util
import heapq
import json
from pathlib import Path
import sys
import time
import record

spec = importlib.util.spec_from_file_location('_mismatch_old_independent_arithmetic', record.PARENT / 'audit.py')
numeric = importlib.util.module_from_spec(spec)
spec.loader.exec_module(numeric)


def cohort():
    parent, bodies = record.parents()
    geometries, profiles, seen = [], [], set()
    for r in parent['profiles']:
        b = bodies[r['profile_id']]
        g = b['geometry']
        if g['geometry_id'] not in seen:
            geometries.append(g)
            seen.add(g['geometry_id'])
        assert F(b['shape']['L']) == 2 and r['command']['nonreopening'] and F(r['residual_energy']) == 0
        assert r['global_pressure_peak'] == b['pressure_certificate']['global_pressure_peak']
        profiles.append({'profile_id': b['profile_id'], 'geometry_id': g['geometry_id'], 'shape': b['shape'],
            'accepted_nominal_peak': b['pressure_certificate']['global_pressure_peak'], 'accepted_zero_residual': True,
            'parent_field_binding': r['field_binding'], 'accepted_nominal_proof_reused': True})
    assert geometries == parent['geometries']
    return {'geometries': geometries, 'profiles': profiles, 'old_ledger': parent['parent_ledger']}


class Prefix:
    """Evaluate a shifted density integral through prefix power moments."""
    def __init__(self, impulses, s):
        L = F(s['L'])
        self.power = 1 if s['kind'] == 'BOX' else 2
        shifts = [(F(0), 1 / L), (L, -1 / L)] if self.power == 1 else [(F(0), 1 / (2 * L*L)), (L, -1 / (L*L)), (2 * L, 1 / (2 * L*L))]
        expanded = numeric.merged((d + k, c * w) for d, c in impulses.items() for k, w in shifts)
        self.keys, self.moments, total = [], [], [F(0)] * 3
        for t, w in sorted(expanded.items()):
            total = [total[j] + w * t**j for j in range(3)]
            self.keys.append(t)
            self.moments.append(total)

    def __call__(self, x, density=False):
        i = bisect_right(self.keys, x) - 1
        if i < 0:
            return F(0)
        m0, m1, m2 = self.moments[i]
        degree = self.power - int(density)
        result = m0 if degree == 0 else x * m0 - m1 if degree == 1 else x*x * m0 - 2 * x * m1 + m2
        return result * (self.power if density else 1)


def queue(g, s, H, cap):
    a, b, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    assert min(a, b, z1, z2) > 0
    W = numeric.merged((F(t), F(w)) for t, w in s['pulses'])
    assert sum(W.values()) == 1
    pending, heap, scheduled = {}, [], set()
    def push(t, side, v):
        if not v or t > H:
            return
        if t not in pending:
            pending[t] = [F(0), F(0)]
        pending[t][side] += v
        if t not in scheduled:
            heapq.heappush(heap, t)
            scheduled.add(t)
    for t, w in W.items():
        push(t + b, 1, z2 * w)
    C, D, events = {}, {}, 0
    while heap:
        t = heapq.heappop(heap)
        scheduled.remove(t)
        ia, ib = pending.pop(t)
        events += 1
        assert events <= cap
        if not ia and not ib:
            continue
        pressure = 2 * (z2 * ia + z1 * ib) / (z1 + z2)
        c, d = pressure - ia, pressure - ib
        assert ia + c == ib + d and (ia - c) / z1 == (d - ib) / z2
        assert ia*ia / z1 + ib*ib / z2 == c*c / z1 + d*d / z2
        if c:
            C[t] = C.get(t, F(0)) + c
            push(t + 2 * a, 0, -c)
        if d:
            D[t] = D.get(t, F(0)) + d
            push(t + 2 * b, 1, d)
    return numeric.merged(C.items()), numeric.merged(D.items()), W, events


def functions(g, s, C, D, W):
    a, b, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    cf, df, wf = Prefix(C, s), Prefix(D, s), Prefix(W, s)
    def at(section, t, x, density=False):
        if section == 1:
            u, v, z = -cf(t - a - x, density), cf(t - a + x, density), z1
        else:
            u, v, z = df(t - x, density), df(t - 2 * b + x, density) + z2 * wf(t - b + x, density), z2
        return u + v, (F(0) if density else F(1)) + (u - v) / z
    return at, lambda t: 2 * df(t - b) + z2 * wf(t), lambda t: 1 - wf(t)


def verify_field(body, g, shape, cap):
    H = F(shape['duration'])
    assert F(body['time']) == H and body['actual_geometry'] == g
    C, D, W, events = queue(g, shape, H, cap)
    assert body['interface_histories_through_time'] == record.pack({'C': sorted(C.items()), 'D': sorted(D.items())})
    all_terms = numeric.terms(g, C, D, W)
    a, b, z1, z2 = [F(g[k]) for k in ['t1', 't2', 'Z1', 'Z2']]
    def boundary(items, x):
        return numeric.merged((d + m * x, c) for d, m, c in items if d + m * x <= H)
    assert boundary(all_terms[0][0], F(0)) == {}
    assert boundary(all_terms[0][0], a) == boundary(all_terms[1][0], F(0))
    assert boundary(all_terms[0][1], a) == boundary(all_terms[1][1], F(0))
    assert boundary(all_terms[1][1], b) == {d: -w for d, w in W.items() if d <= H}
    J = z1 * a + z2 * b
    assert F(body['actual_inertance']) == J
    at, pv, qv = functions(g, shape, C, D, W)
    L = F(shape['L'])
    knots = [F(0), L] if shape['kind'] == 'BOX' else [F(0), L, 2 * L]
    assert len(body['sections']) == 2
    energy, spatial = F(0), 0
    for section, sec, length, z, (pp, qq) in zip([1, 2], body['sections'], [a, b], [z1, z2], all_terms, strict=True):
        assert sec['section'] == section and F(sec['length']) == length and F(sec['Z']) == z
        required = {F(0), length} | {(H - d - k) / m for d, m, c in pp + qq for k in knots if 0 < (H - d - k) / m < length}
        numeric.partition(sec['cells'], length, required)
        for c in sec['cells']:
            lo, hi = F(c['start']), F(c['end'])
            xs = numeric.nodes(lo, hi)
            vals, derivs = [at(section, H, x) for x in xs], [at(section, H, x, True) for x in xs]
            p, q = [numeric.interpolate(xs, [v[j] for v in vals]) for j in [0, 1]]
            pt, qt = [numeric.interpolate(xs, [v[j] for v in derivs]) for j in [0, 1]]
            assert list(map(F, c['p'])) == p and list(map(F, c['Q'])) == q
            assert pt == [-z * q[1], -2 * z * q[2], F(0)] and qt == [-p[1] / z, -2 * p[2] / z, F(0)]
            e = numeric.boole(lambda x: (at(section, H, x)[0]**2 / z + z * at(section, H, x)[1]**2) / 2, lo, hi)
            assert e >= 0
            energy += e
            spatial += 1
    assert at(1, H, F(0))[0] == 0 and at(1, H, a) == at(2, H, F(0)) and at(2, H, b)[1] == 0
    fixed = numeric.merged([(t + b, 2 * c) for t, c in D.items()] + [(t, z2 * w) for t, w in W.items()])
    required = {F(0), H} | {d + k for d in list(fixed) + list(W) for k in knots if 0 < d + k < H}
    cuts = sorted(required)
    assert body['time_cell_count'] == len(cuts) - 1
    work, tape = F(0), record.hashlib.sha256()
    for lo, hi in zip(cuts, cuts[1:]):
        xs = numeric.nodes(lo, hi)
        polynomials = {'p': numeric.interpolate(xs, [pv(t) for t in xs]), 'Q': numeric.interpolate(xs, [qv(t) for t in xs])}
        # Whole causal interval boundary identity, not a future-tail assertion.
        assert all(at(2, t, b) == (pv(t), qv(t)) for t in xs)
        assert all(at(1, t, a) == at(2, t, F(0)) and at(1, t, F(0))[0] == 0 for t in xs)
        increment = numeric.boole(lambda t: pv(t) * qv(t), lo, hi)
        tape.update(record.encoded({'start': lo, 'end': hi, **polynomials, 'work_before': work, 'work_increment': increment}))
        work += increment
    ratio = 2 * energy / J
    assert F(body['energy']) == energy and F(body['boundary_work']) == work and energy + work == J / 2
    assert F(body['energy_fraction']) == ratio and 0 <= ratio <= 1
    assert body['time_coefficients_and_work_sha256'] == tape.hexdigest()
    return {'queue_events': events, 'spatial_cells': spatial, 'time_cells': len(cuts) - 1}


@lru_cache(maxsize=4096)
def shift_integral(kind, L, delta):
    assert L > 0 and delta >= 0
    shape = {'kind': kind, 'L': str(L)}
    end = L if kind == 'BOX' else 2 * L
    knots = [F(0), L] if kind == 'BOX' else [F(0), L, end]
    cuts = sorted(set(knots + [t + delta for t in knots]))
    total = F(0)
    for a, b in zip(cuts, cuts[1:]):
        x1, x2 = a + (b - a) / 3, a + 2 * (b - a) / 3
        y1 = numeric.cdf(shape, x1, True) - numeric.cdf(shape, x1 - delta, True)
        y2 = numeric.cdf(shape, x2, True) - numeric.cdf(shape, x2 - delta, True)
        slope = (y2 - y1) / (x2 - x1)
        intercept = y1 - slope * x1
        points = [a, b]
        if slope and a < -intercept / slope < b:
            points.insert(1, -intercept / slope)
        for low, high in zip(points, points[1:]):
            total += (abs(intercept + slope * low) + abs(intercept + slope * high)) * (high - low) / 2
    return total


def audit_bound(g, s, radii):
    eT, eTheta, er = map(F, radii)
    theta, r = F(g['t1']), F(g['Z1']) / F(g['Z2'])
    assert min(eT, eTheta, er) >= 0 and eT < 1 and er < 1 and 0 < theta - eTheta and theta + eTheta < 1
    corners = [(T, q) for T in [1 - eT, 1 + eT] for q in [theta - eTheta, theta + eTheta]]
    da = max(abs(T * q - theta) for T, q in corners)
    db = max(abs(T * (1 - q) - (1 - theta)) for T, q in corners)
    errors = [2 * da, 2 * db, 2 * eT]
    shifts = [shift_integral(s['kind'], F(s['L']), d) for d in errors]
    drift = max(abs(r * (1 + sign * er) - r) for sign in [-1, 1])
    D = drift + abs((1 - r) / 4) * (shifts[0] + shifts[1]) + ((1 + r) / 4) * shifts[2]
    return {'radii': list(map(str, radii)), 'component_delay_errors': list(map(str, errors)), 'shift_L1_bounds': list(map(str, shifts)),
        'rate_L1_upper': str(D), 'energy_ratio_upper': str(min(F(1), D*D))}


def point_definitions(p):
    values = [{'point_id': 'p00', 'axis': 'MATCHED', 'delta_T': '0', 'delta_theta': '0', 'delta_r': '0'}]
    for axis, key in [('T', 'delta_T'), ('theta', 'delta_theta'), ('r', 'delta_r')]:
        for level in p['error_levels'][1:]:
            for sign in [-1, 1]:
                v = {'point_id': f'p{len(values):02d}', 'axis': axis, 'delta_T': '0', 'delta_theta': '0', 'delta_r': '0'}
                v[key] = str(sign * F(level))
                values.append(v)
    return values


def actual_geometry(g, point):
    T = 1 + F(point['delta_T'])
    theta = F(g['t1']) + F(point['delta_theta'])
    ratio = F(g['Z1']) * (1 + F(point['delta_r'])) / F(g['Z2'])
    assert T > 0 and 0 < theta < 1 and ratio > 0
    a, b = T * theta, T * (1 - theta)
    z1, z2 = 1 / (a + b / ratio), 1 / (ratio * a + b)
    return record.pack({'total_transit': T, 'split': theta, 'ratio': ratio, 't1': a, 't2': b, 'Z1': z1, 'Z2': z2})


def verify(d, p):
    forbidden = {record.HERE / 'kernel.py', record.HERE / 'sources.py', record.HERE / 'study.py'}
    assert all(not getattr(m, '__file__', None) or Path(m.__file__).resolve() not in forbidden for m in list(sys.modules.values()))
    began = time.monotonic()
    assert d['status'] == 'PASS' and d['version'] == record.VERSION and d['limits'] == p['limits']
    data = cohort()
    assert d['cohort'] == data and d['parent_study_sha256'] == record.PARENT_STUDY_SHA and d['parent_audit_sha256'] == record.PARENT_AUDIT_SHA
    points = point_definitions(p)
    assert d['points'] == points and len(d['witnesses']) == 850 and len(d['pairs']) == 425 and len(d['boxes']) == 4250
    by_profile = {r['profile_id']: r for r in data['profiles']}
    by_geometry = {g['geometry_id']: g for g in data['geometries']}
    rows, expected_pairs = [], []
    count = 0
    for g in data['geometries']:
        for point in points:
            actual = actual_geometry(g, point)
            pair = []
            for kind in ['BOX', 'TRIANGLE']:
                r = d['witnesses'][count]
                profile = next(v for v in data['profiles'] if v['geometry_id'] == g['geometry_id'] and v['shape']['kind'] == kind)
                assert r['state_id'] == f'w{count:04d}' and r['profile_id'] == profile['profile_id'] and r['point_id'] == point['point_id']
                assert r['actual_geometry'] == actual and r['postclosure_energy_conserved'] is True and r['mismatch_pressure_bound'] is False
                body = record.read_container(record.HERE, r['field_binding'])
                assert body['state_id'] == r['state_id'] and body['profile_id'] == r['profile_id'] and body['point_id'] == r['point_id']
                rows.append(verify_field(body, actual, profile['shape'], p['resources']['maximum_queue_events_per_witness']))
                assert r['residual_energy_fraction'] == body['energy_fraction']
                if point['axis'] == 'MATCHED':
                    assert F(body['energy_fraction']) == 0
                pair.append(r)
                count += 1
                assert time.monotonic() - began < p['resources']['phase_wall_seconds']
            eb, et = [F(v['residual_energy_fraction']) for v in pair]
            assert et < eb if eb else et == 0
            expected_pairs.append({'geometry_id': g['geometry_id'], 'point_id': point['point_id'], 'BOX_state_id': pair[0]['state_id'],
                'TRIANGLE_state_id': pair[1]['state_id'], 'BOX_minus_TRIANGLE_fraction': str(eb - et), 'strict_reduction': eb > et,
                'same_base_L': True, 'same_duration': False})
    assert d['pairs'] == expected_pairs
    by_state = {r['state_id']: r for r in d['witnesses']}
    indexed = {pid: [r for r in d['witnesses'] if r['profile_id'] == pid] for pid in by_profile}
    point_map = {q['point_id']: q for q in points}
    index = 0
    for profile in data['profiles']:
        g = by_geometry[profile['geometry_id']]
        for eT in p['error_levels']:
            for eTheta in p['error_levels']:
                for er in p['error_levels']:
                    box = d['boxes'][index]
                    radii = [eT, eTheta, er]
                    bound = audit_bound(g, profile['shape'], radii)
                    assert box['box_id'] == f'b{index:04d}' and box['profile_id'] == profile['profile_id']
                    assert all(box[k] == v for k, v in bound.items())
                    candidates = [r for r in indexed[profile['profile_id']] if all(abs(F(point_map[r['point_id']][key])) <= F(rad) for key, rad in zip(['delta_T', 'delta_theta', 'delta_r'], radii))]
                    worst = max(candidates, key=lambda r: F(r['residual_energy_fraction']))
                    assert box['witness_lower_state_id'] == worst['state_id']
                    upper, lower = F(bound['energy_ratio_upper']), F(worst['residual_energy_fraction'])
                    assert 0 <= lower <= upper <= 1
                    expected = ['CERTIFIED_CONTINUOUS_BOX' if upper <= F(cap) else 'REFUTED_BY_POINT_WITNESS' if lower > F(cap) else 'UNRESOLVED' for cap in p['energy_budgets_over_initial']]
                    assert box['decisions'] == expected
                    index += 1
    counts = counts_from(d, rows)
    assert d['counts'] == counts
    for key, cap in [('spatial_cells', 'maximum_spatial_cells'), ('time_cells', 'maximum_time_cells'),
            ('canonical_field_bytes', 'maximum_total_canonical_field_bytes'), ('gzip_field_bytes', 'maximum_total_gzip_field_bytes')]:
        assert counts[key] <= p['resources'][cap]
    return {'status': 'PASS', 'version': record.VERSION, 'study_sha256': record.hashlib.sha256(record.encoded(d)).hexdigest(),
        'counts': counts, 'queue_events_through_closure': sum(v['queue_events'] for v in rows),
        'spatial_cells_verified': counts['spatial_cells'], 'time_cells_verified': counts['time_cells'],
        'continuous_box_bounds_verified': 4250, 'point_energy_balances_verified': 850,
        'primary_kernel_imported': False, 'separate_old_numerical_implementation_reused': True,
        'queue_scope': 'causal events through closure only; all-time residual energy uses the homogeneous-boundary theorem',
        'physical_validation': False, 'operating_authority': 'none'}


def counts_from(d, rows):
    from collections import Counter
    w = d['witnesses']
    return {'geometries': len(d['cohort']['geometries']), 'profiles': len(d['cohort']['profiles']), 'old_roles': len(d['cohort']['old_ledger']),
        'point_roles_per_geometry': len(d['points']), 'witnesses': len(w), 'zero_energy_witnesses': sum(F(r['residual_energy_fraction']) == 0 for r in w),
        'positive_energy_witnesses': sum(F(r['residual_energy_fraction']) > 0 for r in w), 'paired_roles': len(d['pairs']),
        'strict_smoothing_reductions': sum(r['strict_reduction'] for r in d['pairs']), 'equal_smoothing_roles': sum(not r['strict_reduction'] for r in d['pairs']),
        'continuous_boxes': len(d['boxes']), 'budget_roles': sum(len(b['decisions']) for b in d['boxes']),
        'budget_statuses': dict(Counter(s for b in d['boxes'] for s in b['decisions'])),
        'spatial_cells': sum(v['spatial_cells'] for v in rows), 'time_cells': sum(v['time_cells'] for v in rows),
        'canonical_field_bytes': sum(r['field_binding']['canonical_bytes'] for r in w), 'gzip_field_bytes': sum(r['field_binding']['gzip_bytes'] for r in w)}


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
