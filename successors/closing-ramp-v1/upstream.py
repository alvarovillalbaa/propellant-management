"""Pinned read-only water-proxy arithmetic, oscillator and source validation."""
import importlib.util
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[2]
PARENT = OWNER / 'successors/interval-compliance-v1'
sys.path.insert(0, str(OWNER / 'src'))
sys.path.append(str(PARENT))
spec = importlib.util.spec_from_file_location('ramp_sampled_source', OWNER / 'successors/consumer-compliance-v2/consumer_compliance.py')
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)
import physics
from arithmetic import I, DOWN, UP

