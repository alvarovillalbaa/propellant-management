"""Complete matched-state friction families and all future pressure caps."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import kernel
import record
import source


def run(pin, p):
    recurrence, old_points = source.accepted()
    parent_protocol = record.load(record.OWNER/'successors/recurrent-pressure-v1/protocol.json')
    if p['pressure_caps'] != parent_protocol['pressure_caps']:
        raise ValueError('old cap identity')
    old_caps = {(c['state_id'], c['cap']): (i, c) for i, c in enumerate(recurrence['point_caps'])}
    if len(old_caps) != 3400:
        raise ValueError('unique complete parent caps')
    states, rates, caps = [], [], []
    contrasts = 0
    for row in recurrence['points']:
        old = old_points[row['state_id']]
        state = kernel.field_state(old, source.field(row))
        if state['pressure_weight_H'] != Q(row['pressure_weight_H']) or state['primitive_Poincare_D'] != Q(row['primitive_Poincare_D']):
            raise ValueError('geometry parity')
        states.append({k: row[k] for k in ['state_id', 'profile_id', 'point_id', 'actual_geometry', 'field_binding']}|
            {**state, 'parent_pressure_fourth_upper': old['pressure_fourth_upper'], 'parent_recurrent_squared_lower': row['all_future_pressure_squared_lower']})
        for card in p['friction_cards']:
            proof = kernel.envelope(state, card['kappa_interval'])
            rid = len(rates)
            rates.append({'rate_row_id': rid, 'state_id': row['state_id'], 'friction_card': card['id'], 'kappa_interval': card['kappa_interval'], **proof})
            for c in p['pressure_caps']:
                idx, parent = old_caps[row['state_id'], c]
                result = kernel.tail(state, proof, c, old['pressure_fourth_upper'])
                caps.append({'rate_row_id': rid, 'cap': c, 'parent_cap_index': idx,
                    **{k: result[k] for k in ['status', 'sufficient_dyadic_step', 'sufficient_elapsed_time']}})
                contrasts += Q(c) > 0 and parent['status'] == 'FORCED_IN_EVERY_CERTIFIED_WINDOW' and result['status'] == 'UNIFORM_EVENTUAL_CAP_CERTIFIED'
    counts = {'source_fields': len(states), 'positive_energy_states': sum(r['energy'] > 0 for r in states),
        'zero_states': sum(r['energy'] == 0 for r in states), 'source_field_cells': sum(r['field_cells'] for r in states),
        'state_rate_roles': len(rates), 'pressure_cap_roles': len(caps), 'parent_lossless_cap_roles': len(old_caps),
        'cap_statuses': dict(Counter(r['status'] for r in caps)),
        'positive_lossless_recurrence_now_settles': contrasts}
    if (len(states), len(rates), len(caps)) != (850, 3400, 13600):
        raise ValueError('complete registered cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': source.PINS,
        'states': states, 'rates': rates, 'caps': caps, 'counts': counts, 'unit_roles': p['unit_roles'], 'limits': p['limits'],
        'new_measurements': 0, 'new_empirical_source_bodies': 0, 'source_fields_copied': False,
        'damped_closure_process_computed': False, 'future_wave_time_grid_computed': False,
        'sharp_decay_or_minimum_settling_time_identified': False, 'physical_friction_identified': False,
        'old_lossless_results_or_boxes_reclassified': False, 'native_or_consumer_admission': False,
        'physical_validation': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    if a.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
    result = run(a.freeze_sha256, p)
    path = record.HERE/'results/study.json'
    if a.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != a.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact study replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
