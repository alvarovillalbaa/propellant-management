import argparse
from copy import deepcopy
from pathlib import Path
import sys
from common import ROOT, read, write


def check(repo):
    sys.path.insert(0,str(repo.resolve()/'src'))
    from research_contracts import validate, validate_bundle
    count=0
    for p in sorted((ROOT/'results/contracts-v2').glob('*.json')):
        if p.name=='bundle.json':continue
        kind='artifact' if p.name.endswith('.artifact.json') else 'result' if p.name.endswith('.result.json') else p.stem
        errors=validate(read(str(p.relative_to(ROOT))),kind,root=ROOT)
        if errors:raise ValueError((p.name,errors))
        count+=1
    bundle=read('results/contracts-v2/bundle.json')
    errors=validate_bundle(bundle,root=ROOT)
    if errors:raise ValueError(errors)
    bad=deepcopy(read('results/contracts-v2/cases.artifact.json'));bad['payload_sha256']='0'*64
    assert validate(bad,'artifact',root=ROOT)
    bad=deepcopy(bad);bad['payload_path']='../outside.json'
    assert validate(bad,'artifact',root=ROOT)
    bad=deepcopy(bundle);bad['result']['arm_id']='unknown'
    assert validate_bundle(bad,root=ROOT)
    return {'envelopes':count,'linked_bundle':'PASS','tamper_rejections':3,'validator':'FND-01 0.1.0 existing environment; read only','fresh_installation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--contracts-repo',type=Path,required=True);p.add_argument('--output');a=p.parse_args()
    r=check(a.contracts_repo)
    if a.output:write(a.output,r)
    print(r)
