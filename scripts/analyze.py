"""Fixed paired sensitivity analysis; no statistical population claims."""

import argparse
from collections import Counter
import statistics
from common import read, write, check_freeze


def analyze(stage, check=False):
    check_freeze(stage)
    ledger=read(f'results/{stage}/ledger.json.gz'); cases=read(f'data/{stage}-cases.json.gz')
    grouped={c['case_id']:{} for c in cases}; arms={}
    for r in ledger['runs']:
        key=r['model']+'/'+r['policy']; grouped[r['case_id']][key]=r
        arms.setdefault(key,[]).append(r)
    summary={}
    for key,rows in arms.items():
        total=sum(r['summary']['scheduled_intervals'] for r in rows)
        demand=sum(r['summary']['demand_mass_kg'] for r in rows)
        confusion={k:sum(r['summary']['confusion'][k] for r in rows) for k in ('false_ready','false_not_ready','indeterminate','ready')}
        summary[key]={'scheduled':len(rows),'attempted':len(rows),'failed':sum(r['status']=='failed' for r in rows),
            'supply_status_counts':dict(Counter(r['supply_status'] for r in rows)), 'scheduled_intervals':total,
            'demand_mass_kg':demand,'unmet_mass_kg':sum(r['summary']['unmet_mass_kg'] for r in rows),
            'interruption_s':sum(r['summary']['interruption_s'] for r in rows), 'confusion':confusion,
            'false_ready_rate':confusion['false_ready']/total,'indeterminate_rate':confusion['indeterminate']/total,
            'delivered_fraction':1-sum(r['summary']['unmet_mass_kg'] for r in rows)/demand}
    paired=[]
    for cid,rows in grouped.items():
        a,b=rows['reference/fixed'],rows['reference/observer']
        n=a['summary']['scheduled_intervals']; demand=a['summary']['demand_mass_kg']
        paired.append({'case_id':cid,'false_ready_reduction':(a['summary']['confusion']['false_ready']-b['summary']['confusion']['false_ready'])/n,
                       'delivered_fraction_change':(a['summary']['unmet_mass_kg']-b['summary']['unmet_mass_kg'])/demand})
    improvement=summary['reference/fixed']['false_ready_rate']-summary['reference/observer']['false_ready_rate']
    delivery=summary['reference/observer']['delivered_fraction']-summary['reference/fixed']['delivered_fraction']
    model_effect=[]
    for cid,rows in grouped.items():
        a,b=rows['quasi-static/always'],rows['dynamic/always']
        model_effect.append({'case_id':cid,'minimum_margin_change_Pa':b['summary']['minimum_pressure_margin_Pa']-a['summary']['minimum_pressure_margin_Pa'],
                             'unmet_mass_change_kg':b['summary']['unmet_mass_kg']-a['summary']['unmet_mass_kg']})
    result={'protocol_id':read(f'experiments/{stage}-protocol.json')['protocol_id'],'arms':summary,'paired_policy_differences':paired,'paired_model_differences':model_effect,
        'primary':{'false_ready_reduction':improvement,'delivered_fraction_change':delivery,
                   'threshold_met':improvement>=.01 and delivery>=-.02,
                   'conclusion':'Conditional numerical screening threshold met' if improvement>=.01 and delivery>=-.02 else 'Useful observer improvement not demonstrated under the preregistered joint threshold'},
        'sensitivity_ranges':{k:[min(r[k] for r in paired),max(r[k] for r in paired)] for k in ('false_ready_reduction','delivered_fraction_change')},
        'model_effect':{'mean_minimum_margin_change_Pa':statistics.mean(r['minimum_margin_change_Pa'] for r in model_effect),
                       'range_minimum_margin_change_Pa':[min(r['minimum_margin_change_Pa'] for r in model_effect),max(r['minimum_margin_change_Pa'] for r in model_effect)]},
        'out_of_domain':[{'case_id':r['case_id'],'status':r['status'],'supply_status':r.get('supply_status','indeterminate'),'reasons':r['reasons'],
                          'confusion':r.get('summary',{}).get('confusion')} for r in ledger['out_of_domain']],
        'uncertainty_kind':'deterministic sensitivity range; no confidence intervals or operational reliability inference',
        'h2':'Cryogenic thermodynamics deferred, untested',
        'identifiability':'Damping and sensor filtering are assumed, not identified. Sparse delayed level alone does not establish either. Independent time-synchronized level/velocity and bench damping observations needed.'}
    write(f'reports/{stage}/analysis.json',result,check)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="780" height="390" viewBox="0 0 780 390">',
         '<rect width="780" height="390" fill="white"/><g font-family="sans-serif" fill="#152536">',
         '<text x="30" y="30" font-size="20">AE-08 synthetic policy trade-off</text>',
         '<text x="30" y="55">Bar lengths: delivered fraction (blue), false-ready rate (orange)</text>']
    for i,key in enumerate(('reference/always','reference/fixed','reference/observer','reference/never')):
        y=90+i*65; s=summary[key]
        svg += [f'<text x="30" y="{y}">{key}</text>',
                f'<rect x="240" y="{y-15}" width="{s["delivered_fraction"]*400:.3f}" height="18" fill="#246ca6"/>',
                f'<rect x="240" y="{y+8}" width="{s["false_ready_rate"]*400:.3f}" height="10" fill="#cf6c22"/>',
                f'<text x="650" y="{y}">{s["delivered_fraction"]:.3f} / {s["false_ready_rate"]:.3f}</text>']
    svg += ['<text x="30" y="375">Sensitivity fixtures only; no physical or operational qualification.</text></g></svg>']
    from common import ROOT
    p=ROOT/f'reports/{stage}/tradeoff.svg'; data=('\n'.join(svg)+'\n').encode()
    if check:
        if p.read_bytes()!=data: raise ValueError('figure differs')
    else: p.write_bytes(data)
    print(result['primary']['conclusion'])
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('stage',choices=['main-v2']); p.add_argument('--check',action='store_true'); a=p.parse_args()
    analyze(a.stage,a.check)
