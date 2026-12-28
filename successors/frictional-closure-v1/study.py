"""Same closure commands with common friction active during and after closing."""
import argparse
from fractions import Fraction as Q
import json
import kernel
import record
import source

FLAGS = {'friction_active_since_command_start': True, 'same_postclosure_field_stipulated': False,
    'frictional_closure_state_bounded': True, 'frictional_waveform_computed': False,
    'precommand_pressure_zero_flow_one_assumed': True, 'physical_friction_identified': False,
    'physical_validation': False, 'sharp_or_minimum_settling_time_identified': False,
    'old_lossless_results_or_boxes_reclassified': False, 'native_or_consumer_admission': False,
    'source_fields_copied': False, 'new_measurements': 0, 'operating_authority': 'none'}


def run(pin, p):
    damped, wave, profiles, states = source.inputs(p)
    endpoints = sorted({Q(k) for c in p['friction_cards'] for k in c['kappa_interval']})
    commands = []
    for profile in profiles:
        c = kernel.command(profile['shape'])
        c['forcing_variation_by_rate'] = {str(k): kernel.variation(c, k) for k in endpoints}
        commands.append({'profile_id': profile['profile_id'], 'source_profile_sha256': record.digest(profile), **c})
    by = {c['profile_id']: c for c in commands}
    rates, caps = [], []
    for i, state in enumerate(damped['states']):
        command = by[state['profile_id']]
        for j, card in enumerate(p['friction_cards']):
            rid = len(rates)
            if damped['rates'][rid]['state_id'] != state['state_id'] or damped['rates'][rid]['friction_card'] != card['id']:
                raise ValueError('complete matched-state rate order')
            proof = kernel.envelope(state, command, card['kappa_interval'])
            rates.append({'rate_row_id': rid, 'state_id': state['state_id'], 'friction_card': card['id'],
                'kappa_interval': card['kappa_interval'], **proof})
            for m, cap in enumerate(p['pressure_caps']):
                old = damped['caps'][4*rid+m]
                if old['rate_row_id'] != rid or old['cap'] != cap:
                    raise ValueError('complete old cap order')
                lossless = card['id'] == 'lossless'
                result = {k: old[k] for k in ['status', 'sufficient_dyadic_step', 'sufficient_elapsed_time']} if lossless else kernel.tail(proof, cap)
                caps.append({'rate_row_id': rid, 'cap': cap, 'source_matched_cap_sha256': record.digest(old),
                    'source_matched_status': old['status'], 'lossless_parent_result_reused': lossless, **result})
    counts = record.counts(commands, states, rates, caps)
    if any(counts[n] != value for n, value in p['cohort'].items()):
        raise ValueError('whole registered closure cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'source_matched_states_sha256': record.digest(damped['states']), 'source_matched_caps_sha256': record.digest(damped['caps']),
        'source_profiles_sha256': record.digest(profiles), 'commands': commands, 'states': states, 'rates': rates, 'caps': caps,
        'counts': counts, 'units': p['units'], 'limits': p['limits'], **FLAGS}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256, p)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact frictional-closure replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
