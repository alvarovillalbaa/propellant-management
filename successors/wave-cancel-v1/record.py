"""Strict records, field containers and immutable source admission; no wave solver."""
from fractions import Fraction as F
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae08/wave-cancel/1.0.0'
PINS = {'series-resonance-v1': 'b030f7978a311ff7feaeef47a05a4580bd7f0c732ffaccee6f86ff61d91f8555',
    'series-transient-v1': 'b3b566767f3fb0452ab8a6008875ca7d41a420843a653b7a0deabe2526fec9ab',
    'series-energy-v1': '164d98e3f390dcca78ca294cb24ea95a4dc73a3f79e7cce99a5c1ba42046dd53'}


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
    assert len(raw) <= 4194304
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
    result = {}
    for stage, pin in PINS.items():
        path = OWNER / 'successors' / stage / 'results/study.json'
        assert sha(path) == pin
        result[stage] = load(path)
    energy = result['series-energy-v1']
    assert len(energy['cases']) == 85
    for c in energy['cases']:
        obj = read_container(OWNER / 'successors/series-energy-v1', c['field_binding'])
        assert obj['case_id'] == c['id']
    return result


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
