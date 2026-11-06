"""Retain the original main study with its original source."""

import base64
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from common import ROOT,read


def replay():
    archive=read('source_exports/main-v1-source.json.gz')
    with tempfile.TemporaryDirectory(prefix='ae08-main-v1-') as temp:
        checkout=Path(temp)
        for path,data in archive['files'].items():
            p=checkout/path
            if not p.resolve().is_relative_to(checkout.resolve()):raise ValueError('archive path')
            p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(base64.b64decode(data))
        for folder in ('results/main','reports/main'):
            shutil.copytree(ROOT/folder,checkout/folder)
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
        for cmd in (['scripts/study.py','replay','main'],['scripts/analyze.py','main','--check']):
            p=subprocess.run([sys.executable,*cmd],cwd=checkout,env=env,capture_output=True,text=True,timeout=180)
            if p.returncode:raise ValueError(p.stderr)
    print('Original main v1 source, ledger and analysis reproduced; superseded for 12 numerical tolerance failures')


if __name__=='__main__':replay()
