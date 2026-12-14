"""Exclusive versioned finite-closing capture and exact replay."""
import argparse
import hashlib
import json
from pathlib import Path
from fractions import Fraction as F

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];PARENT=HERE.parent/'guarded-feed-v1'
VERSION='ae08/closing-ramp/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json','upstream.py','valve.py','reference.py','audit.py','study.py','tests/unit/test_closing.py')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(path.read_bytes(),object_pairs_hook=pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))
def encoded(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(path,v):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(v))
    return sha(path)
def sources():
    for name,meta in load(HERE/'source-contract.json')['files'].items():
        path=(OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not path.is_relative_to(OWNER):raise ValueError('unconfined source')
        if sha(path)!=meta['sha256'] or path.stat().st_size!=meta['bytes']:raise ValueError('source drift:'+name)
    from upstream import legacy,I,physics,PARENT as equations
    import sys
    if Path(physics.__file__).resolve()!=equations/'physics.py' or Path(sys.modules[I.__module__].__file__).resolve()!=equations/'arithmetic.py':raise ValueError('unbound source module')
    legacy._source_binding();protocol=load(HERE/'protocol.json');slots=load(PARENT/'cases.json')['slots'];report=load(PARENT/'results/study.json');audit=load(PARENT/'results/independent.json')
    if protocol['version']!=VERSION or audit['status']!='PASS' or audit['study_sha256']!=sha(PARENT/'results/study.json'):raise ValueError('source audit or version differs')
    if len(slots)!=13 or len(report['cases'])!=26:raise ValueError('source denominator differs')
    import valve
    if [(r['slot_id'],r['guard_depth']) for r in report['cases']]!=[(s['slot_id'],d) for s in slots for d in [8,12]] or sum(valve.active_seed(r) is not None for r in report['cases'])!=8:raise ValueError('source command matrix differs')
    return protocol,slots,report['cases']
def checked(freeze):
    if sha(HERE/'freeze.json')!=freeze:raise ValueError('external freeze differs')
    record=load(HERE/'freeze.json')
    if record['version']!=VERSION or set(record['files'])!=set(FILES):raise ValueError('freeze closure differs')
    for name,h in record['files'].items():
        if sha(HERE/name)!=h:raise ValueError('frozen source differs:'+name)
    return sources()
def capture(freeze):
    import valve
    p,slots,parents=checked(freeze);index={r['slot_id']:r for r in slots};rows=[]
    for source in parents:
        for tau in p['closing_durations_s_exact']:
            try:row=valve.run(index[source['slot_id']],source,F(tau),p)
            except Exception as exc:row={'slot_id':source['slot_id'],'guard_depth':source['guard_depth'],'closing_duration_s_exact':str(F(tau)),'mode':'RETAINED_NUMERICAL_FAILURE','error':type(exc).__name__+':'+str(exc)}
            rows.append(row)
        print(source['slot_id'],source['guard_depth'],flush=True)
    checked(freeze)
    return {'version':VERSION,'freeze_sha256':freeze,'source_contract_sha256':sha(HERE/'source-contract.json'),'status':'PASS' if all(r['mode']!='RETAINED_NUMERICAL_FAILURE' for r in rows) else 'FAIL',
            'cases':rows,'physical_validation':False,'operating_authority':'none','controller_reoptimized':False,'new_measurements':0,'known_horizon_only':True,'supplied_flow_is_prescribed_counterfactual':True}
def audit(freeze,study_sha):
    import audit as checker
    p,slots,parents=checked(freeze)
    if sha(HERE/'results/study.json')!=study_sha:raise ValueError('external first study differs')
    report=load(HERE/'results/study.json')
    if report['status']!='PASS' or report['freeze_sha256']!=freeze:raise ValueError('first capture not accepted')
    result=checker.check(report,p,slots,parents);checked(freeze)
    return {'version':VERSION,'freeze_sha256':freeze,'study_sha256':study_sha,**result}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for name in ['freeze','study','audit']:parser.add_argument('--'+name+'-sha256')
    args=parser.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first outcome already exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}}));return
    p,*_=checked(args.freeze_sha256);is_audit=args.action in ['audit','audit-replay'];replay=args.action in ['replay','audit-replay'];path=HERE/'results'/('independent.json' if is_audit else 'study.json')
    if not replay:exclusive(HERE/'results'/('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),{'action':args.action,'freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256})
    result=audit(args.freeze_sha256,args.study_sha256) if is_audit else capture(args.freeze_sha256);raw=encoded(result)
    if replay:
        if sha(path)!=(args.audit_sha256 if is_audit else args.study_sha256) or path.read_bytes()!=raw:raise ValueError('exact-byte replay differs')
    else:exclusive(path,result)
    print(json.dumps({'status':result['status'],'sha256':sha(path),'bytes':len(raw)}),flush=True)
    if len(raw)>p['maximum_report_bytes']:raise ValueError('byte budget exceeded;first bytes retained')
    if result['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
