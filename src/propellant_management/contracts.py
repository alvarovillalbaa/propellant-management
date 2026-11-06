"""Domain output checks complementary to the FND-01 envelope validator."""

import math


def validate_result(result):
    def finite(obj):
        if isinstance(obj,float) and not math.isfinite(obj): raise ValueError('nonfinite output')
        if isinstance(obj,dict):
            for v in obj.values(): finite(v)
        if isinstance(obj,list):
            for v in obj: finite(v)
    finite(result)
    if result['schema_version']!='ae08-supply-v1' or result['status'] not in ('completed','failed'): raise ValueError('result version/status')
    if result['status']=='failed' and not result['reasons']: raise ValueError('failed without reason')
    if result['supply_status'] not in ('feasible','infeasible','indeterminate'): raise ValueError('supply status')
    if result['status']=='failed' and result['supply_status']!='indeterminate': raise ValueError('failed supply must be indeterminate')
    if result['supply_status']!='feasible' and not result['reasons']: raise ValueError('supply reasons')
    previous=-1.
    for r in result['trace']:
        if r['time_s']<=previous or r['dt_s']<=0: raise ValueError('trace chronology')
        previous=r['time_s']
        if not (r['mass_kg']>0 and 0<=r['flow_kg_s']<=r['demand_kg_s']): raise ValueError('mass/flow')
        a=r['assessment']
        if a['status'] not in ('feasible','infeasible','indeterminate'): raise ValueError('readiness status')
        if a['status']=='indeterminate' and not a['reasons']: raise ValueError('indeterminate without reason')
        if r['gate_open'] != (a['status']=='feasible'): raise ValueError('gate/readiness mismatch')
        if a['consumer_version']!='generic-consumer-v1': raise ValueError('consumer version')
        if a['measurement_age_s'] is not None and a['measurement_age_s']< -1e-9: raise ValueError('future observation')
    if 'summary' in result:
        s=result['summary']
        if s['completed_intervals']!=len(result['trace']): raise ValueError('interval count')
        if not (0<=s['unmet_mass_kg']<=s['demand_mass_kg']+1e-10): raise ValueError('unmet denominator')
        if result['status']=='completed' and s['scheduled_intervals']!=len(result['trace']): raise ValueError('incomplete successful result')
