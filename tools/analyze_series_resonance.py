"""Exact source-token,root-query and outward period-comparison tables."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/series-resonance-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import record
FREEZE='46413af8ad9d17f95cf6bd531d467cc977746f44901dfcc69314c8e2ee8e088a'
STUDY='b030f7978a311ff7feaeef47a05a4580bd7f0c732ffaccee6f86ff61d91f8555'
AUDIT='60a538ec47a4fa18ada703d56f8cac7b76f9949337c9520bcb77c4047e756a85'


def display(pair,scale=Q(1)):
    lo,hi=[Q(v)*scale for v in pair];n=10**6;a=lo.numerator*n//lo.denominator;b=-((-hi.numerator*n)//hi.denominator)
    def fmt(x):return ('-' if x<0 else '')+str(abs(x)//n)+'.'+str(abs(x)%n).zfill(6)
    return [fmt(a),fmt(b)]


def csv_bytes(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()


def analyze():
    record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    s=record.load(STAGE/'results/study.json');cases=[];queries=[];cells=[]
    for r in s['cases']:
        row={k:r[k] for k in ['case_id','run_id','source_parameter_method','comparison_class','a1_m_s','a2_m_s','tau1_s','tau2_s','impedance_ratio_Z1_over_Z2',
            'pressure_reflection_from2to1','source_period_s','uniform_travel_period_s','uniform_period_signed_relative_residual','period_used_to_infer_source_card']}
        for key in ['omega_bracket_rad_s','frequency_interval_Hz','period_interval_s','series_period_signed_relative_residual','mode_equivalent_speed_m_s','uniform_minus_series_period_s']:
            row[key+'_lo']=r[key][0];row[key+'_hi']=r[key][1]
        row['period_s_lower_out6'],row['period_s_upper_out6']=display(r['period_interval_s'])
        row['uniform_residual_percent_lower_out6'],row['uniform_residual_percent_upper_out6']=display([r['uniform_period_signed_relative_residual']]*2,Q(100))
        row['series_residual_percent_lower_out6'],row['series_residual_percent_upper_out6']=display(r['series_period_signed_relative_residual'],Q(100));cases.append(row)
        for i,q in enumerate(r['queries']):queries.append({'case_id':r['case_id'],'query_index':i,'omega_rad_s_exact':q['omega_rad_s'],
            'determinant_lower_exact':q['determinant_interval'][0],'determinant_upper_exact':q['determinant_interval'][1],'sign':q['sign']})
    for table,rows in enumerate(s['source']['tables'],1):
        for row in rows:
            for i,token in enumerate(row['tokens']):cells.append({'table':table,'source_line':row['source_line'],'column_index':i,'original_token':token,'numeric_value_exact':str(Q(token.replace('−','-').removesuffix('%')))})
    tables={'series-resonance-cases.csv':cases,'series-resonance-root-queries.csv':queries,'series-resonance-source-cells.csv':cells,'series-resonance-source-reductions.csv':s['source_diagnostics']}
    payloads={n:csv_bytes(rows) for n,rows in tables.items()}
    result={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':s['counts'],'case_display':cases,
        'uniform_residual_percent_envelope_out6':display([min(Q(r['uniform_period_signed_relative_residual']) for r in s['cases']),max(Q(r['uniform_period_signed_relative_residual']) for r in s['cases'])],Q(100)),
        'all_uniform_periods_exceed_series_periods':all(Q(r['uniform_minus_series_period_s'][0])>0 for r in s['cases']),
        'all_source_impedance_ratios_below_one':all(0<Q(r['impedance_ratio_Z1_over_Z2'])<1 for r in s['cases']),
        'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'new_measurements':0,'physical_validation':False,'independent_transcription_review':False,'primary_time_series_acquired':False,
        'period_calibration_reuse_is_validation':False,'scope':'Printed-source conditional two-section first modes and nominal residuals;no physical uncertainty,raw wave fit,native admission or operating authority.'}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();obj,tables,payloads=analyze();payloads['series-resonance-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:assert (OUT/n).read_bytes()==b,n
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    print({'status':'PASS','CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(len(r) for rows in tables.values() for r in rows),
        'uniform_residual_percent_envelope_out6':obj['uniform_residual_percent_envelope_out6']})
