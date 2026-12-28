"""Bounded per-case field payloads and immutable source admission."""
import gzip
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; OWNER=HERE.parents[1]; VERSION='ae08/series-energy/1.0.0'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(raw): return hashlib.sha256(raw).hexdigest()
def encoded(obj): return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def decode(raw):
    def unique(items):
        out={}
        for k,v in items:
            if k in out: raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def load(path): return decode(path.read_bytes())
def exclusive(path,obj):
    raw=encoded(obj)
    if len(raw)>4194304: raise ValueError('4MiB report cap')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream: stream.write(raw)
def checked(pin):
    if sha(HERE/'freeze.json')!=pin: raise ValueError('external freeze differs')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for name,h in mapping.items():
            path=Path(name); target=base/path
            if path.is_absolute() or '..' in path.parts or target.is_symlink() or not target.resolve().is_relative_to(base) or sha(target)!=h:
                raise ValueError('source identity/path differs:'+name)
    return load(HERE/'protocol.json')
def parent(protocol):
    result=load(OWNER/protocol['parent_report'])
    if result['status']!='PASS' or len(result['cases'])!=80 or len(result['uniform'])!=5:
        raise ValueError('complete parent cohort differs')
    return result
def field_payload(index,obj,mode):
    path=HERE/f'results/fields/{index:03d}.json.gz'; raw=encoded(obj)
    if len(raw)>8388608: raise ValueError('8MiB per-case canonical cap')
    if mode=='capture':
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as stream: stream.write(gzip.compress(raw,compresslevel=9,mtime=0))
    else:
        with gzip.open(path,'rb') as stream: old=stream.read(8388609)
        if old!=raw: raise ValueError('exact field payload replay differs')
    return {'case_index':index,'path':str(path.relative_to(HERE)),'canonical_bytes':len(raw),'canonical_sha256':digest(raw),
        'gzip_sha256':sha(path),'gzip_bytes':path.stat().st_size}
def read_field(binding):
    relative=Path(binding['path']); path=HERE/relative
    if relative.is_absolute() or '..' in relative.parts or path.is_symlink() or not path.resolve().is_relative_to(HERE): raise ValueError('field path escapes')
    if sha(path)!=binding['gzip_sha256'] or path.stat().st_size!=binding['gzip_bytes']: raise ValueError('field container differs')
    with gzip.open(path,'rb') as stream: raw=stream.read(8388609)
    if len(raw)>8388608 or len(raw)!=binding['canonical_bytes'] or digest(raw)!=binding['canonical_sha256']: raise ValueError('field canonical identity differs')
    obj=decode(raw)
    if encoded(obj)!=raw: raise ValueError('field canonical encoding differs')
    return obj
