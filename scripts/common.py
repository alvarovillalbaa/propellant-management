import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()


def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def read(path):
    p = ROOT/path
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix == '.gz' else p.read_bytes())


def write(path, obj, check=False):
    p = ROOT/path
    data = encoded(obj)
    if p.suffix == '.gz': data = gzip.compress(data, mtime=0)
    if check:
        if p.read_bytes() != data: raise ValueError('replay differs: '+str(path))
    else:
        p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)


def check_freeze(stage):
    freeze = read(f'experiments/{stage}-freeze.json')
    for path, expected in freeze['sha256'].items():
        if sha(path) != expected: raise ValueError('frozen input changed: '+path)
    return freeze
