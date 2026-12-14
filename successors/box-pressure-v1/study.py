"""Complete continuous-box pressure matrix and finite source consistency controls."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import kernel
import record


def execute(protocol, pin):
    began = time.monotonic()
    old, point = record.parents()
    geometries = {g['geometry_id']: g for g in old['cohort']['geometries']}
    profiles = {p['profile_id']: p for p in old['cohort']['profiles']}
    points = {p['point_id']: p for p in old['points']}
    point_cases = {p['state_id']: p for p in point['cases']}
    assert len(point_cases) == 850
    byprofile = {pid: [w for w in old['witnesses'] if w['profile_id'] == pid] for pid in profiles}
    density = {pid: kernel.density(p['shape']) for pid, p in profiles.items()}
    cards = []
    memberships = 0
    for source in old['boxes']:
        pid = source['profile_id']
        profile = profiles[pid]
        radii = list(map(Q, source['radii']))
        state = kernel.bound(geometries[profile['geometry_id']], profile['shape'], radii, density[pid]['extended_derivative_TV'])
        assert state['density_L1_difference_upper'] == Q(source['rate_L1_upper'])
        assert state['energy_ratio_upper'] == Q(source['energy_ratio_upper'])
        assert state['component_delay_errors'] == list(map(Q, source['component_delay_errors']))
        assert state['ordinary_translation_bounds'] == list(map(Q, source['shift_L1_bounds']))
        eligible = [w for w in byprofile[pid] if all(abs(Q(points[w['point_id']][key])) <= radius for key, radius in zip(['delta_T', 'delta_theta', 'delta_r'], radii))]
        assert eligible
        for witness in eligible:
            p = point_cases[witness['state_id']]
            assert p['actual_geometry'] == witness['actual_geometry'] and p['profile_id'] == pid
            assert 2*Q(p['energy']) == Q(witness['residual_energy_fraction']) <= state['energy_ratio_upper']
            assert 2*Q(p['gradient_energy']) <= state['gradient_energy_ratio_upper']
            assert Q(p['closure_pressure_max'])**4 <= state['pressure_fourth_upper']
            memberships += 1
        lower = max(eligible, key=lambda w: Q(point_cases[w['state_id']]['closure_pressure_max']))
        lower_pressure = Q(point_cases[lower['state_id']]['closure_pressure_max'])
        max_gradient = max(eligible, key=lambda w: Q(point_cases[w['state_id']]['gradient_energy']))
        cards.append({'box_id': source['box_id'], 'profile_id': pid, 'radii': radii, **state,
                      'eligible_registered_points': len(eligible), 'registered_closure_lower': lower_pressure,
                      'registered_closure_lower_state_id': lower['state_id'],
                      'registered_gradient_ratio_max': 2*Q(point_cases[max_gradient['state_id']]['gradient_energy']),
                      'registered_gradient_max_state_id': max_gradient['state_id'],
                      'cap_decisions': [kernel.decision(state['pressure_fourth_upper'], lower_pressure, Q(cap)) for cap in protocol['pressure_caps']]})
        assert time.monotonic()-began < protocol['resources']['phase_wall_seconds']
    lookup = {(c['profile_id'], tuple(c['radii'])): c for c in cards}
    pairs = []
    for g in geometries:
        matched = {profiles[pid]['shape']['kind']: pid for pid in profiles if profiles[pid]['geometry_id'] == g}
        b, t = matched['BOX'], matched['TRIANGLE']
        assert profiles[b]['shape']['pulses'] == profiles[t]['shape']['pulses']
        assert density[t]['extended_derivative_TV'] <= density[b]['extended_derivative_TV']
        for source in [c for c in cards if c['profile_id'] == b]:
            target = lookup[(t, tuple(source['radii']))]
            assert target['pressure_fourth_upper'] <= source['pressure_fourth_upper']
            pairs.append({'BOX_box_id': source['box_id'], 'TRIANGLE_box_id': target['box_id'],
                          'pressure_upper_nonstrict_order': True,
                          'pressure_upper_strict_reduction': target['pressure_fourth_upper'] < source['pressure_fourth_upper'],
                          'same_duration': False, 'strict_actual_peak_reduction_claimed': False})
    counts = {'profiles': len(profiles), 'nominal_density_segments': sum(len(d['segments']) for d in density.values()),
              'source_point_fields': 850, 'source_point_pairs': 425, 'source_old_roles': 85,
              'continuous_pressure_boxes': len(cards), 'pressure_cap_roles': sum(len(c['cap_decisions']) for c in cards),
              'pressure_cap_statuses': dict(Counter(s for c in cards for s in c['cap_decisions'])),
              'point_box_memberships_checked': memberships,
              'strict_upper_improvements_over_coarse_variation': sum(c['strict_improvement_over_coarse_variation'] for c in cards),
              'continuous_smoothing_pairs': len(pairs), 'strict_smoothing_upper_reductions': sum(p['pressure_upper_strict_reduction'] for p in pairs),
              'old_energy_boxes_retained': 4250, 'old_energy_decisions_retained': 17000}
    assert (len(cards), len(pairs), counts['pressure_cap_roles']) == (4250, 2125, 17000)
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin,
            'source_binding_sha256': record.sha(record.HERE/'source-binding.json'), 'counts': counts,
            'densities': density, 'cases': cards, 'pairs': pairs, 'pressure_caps': protocol['pressure_caps'],
            'units': protocol['units'], 'limits': protocol['limits'], 'physical_validation': False,
            'new_measurements': 0, 'future_wave_histories_recomputed': False,
            'old_energy_decisions_reclassified': False, 'pressure_during_command_bounded': False,
            'sharp_positive_trajectory_peak': False, 'native_admission': False, 'operating_authority': 'none'}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    protocol = record.checked(args.freeze_sha256)
    result = execute(protocol, args.freeze_sha256)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    else:
        assert args.study_sha256 and record.sha(path) == args.study_sha256
        assert path.read_bytes() == record.encoded(result)
    print(record.encoded({'status': 'PASS', 'counts': result['counts'], 'study_sha256': record.sha(path)}).decode(), end='')


if __name__ == '__main__':
    main()
