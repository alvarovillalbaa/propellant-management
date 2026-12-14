"""Independent quadrature, generator norms and dyadic tail search."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import sys
import record
import source


def need(ok, why):
    if not ok:
        raise ValueError(why)


def value(poly, x):
    out = Q(0)
    for v in reversed(poly):
        out = out*x+v
    return out


def field_state(row, body, endpoints):
    for key in ['state_id', 'profile_id', 'point_id', 'actual_geometry']:
        need(body[key] == row[key], 'source field identity:'+key)
    g = row['actual_geometry']
    lengths, zs = [Q(g[k]) for k in ['t1', 't2']], [Q(g[k]) for k in ['Z1', 'Z2']]
    need(min(lengths+zs) > 0 and sum(a*z for a, z in zip(lengths, zs)) == 1, 'normalized geometry')
    need(len(body['sections']) == 2 and Q(body['actual_inertance']) == 1, 'source sections')
    Ep = Eq = F = cross = J = H = D = prefix = Q(0)
    G = {k: Q(0) for k in endpoints}
    last = None
    cells = 0
    for j, (section, length, z) in enumerate(zip(body['sections'], lengths, zs, strict=True), 1):
        need(section['section'] == j and Q(section['length']) == length and Q(section['Z']) == z, 'whole section identity')
        J += length*z
        H += length/z
        D += prefix*length/z+length*length/2
        prefix += z*length
        cursor = Q(0)
        for cell in section['cells']:
            lo, hi = Q(cell['start']), Q(cell['end'])
            p, flow = [list(map(Q, cell[k])) for k in ['p', 'Q']]
            need(lo == cursor and hi > lo and len(p) == len(flow) == 3, 'complete quadratic partition')
            begin = value(p, lo), value(flow, lo)
            need(begin[0] == 0 if last is None else begin == last, 'reservoir/interface/H1 traces')
            dp, dq = [p[1], 2*p[2]], [flow[1], 2*flow[2]]
            nodes = [lo+(hi-lo)*Q(i, 4) for i in range(5)]
            weights = [7, 32, 12, 32, 7]
            samples = [(value(p, x), value(flow, x), value(dp, x), value(dq, x)) for x in nodes]
            Ep += (hi-lo)/180*sum(w*pv*pv/z for w, (pv, qv, px, qx) in zip(weights, samples, strict=True))
            Eq += (hi-lo)/180*sum(w*z*qv*qv for w, (pv, qv, px, qx) in zip(weights, samples, strict=True))
            for k in endpoints:
                G[k] += (hi-lo)/180*sum(w*(z*qx*qx+(px+k*z*qv)**2/z) for w, (pv, qv, px, qx) in zip(weights, samples, strict=True))
            reduced = [samples[i] for i in [0, 2, 4]]
            F += (hi-lo)/12*sum(w*(px*px/z+z*qx*qx) for w, (pv, qv, px, qx) in zip([1, 4, 1], reduced, strict=True))
            # Integration by parts: boundary/interface p*Q cancels exactly.
            cross -= (hi-lo)/6*sum(w*pv*qx for w, (pv, qv, px, qx) in zip([1, 4, 1], reduced, strict=True))
            last = value(p, hi), value(flow, hi)
            cursor = hi
            cells += 1
        need(cursor == length, 'full section covered')
    E = Ep+Eq
    need(last is not None and last[1] == 0 and E == Q(row['energy']) == Q(body['energy']), 'closed valve/energy')
    need(2*E == Q(body['energy_fraction']) and F == Q(row['gradient_energy']), 'normalization/gradient')
    need(Q(body['time']) == Q(row['closure_witness']['closure_time']) and cross*cross <= 4*F*Eq, 'origin/cross Cauchy')
    return {'energy': E, 'pressure_energy_at_closure': Ep, 'flow_energy_at_closure': Eq,
        'gradient_energy': F, 'pressure_flow_cross': cross, 'inertance_J': J,
        'pressure_weight_H': H, 'primitive_Poincare_D': D, 'field_cells': cells}, G


def envelope(state, generators, rates):
    a, b = map(Q, rates)
    D = state['primitive_Poincare_D']
    deltas = [Q(0) if k == 0 else 1/(2/k+k*D) for k in [a, b]]
    greatest = max(generators[k] for k in [a, b])
    return {'rate_family': 'LOSSLESS' if b == 0 else 'STRICTLY_DAMPED' if a > 0 else 'INCLUDES_ZERO',
        'delta_lower': min(deltas), 'energy_decay_rate_lower': min(deltas)*Q(2, 3),
        'initial_generator_energy_endpoints': [generators[k] for k in [a, b]], 'initial_generator_energy_upper': greatest,
        'pressure_squared_exponential_prefactor': 12*state['inertance_J']*(greatest+b*b*state['energy']), 'energy_prefactor': 3}


def cap_proof(state, proof, cap, upper4):
    E, H, c, B, rho, upper = map(Q, [state['energy'], state['pressure_weight_H'], cap,
        proof['pressure_squared_exponential_prefactor'], proof['energy_decay_rate_lower'], upper4])
    out = {'status': None, 'sufficient_dyadic_step': None, 'sufficient_elapsed_time': None, 'tail_pressure_squared_upper': None}
    if E == 0:
        out.update(status='IDENTICALLY_ZERO', sufficient_dyadic_step=0, sufficient_elapsed_time=Q(0), tail_pressure_squared_upper=Q(0))
    elif c == 0:
        out['status'] = 'NO_IDENTICALLY_ZERO_FUTURE_TAIL'
    elif rho > 0:
        def strict(n):
            return B < c*c*2**n
        if strict(0):
            n = 0
        else:
            lo, hi = 0, 1
            while not strict(hi):
                hi *= 2
                need(hi <= 4096, 'registered integer search cap')
            while hi-lo > 1:
                mid = (lo+hi)//2
                if strict(mid):
                    hi = mid
                else:
                    lo = mid
            n = hi
        need(strict(n) and (n == 0 or not strict(n-1)), 'least sufficient dyadic step')
        out.update(status='UNIFORM_EVENTUAL_CAP_CERTIFIED', sufficient_dyadic_step=n,
            sufficient_elapsed_time=n/rho, tail_pressure_squared_upper=B/Q(2)**n)
    elif proof['rate_family'] == 'INCLUDES_ZERO':
        out['status'] = 'MIXED_RATE_EVENTUAL_CAP_REFUTED_BY_LOSSLESS_MEMBER' if E > H*c*c else 'MIXED_RATE_EVENTUAL_CAP_UNRESOLVED'
    elif upper <= c**4:
        out.update(status='LOSSLESS_ALL_TIME_CAP_CERTIFIED', sufficient_elapsed_time=Q(0))
    elif E > H*c*c:
        out['status'] = 'LOSSLESS_RECURRENT_CAP_VIOLATION'
    else:
        out['status'] = 'LOSSLESS_EVENTUAL_CAP_UNRESOLVED'
    return out


def reconstruct(pin):
    p = record.checked(pin)
    need(not any(n in sys.modules for n in ['kernel', 'study']), 'new primary imported')
    recurrence, old_points = source.accepted()
    parent_p = record.load(record.OWNER/'successors/recurrent-pressure-v1/protocol.json')
    need(p['pressure_caps'] == parent_p['pressure_caps'], 'parent cap roles')
    old_caps = {(c['state_id'], c['cap']): (i, c) for i, c in enumerate(recurrence['point_caps'])}
    need(len(old_caps) == 3400, 'unique parent caps')
    endpoints = sorted({Q(k) for c in p['friction_cards'] for k in c['kappa_interval']})
    states, rates, caps = [], [], []
    contrasts = 0
    for row in recurrence['points']:
        old = old_points[row['state_id']]
        state, G = field_state(old, source.field(row), endpoints)
        need(state['pressure_weight_H'] == Q(row['pressure_weight_H']) and state['primitive_Poincare_D'] == Q(row['primitive_Poincare_D']), 'oriented H/D parity')
        states.append({k: row[k] for k in ['state_id', 'profile_id', 'point_id', 'actual_geometry', 'field_binding']}|
            {**state, 'parent_pressure_fourth_upper': old['pressure_fourth_upper'], 'parent_recurrent_squared_lower': row['all_future_pressure_squared_lower']})
        for card in p['friction_cards']:
            proof = envelope(state, G, card['kappa_interval'])
            rid = len(rates)
            rates.append({'rate_row_id': rid, 'state_id': row['state_id'], 'friction_card': card['id'], 'kappa_interval': card['kappa_interval'], **proof})
            for c in p['pressure_caps']:
                idx, parent = old_caps[row['state_id'], c]
                outcome = cap_proof(state, proof, c, old['pressure_fourth_upper'])
                caps.append({'rate_row_id': rid, 'cap': c, 'parent_cap_index': idx,
                    **{k: outcome[k] for k in ['status', 'sufficient_dyadic_step', 'sufficient_elapsed_time']}})
                contrasts += Q(c) > 0 and parent['status'] == 'FORCED_IN_EVERY_CERTIFIED_WINDOW' and outcome['status'] == 'UNIFORM_EVENTUAL_CAP_CERTIFIED'
    counts = {'source_fields': len(states), 'positive_energy_states': sum(r['energy'] > 0 for r in states),
        'zero_states': sum(r['energy'] == 0 for r in states), 'source_field_cells': sum(r['field_cells'] for r in states),
        'state_rate_roles': len(rates), 'pressure_cap_roles': len(caps), 'parent_lossless_cap_roles': len(old_caps),
        'cap_statuses': dict(Counter(r['status'] for r in caps)),
        'positive_lossless_recurrence_now_settles': contrasts}
    need((len(states), len(rates), len(caps)) == (850, 3400, 13600), 'whole matrix')
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': source.PINS,
        'states': states, 'rates': rates, 'caps': caps, 'counts': counts, 'unit_roles': p['unit_roles'], 'limits': p['limits'],
        'new_measurements': 0, 'new_empirical_source_bodies': 0, 'source_fields_copied': False,
        'damped_closure_process_computed': False, 'future_wave_time_grid_computed': False,
        'sharp_decay_or_minimum_settling_time_identified': False, 'physical_friction_identified': False,
        'old_lossless_results_or_boxes_reclassified': False, 'native_or_consumer_admission': False,
        'physical_validation': False, 'operating_authority': 'none'}
    work = {'complete_fields_reopened': len(states), 'Boole_Simpson_cells': counts['source_field_cells'],
        'distinct_generator_rate_endpoints': len(endpoints), 'generator_norm_integrals': len(endpoints)*len(states),
        'direct_generator_quadrature_cells': len(endpoints)*counts['source_field_cells'], 'state_rate_rows_rebuilt': len(rates), 'cap_rows_rebuilt': len(caps)}
    return record.pack(expected), work


def compare(report, expected):
    need(set(report) == set(expected), 'complete report schema')
    for name in expected:
        need(type(report[name]) is type(expected[name]) and record.encoded(report[name]) == record.encoded(expected[name]), 'complete field:'+name)


def verify(report, pin, study_sha):
    expected, work = reconstruct(pin)
    compare(report, expected)
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha,
        'counts': expected['counts'], 'independent_checks': work, 'new_primary_kernel_or_study_imported': False,
        'future_wave_solver_imported': False, 'source_Fraction_and_written_theory_shared': True,
        'formal_proof_checker': False, 'physical_validation': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    need(record.sha(record.HERE/'results/study.json') == a.study_sha256, 'external study identity')
    if a.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': a.freeze_sha256, 'study_sha256': a.study_sha256, 'preserve_on_failure': True})
    r = verify(record.load(record.HERE/'results/study.json'), a.freeze_sha256, a.study_sha256)
    path = record.HERE/'results/audit.json'
    if a.mode == 'capture':
        record.write(path, r)
    elif record.sha(path) != a.audit_sha256 or path.read_bytes() != record.encoded(r):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': r['counts']}, sort_keys=True))
