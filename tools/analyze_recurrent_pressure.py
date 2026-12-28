"""Complete exact recurrence tables and posthoc descriptive summaries."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from math import isqrt
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/recurrent-pressure-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record

PINS = {'freeze.json': '171fce8f7b11456c7f79f3ca7fd04ce21a55b4ed54816270a9023f3a8f7a2836',
        'results/study.json': '910b6e06e9578ce6feef03f9fc3be9a5e4892a9a03b5870cb9eeacc8162b021b',
        'results/audit.json': '4c413ad68b0d29ee249c18aefb2bd78f39410892b8e09eeead1a76670c4d4330'}


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def sqrt_out6(squared):
    squared = Q(squared)
    scale = 10**6
    lo = isqrt(squared.numerator*scale**2//squared.denominator)
    hi = lo+(Q(lo, scale)**2 < squared)
    return [str(n//scale)+'.'+str(n%scale).zfill(6) for n in [lo, hi]]


def analyze():
    record.checked(PINS['freeze.json'])
    assert all(record.sha(STAGE/n) == h for n, h in PINS.items())
    report = record.load(STAGE/'results/study.json')
    points = []
    for p in report['points']:
        row = {k: p[k] for k in ['state_id', 'profile_id', 'point_id', 'energy', 'gradient_energy', 'closure_pressure_max',
            'pressure_weight_H', 'primitive_Poincare_D', 'all_future_pressure_squared_lower', 'strictly_improves_closure_squared_lower']}
        row.update(p['actual_geometry'])
        points.append(row)
    boxes = []
    for b in report['boxes']:
        row = {k: b[k] for k in ['box_id', 'profile_id', 'pressure_fourth_upper', 'registered_closure_lower',
            'registered_closure_lower_state_id', 'eligible_registered_points', 'recurrent_squared_lower', 'recurrent_witness_state_id']}
        row.update(dict(zip(['eT', 'eTheta', 'er'], b['radii'])))
        for i, cap in enumerate(record.load(STAGE/'protocol.json')['pressure_caps']):
            row['old_cap_'+cap] = b['old_cap_decisions'][i]
            row['cap_'+cap] = b['cap_decisions'][i]
        boxes.append(row)
    tables = {'recurrent-pressure-points.csv': points, 'recurrent-pressure-windows.csv': report['windows'],
        'recurrent-pressure-point-caps.csv': report['point_caps'], 'recurrent-pressure-boxes.csv': boxes,
        'recurrent-pressure-pairs.csv': report['pairs']}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    transitions = Counter((old, new) for b in report['boxes'] for old, new in zip(b['old_cap_decisions'], b['cap_decisions']))
    groups = []
    for kind in ['BOX', 'TRIANGLE']:
        selected = [b for b in report['boxes'] if b['profile_id'].endswith(':'+kind)]
        for i, cap in enumerate(record.load(STAGE/'protocol.json')['pressure_caps']):
            counts = Counter(b['cap_decisions'][i] for b in selected)
            groups.append({'kind': kind, 'cap': cap, 'boxes': len(selected), **dict(counts)})
    positive_caps = [c for c in report['point_caps'] if c['status'] == 'FORCED_IN_EVERY_CERTIFIED_WINDOW' and Q(c['cap']) > 0]
    examples = [(b, i) for b in report['boxes'] for i, status in enumerate(b['cap_decisions']) if status == 'REFUTED_BY_RECURRENT_ENERGY_BOUND']
    example = None
    if examples:
        box, i = examples[0]
        cap = record.load(STAGE/'protocol.json')['pressure_caps'][i]
        point = next(p for p in report['points'] if p['state_id'] == box['recurrent_witness_state_id'])
        window = next(c for c in report['point_caps'] if c['state_id'] == point['state_id'] and c['cap'] == cap)
        example = {'selection': 'first source-ordered new box-cap refutation;posthoc illustration', 'box': box, 'point': point,
            'cap_window': window, 'tail_pressure_lower_sqrt_out6': sqrt_out6(point['all_future_pressure_squared_lower']),
            'sufficient_window_duration_sqrt_out6': sqrt_out6(window['duration_squared'])}
    analysis = {'status': 'PASS', 'version': record.VERSION, 'pins': PINS, 'counts': report['counts'], 'groups': groups,
        'box_cap_transitions': [{'old': old, 'new': new, 'roles': count} for (old, new), count in sorted(transitions.items())],
        'positive_cap_sufficient_N_range': [min(c['window_multiplier'] for c in positive_caps), max(c['window_multiplier'] for c in positive_caps)],
        'worked_example': example, 'CSV': {n: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw),
            'rows': len(tables[n]), 'cells': sum(len(r) for r in tables[n])} for n, raw in payloads.items()},
        'posthoc_summaries_change_registered_cohort': False, 'dimensional_pressure_or_time': False,
        'physical_validation': False, 'new_measurements': 0, 'operating_authority': 'none'}
    return analysis, payloads


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result, files = analyze()
    files['recurrent-pressure-analysis.json'] = record.encoded(result)
    for name, raw in files.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({k: result[k] for k in ['status', 'counts', 'CSV', 'box_cap_transitions', 'positive_cap_sufficient_N_range']}).decode(), end='')
