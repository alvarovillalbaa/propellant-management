"""Recompute the retained pilot with its original immutable source, including failure."""

import base64
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from common import ROOT,read


def replay():
    archive=read('source_exports/pilot-v1-source.json.gz')
    with tempfile.TemporaryDirectory(prefix='ae08-pilot-v1-') as temp:
        checkout=Path(temp)
        for path,data in archive['files'].items():
            p=checkout/path
            if not p.resolve().is_relative_to(checkout.resolve()): raise ValueError('invalid archive path')
            p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(base64.b64decode(data))
        for folder in ('results/pilot','reports/pilot'):
            shutil.copytree(ROOT/folder,checkout/folder)
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
        for cmd in (['scripts/study.py','replay','pilot'],['scripts/analyze.py','pilot','--check']):
            p=subprocess.run([sys.executable,*cmd],cwd=checkout,env=env,capture_output=True,text=True,timeout=120)
            if p.returncode:raise ValueError(p.stderr)
        failure=subprocess.run([sys.executable,'scripts/verify.py','pilot'],cwd=checkout,env=env,capture_output=True,text=True,timeout=120)
        if failure.returncode!=1 or 'eta_m' not in failure.stderr or 'pilot-0000' not in failure.stderr:
            raise ValueError('original pilot failure was not reproduced')
    print('Original pilot ledger, analysis and failed coarse-step convergence reproduced; temporary source removed')


if __name__=='__main__':replay()
