"""Separate command/BV/norm and tail reconstruction with complete source joins."""
import argparse
from fractions import Fraction as Q
import json
import independent
import record


def evaluate(s, pin, study_sha, p):
    damped, wave = record.parents()
    old_protocol = record.load(record.OWNER/'successors/damped-tail-v1/protocol.json')
    if p['friction_cards'] != old_protocol['friction_cards'] or p['pressure_caps'] != old_protocol['pressure_caps']:
        raise ValueError('secondary unchanged rate/cap cards')
    endpoints = sorted({Q(k) for card in p['friction_cards'] for k in card['kappa_interval']})
    profiles = wave['cohort']['profiles']
    commands = []
    for profile in profiles:
        c = independent.command(profile['shape'])
        c['forcing_variation_by_rate'] = {str(k): independent.variation(c, k) for k in endpoints}
        commands.append({'profile_id': profile['profile_id'], 'source_profile_sha256': record.digest(profile), **c})
    by = {c['profile_id']: c for c in commands}
    points = {x['state_id']: x for x in wave['witnesses']}
    states, rates, caps = [], [], []
    for state in damped['states']:
        point = points[state['state_id']]
        if any(state[n] != point[n] for n in ['profile_id', 'point_id', 'actual_geometry', 'field_binding']) or 2*Q(state['energy']) != Q(point['residual_energy_fraction']):
            raise ValueError('secondary lossless source join')
        body = record.field(state)
        c = by[state['profile_id']]
        if Q(body['time']) != Q(c['duration']) or Q(body['actual_inertance']) != 1 or Q(body['energy']) != Q(state['energy']):
            raise ValueError('secondary complete field/command admission')
        states.append({'state_id': state['state_id'], 'profile_id': state['profile_id'], 'source_matched_state_sha256': record.digest(state),
            'source_lossless_witness_sha256': record.digest(point), 'source_field_canonical_sha256': state['field_binding']['canonical_sha256']})
        for card in p['friction_cards']:
            rid = len(rates)
            old = damped['rates'][rid]
            if old['state_id'] != state['state_id'] or old['friction_card'] != card['id']:
                raise ValueError('secondary complete rate join')
            proof = independent.envelope(state, c, card['kappa_interval'])
            rates.append({'rate_row_id': rid, 'state_id': state['state_id'], 'friction_card': card['id'], 'kappa_interval': card['kappa_interval'], **proof})
            for i, cap in enumerate(p['pressure_caps']):
                prior = damped['caps'][4*rid+i]
                if prior['rate_row_id'] != rid or prior['cap'] != cap:
                    raise ValueError('secondary complete cap join')
                lossless = card['id'] == 'lossless'
                result = {k: prior[k] for k in ['status', 'sufficient_dyadic_step', 'sufficient_elapsed_time']} if lossless else independent.tail(proof, cap)
                caps.append({'rate_row_id': rid, 'cap': cap, 'source_matched_cap_sha256': record.digest(prior),
                    'source_matched_status': prior['status'], 'lossless_parent_result_reused': lossless, **result})
    counts = record.counts(commands, states, rates, caps)
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'source_matched_states_sha256': record.digest(damped['states']), 'source_matched_caps_sha256': record.digest(damped['caps']),
        'source_profiles_sha256': record.digest(profiles), 'commands': commands, 'states': states, 'rates': rates, 'caps': caps,
        'counts': counts, 'units': p['units'], 'limits': p['limits'], 'friction_active_since_command_start': True,
        'same_postclosure_field_stipulated': False, 'frictional_closure_state_bounded': True, 'frictional_waveform_computed': False,
        'precommand_pressure_zero_flow_one_assumed': True, 'physical_friction_identified': False, 'physical_validation': False,
        'sharp_or_minimum_settling_time_identified': False, 'old_lossless_results_or_boxes_reclassified': False,
        'native_or_consumer_admission': False, 'source_fields_copied': False, 'new_measurements': 0, 'operating_authority': 'none'}
    if record.encoded(expected) != record.encoded(s):
        raise ValueError('secondary complete frictional closure report mismatch')
    if any(counts[n] != value for n, value in p['cohort'].items()):
        raise ValueError('secondary complete registered cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha, 'counts': counts,
        'commands_reconstructed': len(commands), 'forcing_variation_endpoint_jobs': len(commands)*len(endpoints),
        'original_field_bindings_reopened': len(states), 'closure_norm_bounds_rebuilt': len(rates), 'cap_joins_rebuilt': len(caps),
        'primary_kernel_source_or_study_imported': False, 'old_field_integrals_are_pinned_premises': True,
        'shared': 'Strict source I/O,original data,Fraction,metadata counting and written semigroup/PDE theory',
        'formal_proof_checker': False, 'physical_validation': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    if record.sha(record.HERE/'results/study.json') != args.study_sha256:
        raise ValueError('external study identity')
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'study_sha256': args.study_sha256, 'preserve_on_failure': True})
    result = evaluate(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256, p)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact secondary frictional closure replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
