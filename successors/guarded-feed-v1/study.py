"""Exclusive frozen policy capture, independently audited accounting and replay."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae08/guarded-feed/1.0.0'
FILES = ('README.md', 'reference.md', 'protocol.json', 'cases.json', 'source-contract.json', 'development.json', 'deviation.json', 'upstream.py', 'guard.py', 'control.py', 'study.py', 'audit.py', 'tests/unit/test_guard.py')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate JSON key: ' + key)
            result[key] = value
        return result
    def bad(value):
        raise ValueError('nonfinite JSON: ' + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=bad)

def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()

def exclusive(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = encoded(value)
    with path.open('xb') as stream:
        stream.write(raw)
    return sha(raw)

def sources():
    contract = load((HERE / 'source-contract.json').read_bytes())
    for name, record in contract['files'].items():
        relative = Path(name); path = (OWNER / relative).resolve()
        if relative.is_absolute() or '..' in relative.parts or not path.is_relative_to(OWNER):
            raise ValueError('unconfined upstream path')
        raw = path.read_bytes()
        if len(raw) != record['bytes'] or sha(raw) != record['sha256']:
            raise ValueError('upstream drift: ' + name)
    from upstream import legacy, physics, I, PARENT
    legacy._source_binding()
    if Path(physics.__file__).resolve() != PARENT / 'physics.py' or Path(sys.modules[I.__module__].__file__).resolve() != PARENT / 'arithmetic.py':
        raise ValueError('unbound numerical module origin')
    parent = load((PARENT / 'results/study.json').read_bytes())
    slots = inputs(); expected = [{k: row[k] for k in ('slot_id', 'case', 'policy', 'selection')} for row in parent['cases']]
    if slots != expected:
        raise ValueError('exposed input selection differs from pinned parent')
    protocol = load((HERE / 'protocol.json').read_bytes())
    if [row['slot_id'] for row in slots] != protocol['registered_slots']:
        raise ValueError('registered slot order differs')
    return protocol

def inputs():
    return load((HERE / 'cases.json').read_bytes())['slots']

def checked(digest):
    raw = (HERE / 'freeze.json').read_bytes()
    if sha(raw) != digest:
        raise ValueError('external freeze differs')
    freeze = load(raw)
    if freeze['version'] != VERSION or set(freeze['files']) != set(FILES):
        raise ValueError('frozen closure differs')
    for name, digest in freeze['files'].items():
        if sha((HERE / name).read_bytes()) != digest:
            raise ValueError('frozen local drift: ' + name)
    return sources()

def build(digest):
    from guard import run
    protocol = checked(digest); cases = []
    for slot in inputs():
        for depth in protocol['guard_depths']:
            try:
                row = run(slot, depth, protocol)
            except Exception as exc:
                row = {'slot_id': slot['slot_id'], 'guard_depth': depth, 'retained_failure': type(exc).__name__ + ':' + str(exc)}
            cases.append(row)
            print(slot['slot_id'], depth, row.get('supply_status', row.get('retained_failure')), file=sys.stderr, flush=True)
    checked(digest)
    return {'version': VERSION, 'freeze_sha256': digest, 'source_contract_sha256': sha((HERE / 'source-contract.json').read_bytes()), 'cases': cases, 'new_controller_information': 'perfect model/state and held current-interval inputs', 'source_actions_recomputed': True, 'policy': 'prove prefix then latch zero flow', 'physical_validation': False, 'physical_delivery_validated': False, 'operational_readiness': 'not_established', 'formal_proof_checker': False, 'new_measurements': 0, 'independent_holdout': False, 'limits': protocol['limits']}

def audit(digest, study_sha):
    import audit as checker
    protocol = checked(digest); raw = (HERE / 'results/study.json').read_bytes()
    if sha(raw) != study_sha:
        raise ValueError('external first-study digest differs')
    report = load(raw)
    if report['freeze_sha256'] != digest:
        raise ValueError('first-study freeze differs')
    result = checker.check(report, protocol)
    checked(digest)
    return {'version': VERSION, 'freeze_sha256': digest, 'study_sha256': study_sha, **result}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['seal', 'capture', 'audit', 'replay', 'audit-replay'])
    for name in ('freeze', 'study', 'audit'):
        parser.add_argument('--' + name + '-sha256')
    args = parser.parse_args()
    if args.action == 'seal':
        if (HERE / 'results').exists():
            raise ValueError('first phase claim already exists')
        sources()
        print(exclusive(HERE / 'freeze.json', {'version': VERSION, 'files': {name: sha((HERE / name).read_bytes()) for name in FILES}}))
        return 0
    protocol = checked(args.freeze_sha256)
    if args.action in ('capture', 'audit'):
        if args.action == 'audit' and sha((HERE / 'results/study.json').read_bytes()) != args.study_sha256:
            raise ValueError('external study differs before audit claim')
        exclusive(HERE / ('results/first-attempt.json' if args.action == 'capture' else 'results/first-audit-attempt.json'), {'action': args.action, 'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256})
        result = build(args.freeze_sha256) if args.action == 'capture' else audit(args.freeze_sha256, args.study_sha256)
        print(exclusive(HERE / ('results/study.json' if args.action == 'capture' else 'results/independent.json'), result))
        if len(encoded(result)) > protocol['maximum_report_bytes']:
            raise ValueError('report exceeds predeclared byte budget; first output retained')
        return int(args.action == 'audit' and result['status'] != 'PASS')
    raw = (HERE / ('results/study.json' if args.action == 'replay' else 'results/independent.json')).read_bytes()
    expected = args.study_sha256 if args.action == 'replay' else args.audit_sha256
    if sha(raw) != expected:
        raise ValueError('external first-output digest differs')
    result = build(args.freeze_sha256) if args.action == 'replay' else audit(args.freeze_sha256, args.study_sha256)
    if raw != encoded(result):
        raise ValueError('byte-exact replay differs')
    print('PASS exact ' + args.action + ' ' + sha(raw))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
