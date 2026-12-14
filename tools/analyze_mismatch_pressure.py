"""Lossless exports of every point-geometry pressure and exact kernel maximum."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
import io
from math import isqrt
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/mismatch-pressure-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));import record
FREEZE='59fff4a5fdf6a02db79a61af96453c86a1a22c821b136037c04f791ba6518833'
STUDY='bd4bf6db21d97bfbd06c317d3734f8eccbcf8e26c3fd8e4bbe1ab3129e38203c'
AUDIT='deab86c4f2f62d903c50ca4f8f8d68079173b53003f018efadf52828d036fce3'


def display(x,digits=6):
    x=F(x);s=10**digits
    def show(n):return str(n//s)+'.'+str(n%s).zfill(digits)
    return [show((x*s).__floor__()),show((x*s).__ceil__())]


def fourth(x):
    x=F(x);s=1<<96;n=isqrt(isqrt(x.numerator*s**4//x.denominator))
    assert n**4*x.denominator<=x.numerator*s**4<(n+1)**4*x.denominator
    return F(n,s),F(n if n**4*x.denominator==x.numerator*s**4 else n+1,s)


def tables(d):
    cases=[{**{k:r[k] for k in ['state_id','profile_id','point_id','energy','gradient_energy','closure_pressure_max','invariant_pressure_fourth_upper','pressure_fourth_upper','selected_bound','Green_strictly_improves_invariant','exact_zero_after_closure','continuous_geometry_box_certificate']},
        'pressure_upper_lo':r['pressure_upper_root_bounds'][0],'pressure_upper_hi':r['pressure_upper_root_bounds'][1]} for r in d['cases']]
    kernels=[{'card_id':i,**{k:v for k,v in zip(['t1','t2','Z1','Z2'],r['geometry'],strict=True)},**{k:r[k] for k in ['kappa','k','left_branch']},'G_lo':r['G_sup_bounds'][0],'G_hi':r['G_sup_bounds'][1]} for i,r in enumerate(d['kernel_cards'])]
    byid={r['state_id']:r for r in d['cases']};pairs=[]
    for r in d['pairs']:
        b,t=[byid[r[k]] for k in ['BOX_state_id','TRIANGLE_state_id']]
        pairs.append({**{k:r[k] for k in ['geometry_id','point_id','BOX_state_id','TRIANGLE_state_id']},
            **{arm+'_'+k:q[k] for arm,q in [('BOX',b),('TRIANGLE',t)] for k in ['energy','gradient_energy','pressure_fourth_upper']},
            **{k:r[k] for k in ['strict_gradient_energy_reduction','strict_pressure_upper_reduction','actual_peak_nonstrict_order_from_averaging','strict_actual_peak_order_claimed']}})
    caps=[{'state_id':r['state_id'],'cap':cap,'status':status,'closure_lower':r['closure_pressure_max'],'pressure_fourth_upper':r['pressure_fourth_upper'],
        'continuous_geometry_box_certificate':False} for r in d['cases'] for cap,status in zip(r['pressure_caps'],r['cap_decisions'],strict=True)]
    return {'mismatch-pressure-cases.csv':cases,'mismatch-pressure-kernels.csv':kernels,'mismatch-pressure-pairs.csv':pairs,'mismatch-pressure-caps.csv':caps}


def analyze():
    record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    d=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json');assert a['status']=='PASS' and a['counts']==d['counts'] and a['study_sha256']==STUDY
    data=tables(d);raw={}
    for name,rows in data.items():
        f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);raw[name]=f.getvalue().encode()
    positive=[r for r in d['cases'] if r['Green_strictly_improves_invariant']]
    gains=[100*(1-fourth(F(r['pressure_fourth_upper'])/F(r['invariant_pressure_fourth_upper']))[1]) for r in positive];assert len(gains)==290 and min(gains)>0
    caps={cap:dict(Counter(r['cap_decisions'][i] for r in d['cases'])) for i,cap in enumerate(d['cases'][0]['pressure_caps'])}
    biggest=max(d['cases'],key=lambda r:F(r['pressure_fourth_upper']));lower=max(d['cases'],key=lambda r:F(r['closure_pressure_max']))
    result={'status':'PASS','version':record.VERSION,'scientific_pins':dict(freeze=FREEZE,study=STUDY,audit=AUDIT),'counts':d['counts'],'pressure_caps':caps,
        'relative_upper_reduction_lower_percent_extrema_outward':{'minimum':display(min(gains)),'maximum':display(max(gains))},
        'largest_certified_pressure_upper':{'state_id':biggest['state_id'],'outward':display(F(biggest['pressure_upper_root_bounds'][1]))},
        'largest_closure_pressure_lower':{'state_id':lower['state_id'],'outward':display(F(lower['closure_pressure_max']))},
        'CSV_rows':{k:len(v) for k,v in data.items()},'CSV_cells':{k:sum(len(r) for r in v) for k,v in data.items()},'CSV_sha256':{k:hashlib.sha256(v).hexdigest() for k,v in raw.items()},
        'sharp_positive_trajectory_peak_established':False,'physical_validation':False,'continuous_pressure_error_boxes':0,'limits':d['limits']}
    return result,raw


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args();result,raw=analyze()
    for name,value in raw.items():
        if args.check:assert (OUT/name).read_bytes()==value
        else:
            with (OUT/name).open('xb') as f:f.write(value)
    path=OUT/'mismatch-pressure-analysis.json'
    if args.check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','CSV_rows':result['CSV_rows'],'upper_reduction_percent_extrema_outward':result['relative_upper_reduction_lower_percent_extrema_outward']})
