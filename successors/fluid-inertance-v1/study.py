"""Full258-row frozen closure-tail capture; all failures remain scheduled."""

import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import time

import admission
import column
import remainder

HERE = Path(__file__).resolve().parent
VERSION = 'ae08/fluid-inertance/1.0.0'


def encoded(value): return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def exclusive(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle: handle.write(encoded(value))


def seal():
    admission.checked()
    files = {str(p.relative_to(admission.OWNER)): admission.sha(p) for p in HERE.rglob('*')
             if p.is_file() and 'results' not in p.relative_to(HERE).parts and p.name != 'freeze.json'}
    files.update({name: meta['sha256'] for name, meta in admission.load(HERE / 'source-binding.json')['owner_files'].items()})
    for name, digest in admission.load(HERE / 'development.json')['evidence_receipts'].items():
        if admission.sha(admission.OWNER / name) != digest: raise ValueError('development evidence changed')
        files[name] = digest
    exclusive(HERE / 'freeze.json', {'version': VERSION, 'owner_files': files})


def checked(expected=None):
    if expected is not None and admission.sha(HERE / 'freeze.json') != expected: raise ValueError('external freeze differs')
    frozen = admission.load(HERE / 'freeze.json')
    if frozen['version'] != VERSION: raise ValueError('freeze version differs')
    for name, digest in frozen['owner_files'].items():
        if admission.sha(admission.OWNER / name) != digest: raise ValueError('frozen source drift: ' + name)
    return admission.load(HERE / 'protocol.json')


def descriptor(source, ratio):
    return {'slot_id': source['slot_id'], 'guard_depth': source['guard_depth'],
            'closing_duration_s_exact': source['closing_duration_s_exact'], 'inertia_time_over_closing_time_exact': str(ratio),
            'source_row_sha256': hashlib.sha256(encoded(source)).hexdigest(),
            'physical_validation': False, 'acoustic_applicability': 'UNIDENTIFIED_LINE_GEOMETRY_AND_WAVE_SPEED',
            'full_horizon_readiness': False, 'operating_authority': 'none'}


def aggregate_differences(a, b, settings):
    if [p['log_opening'] for p in a['checkpoints']] != [p['log_opening'] for p in b['checkpoints']]:
        raise ValueError('complete checkpoint coordinates differ')
    result = {}
    for left, right in zip(a['checkpoints'], b['checkpoints'], strict=True):
        for name, value in column.differences(left, right, settings).items():
            current = result.setdefault(name, {'maximum_absolute_difference': 0., 'maximum_fraction_of_tolerance': 0., 'pass': True})
            current['maximum_absolute_difference'] = max(current['maximum_absolute_difference'], value['absolute_difference'])
            current['maximum_fraction_of_tolerance'] = max(current['maximum_fraction_of_tolerance'], value['absolute_difference'] / value['tolerance'])
            current['pass'] = current['pass'] and value['pass']
    return result


def one(slot, guard, source, ratio, hydraulic, settings):
    tau = F(source['closing_duration_s_exact'])
    p = column.prepare(hydraulic.model(slot, guard), tau, ratio, hydraulic, settings)
    comparison = remainder.comparison(p)
    solutions = [column.integrate(p, rate) for rate in settings['primary_log_steps_per_unit']]
    final = solutions[-1]
    refinement = [aggregate_differences(s, final, settings) for s in solutions[:-1]]
    end = final['final']; tolerances = settings['absolute_tolerances']
    scale = p['kinetic0_J'] + abs(end['head_work_J']) + end['line_dissipation_J'] + end['valve_dissipation_J'] + end['column_kinetic_J']
    mechanical_limit = min(tolerances['mechanical_energy_J'], settings['mechanical_roundoff_floor_J'] + settings['mechanical_relative_tolerance'] * scale)
    tests = {'mass': abs(final['mass_residual_kg']) <= tolerances['mass_kg'],
             'thermal': abs(final['thermal_residual_J']) <= tolerances['thermal_energy_J'],
             'mechanical_with_initial_kinetic': abs(final['mechanical_residual_J']) <= mechanical_limit,
             'credit': 0 <= end['credited_mass_kg'] <= end['outflow_kg'] + tolerances['outflow_kg'],
             'refinement': all(v['pass'] for group in refinement for v in group.values())}
    tail = remainder.tail(p, end, comparison)
    if p['complete']:
        tests['remaining_mass_budget'] = F(tail['additional_outflow_upper_kg_exact']) <= F(str(tolerances['outflow_kg']))
        tests['remaining_work_budget'] = all(F(tail[key]) <= F(str(tolerances['mechanical_energy_J'])) for key in
            ['remaining_kinetic_upper_J_exact', 'remaining_head_work_upper_J_exact', 'remaining_line_dissipation_upper_J_exact', 'remaining_valve_dissipation_upper_J_exact'])
    return {**descriptor(source, ratio), 'mode': 'INERTIAL_COLUMN_TAIL', 'numerical_status': 'PASS' if all(tests.values()) else 'FAIL',
            'parameters': {key: p[key] for key in ('mass0', 'temperature0', 'eta0', 'velocity0', 'q0', 'head0', 'R', 'K', 'rho', 'area', 'cp', 'r', 'am', 'ae', 'kl', 'kv', 'inertance_m_inv', 'kinetic0_J', 'exact_coefficients')},
            'response': final, 'refinement': refinement, 'checks': tests, 'mechanical_tolerance_J': mechanical_limit,
            'comparison': comparison, 'remainder': tail,
            'closure_complete_within_known_horizon': p['complete'],
            'command_time_s_exact': str(p['command_exact']), 'computed_horizon_s_exact': str(p['command_exact'] + p['known_duration']),
            'retained_quasi_steady_outflow_kg': source['response']['final']['outflow_kg'],
            'inertial_minus_quasi_outflow_kg': end['outflow_kg'] - source['response']['final']['outflow_kg'],
            'domain_interpretation': 'Mathematical continuation after any recorded sampled proxy-domain exit; no continuous compliance or physical closure pressure.'}


def capture(freeze):
    settings = checked(freeze); slots, guards, closing, parents, hydraulic, _ = admission.checked()
    si = {s['slot_id']: s for s in slots}; gi = {(g['slot_id'], g['guard_depth']): g for g in guards}
    rows = []; start = time.monotonic()
    for parent in parents:
        if parent['mode'] != 'PRESSURE_COUPLED_AREA_TAIL':
            rows.append({**descriptor(parent, F(0)), 'mode': 'INHERITED_SOURCE_SCALARS', 'source_mode': parent['mode'], 'new_tail_computed': False})
            continue
        rows.append({**descriptor(parent, F(0)), 'mode': 'RETAINED_QUASI_STEADY_TAIL',
                     'source_numerical_status': parent['numerical_status'], 'new_tail_computed': False,
                     'retained_outflow_kg': parent['response']['final']['outflow_kg']})
        for ratio in map(F, settings['inertia_time_over_closing_time_exact']):
            try:
                if time.monotonic() - start > settings['phase_wall_limit_s']: raise TimeoutError('registered primary phase budget')
                key = parent['slot_id'], parent['guard_depth']; row = one(si[key[0]], gi[key], parent, ratio, hydraulic, settings)
            except Exception as error:
                row = {**descriptor(parent, ratio), 'mode': 'RETAINED_NUMERICAL_OR_DOMAIN_ERROR', 'type': type(error).__name__, 'reason': str(error)}
            rows.append(row)
        print(json.dumps({'slot': parent['slot_id'], 'depth': parent['guard_depth'], 'duration': parent['closing_duration_s_exact'], 'rows_retained': len(rows)}), flush=True)
    inertial = [r for r in rows if r['mode'] == 'INERTIAL_COLUMN_TAIL']
    errors = [{key: r[key] for key in ('slot_id', 'guard_depth', 'closing_duration_s_exact', 'inertia_time_over_closing_time_exact', 'mode')}
              for r in rows if r['mode'] == 'RETAINED_NUMERICAL_OR_DOMAIN_ERROR' or r.get('numerical_status') == 'FAIL']
    if len(rows) != settings['scheduled_rows'] or len(inertial) != settings['new_inertial_tails']: errors.append({'reason': 'complete denominator not reached'})
    return {'version': VERSION, 'freeze_sha256': freeze, 'status': 'FAIL' if errors else 'PASS', 'rows': rows,
            'retained_errors': errors, 'counts': {'scheduled_rows': len(rows), 'inertial_tails': len(inertial), 'errors_or_failed_rows': len(errors)},
            'physical_validation': False, 'new_measurements': 0, 'new_untouched_holdout': False, 'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('seal', 'capture', 'audit', 'replay', 'replay-audit'))
    parser.add_argument('--freeze-sha256'); parser.add_argument('--study-sha256'); args = parser.parse_args()
    if args.mode == 'seal': seal(); print(admission.sha(HERE / 'freeze.json')); return
    if not args.freeze_sha256: parser.error('external freeze digest required')
    settings = checked(args.freeze_sha256)
    try:
        is_audit = args.mode in ('audit', 'replay-audit')
        if is_audit:
            if not args.study_sha256: parser.error('external study digest required')
            import audit
            result = audit.check(args.freeze_sha256, args.study_sha256)
        else: result = capture(args.freeze_sha256)
        checked(args.freeze_sha256)
        path = HERE / 'results' / ('independent.json' if is_audit else 'study.json'); raw = encoded(result)
        if len(raw) > settings['maximum_primary_report_bytes']: raise RuntimeError('registered report byte cap')
        if args.mode.startswith('replay'):
            if path.read_bytes() != raw: raise AssertionError('scientific exact-byte replay differs')
        else: exclusive(path, result)
        if result['status'] != 'PASS': raise RuntimeError('retained complete-study failures; no numerical acceptance')
    except Exception as error:
        failure = HERE / 'results' / (args.mode + '-first-failure.json')
        if not failure.exists(): exclusive(failure, {'phase': args.mode, 'type': type(error).__name__, 'reason': str(error)})
        raise
    print(json.dumps({'status': result['status'], 'mode': args.mode, 'sha256': admission.sha(path)}))


if __name__ == '__main__': main()
