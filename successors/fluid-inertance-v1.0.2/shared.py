"""Hash-checked reuse of the unchanged first-version physical kernels."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / 'fluid-inertance-v1'
def verify():
    binding = json.loads((HERE / 'source-binding.json').read_text())
    for name, digest in binding['owner_files'].items():
        path = OWNER / name
        if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(OWNER): raise ValueError('unconfined parent source')
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest: raise ValueError('parent source/result changed: ' + name)
def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec); sys.modules[name] = value; spec.loader.exec_module(value)
    return value
verify()
sys.path.insert(0, str(PARENT))
original = module('_ae08_inertia_v1_kernel', PARENT / 'study.py')
