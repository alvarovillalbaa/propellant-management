"""Exact Boole field energies, integrated geometry and independent window search."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import sys
import record
import source


def need(value, message):
    if not value:
        raise ValueError(message)


def value(poly, x):
    result = Q(0)
    for coefficient in reversed(poly):
        result = result*x+coefficient
    return result


def field_integrals(row, body):
    need(body['actual_geometry'] == row['actual_geometry'], 'field geometry')
    for key in ['state_id', 'profile_id', 'point_id']:
        need(body[key] == row[key], 'field source identity:'+key)
    g = row['actual_geometry']
    lengths, impedances = [Q(g[k]) for k in ['t1', 't2']], [Q(g[k]) for k in ['Z1', 'Z2']]
    need(min(lengths+impedances) > 0 and sum(a*z for a, z in zip(lengths, impedances)) == 1, 'normalized geometry')
    need(Q(body['actual_inertance']) == 1 and len(body['sections']) == 2, 'source sections/inertance')
    Ep = Eq = gradient = H = D = prefix_Z = Q(0)
    last = None
    cells = 0
    for j, (section, length, z) in enumerate(zip(body['sections'], lengths, impedances, strict=True), 1):
        need(section['section'] == j and Q(section['length']) == length and Q(section['Z']) == z, 'complete section identity')
        # Integrate A(x)/Z, A=integral_0^x Z, rather than use the primary two-layer formula.
        D += prefix_Z*length/z+length*length/2
        H += length/z
        prefix_Z += z*length
        cursor = Q(0)
        for cell in section['cells']:
            lo, hi = map(Q, [cell['start'], cell['end']])
            p, flow = [list(map(Q, cell[k])) for k in ['p', 'Q']]
            need(lo == cursor and hi > lo and len(p) == len(flow) == 3, 'complete quadratic field partition')
            begin = value(p, lo), value(flow, lo)
            need(begin[0] == 0 if last is None else begin == last, 'reservoir/interface/H1 trace admission')
            nodes = [lo+(hi-lo)*Q(i, 4) for i in range(5)]
            weights = [7, 32, 12, 32, 7]
            Ep += (hi-lo)/180*sum(w*value(p, x)**2/z for w, x in zip(weights, nodes, strict=True))
            Eq += (hi-lo)/180*sum(w*z*value(flow, x)**2 for w, x in zip(weights, nodes, strict=True))
            dp, dq = [p[1], 2*p[2]], [flow[1], 2*flow[2]]
            derivative_values = [value(dp, x)**2/z+z*value(dq, x)**2 for x in [lo, (lo+hi)/2, hi]]
            gradient += (hi-lo)/12*(derivative_values[0]+4*derivative_values[1]+derivative_values[2])
            last = value(p, hi), value(flow, hi)
            cursor = hi
            cells += 1
        need(cursor == length, 'whole section covered')
    need(last is not None and last[1] == 0, 'closed valve trace')
    need(Ep+Eq == Q(row['energy']) == Q(body['energy']), 'full source energy')
    need(2*(Ep+Eq) == Q(row['residual_energy_fraction']) == Q(body['energy_fraction']), 'source normalization')
    need(gradient == Q(row['gradient_energy']), 'source gradient energy/H1 check')
    need(Q(body['time']) == Q(row['closure_witness']['closure_time']), 'source closure origin')
    return {'energy': Ep+Eq, 'pressure_energy_at_closure': Ep, 'flow_energy_at_closure': Eq,
            'pressure_weight_H': H, 'primitive_Poincare_D': D, 'field_cells': cells}


def lower(energy, H, n):
    energy, H, n = map(Q, (energy, H, n))
    need(energy >= 0 and H > 0 and n > 0, 'window domain')
    return max(Q(0), (energy*n-energy)/(H*n))


def cap_window(energy, H, cap):
    energy, H, cap = map(Q, (energy, H, cap))
    need(energy >= 0 and H > 0 and cap >= 0, 'cap domain')
    if energy == 0:
        return {'status': 'IDENTICALLY_ZERO', 'window_multiplier': None, 'window_pressure_squared_lower': Q(0)}
    if energy/H <= cap*cap:
        return {'status': 'NOT_DECIDED_BY_ENERGY', 'window_multiplier': None, 'window_pressure_squared_lower': None}
    def strict(n):
        return energy*(n-1) > H*cap*cap*n
    lo, hi = 1, 2
    while not strict(hi):
        hi *= 2
        need(hi.bit_length() <= 4096, 'registered integer window-search cap')
    while hi-lo > 1:
        middle = (lo+hi)//2
        if strict(middle):
            hi = middle
        else:
            lo = middle
    need(strict(hi) and not strict(hi-1), 'least sufficient integer multiplier')
    return {'status': 'FORCED_IN_EVERY_CERTIFIED_WINDOW', 'window_multiplier': hi,
            'window_pressure_squared_lower': lower(energy, H, hi)}


def verify(report, pin, study_sha):
    p = record.checked(pin)
    need(not any(n in sys.modules for n in ['kernel', 'study']), 'new primary imported')
    need(report['status'] == 'PASS' and report['version'] == record.VERSION and report['freeze_sha256'] == pin, 'header')
    need(report['parent_pins'] == source.PINS and report['unit_roles'] == p['unit_roles'] and report['limits'] == p['limits'], 'source/units/limits')
    flags = ['future_wave_histories_recomputed', 'exact_pressure_peak_or_attaining_time_identified', 'pressure_during_command_bounded',
        'old_energy_decisions_reclassified', 'damped_or_physical_line_recurrence_claimed', 'native_admission', 'physical_validation']
    for key in flags:
        need(report[key] is False, 'unsupported claim:'+key)
    need(type(report['new_measurements']) is int and report['new_measurements'] == 0 and report['operating_authority'] == 'none', 'source/authority')
    old_points, old_boxes, wave = source.accepted()
    points, windows, caps = [], [], []
    work = Counter()
    for old in old_points['cases']:
        state = field_integrals(old, source.field(old))
        work['complete_source_fields'] += 1
        work['Boole_polynomial_energy_cells'] += state['field_cells']
        energy, H, D = [state[k] for k in ['energy', 'pressure_weight_H', 'primitive_Poincare_D']]
        recurrent = energy/H
        need(recurrent**2 <= Q(old['pressure_fourth_upper']), 'accepted point upper consistency')
        points.append({k: old[k] for k in ['state_id', 'profile_id', 'point_id', 'actual_geometry', 'field_binding', 'energy', 'gradient_energy', 'closure_pressure_max']}|
            {'pressure_weight_H': H, 'primitive_Poincare_D': D, 'all_future_pressure_squared_lower': recurrent,
             'strictly_improves_closure_squared_lower': recurrent > Q(old['closure_pressure_max'])**2})
        for n in p['window_multipliers']:
            windows.append({'state_id': old['state_id'], 'window_multiplier': n, 'duration_squared': Q(n)*Q(n)*D,
                'pressure_squared_lower': lower(energy, H, n)})
        for cap in p['pressure_caps']:
            proof = cap_window(energy, H, cap)
            caps.append({'state_id': old['state_id'], 'cap': cap, **proof,
                'duration_squared': None if proof['window_multiplier'] is None else D*proof['window_multiplier']*proof['window_multiplier']})
    need(report['points'] == record.pack(points) and report['windows'] == record.pack(windows) and report['point_caps'] == record.pack(caps), 'complete point/window/cap matrix')
    by_id = {r['state_id']: r for r in points}
    offsets = {r['point_id']: r for r in wave['points']}
    expected_boxes = []
    membership = 0
    for old in old_boxes['cases']:
        candidates = []
        for point in points:
            if point['profile_id'] != old['profile_id']:
                continue
            displacement = offsets[point['point_id']]
            if any(Q(displacement[key]) < -Q(radius) or Q(displacement[key]) > Q(radius)
                   for key, radius in zip(['delta_T', 'delta_theta', 'delta_r'], old['radii'], strict=True)):
                continue
            need(point['all_future_pressure_squared_lower']**2 <= Q(old['pressure_fourth_upper']), 'whole box upper consistency')
            candidates.append(point)
            membership += 1
        need(len(candidates) == old['eligible_registered_points'] and candidates, 'complete membership cohort')
        best = sorted(enumerate(candidates), key=lambda item: (-item[1]['all_future_pressure_squared_lower'], item[0]))[0][1]
        outcomes = []
        for cap in p['pressure_caps']:
            c = Q(cap)
            if Q(old['pressure_fourth_upper']) <= c**4:
                status = 'CERTIFIED_CONTINUOUS_BOX_ALL_TIME'
            elif Q(old['registered_closure_lower']) > c:
                status = 'REFUTED_AT_REGISTERED_CLOSURE'
            elif best['all_future_pressure_squared_lower'] > c*c:
                status = 'REFUTED_BY_RECURRENT_ENERGY_BOUND'
            else:
                status = 'UNRESOLVED'
            outcomes.append(status)
        expected_boxes.append({k: old[k] for k in ['box_id', 'profile_id', 'radii', 'pressure_fourth_upper', 'registered_closure_lower', 'registered_closure_lower_state_id']}|
            {'eligible_registered_points': len(candidates), 'recurrent_squared_lower': best['all_future_pressure_squared_lower'],
             'recurrent_witness_state_id': best['state_id'], 'old_cap_decisions': old['cap_decisions'], 'cap_decisions': outcomes})
    need(report['boxes'] == record.pack(expected_boxes), 'all continuous-box cap decisions')
    pairs = []
    for old in old_points['pairs']:
        b, t = [by_id[old[k]] for k in ['BOX_state_id', 'TRIANGLE_state_id']]
        need(b['actual_geometry'] == t['actual_geometry'], 'matched smoothing geometry')
        delta = b['all_future_pressure_squared_lower']-t['all_future_pressure_squared_lower']
        need(delta >= 0, 'matched energy lower order')
        pairs.append({'BOX_state_id': b['state_id'], 'TRIANGLE_state_id': t['state_id'], 'lower_squared_reduction': delta,
            'strict_lower_bound_reduction': delta > 0, 'strict_actual_supremum_reduction_claimed': False})
    need(report['pairs'] == record.pack(pairs), 'complete smoothing pairs')
    counts = {'source_fields': len(points), 'positive_energy_states': sum(Q(r['energy']) > 0 for r in points),
        'zero_states': sum(Q(r['energy']) == 0 for r in points), 'fixed_window_roles': len(windows), 'point_cap_roles': len(caps),
        'point_cap_statuses': dict(Counter(c['status'] for c in caps)),
        'point_lower_improvements_over_closure': sum(r['strictly_improves_closure_squared_lower'] for r in points),
        'boxes': len(expected_boxes), 'box_cap_roles': 4*len(expected_boxes),
        'box_cap_statuses': dict(Counter(v for b in expected_boxes for v in b['cap_decisions'])),
        'new_box_refutations': sum(v == 'REFUTED_BY_RECURRENT_ENERGY_BOUND' for b in expected_boxes for v in b['cap_decisions']),
        'point_box_memberships': membership, 'smoothing_pairs': len(pairs),
        'strict_smoothing_lower_bound_reductions': sum(r['strict_lower_bound_reduction'] for r in pairs)}
    need(report['counts'] == counts and (len(points), len(expected_boxes), membership) == (850, 4250, 55250), 'whole summary')
    need(set(report) == {'version', 'status', 'freeze_sha256', 'parent_pins', 'counts', 'points', 'windows', 'point_caps', 'boxes', 'pairs',
        'unit_roles', 'limits', 'new_measurements', 'operating_authority', *flags}, 'whole report schema')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha, 'counts': counts,
        'independent_checks': dict(work), 'primary_kernel_imported': False, 'future_wave_solver_imported': False,
        'shared_source_Fraction_and_written_virial_theory': True, 'formal_proof_checker': False, 'physical_validation': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256')
    args = parser.parse_args()
    need(record.sha(record.HERE/'results/study.json') == args.study_sha256, 'external study identity')
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256, 'preserve_on_failure': True})
    result = verify(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
