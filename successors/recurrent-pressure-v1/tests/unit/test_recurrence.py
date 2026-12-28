"""T1 virial/strictness identities and T2 authored two-section field controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record


def fixture():
    geometry = {'t1': '1/2', 't2': '1/2', 'Z1': '1', 'Z2': '1', 'total_transit': '1', 'ratio': '1', 'split': '1/2'}
    row = {'state_id': 'authored', 'profile_id': 'authored', 'point_id': 'authored', 'actual_geometry': geometry,
        'energy': '1/6', 'residual_energy_fraction': '1/3', 'gradient_energy': '1/2', 'closure_pressure_max': '0',
        'closure_witness': {'closure_time': '4'}}
    sections = []
    for j, constant in enumerate(['1', '1/2'], 1):
        sections.append({'section': j, 'length': '1/2', 'Z': '1',
            'cells': [{'start': '0', 'end': '1/2', 'p': ['0', '0', '0'], 'Q': [constant, '-1', '0']}]})
    body = {'state_id': 'authored', 'profile_id': 'authored', 'point_id': 'authored', 'actual_geometry': geometry,
        'actual_inertance': '1', 'energy': '1/6', 'energy_fraction': '1/3', 'time': '4', 'sections': sections}
    return row, body


class Recurrence(unittest.TestCase):
    def test_uniform_geometry(self):
        row, _ = fixture()
        self.assertEqual(kernel.geometry(row['actual_geometry']), {'pressure_weight_H': Q(1), 'primitive_Poincare_D': Q(1, 2)})

    def test_nonuniform_D_uses_source_section_order(self):
        g = {'t1': '1/2', 't2': '1/2', 'Z1': '4/3', 'Z2': '2/3'}
        self.assertEqual(kernel.geometry(g)['primitive_Poincare_D'], Q(3, 4))

    def test_reversing_impedances_changes_D(self):
        a = kernel.geometry({'t1': '1/2', 't2': '1/2', 'Z1': '4/3', 'Z2': '2/3'})
        b = kernel.geometry({'t1': '1/2', 't2': '1/2', 'Z1': '2/3', 'Z2': '4/3'})
        self.assertEqual(b['primitive_Poincare_D'], Q(3, 8))
        self.assertEqual(a['pressure_weight_H'], b['pressure_weight_H'])

    def test_nonpositive_geometry_refused(self):
        with self.assertRaises(ValueError):
            kernel.geometry({'t1': 0, 't2': 1, 'Z1': 1, 'Z2': 1})

    def test_nonunit_inertance_refused(self):
        with self.assertRaises(ValueError):
            kernel.geometry({'t1': 1, 't2': 1, 'Z1': 1, 'Z2': 1})

    def test_half_energy_window_lower(self):
        self.assertEqual(kernel.window_lower(1, 2, 2), Q(1, 4))

    def test_one_multiplier_is_trivial(self):
        self.assertEqual(kernel.window_lower(1, 1, 1), 0)

    def test_shorter_than_D_root_has_no_negative_lower(self):
        self.assertEqual(kernel.window_lower(1, 1, Q(1, 2)), 0)

    def test_longer_windows_increase_bound(self):
        values = [kernel.window_lower(1, 2, n) for n in [1, 2, 4, 16]]
        self.assertTrue(all(a < b for a, b in zip(values, values[1:])))

    def test_virial_endpoint_worst_case_matches_bound(self):
        E, sqrtD, T = Q(3), Q(3), Q(12)
        V0, V1 = E*sqrtD, -E*sqrtD
        meanP = E+(V1-V0)/(2*T)
        self.assertEqual(meanP, E*(1-sqrtD/T))

    def test_zero_energy_remains_zero(self):
        self.assertEqual(kernel.cap_window(0, 1, 0)['status'], 'IDENTICALLY_ZERO')

    def test_positive_energy_forces_zero_cap_in_every_window(self):
        r = kernel.cap_window(Q(1, 6), 1, 0)
        self.assertEqual(r['window_multiplier'], 2)
        self.assertEqual(r['window_pressure_squared_lower'], Q(1, 12))

    def test_asymptotic_equality_does_not_refute(self):
        self.assertEqual(kernel.cap_window(Q(1, 4), 1, Q(1, 2))['status'], 'NOT_DECIDED_BY_ENERGY')

    def test_above_asymptotic_lower_does_not_refute(self):
        self.assertEqual(kernel.cap_window(Q(1, 4), 1, 1)['status'], 'NOT_DECIDED_BY_ENERGY')

    def test_integer_strict_boundary_requires_next_multiplier(self):
        r = kernel.cap_window(Q(1, 2), 1, Q(1, 2))
        self.assertEqual(r['window_multiplier'], 3)
        self.assertEqual(kernel.window_lower(Q(1, 2), 1, 2), Q(1, 4))

    def test_independent_integer_search(self):
        for E, H, c in [(1, 1, 0), (Q(1, 2), 1, Q(1, 2)), (1, 2, Q(7, 10)), (0, 1, 0), (1, 1, 1)]:
            self.assertEqual(kernel.cap_window(E, H, c), audit.cap_window(E, H, c))

    def test_independent_window_algebra(self):
        for n in [Q(1, 2), 1, 2, 4, 16]:
            self.assertEqual(kernel.window_lower(Q(2, 3), Q(7, 4), n), audit.lower(Q(2, 3), Q(7, 4), n))

    def test_full_flow_only_field_has_positive_energy(self):
        row, body = fixture()
        r = audit.field_integrals(row, body)
        self.assertEqual(r['energy'], Q(1, 6))
        self.assertEqual(r['pressure_energy_at_closure'], 0)
        self.assertEqual(r['flow_energy_at_closure'], Q(1, 6))
        self.assertEqual(r['primitive_Poincare_D'], Q(1, 2))

    def test_flow_only_closure_can_gain_recurrent_refutation(self):
        self.assertEqual(kernel.box_decision(1, 0, Q(1, 6), Q(1, 10)), 'REFUTED_BY_RECURRENT_ENERGY_BOUND')

    def test_old_upper_certificate_retained(self):
        self.assertEqual(kernel.box_decision(Q(1, 16), Q(1, 4), Q(1, 16), Q(1, 2)), 'CERTIFIED_CONTINUOUS_BOX_ALL_TIME')

    def test_old_closure_refutation_retained(self):
        self.assertEqual(kernel.box_decision(1, Q(1, 2), Q(1, 16), Q(1, 4)), 'REFUTED_AT_REGISTERED_CLOSURE')

    def test_weak_new_lower_stays_unresolved(self):
        self.assertEqual(kernel.box_decision(1, Q(1, 4), Q(1, 16), Q(1, 2)), 'UNRESOLVED')

    def test_new_lower_contradiction_is_failure(self):
        with self.assertRaises(ValueError):
            kernel.box_decision(Q(1, 16), 0, 1, Q(1, 2))

    def test_closure_pressure_jump_refused(self):
        row, body = fixture()
        body['sections'][1]['cells'][0]['p'][0] = '1'
        with self.assertRaises(ValueError):
            audit.field_integrals(row, body)

    def test_interface_flow_jump_refused(self):
        row, body = fixture()
        body['sections'][1]['cells'][0]['Q'][0] = '1'
        with self.assertRaises(ValueError):
            audit.field_integrals(row, body)

    def test_open_valve_trace_refused(self):
        row, body = fixture()
        body['sections'][1]['cells'][0]['Q'][1] = '0'
        with self.assertRaises(ValueError):
            audit.field_integrals(row, body)

    def test_missing_spatial_cell_refused(self):
        row, body = fixture()
        body['sections'][0]['cells'] = []
        with self.assertRaises(ValueError):
            audit.field_integrals(row, body)

    def test_forged_energy_refused(self):
        row, body = fixture()
        row['energy'] = '0'
        with self.assertRaises(ValueError):
            audit.field_integrals(row, body)

    def test_forged_gradient_energy_refused(self):
        row, body = fixture()
        row['gradient_energy'] = '0'
        with self.assertRaises(ValueError):
            audit.field_integrals(row, body)

    def test_wrong_closure_origin_refused(self):
        row, body = fixture()
        body['time'] = '6'
        with self.assertRaises(ValueError):
            audit.field_integrals(row, body)

    def test_negative_cap_refused(self):
        with self.assertRaises(ValueError):
            kernel.cap_window(1, 1, -1)

    def test_duplicate_json_key_refused(self):
        with self.assertRaises(ValueError):
            record.decode(b'{"a":0,"a":1}')


if __name__ == '__main__':
    unittest.main()
