"""Independent source parsing and sum/difference-cosine eigenmode audit."""
import argparse
import csv
from fractions import Fraction as F
from functools import lru_cache
import re
import record


def rounded(a,bits=128):
    n=2**bits;return [F(a[0].numerator*n//a[0].denominator,n),F(-((-a[1].numerator*n)//a[1].denominator),n)]


@lru_cache(maxsize=1)
def pi_alternate():
    def atan(x):
        value=F(0)
        for k in range(180):value+=(-1)**k*x**(2*k+1)/(2*k+1)
        return [value,value+x**361/361]
    a,b=atan(F(1,2)),atan(F(1,3));return rounded([4*(a[0]+b[0]),4*(a[1]+b[1])],160)


def cosine(x):
    assert abs(x)<=3
    term=value=F(1)
    for k in range(1,33):term*=-x*x/((2*k-1)*(2*k));value+=term
    remainder=abs(term*x*x/(65*66));return [value-remainder,value+remainder]


def characteristic(w,t1,t2,r):
    a=cosine(w*(t1+t2));b=cosine(w*(t1-t2));values=[]
    for x in a:
        for y in b:values.append(((1+r)*x+(1-r)*y)/2)
    return rounded([min(values),max(values)])


def parse_source():
    lines=(record.HERE/'source/tables-web-export.txt').read_text().splitlines();tables=[]
    for indices in [range(890,894),range(905,909),range(927,931)]:
        rows=[]
        for number in indices:
            selected=[line[len('L'+str(number)+': '):] for line in lines if line.startswith('L'+str(number)+': ')]
            assert len(selected)==1;cells=[v.strip() for v in next(csv.reader(selected,delimiter='|'))]
            assert cells[0]==str(len(rows)+1)
            for c in cells:F(c.replace('−','-').strip('%'))
            rows.append({'source_line':number,'tokens':cells})
        tables.append(rows)
    assert [len(t[0]['tokens']) for t in tables]==[6,5,7]
    context=(record.HERE/'source/context-web-export.txt').read_text().splitlines();geometry=[]
    for number in [234,236]:
        line=next(line for line in context if line.startswith('L'+str(number)+': '));parts=line.split(' = ')
        assert len(parts)==4
        D=parts[1].split(' mm',1)[0];wall=parts[2].split(' mm',1)[0];length=parts[3].removesuffix(' m')
        geometry.append({'source_line':number,'diameter_m':F(D)/1000,'wall_thickness_m':F(wall)/1000,'length_m':F(length)})
    return {'tables':tables,'geometry':geometry,'passage_spacing_m':F('29.392'),'source_numeric_table_cells':sum(len(r['tokens']) for t in tables for r in t)}


def check_root(row,t1,t2,r,protocol):
    lo=F(0);hi=F(3,2)/max(t1,t2);assert pi_alternate()[0]>3;queries=row['queries'];assert 2<=len(queries)<=50
    for i,q in enumerate(queries):
        w=F(q['omega_rad_s']);assert w==(lo if i==0 else hi if i==1 else (lo+hi)/2)
        own=characteristic(w,t1,t2,r);given=list(map(F,q['determinant_interval']));assert given[0]<=own[0]<=own[1]<=given[1]
        sign='POSITIVE' if own[0]>0 else 'NEGATIVE' if own[1]<0 else 'UNRESOLVED';assert q['sign']==sign and sign!='UNRESOLVED'
        if i==0:assert sign=='POSITIVE'
        elif i==1:assert sign=='NEGATIVE'
        else:
            assert hi-lo>F(protocol['omega_bracket_width_rad_s'])
            if sign=='POSITIVE':lo=w
            else:hi=w
    assert list(map(F,row['omega_bracket_rad_s']))==[lo,hi] and 0<lo<hi and hi-lo<=F(protocol['omega_bracket_width_rad_s'])
    assert hi*max(t1,t2)<=F(3,2)<pi_alternate()[0]/2
    pi=pi_alternate();freq=[lo/(2*pi[1]),hi/(2*pi[0])];period=[2*pi[0]/hi,2*pi[1]/lo]
    for label,bounds in [('frequency_interval_Hz',freq),('period_interval_s',period)]:
        a,b=map(F,row[label]);assert a<=bounds[0]<=bounds[1]<=b
    assert row['first_positive_mode'] is row['positive_tangent_branch_proved'] is True
    return len(queries)


def verify(study,pin):
    protocol=record.checked(pin);source=parse_source();assert study['source']==record.pack(source) and source['source_numeric_table_cells']==72
    g1,g2=source['geometry'];L=g1['length_m']+g2['length_m'];cases=study['cases'];assert len(cases)==8 and len({r['case_id'] for r in cases})==8
    diagnostics=[];queries=0
    for i in range(4):
        a,b,c=[t[i]['tokens'] for t in source['tables']];assert a[:3]==b[:3] and c[:4]==[a[0],b[4],a[5],a[4]];T=F(b[3])
        diagnostics.append({'run_id':a[0],'head_m_wc_source':a[1],'flow_L_h_source':a[2],'passage_dt_ms_source':a[3],
            'a2_from_printed_passage_m_s':F('29.392')*1000/F(a[3]),'a2_printed_m_s':a[4],
            'a2_printed_reduction_difference_m_s':F('29.392')*1000/F(a[3])-F(a[4]),
            'resultant_speed_from_printed_period_m_s':4*L/T,'resultant_speed_printed_m_s':b[4],
            'method2_reported_difference_percent_token':c[6],'no_rounding_or_metrology_reconstruction_claimed':True})
        for method,speeds in [(1,(a[5],a[4])),(2,(c[4],c[5]))]:
            row=cases[2*i+method-1];a1,a2=map(F,speeds);t1,t2=g1['length_m']/a1,g2['length_m']/a2
            Z1=a1/(g1['diameter_m']**2);Z2=a2/(g2['diameter_m']**2);ratio=Z1/Z2;u=4*(t1+t2)
            expected={'case_id':'run'+a[0]+':method'+str(method),'run_id':a[0],'source_parameter_method':method,'a1_m_s':a1,'a2_m_s':a2,
                'tau1_s':t1,'tau2_s':t2,'impedance_ratio_Z1_over_Z2':ratio,'pressure_reflection_from2to1':(Z1-Z2)/(Z1+Z2),
                'uniform_travel_period_s':u,'uniform_travel_speed_m_s':L/(t1+t2),'source_period_s':T,'source_resultant_speed_m_s':F(b[4]),
                'uniform_period_signed_relative_residual':u/T-1,'period_used_to_infer_source_card':method==2,
                'comparison_class':'PERIOD_CALIBRATION_REUSE' if method==2 else 'SAME_EXPERIMENT_SOURCE_CONDITIONAL'}
            for k,v in expected.items():assert row[k]==record.pack(v),k
            queries+=check_root(row,t1,t2,ratio,protocol);period=list(map(F,row['period_interval_s']))
            for k,v in [('series_period_signed_relative_residual',[p/T-1 for p in period]),('mode_equivalent_speed_m_s',[4*L/period[1],4*L/period[0]]),
                ('uniform_minus_series_period_s',[u-period[1],u-period[0]])]:assert row[k]==record.pack(v),k
    assert study['source_diagnostics']==record.pack(diagnostics)
    counts={'published_runs':4,'source_numeric_table_cells':72,'section_cards':8,'root_queries':queries,'same_experiment_source_conditional_cards':4,'period_calibration_reuse_cards':4}
    assert study['counts']==counts and study['status']=='PASS' and study['version']==record.VERSION and study['freeze_sha256']==pin
    assert study['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and study['source_capture_sha256']==record.sha(record.HERE/'rendered-source-capture-v1.0.1.json')
    for k in ['physical_validation','physical_uncertainty_bounds','independent_transcription_review','new_untouched_empirical_holdout','original_publisher_body_acquired',
        'native_valve_tank_consumer_admission','new_material_parameters_fitted']:assert study[k] is False,k
    assert study['new_measurements']==0 and study['operating_authority']=='none'
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':record.sha(record.HERE/'results/study.json'),'counts':counts,
        'independently_parsed_source_numeric_table_cells':72,'independently_checked_root_queries':queries,'primary_kernel_study_or_extractor_imported':False,
        'shared_written_linear_acoustic_model':True,'independent_source_or_physical_validation':False,
        'arithmetic':'Independent table/geometry parsing,sum/difference cosine determinant,degree64cosine bounds,alternate pi and exact rational root/conversion/source-reduction checks.'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    assert record.sha(record.HERE/'results/study.json')==a.study_sha256;obj=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj):raise ValueError('exact audit replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
