"""Complete Green kernels,candidates,caps and contrasts with outward displays."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]
STAGE=OWNER/'successors/green-pressure-v1'
OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE))
import record
FREEZE='04a5d77df829e3a5537e459b75846a556d078381b130af5c2575bddce92c2c7d'
STUDY='64c02151f8a77252562ff7178d68f84e8dd4d8c389dfd4eb723cbbadb42e8865'
AUDIT='6217043311cdc265601864be9f89b53671c4b364c6b2fb4cdaa3b1a663718d6d'


def display(interval):
    lo,hi=map(F,interval);scale=10**12
    def shown(n):return str(n//scale)+'.'+str(n%scale).zfill(12)
    return shown((lo*scale).__floor__()),shown((hi*scale).__ceil__())


def analyze():
    p=record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    d=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    assert audit['status']=='PASS' and audit['study_sha256']==STUDY and audit['counts']==d['counts']
    parent=record.load(OWNER/p['parent_report']);old={r['id']:r for r in parent['cases']}
    kernels=[{'kernel_index':i,'t1':r['geometry'][0],'t2':r['geometry'][1],'Z1':r['geometry'][2],'Z2':r['geometry'][3],
              'k':r['k'],'s':r['s'],'G_sup_lo':r['G_sup_bounds'][0],'G_sup_hi':r['G_sup_bounds'][1],
              'lower_witness_section':r['lower_witness']['section'],'lower_witness_local_coordinate':r['lower_witness']['local_coordinate'],
              'continuous_cover_cells':r['continuous_cover_cells']} for i,r in enumerate(d['kernel_cards'])]
    candidates=[];cases=[];caps=[]
    for r in d['cases']:
        candidates += [{'case_id':r['id'],'gamma':r['gamma'],'k':c['k'],'s':str(1/F(c['k'])**2),
                        'energy':r['residual_model_energy'],'gradient_energy':r['gradient_energy'],
                        'pressure_squared_upper':c['pressure_squared_upper'],'selected':c['k']==r['selected_k']} for c in r['candidates']]
        bracket=r['Green_pressure_upper_root_bracket'];lo,hi=display(bracket) if bracket is not None else ('','')
        cases.append({'case_id':r['id'],'gamma':r['gamma'],'parent_card':r['parent_card'],'orientation':r['orientation'],
            'energy':r['residual_model_energy'],'gradient_energy':r['gradient_energy'] or '',
            'finite_pressure_lower':r['sampled_spatial_essential_sup_lower'],'old_bound_lo':old[r['id']]['upper_bound_root_bracket'][0] if bracket else '',
            'old_bound_hi':old[r['id']]['upper_bound_root_bracket'][1] if bracket else '',
            'selected_k':r['selected_k'] or '', 'Green_pressure_squared_upper':r['Green_pressure_squared_upper'] or '',
            'Green_root_lo':bracket[0] if bracket else '', 'Green_root_hi':bracket[1] if bracket else '',
            'Green_root_lo_outward':lo,'Green_root_hi_outward':hi,'strict_improvement':r['strict_improvement_over_old_bound']})
        caps += [{'case_id':r['id'],'cap':c['cap'],'old_status':c['old_status'],'status':c['status'],'new_Green_certificate':c['new_Green_certificate'],
                  'finite_snapshot_witness_preserved':c['finite_snapshot_witness'] is not None} for c in r['caps']]
    tables={'green-pressure-kernels.csv':kernels,'green-pressure-candidates.csv':candidates,'green-pressure-cases.csv':cases,
            'green-pressure-caps.csv':caps,'green-pressure-contrasts.csv':d['comparisons']}
    raw={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(rows);raw[name]=stream.getvalue().encode()
    new_caps=[{'case_id':r['id'],'cap':c['cap'],'selected_k':r['selected_k'],'Green_root_outward':list(display(r['Green_pressure_upper_root_bracket']))}
              for r in d['cases'] for c in r['caps'] if c['new_Green_certificate']]
    result={'status':'PASS','version':record.VERSION,'freeze_sha256':FREEZE,'study_sha256':STUDY,'audit_sha256':AUDIT,'counts':d['counts'],
            'new_caps':new_caps,'CSV_rows':{k:len(v) for k,v in tables.items()},'CSV_sha256':{k:hashlib.sha256(v).hexdigest() for k,v in raw.items()},'limits':d['limits']}
    return result,tables,raw


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args();result,tables,raw=analyze()
    for name,data in raw.items():
        if args.check:assert (OUT/name).read_bytes()==data
        else:
            with (OUT/name).open('xb') as f:f.write(data)
    path=OUT/'green-pressure-analysis.json'
    if args.check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','CSV_rows':result['CSV_rows'],'new_caps':result['new_caps'],'counts':result['counts']})
