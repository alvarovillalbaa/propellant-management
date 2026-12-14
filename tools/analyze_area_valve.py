"""Postcapture exact enclosures, matched boundary controls and outward displays."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/area-valve-line-v1'
sys.path.insert(0, str(STAGE)); import records
FREEZE = '0318f8ac659aee295c644c5a828da2d27f7f370f78734ef2f1fa33f006724be5'
STUDY = '4f03bde429eff1af77b137ec03385d0c08821167c09b3a1da0eecbb2cb02197a'
AUDIT = '8939955cd7b5c85dcad150147eac5070c176c4726c5b189f568e7505bb55c486'


def csv_bytes(rows):
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode()


def shown(value, places, upper=False):
    value = Q(value)*10**places; n = -((-value.numerator)//value.denominator) if upper else value.numerator//value.denominator
    sign = '-' if n < 0 else ''; n = abs(n)
    return sign+str(n//10**places)+'.'+str(n % 10**places).zfill(places)


def display_interval(pair, places):
    return '['+shown(pair[0], places)+', '+shown(pair[1], places, True)+']'


def analyze():
    records.checked(FREEZE); assert records.sha(STAGE/'results/study.json') == STUDY and records.sha(STAGE/'results/audit.json') == AUDIT
    study = records.load(STAGE/'results/study.json'); audit = records.load(STAGE/'results/audit.json')
    assert study['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == STUDY
    old = records.load(OWNER/'successors/acoustic-line-v1/results/study.json')
    controls = {row['gamma']['$q']: row for row in old['rows']}
    cases = []; mesh_rows = []; positive = []; display = []; fine_zero = combined_zero = nested_peak = nested_energy = 0
    peak_widths = []; energy_widths = []
    for row in study['rows']:
        identity = {k: row[k] for k in ('head_ratio_exact', 'closure_ratio_exact')}
        control = controls[row['closure_ratio_exact']]; fine = row['meshes'][-1]
        assert all(m['status'] == 'CERTIFIED' for m in row['meshes'])
        for m in row['meshes']:
            mesh_rows.append({**identity, 'N': m['N'], 'status': m['status'], 'complete_boundary_cells': m['completed_cells'],
                              'peak_lower_exact': m['all_time_peak_interval_exact'][0], 'peak_upper_exact': m['all_time_peak_interval_exact'][1],
                              'energy_lower_exact': m['closure_energy_interval_exact'][0], 'energy_upper_exact': m['closure_energy_interval_exact'][1],
                              'work_lower_exact': m['closure_work_interval_exact'][0], 'work_upper_exact': m['closure_work_interval_exact'][1],
                              'balance_lower_exact': m['energy_plus_work_interval_exact'][0], 'balance_upper_exact': m['energy_plus_work_interval_exact'][1],
                              'peak_node_witness_index': m['peak_node_witness']['index'], 'postclosure_energy_enclosures_equal': m['postclosure_energy_enclosures_equal']})
        for field, name in [('all_time_peak_interval_exact', 'peak'), ('closure_energy_interval_exact', 'energy')]:
            intervals = [list(map(Q, m[field])) for m in row['meshes']]
            nested = all(a[0] <= b[0] <= b[1] <= a[1] for a, b in zip(intervals, intervals[1:]))
            if name == 'peak':
                nested_peak += nested; peak_widths.append(intervals[-1][1]-intervals[-1][0])
            else:
                nested_energy += nested; energy_widths.append(intervals[-1][1]-intervals[-1][0])
        grid = list(map(Q, fine['closure_energy_interval_exact'])); combined = list(grid)
        cert = row['four_transit_positive_residual']
        if cert is not None:
            assert cert['status'] == 'STRICTLY_POSITIVE_MODEL_ENERGY' and Q(cert['residual_energy_lower_bound_exact']) > 0
            combined[0] = max(combined[0], Q(cert['residual_energy_lower_bound_exact']))
            positive.append({**identity, 'tail_duration_exact': cert['tail_duration_exact'], 'halvings': cert['halvings'],
                             'tail_characteristic_lower_exact': str(Q(cert['S'][0], 2**40)),
                             'tail_characteristic_upper_exact': str(Q(cert['S'][1], 2**40)),
                             'positive_energy_lower_bound_exact': cert['residual_energy_lower_bound_exact'],
                             'finest_grid_energy_lower_exact': str(grid[0]), 'finest_grid_energy_upper_exact': str(grid[1]),
                             'combined_energy_lower_exact': str(combined[0]), 'combined_energy_upper_exact': str(combined[1]),
                             'prescribed_linear_flow_energy_exact': control['residual_energy_fraction']['$q']})
            display.append({**identity, 'peak_interval_outward6': display_interval(fine['all_time_peak_interval_exact'], 6),
                            'grid_energy_interval_outward9': display_interval(grid, 9),
                            'local_positive_energy_lower_outward9': shown(cert['residual_energy_lower_bound_exact'], 9),
                            'combined_energy_interval_outward9': display_interval(combined, 9)})
        assert 0 <= combined[0] <= combined[1]
        fine_zero += grid[0] == 0; combined_zero += combined[0] == 0
        cases.append({**identity, 'status': fine['status'], 'peak_lower_exact': fine['all_time_peak_interval_exact'][0],
                      'peak_upper_exact': fine['all_time_peak_interval_exact'][1], 'grid_energy_lower_exact': str(grid[0]), 'grid_energy_upper_exact': str(grid[1]),
                      'combined_energy_lower_exact': str(combined[0]), 'combined_energy_upper_exact': str(combined[1]),
                      'local_positive_energy_lower_exact': '' if cert is None else cert['residual_energy_lower_bound_exact'],
                      'prescribed_linear_flow_peak_exact': control['peak_abs_valve_pressure']['$q'],
                      'prescribed_linear_flow_energy_exact': control['residual_energy_fraction']['$q'],
                      'same_effective_area_is_same_flow_law': False, 'physical_pressure_qualified': False})
    tables = {'area-valve-cases.csv': cases, 'area-valve-meshes.csv': mesh_rows, 'area-valve-positive-tails.csv': positive}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    result = {'version': records.VERSION, 'status': 'PASS', 'pins': {'freeze.json': FREEZE, 'results/study.json': STUDY, 'results/audit.json': AUDIT},
              'analyzer_sha256': records.sha(Path(__file__)), 'study_counts': study['counts'], 'independent_counts': audit['counts'],
              'prescribed_flow_control_sha256': records.sha(OWNER/'successors/acoustic-line-v1/results/study.json'),
              'four_transit_positive_energy_controls': len(positive), 'finest_grid_energy_lower_zero_cases': fine_zero,
              'combined_energy_lower_zero_cases': combined_zero, 'all_three_meshes_nested_peak_enclosures': nested_peak,
              'all_three_meshes_nested_energy_enclosures': nested_energy,
              'maximum_finest_peak_enclosure_width_exact': str(max(peak_widths)), 'maximum_finest_energy_enclosure_width_exact': str(max(energy_widths)),
              'display': display,
              'remaining_zero_lower_bound_cases': [{k: row[k] for k in ('head_ratio_exact', 'closure_ratio_exact')} for row in cases if Q(row['combined_energy_lower_exact']) == 0],
              'CSV': {name: {'rows': len(tables[name]), 'sha256': hashlib.sha256(raw).hexdigest()} for name, raw in payloads.items()},
              'new_measurements': 0, 'new_untouched_empirical_holdout': False, 'physical_validation': False,
              'coupled_old_tank_or_consumer_requalified': False, 'shared_written_equations_and_extrema_logic': True,
              'formal_proof_assistant': False, 'operating_authority': 'none'}
    return result, tables, payloads


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    result, tables, payloads = analyze()
    if args.check:
        assert (OUT/'area-valve-analysis.json').read_bytes() == records.encoded(result)
        for name, raw in payloads.items():
            assert (OUT/name).read_bytes() == raw, name
    else:
        records.write(OUT/'area-valve-analysis.json', result)
        for name, raw in payloads.items():
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print({'status': 'PASS', 'cases': len(tables['area-valve-cases.csv']), 'display': result['display'],
           'remaining_zero_lower_bound_cases': result['remaining_zero_lower_bound_cases']})
