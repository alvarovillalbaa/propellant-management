"""Accepted lossless points and confined complete closure-field bodies."""
import gzip
import hashlib
from pathlib import Path
import record

PINS = {
    'recurrent-pressure-v1': {
        'freeze.json': '171fce8f7b11456c7f79f3ca7fd04ce21a55b4ed54816270a9023f3a8f7a2836',
        'results/study.json': '910b6e06e9578ce6feef03f9fc3be9a5e4892a9a03b5870cb9eeacc8162b021b',
        'results/audit.json': '4c413ad68b0d29ee249c18aefb2bd78f39410892b8e09eeead1a76670c4d4330'},
    'mismatch-pressure-v1': {
        'freeze.json': '59fff4a5fdf6a02db79a61af96453c86a1a22c821b136037c04f791ba6518833',
        'results/study.json': 'bd4bf6db21d97bfbd06c317d3734f8eccbcf8e26c3fd8e4bbe1ab3129e38203c',
        'results/audit.json': 'deab86c4f2f62d903c50ca4f8f8d68079173b53003f018efadf52828d036fce3'}}


def accepted():
    reports = []
    for stage, pins in PINS.items():
        base = record.OWNER/'successors'/stage
        for name, value in pins.items():
            if len(value) != 64 or record.sha(base/name) != value:
                raise ValueError('parent identity:'+stage+'/'+name)
        r, a = [record.load(base/n) for n in ['results/study.json', 'results/audit.json']]
        if r['status'] != a['status'] or r['status'] != 'PASS' or a['study_sha256'] != pins['results/study.json'] or a['counts'] != r['counts']:
            raise ValueError('accepted audit:'+stage)
        reports.append(r)
    recurrence, pressure = reports
    if (len(recurrence['points']), len(recurrence['point_caps']), len(pressure['cases'])) != (850, 3400, 850):
        raise ValueError('complete old point cohort')
    by_id = {r['state_id']: r for r in pressure['cases']}
    if len(by_id) != 850:
        raise ValueError('unique state IDs')
    for row in recurrence['points']:
        old = by_id[row['state_id']]
        for key in ['actual_geometry', 'field_binding', 'energy', 'gradient_energy', 'profile_id', 'point_id']:
            if row[key] != old[key]:
                raise ValueError('source join:'+key)
    return recurrence, by_id


def field(row):
    b = row['field_binding']
    base = record.OWNER/'successors/wave-mismatch-v1'
    name = b['path']
    path = base/name
    if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base):
        raise ValueError('field path confinement')
    if path.stat().st_size != b['gzip_bytes'] or record.sha(path) != b['gzip_sha256']:
        raise ValueError('compressed field identity')
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(2097153)
    if len(raw) > 2097152 or len(raw) != b['canonical_bytes'] or hashlib.sha256(raw).hexdigest() != b['canonical_sha256']:
        raise ValueError('complete field identity')
    value = record.decode(raw)
    if record.encoded(value) != raw:
        raise ValueError('canonical field encoding')
    return value
