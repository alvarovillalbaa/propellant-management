"""Exclusive complete capture of authored pressure-dependent valve alternatives."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import records
import model


def run(inputs, protocol, freeze):
    rows = []; errors = []; began = time.monotonic()
    for h in inputs['head_over_impedance_flow_exact']:
        for g in inputs['closure_over_transit_exact']:
            row = {'head_ratio_exact': h, 'closure_ratio_exact': g}; meshes = []; finest = []
            try:
                for N in inputs['cells_per_transit']:
                    summary, cells = model.mesh(model.fixed(h), Q(g), N); meshes.append(summary); finest = cells
                row.update(status='PASS', meshes=meshes, finest_cells=finest,
                           four_transit_positive_residual=model.positive_tail(model.fixed(h), Q(g), inputs['positive_residual_tail_max_halvings']))
            except ValueError as exc:
                row.update(status='RETAINED_NUMERICAL_FAILURE', reason=str(exc), meshes=meshes, finest_cells=finest)
                errors.append({'head_ratio_exact': h, 'closure_ratio_exact': g, 'reason': str(exc)})
            rows.append(row)
            if time.monotonic()-began > protocol['phase_wall_seconds']:
                raise ValueError('300s primary phase cap')
    return {'version': records.VERSION, 'status': 'PASS' if not errors and len(rows) == 20 else 'FAIL',
            'freeze_sha256': freeze, 'source_binding_sha256': records.sha(records.HERE/'source-binding.json'),
            'fixed_point_fraction_bits': 40, 'rows': rows, 'errors': errors,
            'counts': {'cases': len(rows), 'mesh_slots': sum(len(r['meshes']) for r in rows),
                       'mesh_statuses': dict(Counter(m['status'] for r in rows for m in r['meshes'])),
                       'serialized_finest_cells': sum(len(r['finest_cells']) for r in rows),
                       'strict_positive_four_transit_certificates': sum(r.get('four_transit_positive_residual', {}).get('status') == 'STRICTLY_POSITIVE_MODEL_ENERGY' for r in rows if r.get('four_transit_positive_residual') is not None)},
            'new_measurements': 0, 'new_untouched_empirical_holdout': False, 'old_sources_or_outcomes_changed': False,
            'coupled_old_tank_or_consumer_requalified': False, 'physical_validation': False, 'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('capture', 'replay'))
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256'); args = parser.parse_args()
    protocol = records.checked(args.freeze_sha256); path = records.HERE/'results/study.json'
    if args.mode == 'capture' and path.exists():
        raise ValueError('preserve first capture')
    if args.mode == 'replay' and records.sha(path) != args.study_sha256:
        raise ValueError('external study pin')
    result = run(records.load(records.HERE/'inputs.json'), protocol, args.freeze_sha256); records.checked(args.freeze_sha256)
    if args.mode == 'capture':
        records.write(path, result)
    elif records.encoded(result) != path.read_bytes():
        raise ValueError('byte-exact study replay mismatch')
    print({'mode': args.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': records.sha(path)})
    if result['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
