"""T1 exact command/record bounds; T2 authored scalar lifted controls."""
from fractions import Fraction as Q
import math
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import independent as secondary
import kernel
import record

BOX = {'kind': 'BOX', 'L': '2', 'duration': '2', 'pulses': [['0', '1']]}
TRIANGLE = {'kind': 'TRIANGLE', 'L': '2', 'duration': '4', 'pulses': [['0', '1']]}
STATE = {'energy': '1/2', 'gradient_energy': '0', 'primitive_Poincare_D': '1', 'inertance_J': '1'}


def proof(B=1, rho=Q(1, 10), nonzero=True, zero=False):
    return {'pressure_squared_exponential_prefactor': B, 'energy_decay_rate_lower': rho,
        'actual_closure_proven_nonzero_for_all_rates': nonzero, 'actual_closure_proven_zero_for_all_rates': zero}


class CommandBounds(unittest.TestCase):
    def test_box_unit_mass_and_flow(self):
        c = kernel.command(BOX)
        self.assertEqual(c['density_mass'], 1)
        self.assertEqual(c['flow_time_integral'], 1)
        self.assertEqual(c['weighted_density_variation'], 1)
        self.assertEqual(c['cells'][0]['valve_flow'], [1, Q(-1, 2), 0])

    def test_triangle_integral(self):
        c = kernel.command(TRIANGLE)
        self.assertEqual(c['density_mass'], 1)
        self.assertEqual(c['flow_time_integral'], 2)
        self.assertTrue(all(min(kernel.val(x['density'], x['left']), kernel.val(x['density'], x['right'])) >= 0 for x in c['cells']))

    def test_signed_weights_can_be_nonreopening(self):
        shape = {'kind': 'BOX', 'L': '2', 'duration': '4', 'pulses': [['0', '1'], ['1', '-1/2'], ['2', '1/2']]}
        self.assertEqual(kernel.command(shape), secondary.command(shape))

    def test_reopening_refused(self):
        shape = {'kind': 'BOX', 'L': '2', 'duration': '4', 'pulses': [['0', '-1'], ['2', '2']]}
        with self.assertRaises(ValueError):
            kernel.command(shape)

    def test_wrong_mass_refused(self):
        with self.assertRaises(ValueError):
            kernel.command({**BOX, 'pulses': [['0', '1/2']]})

    def test_duration_refused(self):
        with self.assertRaises(ValueError):
            kernel.command({**BOX, 'duration': '3'})

    def test_independent_command_partition(self):
        shape = {'kind': 'TRIANGLE', 'L': '2', 'duration': '6', 'pulses': [['0', '1/4'], ['1', '1/2'], ['2', '1/4']]}
        self.assertEqual(kernel.command(shape), secondary.command(shape))
        self.assertEqual(kernel.command(BOX), secondary.command(BOX))

    def test_box_variation_kink(self):
        c = kernel.command(BOX)
        for rate in [0, Q(1, 4), Q(1, 2), 1, 10]:
            self.assertEqual(kernel.variation(c, rate), max(1, 2*rate))

    def test_independent_variation_crossings(self):
        for shape in [BOX, TRIANGLE]:
            a, b = kernel.command(shape), secondary.command(shape)
            for rate in [0, Q(1, 100), Q(1, 2), 1, 10]:
                self.assertEqual(kernel.variation(a, rate), secondary.variation(b, rate))

    def test_variation_convexity_control(self):
        c = kernel.command(TRIANGLE)
        for theta in [Q(1, 4), Q(1, 2), Q(3, 4)]:
            self.assertLessEqual(kernel.variation(c, theta*10), (1-theta)*kernel.variation(c, 0)+theta*kernel.variation(c, 10))

    def test_negative_variation_rate(self):
        with self.assertRaises(ValueError):
            kernel.variation(kernel.command(BOX), -1)


