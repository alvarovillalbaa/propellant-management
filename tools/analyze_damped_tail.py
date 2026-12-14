"""Complete normalized pressure-tail tables and descriptive horizon ranges."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1]
STAGE=OWNER/'successors/damped-tail-v1'
OUT=OWNER/'docs/results/2026/11-22'
sys.path.insert(0,str(STAGE))
import record
import source

FREEZE='a5c911174a39a7485c07f3fce57127b2d1321f8721cde7390da2a3ad2d7716b2'
STUDY='d74c346d69166f9205b08548a5922c93de98b9ddba966eb08c4f7018c3b051d3'
AUDIT='82521994b38b455f9fb36c0a10d58175672002c754cd5c69e0ceae30b4239298'


def out6(x, upper):
    x=Q(x)*10**6
    n=x.numerator//x.denominator
    if upper and n < x:
        n+=1
    return str(n//10**6)+'.'+str(n%10**6).zfill(6)


def csv_bytes(rows):
    stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    p=record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    s,a=[record.load(STAGE/n)for n in ['results/study.json','results/audit.json']]
    assert s['status']==a['status']=='PASS' and a['study_sha256']==STUDY and a['counts']==s['counts']
    parent,old=source.accepted()
    states=[]
    for row in s['states']:
        states.append({k:row[k]for k in ['state_id','profile_id','point_id','energy','pressure_energy_at_closure',
            'flow_energy_at_closure','gradient_energy','pressure_flow_cross','inertance_J','pressure_weight_H',
            'primitive_Poincare_D','field_cells','parent_pressure_fourth_upper','parent_recurrent_squared_lower']})
    rates=[]
    for row in s['rates']:
        rates.append({k:row[k]for k in ['rate_row_id','state_id','friction_card','rate_family','delta_lower',
            'energy_decay_rate_lower','initial_generator_energy_upper','pressure_squared_exponential_prefactor','energy_prefactor']}|
            {'kappa_lower':row['kappa_interval'][0],'kappa_upper':row['kappa_interval'][1],
             'generator_energy_at_lower':row['initial_generator_energy_endpoints'][0],
             'generator_energy_at_upper':row['initial_generator_energy_endpoints'][1]})
    by_id={r['rate_row_id']:r for r in s['rates']}
    cap_rows=[]
    for row in s['caps']:
        rate=by_id[row['rate_row_id']]
        old_cap=parent['point_caps'][row['parent_cap_index']]
        assert old_cap['state_id']==rate['state_id'] and old_cap['cap']==row['cap']
        bound=None if row['sufficient_dyadic_step'] is None else Q(rate['pressure_squared_exponential_prefactor'])/2**row['sufficient_dyadic_step']
        cap_rows.append({**row,'state_id':rate['state_id'],'friction_card':rate['friction_card'],
            'parent_lossless_status':old_cap['status'],'tail_pressure_squared_upper':str(bound)if bound is not None else 'NA'})
    groups=[]
    for card in p['friction_cards']:
        chosen=[r for r in cap_rows if r['friction_card']==card['id']]
        groups.append({'friction_card':card['id'],'roles':len(chosen),'statuses':dict(Counter(r['status']for r in chosen))})
    horizons=[]
    for card in p['friction_cards'][1:]:
        for cap in p['pressure_caps'][1:]:
            chosen=[r for r in cap_rows if r['friction_card']==card['id']and r['cap']==cap and r['status']=='UNIFORM_EVENTUAL_CAP_CERTIFIED']
            times=[Q(r['sufficient_elapsed_time'])for r in chosen]
            ns=[r['sufficient_dyadic_step']for r in chosen]
            assert len(chosen)==800
            horizons.append({'friction_card':card['id'],'kappa_interval':card['kappa_interval'],'cap':cap,'nonzero_fields':len(chosen),
                'sufficient_dyadic_step_range':[min(ns),max(ns)],'sufficient_normalized_horizon_range':[str(min(times)),str(max(times))],
                'horizon_range_out6':[out6(min(times),False),out6(max(times),True)]})
    example=next(r for r in cap_rows if r['friction_card']==p['friction_cards'][1]['id']and Q(r['cap'])>0 and r['parent_lossless_status']=='FORCED_IN_EVERY_CERTIFIED_WINDOW')
    rate=by_id[example['rate_row_id']]
    worked={'selection':'first source-ordered positive cap with lossless recurrence and a damped tail;posthoc illustration',
        'cap_certificate':example,'envelope':rate,'sufficient_elapsed_time_out6':[out6(example['sufficient_elapsed_time'],False),out6(example['sufficient_elapsed_time'],True)]}
    tables={'damped-tail-states.csv':states,'damped-tail-rates.csv':rates,'damped-tail-caps.csv':cap_rows}
    payloads={n:csv_bytes(rows)for n,rows in tables.items()}
    result={'status':'PASS','version':record.VERSION,'freeze_sha256':FREEZE,'study_sha256':STUDY,'audit_sha256':AUDIT,
        'counts':s['counts'],'friction_groups':groups,'horizon_ranges':horizons,'worked_example':worked,
        'CSV':{n:{'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'rows':len(tables[n]),'cells':sum(len(r)for r in tables[n])}for n,raw in payloads.items()},
        'minimum_actual_settling_time_identified':False,'physical_time_or_friction_identified':False,
        'damped_closure_computed':False,'physical_validation':False,'native_or_consumer_admission':False,'limits':p['limits']}
    return result,payloads


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--check',action='store_true')
    args=cli.parse_args()
    r,payloads=analyze()
    payloads['damped-tail-analysis.json']=record.encoded(r)
    for n,raw in payloads.items():
        if args.check:
            assert (OUT/n).read_bytes()==raw,n
        else:
            with (OUT/n).open('xb')as stream:
                stream.write(raw)
    print(record.encoded({k:r[k]for k in ['status','counts','friction_groups','horizon_ranges','CSV']}).decode(),end='')
