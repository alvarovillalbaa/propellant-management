"""Analytic controls only; no complete source matrix before the freeze."""
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record


def fixture():
    row = {'Z1': '1', 'Z2': '1', 't1': '1/2', 't2': '1/2'}
    sections = []
    for i in (1, 2):
        u, v = F(i - 1, 2), F(i, 2)
        cell = {'start': '0', 'end': '1/2', 'p_start_right': str(u), 'p_end_left': str(v),
            'Q_start_right': '0', 'Q_end_left': '0', 'p_t': '0', 'Q_t': '-1',
            'cell_model_energy': str((u * u + u * v + v * v) / 12)}
        sections.append({'section': i, 'Z': '1', 'travel_length': '1/2', 'cells': [cell]})
    return row, {'label': 'AUTHORED', 'time': '1', 'sections': sections}


class GradientControls(unittest.TestCase):
    def test_01_affine_exact_energy_and_gradient(self):
        row, state = fixture()
        e, f, lower, _, _ = kernel.spatial(state, row, True)
        self.assertEqual((e, f, lower), (F(1, 6), F(1, 2), 1))

    def test_02_temporal_audit_parity(self):
        row, state = fixture()
        self.assertEqual(kernel.spatial(state, row, True), audit.moments(state, row, True))

    def test_03_gradient_bound_exact(self):
        row, _ = fixture()
        a, c, degree, value, family = kernel.powers(F(1, 6), F(1, 2), row)
        self.assertEqual((a, c, degree, value, family), (1, F(4, 3), 2, 1, 'GRADIENT'))

    def test_04_mixed_bound_selected(self):
        row, _ = fixture()
        self.assertEqual(kernel.powers(F(1, 100), F(1), row)[2:], (4, F(4, 25), 'MIXED_ENERGY_GRADIENT'))

    def test_05_tie_selects_gradient(self):
        row, _ = fixture()
        self.assertEqual(kernel.powers(F(1, 4), F(1), row)[-1], 'GRADIENT')

    def test_06_step_not_zero_gradient(self):
        row, state = fixture()
        for i, section in enumerate(state['sections']):
            cell = section['cells'][0]
            cell.update(p_start_right=str(i), p_end_left=str(i), Q_t='0', cell_model_energy=str(F(i, 4)))
        self.assertEqual(kernel.spatial(state, row, False)[:3], (F(1, 4), None, 1))
        with self.assertRaisesRegex(ValueError, 'discontinuity'):
            kernel.spatial(state, row, True)
        with self.assertRaisesRegex(ValueError, 'discontinuity'):
            audit.moments(state, row, True)

    def test_07_interface_flow_discontinuity_refused(self):
        row, state = fixture()
        cell = state['sections'][1]['cells'][0]
        cell.update(Q_start_right='1', Q_end_left='1', cell_model_energy=str(F(cell['cell_model_energy']) + F(1, 4)))
        with self.assertRaisesRegex(ValueError, 'discontinuity'):
            kernel.spatial(state, row, True)

    def test_08_reservoir_trace_refused(self):
        row, state = fixture()
        state['sections'][0]['cells'][0]['p_start_right'] = '1'
        with self.assertRaises(ValueError):
            kernel.spatial(state, row, True)

    def test_09_valve_trace_refused(self):
        row, state = fixture()
        for section in state['sections']:
            cell = section['cells'][0]
            cell.update(Q_start_right='1', Q_end_left='1', cell_model_energy=str(F(cell['cell_model_energy']) + F(1, 4)))
        with self.assertRaisesRegex(ValueError, 'valve'):
            kernel.spatial(state, row, True)

    def test_10_partition_gap_refused(self):
        row, state = fixture()
        state['sections'][0]['cells'][0]['start'] = '1/10'
        with self.assertRaises(ValueError):
            kernel.spatial(state, row, True)

    def test_11_false_temporal_derivative_refused(self):
        row, state = fixture()
        state['sections'][0]['cells'][0]['Q_t'] = '0'
        for method in [kernel.spatial, audit.moments]:
            with self.assertRaises(ValueError):
                method(state, row, True)

    def test_12_roots_independent_exhaustive(self):
        for degree in [2, 4]:
            for n in range(41):
                for d in [1, 3, 7]:
                    value = F(n, d)
                    lo, hi = kernel.root_box(value, degree, 12)
                    self.assertEqual([lo, hi], audit.root_interval(value, degree, 12))
                    self.assertLessEqual(lo ** degree, value)
                    self.assertGreaterEqual(hi ** degree, value)

    def test_13_root_exact_and_zero(self):
        for degree in [2, 4]:
            self.assertEqual(kernel.root_box(0, degree), [0, 0])
            self.assertEqual(kernel.root_box(F(3, 2) ** degree, degree), [F(3, 2), F(3, 2)])

    def test_14_root_domain_refused(self):
        for f in [kernel.root_box, audit.root_interval]:
            with self.assertRaises(ValueError):
                f(-1, 2)

    def test_15_open_cell_witness(self):
        _, state = fixture()
        where = {'section': 2, 'cell': 0, 'endpoint': 'end'}
        a = kernel.interior_witness(state, where, F(99, 100))
        self.assertEqual(a, audit.witness(state, where, F(99, 100)))
        self.assertGreater(abs(F(a['pressure'])), F(99, 100))
        self.assertTrue(0 < F(a['r']) < F(1, 2))

    def test_16_cap_equality_and_step_guard(self):
        row, state = fixture()
        case = {'sampled_spatial_essential_sup_lower': '1', 'gradient_energy': '1/2', 'pressure_squared_bound': '1', 'pressure_fourth_bound': '4/3'}
        where = {'section': 2, 'cell': 0, 'endpoint': 'end'}
        self.assertEqual(kernel.cap_decision(case, F(1), state, where)[0], 'ALL_TIME_BOUND_WITHIN_CAP')
        case['gradient_energy'] = None
        self.assertEqual(kernel.cap_decision(case, F(1), state, where)[0], 'NO_H1_UPPER_BOUND_FOR_STEP')

    def test_17_energy_alone_counterexample(self):
        for n in [1, 4, 16]:
            peak = F(1 if n == 1 else 2 if n == 4 else 4)
            self.assertEqual(peak ** 2 / (6 * n), F(1, 6))
            self.assertEqual(peak ** 2 * n / 2, F(n * n, 2))

    def test_18_amplitude_homogeneity(self):
        row, _ = fixture()
        first = kernel.powers(F(1, 6), F(1, 2), row)
        scaled = kernel.powers(F(9, 6), F(9, 2), row)
        self.assertEqual(scaled[0], 9 * first[0])
        self.assertEqual(scaled[1], 81 * first[1])

    def test_19_json_duplicates_and_nonfinite_refused(self):
        for raw in [b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}']:
            with self.assertRaises(ValueError):
                record.decode(raw)

    def test_20_no_overlap_order_claim(self):
        c = {'gradient_energy': '1/2', 'regularity': 'FINITE_RAMP_PIECEWISE_H1', 'sampled_spatial_essential_sup_lower': '1', 'bound_root_degree': 2, 'bound_radicand': '2'}
        self.assertEqual(kernel.relation(c, deepcopy(c)), 'ORDER_UNRESOLVED')
        self.assertEqual(audit.compare(c, deepcopy(c)), 'ORDER_UNRESOLVED')


if __name__ == '__main__':
    unittest.main()
