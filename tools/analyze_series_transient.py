"""Complete echo/cell tables and outward finite-horizon peak summaries."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/series-transient-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
import record
FREEZE = 'ea1803b74972e1627b757fc98260ba97f1c102b22499254b721da8ede74ecf30'
STUDY = 'b3b566767f3fb0452ab8a6008875ca7d41a420843a653b7a0deabe2526fec9ab'
AUDIT = '8cd9b9bc02e65d0d0eb671672c7bb6496cd648243e3707a3b9e53777f4ad9ca2'


def display(value):
    value = F(value); scale = 10**6
    def shown(n):
        return ('-' if n < 0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(6)
    return [shown((value*scale).__floor__()), shown((value*scale).__ceil__())]


def analyze():
    protocol = record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    report = record.load(STAGE / 'results/study.json'); audit = record.load(STAGE / 'results/audit.json')
    assert audit['status'] == 'PASS' and audit['study_sha256'] == STUDY and audit['summary'] == report['summary']
    cards, cells, impulses, comparisons, pairs, groups = [], [], [], [], [], []
    indexed = {c['id']: c for c in report['cases']}
    for c in report['uniform']+report['cases']:
        row = {k: c.get(k, '') for k in ['id', 'parent_card', 'orientation', 'source_parameter_method', 'comparison_class',
            'gamma', 't1', 't2', 'Z1', 'Z2', 'total_transit', 'inertance', 'reflection_from2', 'horizon', 'minimum', 'maximum', 'absolute_peak']}
        lo, hi = display(c['absolute_peak']); row.update(peak_lo_outward=lo, peak_hi_outward=hi)
        witness = c['maximum_witness'] if F(c['maximum']) >= abs(F(c['minimum'])) else c['minimum_witness']
        row.update(peak_time=witness['time'], peak_side=witness['side'], signed_peak_pressure=witness['value'],
                   affine_cells=len(c['cells']), impulses=len(c['pressure_impulses']))
        cards.append(row)
        for i, cell in enumerate(c['cells']):
            cells.append({'case_id': c['id'], 'index': i, **cell})
        for i, (t, v) in enumerate(c['pressure_impulses']):
            impulses.append({'case_id': c['id'], 'index': i, 'delay': t, 'pressure_amplitude': v})
    for c in report['comparisons']:
        lo, hi = display(c['series_over_uniform_peak'])
        comparisons.append({**c, 'ratio_lo_outward': lo, 'ratio_hi_outward': hi})
    for c in report['order_pairs']:
        lo, hi = display(c['source_minus_reversed_peak'])
        pairs.append({**c, 'source_peak': indexed[c['source_order_id']]['absolute_peak'],
                      'reversed_peak': indexed[c['reversed_order_id']]['absolute_peak'], 'difference_lo_outward': lo, 'difference_hi_outward': hi})
    for orientation in protocol['orientations']:
        for gamma in protocol['closing_time_over_total_transit']:
            subset = [c for c in comparisons if indexed[c['case_id']]['orientation'] == orientation and indexed[c['case_id']]['gamma'] == gamma]
            values = [F(c['series_over_uniform_peak']) for c in subset]
            low, high = min(values), max(values)
            groups.append({'orientation': orientation, 'gamma': gamma, 'cases': len(subset), 'ratio_min_exact': str(low), 'ratio_max_exact': str(high),
                'ratio_lo_outward': display(low)[0], 'ratio_hi_outward': display(high)[1],
                'above_uniform': sum(v > 1 for v in values), 'below_uniform': sum(v < 1 for v in values), 'equal_uniform': sum(v == 1 for v in values)})
    tables = {'series-transient-cases.csv': cards, 'series-transient-cells.csv': cells, 'series-transient-impulses.csv': impulses,
        'series-transient-comparisons.csv': comparisons, 'series-transient-order-pairs.csv': pairs, 'series-transient-groups.csv': groups}
    raw = {}
    for name, rows in tables.items():
        stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); raw[name] = stream.getvalue().encode()
    # This is a cross-check against the unchanged ideal uniform-line first report.
    parent = record.load(OWNER / 'successors/acoustic-line-v1/results/study.json')
    old = {c['gamma']['$q']: c for c in parent['rows']}
    legacy = [{'gamma': c['gamma'], 'new_peak': c['absolute_peak'], 'parent_peak': old[c['gamma']]['peak_abs_valve_pressure']['$q'],
               'equal': c['absolute_peak'] == old[c['gamma']]['peak_abs_valve_pressure']['$q']} for c in report['uniform']]
    assert all(c['equal'] for c in legacy)
    result = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'summary': report['summary'], 'groups': groups, 'legacy_uniform_peak_checks': legacy,
        'all_source_order_peaks_above_reversed': all(F(c['source_minus_reversed_peak']) > 0 for c in pairs),
        'CSV_rows': {k: len(v) for k, v in tables.items()}, 'CSV_sha256': {k: hashlib.sha256(v).hexdigest() for k, v in raw.items()},
        'limits': report['limits'], 'physical_validation': False, 'all_time_peak_certified': False}
    return result, tables, raw


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    result, tables, raw = analyze()
    for name, data in raw.items():
        if args.check:
            assert (OUT / name).read_bytes() == data
        else:
            with (OUT / name).open('xb') as stream:
                stream.write(data)
    target = OUT / 'series-transient-analysis.json'
    if args.check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print({'status': 'PASS', 'CSV_rows': result['CSV_rows'], 'groups': result['groups']})
