import argparse
import json
from pathlib import Path
from .model import simulate

p = argparse.ArgumentParser(description='AE-08 offline synthetic liquid-system simulator')
p.add_argument('case', type=Path)
p.add_argument('--model', choices=['quasi-static','dynamic','reference'], default='dynamic')
p.add_argument('--policy', choices=['always','fixed','observer','never'], default='observer')
p.add_argument('--output', type=Path)
a = p.parse_args()
r = simulate(json.loads(a.case.read_text()), a.model, a.policy)
s = json.dumps(r, sort_keys=True, indent=2, allow_nan=False)+'\n'
if a.output: a.output.write_text(s)
else: print(s, end='')
raise SystemExit(0 if r['status'] == 'completed' else 1)
