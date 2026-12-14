"""Read-only version/hash admission of the entire earlier hydraulic matrix."""

from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / 'hydraulic-area-v1.0.1'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result: raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, PARENT / filename)
    value = importlib.util.module_from_spec(spec); sys.modules[name] = value; spec.loader.exec_module(value)
    return value


@lru_cache(maxsize=1)
def checked():
    binding = load(HERE / 'source-binding.json')
    for name, meta in binding['owner_files'].items():
        path = OWNER / name
        if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(OWNER):
            raise ValueError('unconfined source path')
        if sha(path) != meta['sha256'] or path.stat().st_size != meta['bytes']: raise ValueError('source changed: ' + name)
    source = module('_ae08_inertia_source', 'source.py')
    hydraulic = module('_ae08_inertia_quasi_parameters', 'hydraulics.py')
    reference = module('_ae08_inertia_separate_parameters', 'audit_reference.py')
    slots, guards, closing = source.checked()
    report = load(PARENT / 'results/study.json'); audit = load(PARENT / 'results/independent.json')
    if report['status'] != 'PASS' or audit['status'] != 'PASS' or audit['study_sha256'] != sha(PARENT / 'results/study.json'):
        raise ValueError('complete passing hydraulic source required')
    if report['version'] != 'ae08/hydraulic-area/1.0.1' or len(report['cases']) != 130:
        raise ValueError('source version/denominator differs')
    keys = lambda rows: [(r['slot_id'], r['guard_depth'], r['closing_duration_s_exact']) for r in rows]
    if keys(report['cases']) != keys(closing): raise ValueError('complete ordered source matrix differs')
    if sum(r['mode'] == 'PRESSURE_COUPLED_AREA_TAIL' for r in report['cases']) != 32:
        raise ValueError('all32 source hydraulic tails required')
    return slots, guards, closing, report['cases'], hydraulic, reference
