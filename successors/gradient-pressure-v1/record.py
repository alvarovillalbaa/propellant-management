"""Strict immutable inputs; reuse the old compressed fields in place."""
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER / 'successors/series-energy-v1'
VERSION = 'ae08/gradient-pressure/1.0.0'
PARENT_SHA = '164d98e3f390dcca78ca294cb24ea95a4dc73a3f79e7cce99a5c1ba42046dd53'
PARENT_AUDIT = '23f548d196f579a1dddcf34268376a4e7a3755fd2e804e670f1a2a3640399e97'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def decode(raw):
    def unique(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError('duplicate JSON key')
            result[k] = v
        return result
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def load(path):
    return decode(path.read_bytes())


def exclusive(path, obj):
    raw = encoded(obj)
    if len(raw) > 4194304:
        raise ValueError('4MiB report cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def confined(base, name):
    rel = Path(name)
    target = base / rel
    if rel.is_absolute() or '..' in rel.parts or target.is_symlink() or not target.resolve().is_relative_to(base):
        raise ValueError('input path escapes')
    return target


def checked(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external freeze differs')
    for base, mapping in [(HERE, load(HERE / 'freeze.json')['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, digest in mapping.items():
            if sha(confined(base, name)) != digest:
                raise ValueError('frozen input differs:' + name)
    p = load(HERE / 'protocol.json')
    if p['version'] != VERSION:
        raise ValueError('protocol version differs')
    return p


def parent():
    if sha(PARENT / 'results/study.json') != PARENT_SHA or sha(PARENT / 'results/audit.json') != PARENT_AUDIT:
        raise ValueError('parent identity differs')
    result = load(PARENT / 'results/study.json')
    if result['status'] != 'PASS' or len(result['cases']) != 85 or len({c['id'] for c in result['cases']}) != 85:
        raise ValueError('complete parent cohort differs')
    if result['all_time_local_pressure_peak_certified'] or not result['all_time_postclosure_model_energy_constant']:
        raise ValueError('parent proof boundary differs')
    return result


def read_field(binding):
    path = confined(PARENT, binding['path'])
    if path.stat().st_size != binding['gzip_bytes'] or sha(path) != binding['gzip_sha256']:
        raise ValueError('old field container differs')
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(8388609)
    if len(raw) > 8388608 or len(raw) != binding['canonical_bytes'] or hashlib.sha256(raw).hexdigest() != binding['canonical_sha256']:
        raise ValueError('old field canonical identity differs')
    obj = decode(raw)
    if encoded(obj) != raw:
        raise ValueError('old field encoding differs')
    return obj
