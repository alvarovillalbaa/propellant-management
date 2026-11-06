import argparse
from datetime import datetime, timezone
import subprocess
from common import ROOT, read, write, sha, check_freeze
from propellant_management import simulate


def freeze(stage):
    path = ROOT/f'experiments/{stage}-freeze.json'
    if path.exists(): raise ValueError('freeze already exists')
    paths = sorted(str(p.relative_to(ROOT)) for folder in ('src','scripts','fluid_cards','geometry_cards')
                   for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in ('.py','.json'))
    paths += ['environment.json',f'experiments/{stage}-protocol.json',f'data/{stage}-cases.json.gz','data/out-of-domain-cases.json']
    write(path, {'stage':stage,'frozen_at':datetime.now(timezone.utc).isoformat(),
                'code_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                'sha256':{p:sha(p) for p in paths}})


def run(stage, check=False):
    check_freeze(stage)
    cases = read(f'data/{stage}-cases.json.gz'); protocol = read(f'experiments/{stage}-protocol.json')
    rows = [simulate(c,model,policy) for c in cases for model,policy in protocol['arms']]
    ood = [simulate(c,'reference','observer') for c in read('data/out-of-domain-cases.json')]
    write(f'results/{stage}/ledger.json.gz',{'protocol_id':protocol['protocol_id'],'runs':rows,'out_of_domain':ood},check)
    print(f'{stage}: {len(rows)} scheduled runs recomputed; {len(ood)} deliberate domain/sensor probes')


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('command',choices=['freeze','run','replay']); p.add_argument('stage',choices=['pilot','main']); a=p.parse_args()
    if a.command == 'freeze': freeze(a.stage)
    else: run(a.stage,a.command=='replay')
