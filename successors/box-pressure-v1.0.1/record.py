"""Strict exclusive records and accepted source reports reused in place."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae08/box-pressure/1.0.1'
PINS = {
    'successors/wave-mismatch-v1/freeze.json': '57b18ff8e49efcc59f56a78a8d689fcde4d7c45b8d3cb74083be2bb026cbb0d9',
    'successors/wave-mismatch-v1/results/study.json': 'fb5ff1d798650edd78c71220030471b9098fc3b7adf72066c316eb4b4e4de688',
    'successors/wave-mismatch-v1/results/audit.json': '77f3b9a3a48a86bc7de9de3c31ea4a1173cd50d1b4fb3696d428a0ef9e393f25',
    'successors/mismatch-pressure-v1/freeze.json': '59fff4a5fdf6a02db79a61af96453c86a1a22c821b136037c04f791ba6518833',
    'successors/mismatch-pressure-v1/results/study.json': 'bd4bf6db21d97bfbd06c317d3734f8eccbcf8e26c3fd8e4bbe1ab3129e38203c',
    'successors/mismatch-pressure-v1/results/audit.json': 'deab86c4f2f62d903c50ca4f8f8d68079173b53003f018efadf52828d036fce3',
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    def unique(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError('duplicate key')
            out[key] = value
        return out
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def pack(value):
    if isinstance(value, Q):
        return str(value)
    if isinstance(value, dict):
        return {k: pack(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [pack(v) for v in value]
    return value


def encoded(value):
    return (json.dumps(pack(value), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def write(path, value):
    raw = encoded(value)
    if len(raw) > 12582912:
        raise ValueError('12MiB record cap')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    assert sha(HERE/'freeze.json') == pin
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']),
                          (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, digest in mapping.items():
            path = base/name
            assert not Path(name).is_absolute() and '..' not in Path(name).parts and not path.is_symlink() and path.resolve().is_relative_to(base)
            assert sha(path) == digest, name
    assert all(sha(OWNER/name) == digest for name, digest in PINS.items())
    protocol = load(HERE/'protocol.json')
    assert protocol['version'] == VERSION
    return protocol


def parents():
    assert all(sha(OWNER/name) == digest for name, digest in PINS.items())
    energy = load(OWNER/'successors/wave-mismatch-v1/results/study.json')
    pressure = load(OWNER/'successors/mismatch-pressure-v1/results/study.json')
    assert len(energy['boxes']) == 4250 and len(energy['witnesses']) == len(pressure['cases']) == 850
    assert len(energy['pairs']) == 425 and len(energy['cohort']['profiles']) == 34
    assert len(energy['cohort']['geometries']) == 17 and len(energy['cohort']['old_ledger']) == 85
    assert sum(len(b['decisions']) for b in energy['boxes']) == 17000
    return energy, pressure
