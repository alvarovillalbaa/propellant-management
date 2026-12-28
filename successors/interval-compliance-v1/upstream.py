"""Pinned original plant/controller and sampled consumer audit;read only."""
import importlib.util
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2];PARENT=ROOT/'successors/consumer-compliance-v2'
sys.path.insert(0,str(ROOT/'src'))
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);out=importlib.util.module_from_spec(spec);spec.loader.exec_module(out);return out
legacy=module('interval_sampled_consumer',PARENT/'consumer_compliance.py')
parent_fixtures=module('interval_parent_fixtures',PARENT/'fixtures.py')

