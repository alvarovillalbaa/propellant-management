"""Accepted nominal inputs and complete registered parameter roles."""
from fractions import Fraction as F
import importlib.util
import record


def module(label, path):
    spec = importlib.util.spec_from_file_location(label, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def cohort():
    p, bodies = record.parents()
    profiles = []
    for r in p['profiles']:
        assert F(r['shape']['L']) == 2 and r['command']['nonreopening'] and F(r['residual_energy']) == 0
        profiles.append({'profile_id': r['profile_id'], 'geometry_id': r['geometry_id'], 'shape': r['shape'],
            'accepted_nominal_peak': r['global_pressure_peak'], 'accepted_zero_residual': True,
            'parent_field_binding': r['field_binding'], 'accepted_nominal_proof_reused': True})
    return {'geometries': p['geometries'], 'profiles': profiles, 'old_ledger': p['parent_ledger']}


def points(p):
    result = [{'point_id': 'p00', 'axis': 'MATCHED', 'delta_T': F(0), 'delta_theta': F(0), 'delta_r': F(0)}]
    for axis, key in [('T', 'delta_T'), ('theta', 'delta_theta'), ('r', 'delta_r')]:
        for text in p['error_levels'][1:]:
            for sign in [-1, 1]:
                item = {'point_id': f'p{len(result):02d}', 'axis': axis, 'delta_T': F(0), 'delta_theta': F(0), 'delta_r': F(0)}
                item[key] = sign * F(text)
                result.append(item)
    return result


def actual(g, point):
    theta0, ratio0 = F(g['t1']), F(g['Z1']) / F(g['Z2'])
    T, theta, ratio = 1 + F(point['delta_T']), theta0 + F(point['delta_theta']), ratio0 * (1 + F(point['delta_r']))
    assert T > 0 and 0 < theta < 1 and ratio > 0
    a, b = T * theta, T * (1 - theta)
    z2 = 1 / (ratio * a + b)
    return {'total_transit': T, 'split': theta, 'ratio': ratio, 't1': a, 't2': b, 'Z1': ratio * z2, 'Z2': z2}
