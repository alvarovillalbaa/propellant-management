"""Resolution-only successor; physical methods and all source rows reused in place."""
import argparse
import json
from fractions import Fraction as F
from pathlib import Path
import sys
import time
import shared
original = shared.original
admission = original.admission
HERE = Path(__file__).resolve().parent
VERSION = 'ae08/fluid-inertance/1.0.2'
encoded, exclusive = original.encoded, original.exclusive
one, descriptor, aggregate_differences = original.one, original.descriptor, original.aggregate_differences

def seal():
    shared.verify()
    files = dict(admission.load(HERE / 'source-binding.json')['owner_files'])
    files.update({str(p.relative_to(admission.OWNER)): admission.sha(p) for p in HERE.rglob('*') if p.is_file() and 'results' not in p.relative_to(HERE).parts and p.name != 'freeze.json'})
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
    if not args.freeze_sha256: parser.error('external freeze required')
    settings = checked(args.freeze_sha256)
    try:
        is_audit = args.mode in ('audit', 'replay-audit')
        if is_audit:
            if not args.study_sha256: parser.error('external study digest required')
            checker = shared.module('_ae08_inertia_corrected_audit', HERE / 'audit.py')
            result = checker.check(sys.modules[__name__], args.freeze_sha256, args.study_sha256)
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
    print(encoded({'status': result['status'], 'mode': args.mode, 'sha256': admission.sha(path)}).decode().strip())

if __name__ == '__main__': main()
