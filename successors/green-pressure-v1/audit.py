"""Independent positive-exp transfer matrices and finer continuous covers."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import time
import record


def require(ok,why):
    if not ok:raise ValueError(why)


def dyadic(lo,hi,bits):
    s=1<<bits
    return F((lo*s).__floor__(),s),F((hi*s).__ceil__(),s)


def plus(a,b):return a[0]+b[0],a[1]+b[1]
def times(a,b):return a[0]*b[0],a[1]*b[1]
def const(a,c):return a[0]*c,a[1]*c
def ratio(a,b):
    require(b[0]>0,'positive audit denominator')
    return a[0]/b[1],a[1]/b[0]


@lru_cache(None)
def exp_positive(x):
    x=F(x);require(0<=x<=16,'audit exp domain')
    if not x:return F(1),F(1)
    y=x;n=0
    while y>F(1,4):y/=2;n+=1
    term=total=F(1)
    for i in range(1,81):term*=y/i;total+=term
    tail=term*y/81/(1-y/82)
    lo,hi=dyadic(total,total+tail,192)
    for _ in range(n):lo,hi=dyadic(lo*lo,hi*hi,192)
    return lo,hi


@lru_cache(None)
def cs(x):
    e=exp_positive(x);minus=(1/e[1],1/e[0])
    return ((e[0]+minus[0])/2,(e[1]+minus[1])/2),((e[0]-minus[1])/2,(e[1]-minus[0])/2)


def propagate(state,length,z,k):
    c,s=cs(length*k);a=1/(k*z);u,v=state
    return plus(times(c,u),const(times(s,v),1/a)),plus(const(times(s,u),a),times(c,v))


def fundamental_states(g,k,section,x):
    t1,t2,z1,z2=map(F,g);k=F(k);x=F(x);a1=1/(k*z1)
    left0=((F(0),F(0)),(a1,a1));right0=((F(1),F(1)),(F(0),F(0)))
    li=propagate(left0,t1,z1,k);ri=propagate(right0,t2,z2,k)
    w=plus(times(li[1],ri[0]),times(li[0],ri[1]))
    if section==1:left=propagate(left0,x,z1,k);right=propagate(ri,t1-x,z1,k)
    else:left=propagate(li,x,z2,k);right=propagate(right0,t2-x,z2,k)
    return left,right,w


def point(g,k,section,x):
    l,h,w=fundamental_states(g,k,section,x)
    return ratio(times(l[0],h[0]),w)


def refined_card(g,k,cells=256):
    t1,t2,z1,z2=map(F,g)
    require(t1+t2==1 and t1*z1+t2*z2==1 and min(t1,t2,z1,z2)>0,'audit geometry domain')
    low=high=F(0)
    for section,length in [(1,t1),(2,t2)]:
        previous=None
        for i in range(cells+1):
            x=length*i/cells;l,h,w=fundamental_states(g,k,section,x)
            value=ratio(times(l[0],h[0]),w)
            low=max(low,value[0])
            if previous is not None:high=max(high,ratio(times(l[0],previous[0]),w)[1])
            previous=h
    return dyadic(low,high,112)


def source_state(old,body):
    require(body['case_id']==old['id'],'field case identity')
    finite=old['gradient_energy'] is not None;maximum=F(0);cells=0
    for index in [2,3,4,5]:
        state=body['snapshots'][index];energy=gradient=F(0);last=None
        require(F(state['time'])==F(old['gamma'])+[0,1,2,4][index-2],'postclosure time identity')
        for sec,section in enumerate(state['sections'],1):
            z,length=map(F,[old['Z'+str(sec)],old['t'+str(sec)]]);edge=F(0)
            require(F(section['Z'])==z and F(section['travel_length'])==length,'field geometry identity')
            for c in section['cells']:
                begin,end=map(F,[c['start'],c['end']]);require(begin==edge and end>begin,'field coverage')
                width=end-begin;p0,p1,q0,q1=map(F,[c['p_start_right'],c['p_end_left'],c['Q_start_right'],c['Q_end_left']])
                pr,qr=(p1-p0)/width,(q1-q0)/width
                require(F(c['p_t'])+z*qr==0 and z*F(c['Q_t'])+pr==0,'local PDE identity')
                e=width/6*((p0*p0+p0*p1+p1*p1)/z+z*(q0*q0+q0*q1+q1*q1))
                require(e==F(c['cell_model_energy']),'source cell energy')
                energy+=e;gradient+=width/2*(pr*pr/z+z*qr*qr)
                if finite:
                    if last is None:require(p0==0,'reservoir pressure trace')
                    else:require(last==(p0,q0),'H1 field continuity')
                maximum=max(maximum,abs(p0),abs(p1));last=(p1,q1);edge=end;cells+=1
            require(edge==length,'complete section field')
        require(energy==F(old['residual_model_energy']),'source E invariant')
        if finite:require(last[1]==0 and gradient==F(old['gradient_energy']),'source F invariant/boundary')
    require(maximum==F(old['sampled_spatial_essential_sup_lower']),'finite lower evidence')
    return cells


def verify(report,pin,study_pin):
    began=time.monotonic();p=record.checked(pin);parent=record.load(record.OWNER/p['parent_report'])
    require(report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin,'report header')
    require(report['parent_report_sha256']==record.sha(record.OWNER/p['parent_report']),'parent pin')
    require(report['limits']==p['limits'] and report['unit_roles']==p['unit_roles'],'units/limits')
    require(len(report['cases'])==85 and len(report['kernel_cards'])==153 and len(report['comparisons'])==120,'complete denominator')
    geometries=list(dict.fromkeys(tuple(r[k] for k in ['t1','t2','Z1','Z2']) for r in parent['cases']))
    cards={};refinements=[]
    for index,(g,k) in enumerate((g,k) for g in geometries for k in p['k_catalogue']):
        c=report['kernel_cards'][index]
        require(c['geometry']==list(g) and c['k']==k and F(c['s'])==1/F(k)**2,'kernel identity/weight')
        require(c['continuous_cover_cells']==256 and c['point_grid_is_upper_bound'] is False,'continuous cover semantics')
        lower,upper=map(F,c['G_sup_bounds']);lo,hi=refined_card(g,k,p['audit']['cells_per_section'])
        require(0<lower<=lo<=hi<=upper,'finer Green continuous enclosure')
        witness=c['lower_witness'];sec=witness['section'];x=F(witness['local_coordinate'])
        require(sec in (1,2) and 0<=x<=F(g[sec-1]) and point(g,k,sec,x)[0]>=lower,'kernel lower witness')
        cards[g,k]=c;refinements.append({'geometry':list(g),'k':k,'G_sup_bounds':[str(lo),str(hi)],'continuous_cover_cells':512})
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('audit wall cap')
    actual=[];source_cells=0
    for old,r in zip(parent['cases'],report['cases'],strict=True):
        for key in ['id','gamma','parent_card','orientation','t1','t2','Z1','Z2','regularity','residual_model_energy','gradient_energy','sampled_spatial_essential_sup_lower','field_binding']:
            require(r[key]==old[key],'case source field:'+key)
        source_cells+=source_state(old,record.field(old['field_binding']))
        finite=old['gradient_energy'] is not None;expected=[]
        if finite:
            e,f=map(F,[old['residual_model_energy'],old['gradient_energy']]);g=tuple(old[k] for k in ['t1','t2','Z1','Z2'])
            for k in p['k_catalogue']:
                b=2*(e+f/F(k)**2)*F(cards[g,k]['G_sup_bounds'][1])
                expected.append({'k':k,'pressure_squared_upper':str(b)})
            require(r['candidates']==expected,'candidate energy/gradient weight')
            selected=min(expected,key=lambda c:F(c['pressure_squared_upper']));best=F(selected['pressure_squared_upper'])
            require(r['selected_k']==selected['k'] and F(r['Green_pressure_squared_upper'])==best,'finite catalogue selection')
            lo,hi=map(F,r['Green_pressure_upper_root_bracket'])
            require(0<=lo<=hi and lo*lo<=best<=hi*hi and hi-lo<=F(1,1<<64),'root enclosure')
            require(F(old['sampled_spatial_essential_sup_lower'])**2<=best,'lower versus Green upper')
            require(r['strict_improvement_over_old_bound']==(best<F(old['upper_bound_root_bracket'][0])**2),'strict bound improvement')
        else:
            require(r['candidates']==[] and all(r[k] is None for k in ['selected_k','Green_pressure_squared_upper','Green_pressure_upper_root_bracket']) and not r['strict_improvement_over_old_bound'],'step H1 guard')
        require(len(r['caps'])==3,'case cap denominator')
        for cap,oldcap,c in zip(p['pressure_caps'],old['caps'],r['caps'],strict=True):
            status=oldcap['status']
            if status=='INCONCLUSIVE_BOUNDS' and F(r['Green_pressure_squared_upper'])<=F(cap)**2:status='ALL_TIME_BOUND_WITHIN_CAP'
            require(c=={'cap':cap,'status':status,'old_status':oldcap['status'],'new_Green_certificate':status!=oldcap['status'],'finite_snapshot_witness':oldcap['witness']},'cap/witness disposition')
        actual.append(r)
    byid={r['id']:r for r in actual}
    for old,c in zip(parent['comparisons'],report['comparisons'],strict=True):
        left,right=byid[old['left']],byid[old['right']];status=old['relation']
        if status=='ORDER_UNRESOLVED':
            if F(left['sampled_spatial_essential_sup_lower'])**2>F(right['Green_pressure_squared_upper']):status='LEFT_STRICTLY_ABOVE_RIGHT'
            elif F(right['sampled_spatial_essential_sup_lower'])**2>F(left['Green_pressure_squared_upper']):status='RIGHT_STRICTLY_ABOVE_LEFT'
        require(c=={**old,'old_relation':old['relation'],'relation':status,'new_Green_order_certificate':status!=old['relation']},'contrast relation')
    counts={'cases':85,'finite_ramps':68,'steps':17,'geometries':17,'kernel_cards':153,'continuous_kernel_cover_cells':39168,
        'candidate_bounds':612,'strictly_improved_pressure_upper_bounds':sum(r['strict_improvement_over_old_bound'] for r in actual),
        'cap_decisions':255,'cap_statuses':dict(Counter(c['status'] for r in actual for c in r['caps'])),
        'new_Green_cap_certificates':sum(c['new_Green_certificate'] for r in actual for c in r['caps']),
        'new_Green_order_certificates':sum(c['new_Green_order_certificate'] for c in report['comparisons']),
        'order_relations':dict(Counter(c['relation'] for c in report['comparisons'] if c['kind']=='SOURCE_VS_REVERSED')),
        'uniform_relations':dict(Counter(c['relation'] for c in report['comparisons'] if c['kind']=='SERIES_VS_UNIFORM')),'field_bodies_reopened_in_place':85}
    require(report['counts']==counts and source_cells==2068,'summary/source field counts')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_pin,'counts':counts,
        'kernel_refinements':refinements,'continuous_kernel_cover_cells':78336,'source_field_bodies_reopened':85,
        'source_postclosure_states':340,'source_postclosure_cells':source_cells,'candidate_bounds_verified':612,'cap_decisions_verified':255,
        'primary_modules_imported':False,'parent_written_invariant_theorem_reused':True,'formal_proof_checker':False,'limits':p['limits']}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256');args=parser.parse_args()
    source=record.STAGE/'results/study.json';path=record.STAGE/'results/audit.json'
    require(record.sha(source)==args.study_sha256,'external primary report pin')
    result=verify(record.load(source),args.freeze_sha256,args.study_sha256)
    if args.action=='capture':record.write(path,result)
    else:require(record.sha(path)==args.audit_sha256 and path.read_bytes()==record.encoded(result),'strict independent replay')
    print({'status':'PASS','study_sha256':args.study_sha256,'audit_sha256':record.sha(path),'counts':result['counts']})
