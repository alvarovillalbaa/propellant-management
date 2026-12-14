"""Authored development controls;no physical valve or whole-matrix pretest."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model
import audit
import records

U = model.SCALE


class ValveControls(unittest.TestCase):
    def test_initial_root(self):
        self.assertEqual(model.root(U, U, U), [U, U])

    def test_closed_negative_head(self):
        self.assertEqual(model.root(U, 0, -10*U), [0, 0])

    def test_zero_head_drop(self):
        self.assertEqual(model.root(U, U, -U), [0, 0])

    def test_polynomial_signs(self):
        lo, hi = model.root(U, U//2, U)
        F = lambda k: U*k*k+(U//2)**2*(k-2*U)
        self.assertLessEqual(F(lo), 0); self.assertGreaterEqual(F(hi), 0); self.assertEqual(hi-lo, 1)

    def test_independent_bisection(self):
        for h, a, r in [('1', '1/2', '1'), ('1/4', '1/4', '-1/8'), ('16', '3/4', '1'), ('1', '1', '-1')]:
            values = tuple(model.fixed(v) for v in (h, a, r))
            self.assertEqual(model.root(*values), audit.solve(*values, Counter()))

    def test_head_domain(self):
        with self.assertRaises(ValueError):
            model.root(0, U, U)

    def test_area_domain(self):
        with self.assertRaises(ValueError):
            model.root(U, 2*U, U)

    def test_no_forward_root(self):
        with self.assertRaises(ValueError):
            model.root(U, U, -2*U)

    def test_dyadic_lattice(self):
        self.assertEqual(model.fixed('1/8'), U//8)

    def test_nondyadic_refusal(self):
        with self.assertRaises(ValueError):
            model.fixed('1/3')

    def test_aperture(self):
        self.assertEqual([model.area_at(t, Q(4)) for t in (0, 2, 4, 8)], [U, U//2, 0, 0])

    def test_initial_characteristic(self):
        self.assertEqual(model.segment(U, Q(4), Q(-1), Q(0)), [-U, -U])

    def test_corner_inclusion(self):
        cell = model.boundary(U, [U//4, 3*U//4], [0, U])
        for r in (0, U//2, U):
            for a in (U//4, U//2, 3*U//4):
                q = model.root(U, a, r)
                self.assertLessEqual(cell['q'][0], q[0]); self.assertGreaterEqual(cell['q'][1], q[1])
                self.assertLessEqual(cell['S'][0], r-2*q[1]); self.assertGreaterEqual(cell['S'][1], r-2*q[0])

    def test_interior_convex_minimum(self):
        cell = model.boundary(U, [U, U], [-U, U])
        self.assertEqual(cell['S'], [-5*U//4, -U])

    def test_point_cover_width(self):
        cell = model.boundary(U, [U//2, U//2], [U, U])
        self.assertLessEqual(cell['p'][1]-cell['p'][0], 1)
        self.assertLessEqual(cell['S'][1]-cell['S'][0], 2)

    def test_interval_head_refusal(self):
        with self.assertRaisesRegex(ValueError, 'forward head'):
            model.boundary(U, [0, U//2], [-2*U, U])

    def test_closed_characteristic_interval(self):
        cell = model.boundary(U, [0, 0], [-3*U, 2*U])
        self.assertEqual(cell['S'], [-3*U, 2*U]); self.assertEqual(cell['q'], [0, 0])

    def test_instantaneous_energy_and_peak(self):
        summary, cells = model.mesh(U, Q(0), 8)
        self.assertEqual(summary['all_time_peak_interval_exact'], ['1', '1'])
        self.assertEqual(summary['closure_energy_interval_exact'], ['1', '1'])
        self.assertEqual(summary['closure_work_interval_exact'], ['0', '0'])

    def test_open_root_above_area(self):
        self.assertGreater(model.root(U, U//2, U)[0], U//2)

    def test_four_transit_positive_tail(self):
        result = model.positive_tail(U, Q(4), 24)
        self.assertEqual(result['status'], 'STRICTLY_POSITIVE_MODEL_ENERGY')
        self.assertGreater(Q(result['residual_energy_lower_bound_exact']), 0)

    def test_continuous_balance(self):
        summary, cells = model.mesh(U, Q(4), 8)
        lo, hi = map(Q, summary['energy_plus_work_interval_exact'])
        self.assertLessEqual(lo, 1); self.assertGreaterEqual(hi, 1)

    def test_closed_periodic_energy(self):
        summary, cells = model.mesh(U, Q(4), 8)
        self.assertTrue(summary['postclosure_energy_enclosures_equal'])

    def test_independent_mesh(self):
        expected, cells = model.mesh(U, Q(4), 8)
        actual, reconstructed = audit.mesh(U, Q(4), 8, Counter())
        self.assertEqual(actual, expected); self.assertEqual(reconstructed, cells)

    def test_independent_tail(self):
        self.assertEqual(model.positive_tail(U, Q(4), 24), audit.tail(U, Q(4), 24, Counter()))

    def test_decimal_instantaneous_right_limit(self):
        p, s = audit.decimal_node('1', Q(0), Q(0), Counter())
        self.assertEqual(p, 1); self.assertEqual(s, 1)
        self.assertEqual(audit.interval_tail(U, Q(0), Q(0), Q(0), Counter()), [U, U])

    def test_decimal_finite_node(self):
        p, s = audit.decimal_node('1', Q(4), Q(4), Counter())
        lo, hi = model.segment(U, Q(4), Q(4), Q(4))
        self.assertLessEqual(Q(lo, U), Q(s)); self.assertGreaterEqual(Q(hi, U), Q(s))

    def test_square_crossing(self):
        self.assertEqual(model.square_interval([-2, 3]), [0, 9])

    def test_no_tail_claim_other_duration(self):
        self.assertIsNone(model.positive_tail(U, Q(8), 24))

    def test_strict_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'x.json'
            for content in ('{"a":1,"a":2}', '{"a":NaN}'):
                p.write_text(content)
                with self.assertRaises(ValueError):
                    records.load(p)

    def test_exclusive_record(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'x.json'; records.write(p, {'a': 1})
            with self.assertRaises(FileExistsError):
                records.write(p, {'a': 2})
            self.assertEqual(records.load(p), {'a': 1})


if __name__ == '__main__':
    unittest.main()
