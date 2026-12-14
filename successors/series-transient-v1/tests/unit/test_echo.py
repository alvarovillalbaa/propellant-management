"""T2: authored acoustic controls; no complete source transient matrix."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import echo
import audit


class EchoControls(unittest.TestCase):
    def test_zero_transit_refused(self):
        with self.assertRaises(ValueError):
            echo.case(F(0), F(1), F(1), F(1), F(0), F(4))

    def test_zero_impedance_refused(self):
        with self.assertRaises(ValueError):
            echo.case(F(1), F(1), F(0), F(1), F(0), F(4))

    def test_negative_closure_refused(self):
        with self.assertRaises(ValueError):
            echo.case(F(1), F(1), F(1), F(1), F(-1), F(4))

    def test_nonpositive_horizon_refused(self):
        with self.assertRaises(ValueError):
            echo.case(F(1), F(1), F(1), F(1), F(0), F(0))

    def test_invalid_normalization_refused(self):
        with self.assertRaises(ValueError):
            echo.normalize(F(1), F(1), F(-1))

    def test_normalized_inertance_transit(self):
        a, b, x, y = echo.normalize(F(2), F(3), F(1, 2))
        self.assertEqual(a+b, 1); self.assertEqual(a*x+b*y, 1)

    def test_reversal_preserves_both(self):
        a = echo.normalize(F(2), F(3), F(1, 2)); b = echo.normalize(F(2), F(3), F(1, 2), True)
        self.assertEqual(b, (a[1], a[0], a[3], a[2]))

    def test_step_right_at_zero(self):
        self.assertEqual(echo.closure(F(0), F(0)), 1)

    def test_step_left_at_zero(self):
        self.assertEqual(echo.closure(F(0), F(0), 'LEFT'), 0)

    def test_ramp_before_start(self):
        self.assertEqual(echo.closure(F(-1), F(2)), 0)

    def test_ramp_middle_and_end(self):
        self.assertEqual(echo.closure(F(1), F(2)), F(1, 2)); self.assertEqual(echo.closure(F(3), F(2)), 1)

    def test_uniform_step_impulses(self):
        self.assertEqual(echo.kernel(F(1, 2), F(1, 2), F(1), F(1), F(4)), [(F(0), F(1)), (F(2), F(-2)), (F(4), F(2))])

    def test_matched_impedance_unequal_transits(self):
        self.assertEqual(echo.kernel(F(1, 3), F(2, 3), F(1), F(1), F(4)), [(F(0), F(1)), (F(2), F(-2)), (F(4), F(2))])

    def test_uniform_step_extrema(self):
        c = echo.case(F(1, 2), F(1, 2), F(1), F(1), F(0), F(4))
        self.assertEqual((c['minimum'], c['maximum'], c['absolute_peak']), ('-1', '1', '1'))

    def test_uniform_four_transit_ramp_residual(self):
        terms = echo.kernel(F(1, 2), F(1, 2), F(1), F(1), F(8))
        self.assertEqual(echo.pressure(terms, F(5), F(4)), 0)

    def test_first_valve_jump(self):
        c = echo.case(F(1, 3), F(2, 3), F(2), F(1), F(0), F(1))
        self.assertEqual(c['horizon_right'], '1')

    def test_first_interface_return(self):
        terms = echo.kernel(F(1, 3), F(2, 3), F(2), F(1), F(3, 2))
        self.assertEqual(terms, [(F(0), F(1)), (F(4, 3), F(2, 3))])

    def test_source_reversal_changes_early_pressure(self):
        a = echo.normalize(F(1), F(1), F(1, 2)); b = echo.normalize(F(1), F(1), F(1, 2), True)
        self.assertNotEqual(echo.kernel(*a, F(1, 2))[0][1], echo.kernel(*b, F(1, 2))[0][1])

    def test_end_right_jump_retained(self):
        c = echo.case(F(1, 2), F(1, 2), F(1), F(1), F(0), F(2))
        self.assertEqual(c['cells'][-1]['end_left'], '1'); self.assertEqual(c['horizon_right'], '-1')

    def test_ramp_continuity(self):
        c = echo.case(F(1, 3), F(2, 3), F(2), F(1), F(1), F(4))
        self.assertTrue(all(a['end_left'] == b['start_right'] for a, b in zip(c['cells'], c['cells'][1:])))

    def test_queue_matches_step_coincident_arrivals(self):
        args = (F(1, 2), F(1, 2), F(2), F(1), F(0), F(4))
        expected = echo.case(*args); actual, count = audit.reconstruct(*args)
        self.assertEqual(actual, expected); self.assertGreater(count, 0)

    def test_queue_matches_ramp_unequal_arrivals(self):
        args = (F(1, 3), F(2, 3), F(2), F(1), F(1, 2), F(4))
        self.assertEqual(audit.reconstruct(*args)[0], echo.case(*args))

    def test_queue_matched_interface(self):
        terms, _ = audit.impulses(F(1, 4), F(3, 4), F(1), F(1), F(4))
        self.assertEqual(terms, [(F(0), F(1)), (F(2), F(-2)), (F(4), F(2))])

    def test_queue_invalid_domain(self):
        with self.assertRaises(ValueError):
            audit.impulses(F(-1), F(1), F(1), F(1), F(4))


if __name__ == '__main__':
    unittest.main()
