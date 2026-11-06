"""Small gitless source replay; no installation, network sockets denied."""

from datetime import datetime, timezone
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from common import ROOT, write


def verify(python):
    commands=[['-m','unittest','discover','-s','tests/unit'],
              ['scripts/study.py','replay','pilot'],['scripts/study.py','replay','main'],
              ['scripts/analyze.py','pilot','--check'],['scripts/analyze.py','main','--check'],
              ['scripts/verify.py','pilot'],['scripts/verify.py','main'],['scripts/export.py','--check'],
              ['-m','propellant_management','examples/case.json','--model','reference','--policy','observer','--output','cli.json']]
    with tempfile.TemporaryDirectory(prefix='ae08-export-') as temp:
        checkout=Path(temp)/'source';checkout.mkdir()
        for folder in ('src','scripts','tests','experiments','data','results','reports','examples','model_cards','fluid_cards','geometry_cards'):
            shutil.copytree(ROOT/folder,checkout/folder,ignore=shutil.ignore_patterns('__pycache__','tmp'))
        shutil.copy2(ROOT/'environment.json',checkout/'environment.json')
        deny=Path(temp)/'deny';deny.mkdir()
        (deny/'sitecustomize.py').write_text("import socket\nclass DisabledSocket(socket.socket):\n    def __new__(cls,*a,**k):\n        raise RuntimeError('AE-08 network denied')\nsocket.socket=DisabledSocket\n")
        env=dict(os.environ,PYTHONPATH=str(checkout/'src')+os.pathsep+str(deny),PYTHONDONTWRITEBYTECODE='1')
        probe=subprocess.run([python,'-c','import socket;socket.socket()'],cwd=checkout,env=env,capture_output=True,text=True)
        assert probe.returncode and 'AE-08 network denied' in probe.stderr
        receipts=[]
        for command in commands:
            p=subprocess.run([python,*command],cwd=checkout,env=env,capture_output=True,text=True,timeout=180)
            receipt={'command':[Path(python).name,*command],'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr};receipts.append(receipt)
            if p.returncode:raise ValueError(receipt)
        if (checkout/'cli.json').read_bytes()!=(checkout/'examples/transient.json').read_bytes():raise ValueError('CLI result differs')
    return {'verified_at':datetime.now(timezone.utc).isoformat(),'python':Path(python).name,'gitless':True,'network_probe':'PASS',
            'commands':receipts,'temporary_resources_removed':True,'fresh_installation':False,'FND01_validator_in_export':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--python',default=sys.executable);p.add_argument('--output',default='docs/results/2026/11-06/source-export.json');a=p.parse_args()
    write(a.output,verify(a.python));print('gitless network-denied source replay PASS')
