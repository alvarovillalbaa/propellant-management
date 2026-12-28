"""Exact complete continuous-pressure case,profile,pair and denominator tables."""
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
STAGE = OWNER/'successors/box-pressure-v1.0.1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record

PINS = {'freeze.json': '87626d5934ae176298ff2fb266dcfa74099e791fa501b8180918bf19e8eb25bf',
        'results/study.json': 'dba9d0c52cfbe581c8b8d7ed78fe158dc936673611e790e7450eb8721040f770',
        'results/audit.json': '9c7e3912f59864bed13196da7e41c7c1d693aa605c6af214a89eb4265d4c6530'}


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def root_out6(fourth):
    fourth = Q(fourth)
    scale = 10**6
    lo = isqrt(isqrt(fourth.numerator*scale**4//fourth.denominator))
    hi = lo+(Q(lo, scale)**4 < fourth)
    return [str(n//scale)+'.'+str(n%scale).zfill(6) for n in [lo, hi]]


def analyze():
    record.checked(PINS['freeze.json'])
    assert all(record.sha(STAGE/n) == h for n, h in PINS.items())
    source = record.load(STAGE/'results/study.json')
    cases = []
    for c in source['cases']:
        row = {k: c[k] for k in ['box_id', 'profile_id']}
        row.update(dict(zip(['eT', 'eTheta', 'er'], c['radii'])))
        row.update({k: c[k] for k in ['density_L1_difference_upper', 'derivative_measure_difference_upper', 'energy_ratio_upper',
                                     'gradient_energy_ratio_upper', 'Zmax_box_upper', 'pressure_fourth_upper',
                                     'coarse_variation_pressure_fourth_upper', 'strict_improvement_over_coarse_variation',
                                     'eligible_registered_points', 'registered_closure_lower', 'registered_closure_lower_state_id',
                                     'registered_gradient_ratio_max', 'registered_gradient_max_state_id']})
        row.update({'cap_'+cap: value for cap, value in zip(source['pressure_caps'], c['cap_decisions'])})
        cases.append(row)
    profiles = []
    for pid, density in source['densities'].items():
        for segment in density['segments']:
            profiles.append({'profile_id': pid, 'kind': density['kind'], 'L': density['L'], 'duration': density['duration'],
                             'extended_derivative_TV': density['extended_derivative_TV'], **segment})
    summaries = []
    gained = 0
    for kind in ['BOX', 'TRIANGLE']:
        selected = [c for c in source['cases'] if c['profile_id'].endswith(':'+kind)]
        for i, cap in enumerate(source['pressure_caps']):
            statuses = Counter(c['cap_decisions'][i] for c in selected)
            new = sum(c['cap_decisions'][i] == 'CERTIFIED_CONTINUOUS_BOX_ALL_TIME' and Q(c['coarse_variation_pressure_fourth_upper']) > Q(cap)**4 for c in selected)
            gained += new
            summaries.append({'kind': kind, 'cap': cap, 'boxes': len(selected),
                              'certified': statuses['CERTIFIED_CONTINUOUS_BOX_ALL_TIME'],
                              'refuted_at_registered_closure': statuses['REFUTED_AT_REGISTERED_CLOSURE'],
                              'unresolved': statuses['UNRESOLVED'], 'new_certificates_over_coarse_variation': new})
    tables = {'box-pressure-cases.csv': cases, 'box-pressure-density-segments.csv': profiles,
              'box-pressure-pairs.csv': source['pairs'], 'box-pressure-summaries.csv': summaries}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    examples = [c for c in source['cases'] if c['profile_id'].endswith(':TRIANGLE') and c['cap_decisions'][2] == 'CERTIFIED_CONTINUOUS_BOX_ALL_TIME'
                and Q(c['coarse_variation_pressure_fourth_upper']) > Q(1, 100)**4]
    example = None
    if examples:
        c = examples[0]
        example = {'selection': 'first source-ordered TRIANGLEbox newly certified at1/100over the coarse variation bound;posthoc illustration',
                   'box_id': c['box_id'], 'profile_id': c['profile_id'], 'radii': c['radii'],
                   'new_pressure_upper_numeric_root_out6': root_out6(c['pressure_fourth_upper']),
                   'coarse_pressure_upper_numeric_root_out6': root_out6(c['coarse_variation_pressure_fourth_upper'])}
    result = {'status': 'PASS', 'version': record.VERSION, 'pins': PINS, 'counts': source['counts'], 'summaries': summaries,
              'new_cap_certificates_over_coarse_variation': gained, 'worked_example': example,
              'CSV': {n: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[n]),
                          'cells': sum(len(r) for r in tables[n])} for n, raw in payloads.items()},
              'physical_validation': False, 'dimensional_pressure': False, 'new_measurements': 0,
              'old_energy_decisions_reclassified': False, 'native_admission': False,
              'recovered_laptop_data_inspected_or_merged': False}
    return result, payloads


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result, payloads = analyze()
    payloads['box-pressure-analysis.json'] = record.encoded(result)
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({'status': 'PASS', 'CSV': result['CSV'], 'new_cap_certificates_over_coarse_variation': result['new_cap_certificates_over_coarse_variation'],
                          'example': result['worked_example']}).decode(), end='')


if __name__ == '__main__':
    main()
