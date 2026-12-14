"""Accepted command and closure references, reopened in place without copying."""
from fractions import Fraction as Q
import record


def inputs(p):
    damped, wave = record.parents()
    old = record.load(record.OWNER/'successors/damped-tail-v1/protocol.json')
    if p['friction_cards'] != old['friction_cards'] or p['pressure_caps'] != old['pressure_caps']:
        raise ValueError('unchanged rates and caps')
    profiles = wave['cohort']['profiles']
    by_profile = {r['profile_id']: r for r in profiles}
    points = {r['state_id']: r for r in wave['witnesses']}
    if len(by_profile) != 34 or len(points) != 850:
        raise ValueError('unique complete sources')
    states = []
    for state in damped['states']:
        point = points[state['state_id']]
        if any(state[n] != point[n] for n in ['profile_id', 'point_id', 'actual_geometry', 'field_binding']) or 2*Q(state['energy']) != Q(point['residual_energy_fraction']):
            raise ValueError('lossless reference join')
        body = record.field(state)
        if Q(body['time']) != Q(by_profile[state['profile_id']]['shape']['duration']) or Q(body['actual_inertance']) != 1 or Q(body['energy']) != Q(state['energy']):
            raise ValueError('closure time/inertance/source energy')
        states.append({'state_id': state['state_id'], 'profile_id': state['profile_id'],
            'source_matched_state_sha256': record.digest(state), 'source_lossless_witness_sha256': record.digest(point),
            'source_field_canonical_sha256': state['field_binding']['canonical_sha256']})
    return damped, wave, profiles, states
