"""Read-only access to pinned parent equations and original case validation."""
import importlib.util
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[2]
PARENT = OWNER / 'successors/interval-compliance-v1'
sys.path.insert(0, str(OWNER / 'src'))
sys.path.append(str(PARENT))

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

legacy = module('guard_sampled_consumer', OWNER / 'successors/consumer-compliance-v2/consumer_compliance.py')
import physics
from arithmetic import I
