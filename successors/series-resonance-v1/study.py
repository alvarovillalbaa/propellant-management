"""All four published runs under both reported parameter-reduction methods."""
import argparse
from fractions import Fraction as Q
import time
import record
import kernel


def run(protocol,inputs,pin):
    began=time.monotonic();source=record.published();t1,t2,t3=source['tables'];g1,g2=source['geometry'];cases=[];diagnostics=[]
    for a,b,c in zip(t1,t2,t3,strict=True):
        av,bv,cv=a['tokens'],b['tokens'],c['tokens'];assert av[:3]==bv[:3] and cv[:4]==[av[0],bv[4],av[5],av[4]]
        T=Q(bv[3]);L=g1['length_m']+g2['length_m']
        diagnostics.append({'run_id':av[0],'head_m_wc_source':av[1],'flow_L_h_source':av[2],'passage_dt_ms_source':av[3],
            'a2_from_printed_passage_m_s':source['passage_spacing_m']/(Q(av[3])/1000),'a2_printed_m_s':av[4],
            'a2_printed_reduction_difference_m_s':source['passage_spacing_m']/(Q(av[3])/1000)-Q(av[4]),
            'resultant_speed_from_printed_period_m_s':4*L/T,'resultant_speed_printed_m_s':bv[4],
            'method2_reported_difference_percent_token':cv[6],'no_rounding_or_metrology_reconstruction_claimed':True})
        for method,(a1,a2) in enumerate([(Q(av[5]),Q(av[4])),(Q(cv[4]),Q(cv[5]))],1):
            tau1,tau2=g1['length_m']/a1,g2['length_m']/a2;r=a1*g2['diameter_m']**2/(a2*g1['diameter_m']**2)
            root=kernel.solve(tau1,tau2,r,protocol);uniform=4*(tau1+tau2);period=root['period_interval_s']
            cases.append({'case_id':'run'+av[0]+':method'+str(method),'run_id':av[0],'source_parameter_method':method,'a1_m_s':a1,'a2_m_s':a2,
                'tau1_s':tau1,'tau2_s':tau2,'impedance_ratio_Z1_over_Z2':r,'pressure_reflection_from2to1':(r-1)/(r+1),
                'uniform_travel_period_s':uniform,'uniform_travel_speed_m_s':L/(tau1+tau2),'source_period_s':T,'source_resultant_speed_m_s':Q(bv[4]),
                'uniform_period_signed_relative_residual':uniform/T-1,'series_period_signed_relative_residual':[v/T-1 for v in period],
                'mode_equivalent_speed_m_s':[4*L/period[1],4*L/period[0]],'uniform_minus_series_period_s':[uniform-period[1],uniform-period[0]],
                'period_used_to_infer_source_card':method==2,'comparison_class':'PERIOD_CALIBRATION_REUSE' if method==2 else 'SAME_EXPERIMENT_SOURCE_CONDITIONAL',**root})
        if time.monotonic()-began>protocol['phase_wall_seconds']:raise ValueError('phase wall cap')
    assert len(cases)==protocol['section_cards']==8
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'source_capture_sha256':record.sha(record.HERE/'rendered-source-capture-v1.0.1.json'),'source':source,'source_diagnostics':diagnostics,'cases':cases,
        'counts':{'published_runs':4,'source_numeric_table_cells':72,'section_cards':8,'root_queries':sum(len(r['queries']) for r in cases),
            'same_experiment_source_conditional_cards':4,'period_calibration_reuse_cards':4},
        'new_measurements':0,'physical_validation':False,'physical_uncertainty_bounds':False,'independent_transcription_review':False,
        'new_untouched_empirical_holdout':False,'original_publisher_body_acquired':False,'native_valve_tank_consumer_admission':False,
        'new_material_parameters_fitted':False,'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args();protocol=record.checked(a.freeze_sha256);path=record.HERE/'results/study.json'
    if a.mode=='capture' and path.exists():raise ValueError('preserve first capture')
    if a.mode=='replay' and record.sha(path)!=a.study_sha256:raise ValueError('external study pin')
    obj=run(protocol,record.load(record.HERE/'inputs.json'),a.freeze_sha256)
    if a.mode=='capture':record.write(path,obj)
    elif path.read_bytes()!=record.encoded(obj):raise ValueError('exact study replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
