"""Reopen complete accepted point/box/field evidence, without a wave solver."""
import gzip
import hashlib
from pathlib import Path
import record

PINS = {
    'mismatch-pressure-v1': {'freeze.json': '59fff4a5fdf6a02db79a61af96453c86a1a22c821b136037c04f791ba6518833',
        'results/study.json': 'bd4bf6db21d97bfbd06c317d3734f8eccbcf8e26c3fd8e4bbe1ab3129e38203c',
        'results/audit.json': 'deab86c4f2f62d903c50ca4f8f8d68079173b53003f018efadf52828d036fce3'},
    'box-pressure-v1.0.1': {'freeze.json': '87626d5934ae176298ff2fb266dcfa74099e791fa501b8180918bf19e8eb25bf',
        'results/study.json': 'dba9d0c52cfbe581c8b8d7ed78fe158dc936673611e790e7450eb8721040f770',
        'results/audit.json': '9c7e3912f59864bed13196da7e41c7c1d693aa605c6af214a89eb4265d4c6530'},
    'wave-mismatch-v1': {'freeze.json': '57b18ff8e49efcc59f56a78a8d689fcde4d7c45b8d3cb74083be2bb026cbb0d9',
        'results/study.json': 'fb5ff1d798650edd78c71220030471b9098fc3b7adf72066c316eb4b4e4de688',
        'results/audit.json': '77f3b9a3a48a86bc7de9de3c31ea4a1173cd50d1b4fb3696d428a0ef9e393f25'},
}


def accepted():
    reports = {}
    for stage, pins in PINS.items():
        base = record.OWNER/'successors'/stage
        for name, digest in pins.items():
            if record.sha(base/name) != digest:
                raise ValueError('accepted parent identity:'+stage+'/'+name)
        report, audit = [record.load(base/name) for name in ['results/study.json', 'results/audit.json']]
        if report['status'] != 'PASS' or audit['status'] != 'PASS' or audit['study_sha256'] != pins['results/study.json']:
            raise ValueError('accepted parent audit:'+stage)
        reports[stage] = report
    points, boxes, wave = [reports[n] for n in ['mismatch-pressure-v1', 'box-pressure-v1.0.1', 'wave-mismatch-v1']]
    if (len(points['cases']), len(boxes['cases']), len(wave['points']), len(points['pairs'])) != (850, 4250, 25, 425):
        raise ValueError('complete accepted cohort')
    return points, boxes, wave


def field(row):
    binding = row['field_binding']
    base = record.OWNER/'successors/wave-mismatch-v1'
    name = binding['path']
    path = base/name
    if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base):
        raise ValueError('field path confinement')
    if path.stat().st_size != binding['gzip_bytes'] or record.sha(path) != binding['gzip_sha256']:
        raise ValueError('field compressed identity')
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(2097153)
    if len(raw) > 2097152 or len(raw) != binding['canonical_bytes'] or hashlib.sha256(raw).hexdigest() != binding['canonical_sha256']:
        raise ValueError('canonical field identity')
    value = record.decode(raw)
    if record.encoded(value) != raw:
        raise ValueError('canonical field encoding')
    return value
