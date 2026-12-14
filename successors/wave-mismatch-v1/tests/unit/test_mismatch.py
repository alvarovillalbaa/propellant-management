"""Authored analytic controls; never execute the registered complete matrix."""
import copy
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record
import sources


def fixture(kind='BOX', theta=F(2, 5), r=F(2)):
    z2 = 1 / (r * theta + 1 - theta)
    g = {'t1': str(theta), 't2': str(1-theta), 'Z1': str(r*z2), 'Z2': str(z2)}
    s = {'kind': kind, 'L': '2', 'duration': '4' if kind == 'BOX' else '6',
        'pulses': [[str(t), str(w)] for t, w in [(0, (1+r)/4), (2*theta, (1-r)/4), (2*(1-theta), (1-r)/4), (2, (1+r)/4)]]}
    return g, s


def actual(g, T='0', theta='0', r='0'):
    return sources.actual(g, {'delta_T': T, 'delta_theta': theta, 'delta_r': r})


def state(g, s):
    b = kernel.field_state(g, s, F(s['duration']))
    b['actual_geometry'] = g
    return record.pack(b)


class Controls(unittest.TestCase):
    def test_01_box_shift_integral(self):
        for d in map(F, ['0', '1/1000', '1', '2', '3', '4', '5']):
            self.assertEqual(kernel.shift_distance('BOX', F(2), d), audit.shift_integral('BOX', F(2), d))

    def test_02_triangle_shift_integral(self):
        for d in map(F, ['0', '1/1000', '1', '2', '3', '4', '5']):
            self.assertEqual(kernel.shift_distance('TRIANGLE', F(2), d), audit.shift_integral('TRIANGLE', F(2), d))

    def test_03_shift_scaling(self):
        for kind in ['BOX', 'TRIANGLE']:
            self.assertEqual(kernel.shift_distance(kind, F(3), F(7, 5)), kernel.shift_distance(kind, F(15), F(7)))

    def test_04_box_corner_independence(self):
        g, s = fixture('TRIANGLE')
        radii = ['1/10', '1/20', '1/100']
        self.assertEqual(record.pack(kernel.box_bound(g, s, radii)), audit.audit_bound(g, s, radii))

    def test_05_invalid_box_domain(self):
        g, s = fixture()
        for radii in [['1', '0', '0'], ['0', '2/5', '0'], ['0', '0', '1'], ['-1/10', '0', '0']]:
            with self.assertRaises(AssertionError):
                kernel.box_bound(g, s, radii)

    def test_06_uniform_split_zero_bound(self):
        g, s = fixture(r=F(1))
        self.assertEqual(kernel.box_bound(g, s, ['0', '1/10', '0'])['energy_ratio_upper'], 0)

    def test_07_total_delay_keeps_correlation(self):
        g, s = fixture()
        v = kernel.box_bound(g, s, ['1/10', '1/10', '0'])
        self.assertEqual(v['component_delay_errors'][2], F(1, 5))
        self.assertGreater(sum(v['component_delay_errors'][:2]), v['component_delay_errors'][2])

    def test_08_certified(self):
        self.assertEqual(kernel.decisions(F(1, 100), F(0), ['1/100']), ['CERTIFIED_CONTINUOUS_BOX'])

    def test_09_refuted(self):
        self.assertEqual(kernel.decisions(F(1, 10), F(1, 100), ['1/1000']), ['REFUTED_BY_POINT_WITNESS'])

    def test_10_unresolved(self):
        self.assertEqual(kernel.decisions(F(1, 10), F(1, 1000), ['1/100']), ['UNRESOLVED'])

    def test_11_invalid_enclosure(self):
        with self.assertRaises(AssertionError):
            kernel.decisions(F(1, 100), F(1, 10), ['0'])

    def test_12_matched_rest_both_shapes(self):
        for kind in ['BOX', 'TRIANGLE']:
            g, s = fixture(kind)
            ag = actual(g)
            b = state(ag, s)
            audit.verify_field(b, record.pack(ag), s, 4096)
            self.assertEqual(F(b['energy_fraction']), 0)

    def test_13_uniform_time_error_is_positive(self):
        g, s = fixture(r=F(1), theta=F(1, 2))
        self.assertEqual(F(state(actual(g, T='1/100'), s)['energy_fraction']), F(299, 3030000))

    def test_14_ratio_error_positive(self):
        g, s = fixture()
        ag = actual(g, r='1/100')
        b = state(ag, s)
        audit.verify_field(b, record.pack(ag), s, 4096)
        self.assertGreater(F(b['energy_fraction']), 0)

    def test_15_uniform_split_alias(self):
        g, s = fixture(r=F(1))
        self.assertEqual(F(state(actual(g, theta='1/10'), s)['energy_fraction']), 0)

    def test_16_mirrored_split_alias(self):
        g, s = fixture()
        self.assertEqual(F(state(actual(g, theta='1/5'), s)['energy_fraction']), 0)

    def test_17_common_impedance_gain(self):
        g, s = fixture('TRIANGLE')
        ag = actual(g, T='-1/10')
        b = state(ag, s)
        gain = dict(ag, Z1=F(ag['Z1'])*7, Z2=F(ag['Z2'])*7)
        self.assertEqual(F(state(gain, s)['energy_fraction']), F(b['energy_fraction']))

    def test_18_postclosure_energy_constant(self):
        g, s = fixture('TRIANGLE')
        ag = actual(g, T='-1/10')
        b = state(ag, s)
        later = dict(s, duration='7')
        c = state(ag, later)
        audit.verify_field(c, record.pack(ag), later, 4096)
        self.assertEqual(b['energy_fraction'], c['energy_fraction'])

    def test_19_smoothing_strict(self):
        g, s = fixture()
        _, t = fixture('TRIANGLE')
        ag = actual(g, T='-1/10')
        self.assertLess(F(state(ag, t)['energy_fraction']), F(state(ag, s)['energy_fraction']))

    def test_20_continuous_bound_contains_joint_fixture(self):
        g, s = fixture('TRIANGLE')
        ag = actual(g, T='-1/10', theta='1/20', r='-1/100')
        b = state(ag, s)
        audit.verify_field(b, record.pack(ag), s, 4096)
        self.assertLessEqual(F(b['energy_fraction']), kernel.box_bound(g, s, ['1/10', '1/20', '1/100'])['energy_ratio_upper'])

    def test_21_field_polynomial_forgery(self):
        self.refuse(lambda b: b['sections'][0]['cells'][0]['p'].__setitem__(0, '1'))

    def test_22_energy_forgery(self):
        self.refuse(lambda b: b.update(energy='1/2'))

    def test_23_work_tape_forgery(self):
        self.refuse(lambda b: b.update(time_coefficients_and_work_sha256='0'*64))

    def test_24_missing_spatial_cell(self):
        self.refuse(lambda b: b['sections'][0]['cells'].pop())

    def refuse(self, mutation):
        g, s = fixture('TRIANGLE')
        ag = record.pack(actual(g, T='-1/10'))
        b = state(ag, s)
        fake = copy.deepcopy(b)
        mutation(fake)
        with self.assertRaises((AssertionError, KeyError, IndexError)):
            audit.verify_field(fake, ag, s, 4096)


if __name__ == '__main__':
    unittest.main()
