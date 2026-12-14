"""Strict immutable source records and bounded in-place field reading."""
from fractions import Fraction as F
import gzip
import hashlib
import json
from pathlib import Path

STAGE=Path(__file__).resolve().parent;OWNER=STAGE.parents[1];VERSION='ae08/mismatch-pressure/1.0.0'


def decode(raw):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))


def load(path):return decode(Path(path).read_bytes())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pack(v):
    if isinstance(v,F):return str(v)
    if isinstance(v,dict):return {k:pack(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return list(map(pack,v))
    return v


def encoded(v):return (json.dumps(pack(v),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def write(path,obj):
    path=Path(path);raw=encoded(obj);assert len(raw)<=12582912
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)


def checked(pin):
    assert sha(STAGE/'freeze.json')==pin
    for base,mapping in [(STAGE,load(STAGE/'freeze.json')['files_sha256']),(OWNER,load(STAGE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            target=base/n;assert not Path(n).is_absolute() and '..' not in Path(n).parts and not target.is_symlink()
            assert target.resolve().is_relative_to(base) and sha(target)==h,n
    return load(STAGE/'protocol.json')


def parent(p):
    for key in ['parent_report','parent_audit']:assert sha(OWNER/p[key])==p[key+'_sha256']
    d,a=load(OWNER/p['parent_report']),load(OWNER/p['parent_audit'])
    assert d['status']==a['status']=='PASS' and a['study_sha256']==p['parent_report_sha256']
    assert len(d['witnesses'])==850 and len(d['pairs'])==425 and len(d['boxes'])==4250 and sum(len(b['decisions']) for b in d['boxes'])==17000
    return d


def field(p,row):
    base=(OWNER/p['parent_report']).parents[1];binding=row['field_binding'];n=Path(binding['path']);path=base/n
    assert not n.is_absolute() and '..' not in n.parts and not path.is_symlink() and path.resolve().is_relative_to(base)
    assert sha(path)==binding['gzip_sha256'] and path.stat().st_size==binding['gzip_bytes']
    with gzip.open(path,'rb') as f:raw=f.read(4194305)
    assert len(raw)<=4194304 and len(raw)==binding['canonical_bytes'] and hashlib.sha256(raw).hexdigest()==binding['canonical_sha256']
    obj=decode(raw);assert encoded(obj)==raw
    return obj
