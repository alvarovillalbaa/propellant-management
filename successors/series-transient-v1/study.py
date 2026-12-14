"""Frozen prescribed-flow transient contrasts on eight reused source cards."""
import argparse
from fractions import Fraction as F
import time
import echo
import record


def run(protocol, freeze):
    began = time.monotonic(); parent = record.load(record.OWNER / protocol['parent_report'])
    if len(parent['cases']) != protocol['source_cards']:
        raise ValueError('source card denominator')
    gammas = list(map(F, protocol['closing_time_over_total_transit']))
    uniform = [{'id': 'uniform:'+str(g), **echo.case(F(1, 2), F(1, 2), F(1), F(1), g, g+4)} for g in gammas]
    cases, comparisons = [], []
    for source in parent['cases']:
        for orientation in protocol['orientations']:
            t1, t2, z1, z2 = echo.normalize(F(source['tau1_s']), F(source['tau2_s']), F(source['impedance_ratio_Z1_over_Z2']), orientation == 'REVERSED_AUTHORED')
            for gamma, comparator in zip(gammas, uniform, strict=True):
                cid = source['case_id']+':'+orientation+':'+str(gamma)
                row = {'id': cid, 'parent_card': source['case_id'], 'orientation': orientation,
                    'source_parameter_method': source['source_parameter_method'], 'comparison_class': source['comparison_class'],
                    **echo.case(t1, t2, z1, z2, gamma, gamma+4)}
                if row['total_transit'] != '1' or row['inertance'] != '1':
                    raise ValueError('comparator normalization')
                cases.append(row)
                peak, base = F(row['absolute_peak']), F(comparator['absolute_peak'])
                comparisons.append({'case_id': cid, 'uniform_id': comparator['id'], 'series_peak': str(peak), 'uniform_peak': str(base),
                    'series_minus_uniform_peak': str(peak-base), 'series_over_uniform_peak': str(peak/base) if base else None,
                    'peak_relation': 'ABOVE_UNIFORM' if peak > base else 'BELOW_UNIFORM' if peak < base else 'EQUAL_UNIFORM'})
                if time.monotonic()-began > protocol['phase_wall_seconds']:
                    raise ValueError('phase wall cap')
    if len(cases) != protocol['scheduled_series_cases'] or len(uniform) != protocol['uniform_comparators']:
        raise ValueError('scheduled matrix mismatch')
    order_pairs = []
    index = {(c['parent_card'], c['orientation'], c['gamma']): c for c in cases}
    for source in parent['cases']:
        for gamma in gammas:
            a, b = [index[source['case_id'], o, str(gamma)] for o in protocol['orientations']]
            difference = F(a['absolute_peak'])-F(b['absolute_peak'])
            order_pairs.append({'parent_card': source['case_id'], 'gamma': str(gamma), 'source_order_id': a['id'], 'reversed_order_id': b['id'],
                'source_minus_reversed_peak': str(difference), 'peak_equal': difference == 0})
    summary = {'source_cards': 8, 'series_cases': len(cases), 'uniform_comparators': len(uniform), 'order_pairs': len(order_pairs),
        'affine_cells': sum(len(c['cells']) for c in cases+uniform),
        'pressure_impulses': sum(len(c['pressure_impulses']) for c in cases+uniform),
        'above_uniform': sum(c['peak_relation'] == 'ABOVE_UNIFORM' for c in comparisons),
        'below_uniform': sum(c['peak_relation'] == 'BELOW_UNIFORM' for c in comparisons),
        'equal_uniform': sum(c['peak_relation'] == 'EQUAL_UNIFORM' for c in comparisons),
        'order_peak_differences': sum(not c['peak_equal'] for c in order_pairs), 'new_measurements': 0}
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': freeze,
            'parent_report_sha256': record.sha(record.OWNER / protocol['parent_report']), 'limits': protocol['limits'],
            'uniform': uniform, 'cases': cases, 'comparisons': comparisons, 'order_pairs': order_pairs, 'summary': summary}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256'); args = parser.parse_args()
    protocol = record.checked(args.freeze_sha256); path = record.STAGE / 'results/study.json'
    if args.action == 'replay' and (not args.study_sha256 or record.sha(path) != args.study_sha256):
        raise ValueError('external study pin mismatch')
    result = run(protocol, args.freeze_sha256); data = record.encoded(result)
    if len(data) > protocol['maximum_report_bytes']:
        raise ValueError('report byte cap')
    if args.action == 'capture':
        record.write(path, result)
    elif path.read_bytes() != data:
        raise ValueError('exact first-report replay mismatch')
    print({'status': 'PASS', 'study_sha256': record.sha(path), 'summary': result['summary']})
