"""T2 authored densities,translation measures,geometry and cap quantifiers."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record


def geometry(theta=Q(1, 3), ratio=Q(1, 2)):
    z2 = 1/(ratio*theta+1-theta)
    return {'t1': str(theta), 't2': str(1-theta), 'Z1': str(ratio*z2), 'Z2': str(z2)}


def shape(kind='BOX', theta=Q(1, 3), ratio=Q(1, 2)):
    pulses = [(Q(0), (1+ratio)/4), (2*theta, (1-ratio)/4),
              (2*(1-theta), (1-ratio)/4), (Q(2), (1+ratio)/4)]
    return {'kind': kind, 'L': '2', 'duration': '4' if kind == 'BOX' else '6',
            'pulses': [[str(d), str(w)] for d, w in pulses]}


class Pressure(unittest.TestCase):
    def test_uniform_extended_variation(self):
        for kind in ['BOX', 'TRIANGLE']:
            density = kernel.density(shape(kind, ratio=Q(1)))
            self.assertEqual(density['extended_derivative_TV'], Q(1, 2))
            self.assertEqual(density['mass'], 1)

    def test_density_direct_audit(self):
        for ratio in [Q(1, 2), Q(1), Q(2)]:
            for kind in ['BOX', 'TRIANGLE']:
                audit.equal(kernel.density(shape(kind, ratio=ratio)), audit.density(shape(kind, ratio=ratio)))

    def test_endpoint_atoms_not_dropped(self):
        self.assertEqual(kernel.translation('BOX', True, Q(1, 1000), Q(2)), 2)
        self.assertEqual(audit.translation('BOX', True, Q(1, 1000), Q(2)), 2)

    def test_zero_shift_exact(self):
        for kind in ['BOX', 'TRIANGLE']:
            for derivative in [False, True]:
                self.assertEqual(kernel.translation(kind, derivative, Q(0), Q(2)), 0)
                self.assertEqual(audit.translation(kind, derivative, Q(0), Q(2)), 0)

    def test_triangle_derivative_continuous_shift(self):
        self.assertEqual(kernel.translation('TRIANGLE', True, Q(1, 1000), Q(2)), Q(1, 1000))

    def test_all_translation_regimes(self):
        for kind in ['BOX', 'TRIANGLE']:
            for derivative in [False, True]:
                for distance in [Q(0), Q(1, 100), Q(1), Q(2), Q(3), Q(4), Q(5)]:
                    self.assertEqual(kernel.translation(kind, derivative, distance, Q(2)), audit.translation(kind, derivative, distance, Q(2)))

    def test_triangle_saturation(self):
        for distance in [Q(2), Q(3), Q(4)]:
            self.assertEqual(kernel.translation('TRIANGLE', True, distance, Q(2)), 2)

    def test_negative_density_refused(self):
        with self.assertRaises(AssertionError):
            kernel.density(shape('BOX', ratio=Q(4)))

    def test_nonunit_mass_refused(self):
        s = shape()
        s['pulses'][0][1] = '1'
        with self.assertRaises(AssertionError):
            kernel.density(s)

    def test_zero_error_cancels(self):
        for kind in ['BOX', 'TRIANGLE']:
            s = shape(kind)
            result = kernel.bound(geometry(), s, [Q(0)]*3, kernel.density(s)['extended_derivative_TV'])
            self.assertEqual(result['pressure_fourth_upper'], 0)
            self.assertEqual(result['gradient_energy_ratio_upper'], 0)

    def test_uniform_split_alias(self):
        for kind in ['BOX', 'TRIANGLE']:
            s = shape(kind, ratio=Q(1))
            result = kernel.bound(geometry(ratio=Q(1)), s, [Q(0), Q(1, 10), Q(0)], kernel.density(s)['extended_derivative_TV'])
            self.assertEqual(result['pressure_fourth_upper'], 0)

    def test_ratio_only_derivative_bound(self):
        s = shape()
        d1, _, _ = kernel.mismatch(geometry(), s, [Q(0), Q(0), Q(1, 10)], derivative=True)
        self.assertEqual(d1, Q(1, 20))

    def test_total_delay_not_section_sum(self):
        _, _, deviations = kernel.errors(geometry(), [Q(1, 10), Q(1, 10), Q(0)])
        self.assertEqual(deviations[2], Q(1, 10))
        self.assertGreater(deviations[0]+deviations[1], deviations[2])

    def test_geometry_monotone_branches(self):
        for ratio in [Q(1, 2), Q(1), Q(2)]:
            for kind in ['BOX', 'TRIANGLE']:
                s = shape(kind, ratio=ratio)
                radii = [Q(1, 10)]*3
                variation = kernel.density(s)['extended_derivative_TV']
                audit.equal(kernel.bound(geometry(ratio=ratio), s, radii, variation), audit.bound(geometry(ratio=ratio), s, radii, variation))

    def test_continuous_box_is_positive(self):
        with self.assertRaises(AssertionError):
            kernel.errors(geometry(), [Q(0), Q(1), Q(0)])

    def test_fourth_power_equality_certifies(self):
        self.assertEqual(kernel.decision(Q(1, 16), Q(1, 2), Q(1, 2)), 'CERTIFIED_CONTINUOUS_BOX_ALL_TIME')

    def test_point_refutes_only_strict_excess(self):
        self.assertEqual(kernel.decision(Q(1), Q(1, 2), Q(1, 2)), 'UNRESOLVED')
        self.assertEqual(kernel.decision(Q(1), Q(3, 4), Q(1, 2)), 'REFUTED_AT_REGISTERED_CLOSURE')

    def test_zero_cap_not_false_positive(self):
        self.assertEqual(kernel.decision(Q(1, 100), Q(0), Q(0)), 'UNRESOLVED')

    def test_derivative_comparison_never_weakens_coarse(self):
        for kind in ['BOX', 'TRIANGLE']:
            s = shape(kind)
            b = kernel.bound(geometry(), s, [Q(1, 100)]*3, kernel.density(s)['extended_derivative_TV'])
            self.assertLessEqual(b['pressure_fourth_upper'], b['coarse_variation_pressure_fourth_upper'])

    def test_smoothing_bound_order(self):
        values = []
        for kind in ['BOX', 'TRIANGLE']:
            s = shape(kind)
            values.append(kernel.bound(geometry(), s, [Q(1, 100)]*3, kernel.density(s)['extended_derivative_TV'])['pressure_fourth_upper'])
        self.assertLess(values[1], values[0])

    def test_pressure_normalization(self):
        s = shape()
        b = kernel.bound(geometry(), s, [Q(1, 100)]*3, kernel.density(s)['extended_derivative_TV'])
        self.assertEqual(b['interpolation_pressure_fourth_upper'], 4*b['Zmax_box_upper']**2*b['energy_ratio_upper']*b['gradient_energy_ratio_upper'])

    def test_unknown_report_claim_refused(self):
        with self.assertRaises(ValueError):
            audit.equal({'physical_validation': True}, {'physical_validation': False})

    def test_two_way_transport_delay_contract(self):
        s = shape()
        radii = [Q(1, 10), Q(1, 10), Q(0)]
        _, _, one_way = kernel.errors(geometry(), radii)
        b = kernel.bound(geometry(), s, radii, kernel.density(s)['extended_derivative_TV'])
        self.assertEqual(b['component_delay_errors'], [2*x for x in one_way])

    def test_audit_two_way_total_delay(self):
        s = shape('TRIANGLE')
        radii = [Q(1, 100), Q(0), Q(0)]
        b = audit.bound(geometry(), s, radii, audit.density(s)['extended_derivative_TV'])
        self.assertEqual(b['component_delay_errors'][2], Q(1, 50))

    def test_fraction_serialization_is_exact(self):
        self.assertEqual(record.pack(Q('0.001')), '1/1000')
        self.assertEqual(record.pack([Q(1, 3)]), ['1/3'])


if __name__ == '__main__':
    unittest.main()
