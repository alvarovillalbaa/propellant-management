"""Versioned correction of exact-contact metadata; old reports stay immutable."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def unique(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate key')
            d[k] = v
        return d
    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def result(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('contact external freeze differs')
    for name, h in load(HERE / 'freeze.json')['files_sha256'].items():
        if sha(HERE / name) != h:
            raise ValueError('contact source differs')
    p = load(HERE / 'protocol.json')
    if sha(PARENT / 'results/study.json') != p['parent_study_sha256'] or sha(PARENT / 'results/audit.json') != p['parent_audit_sha256']:
        raise ValueError('contact parent differs')
    parent = load(PARENT / 'results/study.json')
    rows = []
    for c in parent['cases']:
        lower = F(c['sampled_spatial_essential_sup_lower'])
        exact = None
        if c['gradient_energy'] is None:
            status = 'UPPER_UNAVAILABLE_FOR_STEP'
        elif lower ** c['bound_root_degree'] == F(c['bound_radicand']):
            status, exact = 'EXACT_BOUND_CONTACT', str(lower)
        else:
            status = 'BOUND_GAP_RETAINED'
        rows.append({'case_id': c['id'], 'status': status, 'exact_postclosure_pressure_supremum': exact})
    from collections import Counter
    return {'version': p['version'], 'status': 'PASS', 'freeze_sha256': pin, 'parent_study_sha256': p['parent_study_sha256'],
        'cases': rows, 'counts': dict(Counter(c['status'] for c in rows)),
        'old_bounds_or_reports_changed': False, 'old_positive_energy_exact_peak_metadata_is_exhaustive': False,
        'limits': p['limits']}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--report-sha256')
    a = cli.parse_args()
    obj = result(a.freeze_sha256)
    path = HERE / 'results/contact.json'
    if a.mode == 'capture':
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(encoded(obj))
    elif sha(path) != a.report_sha256 or path.read_bytes() != encoded(obj):
        raise ValueError('contact exact replay differs')
    print(json.dumps({'status': 'PASS', 'report_sha256': sha(path), 'counts': obj['counts']}))


if __name__ == '__main__':
    main()
