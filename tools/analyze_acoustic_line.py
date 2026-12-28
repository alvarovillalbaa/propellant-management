"""Readback of exact normalized acoustic peaks,energy and fixed-J witnesses."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/acoustic-line-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import common
PINS={'freeze.json':'df35b0fb772f9846bdba83dcf399f9cb5b7cad4feeb9cbd18a77b71e5d462ceb',
      'results/study.json':'4ba41f6f6ad34e0daa45c611b77f024274d83750c572eb60eec9a86dfb3cda41',
      'results/audit.json':'3c44f7f0868fe1a9b89eefec25e0bfc1c8c68669beb39e8fd19ca4d8e53dc4b9'}

def analyze():
    for n,h in PINS.items():assert common.sha(STAGE/n)==h,n
    common.checked(PINS['freeze.json']);study=common.load(STAGE/'results/study.json');audit=common.load(STAGE/'results/audit.json')
    assert study['status']==audit['status']=='PASS' and audit['study_sha256']==PINS['results/study.json']
    rows=[]
    for row in study['rows']:
        rows.append({'closing_time_over_transit_exact':row['gamma'],'peak_abs_pressure_over_Zq0_exact':row['peak_abs_valve_pressure'],
                     'residual_energy_over_initial_exact':row['residual_energy_fraction'],
                     'removed_energy_fraction_exact':1-row['residual_energy_fraction'],
                     'peak_abs_pressure_rounded6':format(float(row['peak_abs_valve_pressure']),'.6f'),
                     'residual_energy_fraction_rounded6':format(float(row['residual_energy_fraction']),'.6f'),
                     'spatial_snapshots':len(row['snapshots']),'boundary_cells':len(row['boundary_cells'])})
    witnesses=study['same_inertance_witnesses'];payloads={}
    for n,data in [('acoustic-line-cases.csv',rows),('acoustic-line-same-inertance.csv',witnesses)]:
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(data[0]),lineterminator='\n');writer.writeheader();writer.writerows(data);payloads[n]=stream.getvalue().encode()
    result={'version':common.VERSION,'status':'PASS','pins':PINS,'counts':audit['counts'],'cases':rows,'same_inertance_witnesses':witnesses,
            'CSV':{n:{'sha256':hashlib.sha256(raw).hexdigest(),'rows':9 if 'cases' in n else 3} for n,raw in payloads.items()},
            'zero_residual_registered_ratios_exact':[r['gamma'] for r in study['rows'] if r['residual_energy_fraction']==0],
            'all_time_valve_peak_scope':audit['all_time_peak_scope'],'pressure_is_normalized_gauge_perturbation':True,
            'old_area_closure_or_consumer_pressure_corrected':False,'new_measurements':0,'physical_validation':False,'operating_authority':'none'}
    return result,rows,witnesses,payloads

def main(check):
    result,_,_,payloads=analyze();payloads['acoustic-line-analysis.json']=common.encoded(result)
    for n,raw in payloads.items():
        p=OUT/n
        if check:assert p.read_bytes()==raw,n
        else:
            with p.open('xb') as f:f.write(raw)
    print({'status':'PASS','cases':9,'same_inertance_witnesses':3,'counts':result['counts']})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');main(parser.parse_args().check)
