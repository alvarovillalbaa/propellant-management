"""Complete closure-state bounds, source lineage and descriptive tail tables."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/frictional-closure-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record

FREEZE = '9d808738645852dbb5029342c499ef10f9b5efa8f9c378869c8d0f52c8128093'
STUDY = 'aa0d936c357e19fa95cac0b53fa1b1ab396a962f35aa3f676d42779be517d857'
AUDIT = '083ed3bcabc09e0c8af073919c5978d838a8bc56dfe6d77f79961fb56197ff2a'


def out6(x, upper):
    x = Q(x)*10**6
    n = x.numerator//x.denominator
    if upper and n < x:
        n += 1
    return str(n//10**6)+'.'+str(n%10**6).zfill(6)


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    s, a = [record.load(STAGE/n) for n in ['results/study.json', 'results/audit.json']]
    assert s['status'] == a['status'] == 'PASS' and a['study_sha256'] == STUDY and a['counts'] == s['counts']
    damped, wave = record.parents()
    states = s['states']
    commands = []
    for c in s['commands']:
        commands.append({k: c[k] for k in ['profile_id', 'source_profile_sha256', 'duration', 'flow_time_integral',
            'weighted_density_variation', 'density_mass']} | {'density_cells': len(c['cells'])} |
            {'forcing_variation_at_'+k: v for k, v in c['forcing_variation_by_rate'].items()})
    rates = []
    for r in s['rates']:
        flat = {k: r[k] for k in ['rate_row_id', 'state_id', 'friction_card', 'state_difference_norm_upper',
            'generator_difference_norm_upper', 'energy_decay_rate_lower', 'pressure_squared_exponential_prefactor',
            'actual_closure_proven_nonzero_for_all_rates', 'actual_closure_proven_zero_for_all_rates']}
        for key in ['kappa_interval', 'source_state_norm_interval', 'source_generator_norm_interval',
                'closure_energy_interval', 'closure_generator_energy_interval', 'forcing_variation_endpoints']:
            flat[key+'_lower' if key != 'forcing_variation_endpoints' else key+'_at_lower'] = r[key][0]
            flat[key+'_upper' if key != 'forcing_variation_endpoints' else key+'_at_upper'] = r[key][1]
        rates.append(flat)
    caps = [{**c, 'state_id': s['rates'][c['rate_row_id']]['state_id'],
        'friction_card': s['rates'][c['rate_row_id']]['friction_card']} for c in s['caps']]
    groups, horizons = [], []
    for card in p['friction_cards']:
        chosen = [r for r in caps if r['friction_card'] == card['id']]
        groups.append({'friction_card': card['id'], 'roles': len(chosen), 'statuses': dict(Counter(r['status'] for r in chosen))})
        if card['id'] == 'lossless':
            continue
        for cap in p['pressure_caps'][1:]:
            rows = [r for r in chosen if r['cap'] == cap]
            assert len(rows) == 850 and all(r['status'] == 'UNIFORM_EVENTUAL_CAP_CERTIFIED' for r in rows)
            times, ns = [Q(r['sufficient_elapsed_time']) for r in rows], [r['sufficient_dyadic_step'] for r in rows]
            horizons.append({'friction_card': card['id'], 'kappa_interval': card['kappa_interval'], 'cap': cap,
                'fields': len(rows), 'sufficient_dyadic_step_range': [min(ns), max(ns)],
                'sufficient_normalized_horizon_range': [str(min(times)), str(max(times))],
                'horizon_range_out6': [out6(min(times), False), out6(max(times), True)]})
    old_zero = {r['state_id'] for r in damped['states'] if Q(r['energy']) == 0}
    old_zero_caps = [r for r in caps if r['state_id'] in old_zero and r['friction_card'] != 'lossless']
    assert len(old_zero) == 50 and len(old_zero_caps) == 600
    example = next(r for r in caps if r['state_id'] in old_zero and r['friction_card'] != 'lossless' and Q(r['cap']) > 0)
    tables = {'frictional-closure-states.csv': states, 'frictional-closure-commands.csv': commands,
        'frictional-closure-rates.csv': rates, 'frictional-closure-caps.csv': caps}
    payloads = {n: csv_bytes(rows) for n, rows in tables.items()}
    lineage = {'status': 'PASS', 'parent_pins': record.PINS, 'source_binding_sha256': record.sha(STAGE/'source-binding.json'),
        'source_binding_files': len(record.load(STAGE/'source-binding.json')['owner_files']),
        'source_matched_states_sha256': s['source_matched_states_sha256'], 'source_matched_caps_sha256': s['source_matched_caps_sha256'],
        'source_profiles_sha256': s['source_profiles_sha256'], 'source_field_refs': states,
        'complete_original_fields_copied': False, 'field_energy_integrals_newly_recomputed': False,
        'physical_validation': False, 'native_or_consumer_admission': False}
    result = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': s['counts'], 'friction_groups': groups, 'horizon_ranges': horizons,
        'old_lossless_cancelled_fields': len(old_zero), 'positive_rate_caps_from_old_cancelled_fields': len(old_zero_caps),
        'old_cancelled_positive_rate_statuses': dict(Counter(r['status'] for r in old_zero_caps)),
        'worked_example': {'selection': 'first source-ordered old lossless cancellation with positive friction and cap;posthoc illustration',
            'cap_certificate': example, 'envelope': s['rates'][example['rate_row_id']]},
        'CSV': {n: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[n]),
            'cells': sum(len(r) for r in tables[n])} for n, raw in payloads.items()},
        'friction_active_since_command_start': True, 'actual_closure_bounded': True,
        'same_postclosure_field_stipulated': False, 'pointwise_waveform_computed': False,
        'physical_time_or_friction_identified': False, 'minimum_actual_settling_time_identified': False,
        'physical_validation': False, 'native_or_consumer_admission': False, 'limits': p['limits']}
    return result, payloads, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result, payloads, lineage = analyze()
    payloads.update({'frictional-closure-analysis.json': record.encoded(result), 'frictional-closure-lineage.json': record.encoded(lineage)})
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({k: result[k] for k in ['status', 'counts', 'horizon_ranges', 'CSV']}).decode(), end='')
