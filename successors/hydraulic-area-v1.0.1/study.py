"""Exclusive freeze, first capture and exact replay of all registered slots."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

import hydraulics as h
import source

HERE = Path(__file__).resolve().parent
VERSION = 'ae08/hydraulic-area/1.0.1'
FILES = ('README.md', 'reference.md', 'protocol.json', 'deviation.json',
         'source-audit.json', 'source-contract.json', 'development.json',
         'source.py', 'hydraulics.py', 'audit_reference.py', 'study.py',
         'audit.py', 'tests/unit/test_hydraulics.py')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return source.parent.load(path)


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def exclusive(path, value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(value))
    return sha(path)


def checked(freeze_sha256):
    if sha(HERE / 'freeze.json') != freeze_sha256:
        raise ValueError('external scientific freeze differs')
    freeze = load(HERE / 'freeze.json')
    if freeze['version'] != VERSION or set(freeze['files']) != set(FILES):
        raise ValueError('freeze closure differs')
    for name, expected in freeze['files'].items():
        if sha(HERE / name) != expected:
            raise ValueError('frozen source drift: ' + name)
    settings = load(HERE / 'protocol.json')
    if settings['version'] != VERSION:
        raise ValueError('scientific version differs')
    slots, guards, closing = source.checked()
    return settings, slots, guards, closing


def one(slot, guard, parent, tau, settings):
    base = {'slot_id': parent['slot_id'], 'guard_depth': parent['guard_depth'],
            'closing_duration_s_exact': str(tau),
            'source_guard_row_sha256': hashlib.sha256(encoded(guard)).hexdigest(),
            'source_closing_row_sha256': hashlib.sha256(encoded(parent)).hexdigest(),
            'physical_validation': False, 'operating_authority': 'none',
            'full_horizon_readiness': False, 'continuous_compliance_certified': False}
    if tau == 0 or h.active_seed(guard) is None:
        return {**base, 'mode': 'INHERITED_PARENT_SCALARS',
                'inherited_parent_mode': parent['mode'],
                'inherited_parent_supply_status': parent['supply_status'],
                'new_hydraulic_tail_computed': False}
    p = h.model(slot, guard)
    initial = {key: p[key] for key in ['mass0', 'temperature0', 'eta0', 'velocity0',
                                      'q0', 'head0', 'R', 'K', 'backpressure']}
    if p['K'] <= 0:
        return {**base, 'mode': 'NO_COMPATIBLE_PASSIVE_OPEN_VALVE', 'initial': initial,
                'reason': 'Matching the source q0 needs nonpositive finite passive K; no clipping or retuning.',
                'new_hydraulic_tail_computed': False}
    solutions = [h.integrate(p, tau, n, settings['checkpoint_count_per_segment'])
                 for n in settings['primary_substeps_per_segment']]
    final = solutions[-1]
    tolerances = settings['absolute_tolerances']
    convergence = [h.difference(s['final'], final['final'], tolerances)
                   for s in solutions[:-1]]
    checks = {
        'initial_flow_match': abs(h.flow(p['head0'], 1., p['R'], p['K']) - p['q0']) <= tolerances['initial_flow_match_kg_s'],
        'mass_balance': abs(final['mass_residual_kg']) <= tolerances['mass_kg'],
        'thermal_balance': abs(final['thermal_residual_J']) <= tolerances['thermal_energy_J'],
        'mechanical_balance': abs(final['mechanical_residual_J']) <= tolerances['mechanical_energy_J'],
        'pressure_identity': final['pressure_identity_max_abs_Pa'] <= tolerances['pressure_identity_Pa'],
        'convergence': all(x['pass'] for row in convergence for x in row.values()),
    }
    baseline = float(F(parent['additional_outflow_kg_exact']))
    return {**base, 'mode': 'PRESSURE_COUPLED_AREA_TAIL', 'initial': initial,
            'new_hydraulic_tail_computed': True, 'response': final,
            'primary_refinement': convergence, 'numerical_checks': checks,
            'numerical_status': 'PASS' if all(checks.values()) else 'FAIL',
            'known_horizon_s_exact': str(p['horizon_exact']),
            'command_time_s_exact': str(p['command_exact']),
            'computed_until_s_exact': str(min(p['horizon_exact'], p['command_exact'] + tau)),
            'closure_complete_within_known_horizon': p['command_exact'] + tau <= p['horizon_exact'],
            'parent_prescribed_tail_outflow_kg': baseline,
            'area_minus_prescribed_tail_outflow_kg': final['final']['outflow_kg'] - baseline,
            'area_over_prescribed_tail_outflow': final['final']['outflow_kg'] / baseline,
            'constant_head_full_closure_ratio': 2 / (1 + (p['K'] / (p['R'] + p['K'])) ** .5),
            'source_status_not_promoted': parent['supply_status']}


def capture(freeze):
    settings, slots, guards, parents = checked(freeze)
    slot_index = {s['slot_id']: s for s in slots}
    guard_index = {(g['slot_id'], g['guard_depth']): g for g in guards}
    rows = []
    for parent in parents:
        guard = guard_index[parent['slot_id'], parent['guard_depth']]
        tau = F(parent['closing_duration_s_exact'])
        try:
            row = one(slot_index[parent['slot_id']], guard, parent, tau, settings)
        except Exception as exc:
            row = {'slot_id': parent['slot_id'], 'guard_depth': parent['guard_depth'],
                   'closing_duration_s_exact': str(tau), 'mode': 'RETAINED_NUMERICAL_FAILURE',
                   'error': type(exc).__name__ + ':' + str(exc)}
        rows.append(row)
    checked(freeze)
    failed = [r for r in rows if r['mode'] == 'RETAINED_NUMERICAL_FAILURE' or r.get('numerical_status') == 'FAIL']
    return {'version': VERSION, 'freeze_sha256': freeze,
            'source_contract_sha256': sha(HERE / 'source-contract.json'),
            'status': 'FAIL' if failed else 'PASS', 'cases': rows,
            'new_measurements': 0, 'new_untouched_holdout': False,
            'physical_validation': False, 'full_horizon_readiness': False,
            'continuous_compliance_certified': False, 'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['seal', 'capture', 'audit', 'replay', 'audit-replay'])
    for name in ['freeze', 'study', 'audit']:
        parser.add_argument('--' + name + '-sha256')
    args = parser.parse_args()
    if args.action == 'seal':
        if (HERE / 'results').exists():
            raise ValueError('source outcome already exists')
        source.checked()
        print(exclusive(HERE / 'freeze.json', {'version': VERSION,
                        'files': {name: sha(HERE / name) for name in FILES}}))
        return
    settings, *_ = checked(args.freeze_sha256)
    is_audit = args.action in ['audit', 'audit-replay']
    replay = args.action in ['replay', 'audit-replay']
    path = HERE / 'results' / ('independent.json' if is_audit else 'study.json')
    if not replay:
        exclusive(HERE / 'results' / ('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),
                  {'action': args.action, 'freeze_sha256': args.freeze_sha256,
                   'study_sha256': args.study_sha256})
    if is_audit:
        if sha(HERE / 'results/study.json') != args.study_sha256:
            raise ValueError('external first-study hash differs')
        import audit
        result = audit.check(args.freeze_sha256, args.study_sha256)
    else:
        result = capture(args.freeze_sha256)
    raw = encoded(result)
    if len(raw) > settings['maximum_report_bytes']:
        raise ValueError('registered report byte cap exceeded')
    if replay:
        expected = args.audit_sha256 if is_audit else args.study_sha256
        if sha(path) != expected or path.read_bytes() != raw:
            raise ValueError('exact-byte replay differs')
    else:
        exclusive(path, result)
    print(json.dumps({'status': result['status'], 'sha256': sha(path), 'bytes': len(raw)}))
    if not replay and result['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()

