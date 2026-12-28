"""Strict records, field containers and immutable source admission; no wave solver."""
from fractions import Fraction as F
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae08/wave-mismatch/1.0.0'
PARENT = OWNER / 'successors/wave-cancel-v1'
PARENT_STUDY_SHA = '219c2077ec854b30d3d3883c82100aeedff94569391a0e41e9177df7b9041058'
PARENT_AUDIT_SHA = '386aebb1616775509ca73dac3aded3ec6dd3bdedb982e266844efbe148300230'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def decode(raw):
    def pairs(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def load(path):
    return decode(Path(path).read_bytes())


def pack(v):
    if isinstance(v, F):
        return str(v)
    if isinstance(v, dict):
        return {k: pack(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return list(map(pack, v))
    return v


def encoded(v):
    return (json.dumps(pack(v), sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def write(path, v):
    raw = encoded(v)
    assert len(raw) <= 12582912
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)


def checked(pin):
    assert sha(HERE / 'freeze.json') == pin
    for base, mapping in [(HERE, load(HERE / 'freeze.json')['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for n, h in mapping.items():
            target = base / n
            assert not Path(n).is_absolute() and '..' not in Path(n).parts
            assert not target.is_symlink() and target.resolve().is_relative_to(base) and sha(target) == h, n
    return load(HERE / 'protocol.json')


def read_container(base, binding):
    n = Path(binding['path'])
    path = base / n
    assert not n.is_absolute() and '..' not in n.parts and not path.is_symlink() and path.resolve().is_relative_to(base)
    assert sha(path) == binding['gzip_sha256'] and path.stat().st_size == binding['gzip_bytes']
    with gzip.open(path, 'rb') as f:
        raw = f.read(4194305)
    assert len(raw) <= 4194304 and len(raw) == binding['canonical_bytes']
    assert hashlib.sha256(raw).hexdigest() == binding['canonical_sha256']
    obj = decode(raw)
    assert encoded(obj) == raw
    return obj


def parents():
    assert sha(PARENT / 'results/study.json') == PARENT_STUDY_SHA
    assert sha(PARENT / 'results/audit.json') == PARENT_AUDIT_SHA
    data = load(PARENT / 'results/study.json')
    assert len(data['profiles']) == 34 and len(data['parent_ledger']) == 85
    bodies = {}
    for row in data['profiles']:
        obj = read_container(PARENT, row['field_binding'])
        assert obj['profile_id'] == row['profile_id'] and obj['shape'] == row['shape']
        assert row['profile_id'] not in bodies
        bodies[row['profile_id']] = obj
    for row in data['parent_ledger']:
        obj = read_container(OWNER / 'successors/series-energy-v1', row['field_binding'])
        assert obj['case_id'] == row['parent_case_id']
    return data, bodies


def field(index, obj, mode):
    path = HERE / 'results/fields' / f'{index:03d}.json.gz'
    raw = encoded(obj)
    assert len(raw) <= 4194304
    if mode == 'capture':
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as f:
            f.write(gzip.compress(raw, compresslevel=9, mtime=0))
    binding = {'path': str(path.relative_to(HERE)), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
        'canonical_bytes': len(raw), 'gzip_sha256': sha(path), 'gzip_bytes': path.stat().st_size}
    assert encoded(read_container(HERE, binding)) == raw
    return binding
