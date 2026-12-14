"""Source-card normalization and parent-role ledger; old proofs remain accepted."""
from fractions import Fraction as F
import record


def cohort():
    parent = record.parents()
    geometries = []
    for c in parent['series-resonance-v1']['cases']:
        a, b, r = map(F, [c['tau1_s'], c['tau2_s'], c['impedance_ratio_Z1_over_Z2']])
        T = a + b
        z2 = T / (r * a + b)
        values = [a / T, b / T, r * z2, z2]
        for orientation in ['SOURCE_ORDER', 'REVERSED_AUTHORED']:
            t1, t2, z1, z2n = values if orientation == 'SOURCE_ORDER' else [values[1], values[0], values[3], values[2]]
            geometries.append({'geometry_id': c['case_id'] + ':' + orientation, 'parent_card': c['case_id'], 'orientation': orientation,
                'source_parameter_method': c['source_parameter_method'], 'comparison_class': c['comparison_class'],
                't1': str(t1), 't2': str(t2), 'Z1': str(z1), 'Z2': str(z2n)})
    geometries.append({'geometry_id': 'uniform', 'parent_card': 'uniform', 'orientation': 'AUTHORED_UNIFORM',
        'source_parameter_method': 'NONE', 'comparison_class': 'AUTHORED_UNIFORM_REFERENCE', 't1': '1/2', 't2': '1/2', 'Z1': '1', 'Z2': '1'})
    ledger = []
    by_id = {c['id']: c for c in parent['series-transient-v1']['cases'] + parent['series-transient-v1']['uniform']}
    for c in parent['series-energy-v1']['cases']:
        old = by_id[c['id']]
        assert all(c[k] == old[k] for k in ['t1', 't2', 'Z1', 'Z2', 'gamma'])
        gid = c['parent_card'] + ':' + c['orientation'] if 'parent_card' in c else 'uniform'
        g = next(g for g in geometries if g['geometry_id'] == gid)
        assert all(c[k] == g[k] for k in ['t1', 't2', 'Z1', 'Z2'])
        ledger.append({'parent_case_id': c['id'], 'geometry_id': gid, 'gamma': c['gamma'],
            'accepted_residual_energy': c['residual_model_energy'], 'accepted_finite_valve_peak': old['absolute_peak'],
            'field_binding': c['field_binding'], 'accepted_parent_proof_reused': True})
    assert len(geometries) == 17 and len(ledger) == 85
    return geometries, ledger
