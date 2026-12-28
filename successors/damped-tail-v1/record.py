"""Exclusive strict JSON records and immutable source admission."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae08/damped-tail/1.0.0'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack(x):
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, dict):
        return {k: pack(v) for k, v in x.items()}
    return [pack(v) for v in x] if isinstance(x, (list, tuple)) else x


def encoded(x):
    return (json.dumps(pack(x), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def digest(x):
    return hashlib.sha256(encoded(x)).hexdigest()


def decode(raw):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def load(path):
    return decode(path.read_bytes())


def write(path, x):
    raw = encoded(x)
    if len(raw) > 12582912:
        raise ValueError('12MiB report cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for n, v in mapping.items():
            path = base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path) != v:
                raise ValueError('bound path/source:'+n)
    return load(HERE/'protocol.json')
