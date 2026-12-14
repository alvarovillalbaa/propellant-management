"""Separate direct-density,translation-integral and monotone-branch audit."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import record


def equal(actual, expected):
    if record.encoded(actual) != record.encoded(expected):
        raise ValueError('complete rational record mismatch')


def base(kind, x, L, derivative=False):
    if kind == 'BOX':
        assert not derivative
        return Q(1)/L if 0 < x < L else Q(0)
    if derivative:
        return Q(1)/L**2 if 0 < x < L else -Q(1)/L**2 if L < x < 2*L else Q(0)
    return x/L**2 if 0 <= x <= L else (2*L-x)/L**2 if L < x <= 2*L else Q(0)


def density(shape):
    L = Q(shape['L'])
    kind = shape['kind']
    assert L > 0 and kind in ['BOX', 'TRIANGLE']
    pulses = [(Q(d), Q(w)) for d, w in shape['pulses']]
    knots = sorted({d+k*L for d, _ in pulses for k in range(2 if kind == 'BOX' else 3)})
    assert knots[0] == 0 and knots[-1] == Q(shape['duration'])
    value = lambda t: sum((w*base(kind, t-d, L) for d, w in pulses), Q(0))
    segments = []
    variation = mass = Q(0)
    constants = [Q(0)]
    for left, right in zip(knots, knots[1:]):
        if kind == 'BOX':
            a = value((left+right)/2)
            b = a
            constants.append(a)
        else:
            a, b = value(left), value(right)
            variation += abs(b-a)
        assert min(a, b) >= 0
        mass += (a+b)*(right-left)/2
        segments.append({'left': left, 'right': right, 'value_left': a, 'slope': (b-a)/(right-left)})
    if kind == 'BOX':
        constants.append(Q(0))
        variation = sum((abs(b-a) for a, b in zip(constants, constants[1:])), Q(0))
    assert mass == 1 and sum(w for _, w in pulses) == 1
    return {'kind': kind, 'L': L, 'duration': Q(shape['duration']), 'mass': mass,
            'nonnegative': True, 'extended_derivative_TV': variation, 'segments': segments}


@lru_cache(maxsize=8192)
def translation(kind, derivative, distance, L):
    assert distance >= 0 and L > 0
    if derivative and kind == 'BOX':
        measure = {}
        for at, amount in [(Q(0), Q(1)/L), (L, -Q(1)/L), (distance, -Q(1)/L), (L+distance, Q(1)/L)]:
            measure[at] = measure.get(at, Q(0))+amount
        return sum(map(abs, measure.values()), Q(0))
    support = [Q(0), L] if kind == 'BOX' else [Q(0), L, 2*L]
    knots = sorted(set(support+[x+distance for x in support]))
    value = lambda t: base(kind, t, L, derivative)-base(kind, t-distance, L, derivative)
    area = Q(0)
    for left, right in zip(knots, knots[1:]):
        width = right-left
        if kind == 'BOX' or derivative:
            area += abs(value((left+right)/2))*width
        else:
            a, b = value(left), value(right)
            if a*b >= 0:
                area += width*(abs(a)+abs(b))/2
            else:
                area += width*(a*a+b*b)/(2*(abs(a)+abs(b)))
    return area


def bound(geometry, shape, radii, variation):
    theta = Q(geometry['t1'])
    assert theta+Q(geometry['t2']) == 1
    ratio = Q(geometry['Z1'])/Q(geometry['Z2'])
    eT, eth, er = map(Q, radii)
    assert 0 <= eT < 1 and 0 <= er < 1 and eth >= 0 and 0 < theta-eth <= theta+eth < 1
    times, splits, ratios = [1-eT, 1+eT], [theta-eth, theta+eth], [ratio*(1-er), ratio*(1+er)]
    deviations = [max(abs(T*t-theta) for T, t in product(times, splits)),
                  max(abs(T*(1-t)-(1-theta)) for T, t in product(times, splits)), eT]
    weights = [(1+ratio)/4, (1-ratio)/4, (1-ratio)/4, (1+ratio)/4]
    changed = [[(1+r)/4, (1-r)/4, (1-r)/4, (1+r)/4] for r in ratios]
    coefficient_change = max(sum((abs(a-b) for a, b in zip(weights, values)), Q(0)) for values in changed)
    norms0 = [translation(shape['kind'], False, 2*d, Q(shape['L'])) for d in deviations]
    norms1 = [translation(shape['kind'], True, 2*d, Q(shape['L'])) for d in deviations]
    d0 = coefficient_change+sum((abs(w)*n for w, n in zip(weights[1:], norms0)), Q(0))
    d1 = coefficient_change*2/Q(shape['L'])+sum((abs(w)*n for w, n in zip(weights[1:], norms1)), Q(0))
    candidates = []
    if ratios[0] <= 1:
        candidates.append(Q(1)/(times[0]*(ratios[0]*splits[1]+1-splits[1])))
    if ratios[1] >= 1:
        candidates.append(ratios[1]/(times[0]*(ratios[1]*splits[0]+1-splits[0])))
    zmax = max(candidates)
    attaining = []
    for T, t, r in product(times, splits, ratios):
        actual = max(r, Q(1))/(T*(r*t+1-t))
        assert actual <= zmax
        if actual == zmax:
            attaining.append((T, t, r))
    assert attaining
    energy, gradient = min(Q(1), d0*d0), min(variation*variation, d1*d1)
    first, second = gradient*gradient, 4*zmax*zmax*energy*gradient
    coarse = min(variation**4, 4*zmax*zmax*energy*variation**2)
    return {'component_delay_errors': [2*x for x in deviations], 'ordinary_translation_bounds': norms0,
            'derivative_translation_bounds': norms1, 'density_L1_difference_upper': d0,
            'derivative_measure_difference_upper': d1, 'energy_ratio_upper': energy,
            'gradient_energy_ratio_upper': gradient, 'Zmax_box_upper': zmax,
            'Zmax_attaining_corner_T_theta_r': min(attaining),
            'gradient_pressure_fourth_upper': first, 'interpolation_pressure_fourth_upper': second,
            'pressure_fourth_upper': min(first, second), 'coarse_variation_pressure_fourth_upper': coarse,
            'strict_improvement_over_coarse_variation': min(first, second) < coarse}


def reconstruct(protocol, pin):
    old, previous = record.parents()
    geometries = {g['geometry_id']: g for g in old['cohort']['geometries']}
    profiles = {p['profile_id']: p for p in old['cohort']['profiles']}
    points = {p['point_id']: p for p in old['points']}
    pressure = {p['state_id']: p for p in previous['cases']}
    assert len(pressure) == 850
    byprofile = {pid: [] for pid in profiles}
    for witness in old['witnesses']:
        pid = witness['profile_id']
        point = points[witness['point_id']]
        g = geometries[profiles[pid]['geometry_id']]
        T, t, r = 1+Q(point['delta_T']), Q(g['t1'])+Q(point['delta_theta']), Q(g['Z1'])/Q(g['Z2'])*(1+Q(point['delta_r']))
        z2 = Q(1)/(T*(r*t+1-t))
        equal(witness['actual_geometry'], {'total_transit': T, 'split': t, 'ratio': r, 't1': T*t, 't2': T*(1-t), 'Z1': r*z2, 'Z2': z2})
        assert pressure[witness['state_id']]['actual_geometry'] == witness['actual_geometry']
        byprofile[pid].append(witness)
    densities = {pid: density(p['shape']) for pid, p in profiles.items()}
    cases = []
    memberships = 0
    for source in old['boxes']:
        pid = source['profile_id']
        radii = list(map(Q, source['radii']))
        state = bound(geometries[profiles[pid]['geometry_id']], profiles[pid]['shape'], radii, densities[pid]['extended_derivative_TV'])
        equal(state['density_L1_difference_upper'], Q(source['rate_L1_upper']))
        equal(state['energy_ratio_upper'], Q(source['energy_ratio_upper']))
        equal(state['component_delay_errors'], list(map(Q, source['component_delay_errors'])))
        equal(state['ordinary_translation_bounds'], list(map(Q, source['shift_L1_bounds'])))
        eligible = []
        for witness in byprofile[pid]:
            coordinates = [abs(Q(points[witness['point_id']][k])) for k in ['delta_T', 'delta_theta', 'delta_r']]
            if any(v > radius for v, radius in zip(coordinates, radii)):
                continue
            eligible.append(witness)
            p = pressure[witness['state_id']]
            assert p['profile_id'] == pid
            assert 2*Q(p['energy']) == Q(witness['residual_energy_fraction']) <= state['energy_ratio_upper']
            assert 2*Q(p['gradient_energy']) <= state['gradient_energy_ratio_upper']
            assert Q(p['closure_pressure_max'])**4 <= state['pressure_fourth_upper']
            memberships += 1
        assert eligible
        lower = max(eligible, key=lambda w: Q(pressure[w['state_id']]['closure_pressure_max']))
        max_gradient = max(eligible, key=lambda w: Q(pressure[w['state_id']]['gradient_energy']))
        lp = Q(pressure[lower['state_id']]['closure_pressure_max'])
        decisions = []
        for cap in map(Q, protocol['pressure_caps']):
            if state['pressure_fourth_upper'] <= cap**4:
                decisions.append('CERTIFIED_CONTINUOUS_BOX_ALL_TIME')
            elif lp > cap:
                decisions.append('REFUTED_AT_REGISTERED_CLOSURE')
            else:
                decisions.append('UNRESOLVED')
        cases.append({'box_id': source['box_id'], 'profile_id': pid, 'radii': radii, **state,
                      'eligible_registered_points': len(eligible), 'registered_closure_lower': lp,
                      'registered_closure_lower_state_id': lower['state_id'],
                      'registered_gradient_ratio_max': 2*Q(pressure[max_gradient['state_id']]['gradient_energy']),
                      'registered_gradient_max_state_id': max_gradient['state_id'], 'cap_decisions': decisions})
    lookup = {(c['profile_id'], tuple(c['radii'])): c for c in cases}
    pairs = []
    for g in geometries:
        kinds = {p['shape']['kind']: p['profile_id'] for p in profiles.values() if p['geometry_id'] == g}
        b, t = kinds['BOX'], kinds['TRIANGLE']
        assert profiles[b]['shape']['pulses'] == profiles[t]['shape']['pulses']
        assert densities[t]['extended_derivative_TV'] <= densities[b]['extended_derivative_TV']
        for source in [c for c in cases if c['profile_id'] == b]:
            target = lookup[(t, tuple(source['radii']))]
            assert target['pressure_fourth_upper'] <= source['pressure_fourth_upper']
            pairs.append({'BOX_box_id': source['box_id'], 'TRIANGLE_box_id': target['box_id'],
                          'pressure_upper_nonstrict_order': True,
                          'pressure_upper_strict_reduction': target['pressure_fourth_upper'] < source['pressure_fourth_upper'],
                          'same_duration': False, 'strict_actual_peak_reduction_claimed': False})
    counts = {'profiles': 34, 'nominal_density_segments': sum(len(d['segments']) for d in densities.values()),
              'source_point_fields': 850, 'source_point_pairs': 425, 'source_old_roles': 85,
              'continuous_pressure_boxes': len(cases), 'pressure_cap_roles': sum(len(c['cap_decisions']) for c in cases),
              'pressure_cap_statuses': dict(Counter(s for c in cases for s in c['cap_decisions'])),
              'point_box_memberships_checked': memberships,
              'strict_upper_improvements_over_coarse_variation': sum(c['strict_improvement_over_coarse_variation'] for c in cases),
              'continuous_smoothing_pairs': len(pairs), 'strict_smoothing_upper_reductions': sum(p['pressure_upper_strict_reduction'] for p in pairs),
              'old_energy_boxes_retained': 4250, 'old_energy_decisions_retained': 17000}
    assert (len(cases), len(pairs), counts['pressure_cap_roles']) == (4250, 2125, 17000)
    expected = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin,
                'source_binding_sha256': record.sha(record.HERE/'source-binding.json'), 'counts': counts,
                'densities': densities, 'cases': cases, 'pairs': pairs, 'pressure_caps': protocol['pressure_caps'],
                'units': protocol['units'], 'limits': protocol['limits'], 'physical_validation': False,
                'new_measurements': 0, 'future_wave_histories_recomputed': False,
                'old_energy_decisions_reclassified': False, 'pressure_during_command_bounded': False,
                'sharp_positive_trajectory_peak': False, 'native_admission': False, 'operating_authority': 'none'}
    proof = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin, 'counts': counts,
             'primary_kernel_or_wave_solver_imported': False, 'density_segments_checked': counts['nominal_density_segments'],
             'derivative_translation_integrals_or_atomic_norms': 3*len(cases),
             'ordinary_translation_integrals': 3*len(cases), 'whole_box_impedance_extrema': len(cases),
             'old_actual_point_geometries_reconstructed': 850, 'point_energy_gradient_pressure_checks': 3*memberships,
             'pressure_cap_decisions_checked': 17000, 'physical_validation': False}
    return expected, proof


def verify(obj, protocol, pin):
    expected, proof = reconstruct(protocol, pin)
    equal(obj, expected)
    return {**proof, 'study_sha256': record.sha(record.HERE/'results/study.json')}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    protocol = record.checked(args.freeze_sha256)
    assert record.sha(record.HERE/'results/study.json') == args.study_sha256
    result = verify(record.load(record.HERE/'results/study.json'), protocol, args.freeze_sha256)
    target = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(target, result)
    else:
        assert args.audit_sha256 and record.sha(target) == args.audit_sha256
        assert target.read_bytes() == record.encoded(result)
    print(record.encoded(result).decode(), end='')


if __name__ == '__main__':
    main()
