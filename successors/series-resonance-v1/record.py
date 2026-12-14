"""Strict local records and declared normalized-source extraction."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae08/series-resonance/1.0.0'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(Path(p).read_bytes(),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))


def pack(x):
    if isinstance(x,Q):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [pack(v) for v in x]
    return x


def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def write(p,x):
    b=encoded(x)
    if len(b)>4194304:raise ValueError('4MiB record cap')
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)


def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h:raise ValueError('frozen source/path:'+n)
    capture=load(HERE/'rendered-source-capture-v1.0.1.json')
    for row in capture['rows']:
        b=(HERE/row['path']).read_bytes()
        if len(b)!=row['stored_bytes'] or sha(HERE/row['path'])!=row['stored_sha256'] or hashlib.sha256(b[:-1]).hexdigest()!=row['tool_output_sha256']:raise ValueError('normalized-source capture')
    return load(HERE/'protocol.json')


def published():
    text=(HERE/'source/tables-web-export.txt').read_text();rows={}
    for match in re.finditer(r'^L(\d+): (.*)$',text,re.M):
        n=int(match[1])
        if n in rows and rows[n]!=match[2]:raise ValueError('ambiguous rendered line')
        rows[n]=match[2]
    tables=[]
    for first,width in [(890,6),(905,5),(927,7)]:
        table=[]
        for i in range(4):
            values=[s.strip() for s in rows[first+i].split('|')]
            if len(values)!=width or values[0]!=str(i+1):raise ValueError('source table inventory')
            for token in values:Q(token.replace('−','-').removesuffix('%'))
            table.append({'source_line':first+i,'tokens':values})
        tables.append(table)
    context=(HERE/'source/context-web-export.txt').read_text();geometry=[]
    for n in [234,236]:
        selected=[line.split(': ',1)[1] for line in context.splitlines() if line.startswith('L'+str(n)+': ')]
        if not selected or len(set(selected))!=1:raise ValueError('geometry source line')
        line=selected[0];mm=re.findall(r'= ([0-9.]+) mm',line);length=re.search(r'= ([0-9.]+) m$',line)
        if len(mm)!=2 or length is None:raise ValueError('geometry units')
        geometry.append({'source_line':n,'diameter_m':Q(mm[0])/1000,'wall_thickness_m':Q(mm[1])/1000,'length_m':Q(length[1])})
    if '29.392 m' not in rows[884]:raise ValueError('passage spacing')
    return {'tables':tables,'geometry':geometry,'passage_spacing_m':Q('29.392'),'source_numeric_table_cells':72}