class NormBounds(unittest.TestCase):
    def test_exact_root(self):
        self.assertEqual(kernel.root(0), [0, 0])
        self.assertEqual(kernel.root(4), [2, 2])

    def test_outward_irrational_root(self):
        a, b = kernel.root(2)
        self.assertTrue(a*a < 2 < b*b)
        self.assertEqual(b-a, Q(1, 2**80))

    def test_independent_binary_root(self):
        for x in [0, 2, Q(1, 2**400), Q(72, 37)]:
            self.assertEqual(kernel.root(x), secondary.root(x))

    def test_lossless_energy_parity(self):
        r = kernel.envelope(STATE, kernel.command(BOX), [0, 0])
        self.assertEqual(r['closure_energy_interval'], [Q(1, 2), Q(1, 2)])
        self.assertEqual(r['closure_generator_energy_interval'], [0, 0])
        self.assertEqual(r['state_difference_norm_upper'], 0)

    def test_old_zero_not_assumed_zero_with_friction(self):
        r = kernel.envelope({**STATE, 'energy': '0'}, kernel.command(BOX), ['1/100', '1/10'])
        self.assertFalse(r['actual_closure_proven_zero_for_all_rates'])
        self.assertGreater(r['closure_energy_interval'][1], 0)

    def test_uniform_state_difference_bound(self):
        r = kernel.envelope(STATE, kernel.command(BOX), ['1/100', '1/10'])
        self.assertEqual(r['state_difference_norm_upper'], Q(1, 5))
        self.assertEqual(r['generator_difference_norm_upper'], Q(3, 10))

    def test_independent_envelopes(self):
        for interval in [[0, 0], [Q(1, 100), Q(1, 10)], [1, 10]]:
            self.assertEqual(kernel.envelope(STATE, kernel.command(BOX), interval), secondary.envelope(STATE, secondary.command(BOX), interval))

    def test_nonzero_state_lower(self):
        r = kernel.envelope(STATE, kernel.command(BOX), ['1/100', '1/10'])
        self.assertTrue(r['actual_closure_proven_nonzero_for_all_rates'])

    def test_invalid_normalization(self):
        with self.assertRaises(ValueError):
            kernel.envelope({**STATE, 'inertance_J': '2'}, kernel.command(BOX), [1, 2])

    def test_scalar_lifted_control(self):
        # T2: A0=0,B=1,v=1 gives actual x_k(T)=exp(-k*T),not a pipe experiment.
        rate = Q(1, 4)
        r = kernel.envelope(STATE, kernel.command(BOX), [rate, rate])
        actual = math.exp(-float(rate)*2)
        self.assertLessEqual(float(r['closure_energy_interval'][0]), actual*actual/2)
        self.assertGreaterEqual(float(r['closure_energy_interval'][1]), actual*actual/2)
        self.assertLessEqual(rate*actual, float(r['generator_difference_norm_upper']))


class TailAndRecords(unittest.TestCase):
    def test_strict_dyadic_boundary(self):
        r = kernel.tail(proof(1), 1)
        self.assertEqual(r['sufficient_dyadic_step'], 1)
        self.assertEqual(r['sufficient_elapsed_time'], 10)

    def test_instant_positive_cap(self):
        self.assertEqual(kernel.tail(proof(Q(1, 2)), 1)['sufficient_dyadic_step'], 0)

    def test_zero_cap_nonzero_state(self):
        self.assertEqual(kernel.tail(proof(), 0)['status'], 'NO_IDENTICALLY_ZERO_FUTURE_TAIL')

    def test_zero_cap_unknown_state(self):
        self.assertEqual(kernel.tail(proof(nonzero=False), 0)['status'], 'ACTUAL_EXTINCTION_UNRESOLVED')

    def test_known_zero_state(self):
        self.assertEqual(kernel.tail(proof(B=0, nonzero=False, zero=True), 0)['status'], 'IDENTICALLY_ZERO')

    def test_independent_horizons(self):
        for B in [Q(1, 100), 1, 1000]:
            for cap in [0, Q(1, 1000), 1]:
                self.assertEqual(kernel.tail(proof(B), cap), secondary.tail(proof(B), cap))

    def test_zero_rate_not_accepted_as_positive_tail(self):
        with self.assertRaises(ValueError):
            kernel.tail(proof(rho=0), 1)

    def test_bad_root_and_json(self):
        with self.assertRaises(ValueError):
            kernel.root(-1)
        for raw in ['{"a":1,"a":2}', '{"a":NaN}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                record.decode(raw)

    def test_exclusive_record(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'record.json'
            record.write(p, {'a': Q(1, 3)})
            with self.assertRaises(FileExistsError):
                record.write(p, {})

    def test_confined_path(self):
        with self.assertRaises(ValueError):
            record.child(record.HERE, '../x')


if __name__ == '__main__':
    unittest.main()
