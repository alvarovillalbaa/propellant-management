"""Strict externally pinned Green evidence with old compressed fields in place."""
import gzip
import hashlib
import json
from pathlib import Path
STAGE=Path(__file__).resolve().parent
OWNER=STAGE.parents[1]
VERSION='ae08/green-pressure/1.0.0'


def decode(raw):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key:'+k)
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))


def load(p):return decode(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def encoded(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def write(p,obj):
    p=Path(p);raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('individual report cap')
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)


def confined(base,name):
    rel=Path(name);p=(base/rel).resolve()
    if rel.is_absolute() or '..' in rel.parts or not p.is_relative_to(base):raise ValueError('path escapes owner')
    return p


def checked(pin):
    if sha(STAGE/'freeze.json')!=pin:raise ValueError('external freeze pin')
    for base,mapping in [(STAGE,load(STAGE/'freeze.json')['files_sha256']),(OWNER,load(STAGE/'source-binding.json')['owner_files'])]:
        for name,h in mapping.items():
            if sha(confined(base,name))!=h:raise ValueError('immutable bytes differ:'+name)
    p=load(STAGE/'protocol.json')
    if p['version']!=VERSION:raise ValueError('version differs')
    return p


def field(binding):
    path=confined(OWNER/'successors/series-energy-v1',binding['path'])
    if sha(path)!=binding['gzip_sha256'] or path.stat().st_size!=binding['gzip_bytes']:raise ValueError('field container binding')
    with gzip.open(path,'rb') as f:raw=f.read(8388609)
    if len(raw)!=binding['canonical_bytes'] or len(raw)>8388608 or hashlib.sha256(raw).hexdigest()!=binding['canonical_sha256']:raise ValueError('canonical field binding')
    obj=decode(raw)
    canonical=(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    if raw!=canonical:raise ValueError('old canonical encoding')
    return obj
