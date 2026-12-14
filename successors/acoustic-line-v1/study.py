"""Write-once exact reflection capture and separately pinned replay."""
import argparse
import time
import common

def capture(settings):
    import line
    began=time.monotonic();rows=[]
    for gamma in settings['closure_ratios_exact']:
        if time.monotonic()-began>120:raise TimeoutError('capture120s cap')
        rows.append(line.solve(common.Q(gamma)))
    by={r['gamma']:r for r in rows};witness=[]
    for transit in settings['shared_inertance_witness']['transit_over_reference_exact']:
        transit=common.Q(transit);gamma=1/transit;row=by[gamma]
        witness.append({'transit_over_reference':transit,'gamma_at_same_closing_time':gamma,
                        'instantaneous_peak_pressure_relative':1/transit,
                        'linear_closure_peak_pressure_relative':row['peak_abs_valve_pressure']/transit,
                        'linear_closure_residual_energy_fraction':row['residual_energy_fraction']})
    return {'version':common.VERSION,'status':'PASS','freeze_sha256':common.sha(common.HERE/'freeze.json'),
            'rows':rows,'same_inertance_witnesses':witness,
            'counts':{'dimensionless_cases':len(rows),'same_inertance_witnesses':len(witness),
                      'boundary_time_cells':sum(len(r['boundary_cells']) for r in rows),
                      'spatial_snapshots':sum(len(r['snapshots']) for r in rows),
                      'spatial_affine_cells':sum(len(s['spatial_cells']) for r in rows for s in r['snapshots'])},
            'new_measurements':0,'old_inertial_tails_modified':False,'physical_validation':False,'operating_authority':'none'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('capture','replay'))
    parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');args=parser.parse_args()
    settings=common.checked(args.freeze_sha256);target=common.HERE/'results/study.json'
    try:
        if args.mode=='replay' and common.sha(target)!=args.study_sha256:raise ValueError('external study mismatch')
        result=capture(settings)
        if args.mode=='capture':common.write(target,result)
        elif target.read_bytes()!=common.encoded(result):raise AssertionError('exact primary replay differs')
        print({'mode':args.mode,'status':'PASS','sha256':common.sha(target),'counts':result['counts']})
    except Exception as exc:
        p=common.HERE/'results'/('first-failure-'+args.mode+'.json')
        if not p.exists():common.write(p,{'status':'FAIL','type':type(exc).__name__,'reason':str(exc),'freeze_sha256':args.freeze_sha256})
        raise

if __name__=='__main__':main()
