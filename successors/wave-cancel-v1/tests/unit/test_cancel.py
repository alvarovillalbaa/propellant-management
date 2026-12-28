"""Authored model controls only; no complete inherited geometry matrix."""
from copy import deepcopy
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record

P = record.load(record.HERE / 'protocol.json')


def geometry(a=F(2, 5), ratio=F(2)):
    b = 1 - a
    z2 = 1 / (ratio * a + b)
    return {'geometry_id': 'authored-fixture', 't1': str(a), 't2': str(b), 'Z1': str(ratio * z2), 'Z2': str(z2)}


@lru_cache(maxsize=16)
def example(kind='BOX', a=F(2, 5), ratio=F(2)):
    g = geometry(a, ratio)
    report, body = kernel.analyze(g, kernel.shape(g, kind), P)
    report, body = record.pack(report), record.pack(body)
    audit.verify_profile(report, body, g, P)
    return g, report, body


class CancellationControls(unittest.TestCase):
    def test_01_uniform_box_matches_four_transit_ramp(self):
        g, r, body = example('BOX', F(1, 2), F(1))
        self.assertEqual(F(r['shape']['duration']), 4)
        self.assertEqual(F(r['global_pressure_peak']), F(1, 2))
        self.assertEqual(F(r['command']['minimum_closing_rate']), F(1, 4))
        self.assertEqual(F(r['command']['maximum_closing_rate']), F(1, 4))

    def test_02_uniform_triangle_peak(self):
        g, r, body = example('TRIANGLE', F(1, 2), F(1))
        self.assertEqual(F(r['global_pressure_peak']), F(3, 8))
        self.assertEqual(F(r['shape']['duration']), 6)

    def test_03_normalization(self):
        a, b, z1, z2 = kernel.parameters(geometry())
        self.assertEqual(a + b, 1)
        self.assertEqual(a * z1 + b * z2, 1)

    def test_04_signed_delay_weights_can_be_nonreopening(self):
        g, r, body = example()
        self.assertTrue(any(F(w) < 0 for t, w in r['shape']['pulses']))
        self.assertTrue(r['command']['nonreopening'])

    def test_05_box_reopening_is_retained(self):
        g, r, body = example('BOX', F(1, 4), F(4))
        self.assertLess(F(r['command']['minimum_closing_rate']), 0)
        self.assertFalse(r['command']['nonreopening'])
        self.assertEqual(r['command']['status'], 'SIGNED_RATE_REOPENING_DIAGNOSTIC')

    def test_06_triangle_restores_nonreopening(self):
        g, r, body = example('TRIANGLE', F(1, 4), F(4))
        self.assertTrue(r['command']['nonreopening'])
        self.assertEqual(F(r['residual_energy']), 0)

    def test_07_large_ratio_uses_registered_wider_base(self):
        g, r, body = example('TRIANGLE', F(2, 5), F(100))
        self.assertEqual(F(r['shape']['L']), F(203, 5))
        self.assertTrue(r['command']['nonreopening'])

    def test_08_unit_mass_of_both_shapes(self):
        for kind in ['BOX', 'TRIANGLE']:
            s = kernel.shape(geometry(), kind)
            self.assertEqual(sum(w for t, w in s['pulses']), 1)

    def test_09_complete_scattering_queue_terminates(self):
        g, r, body = example()
        C, D, W, events = audit.queue(g, r['shape'], 4096)
        self.assertLess(events, 30)
        self.assertEqual(body['finite_interface_kernels'], record.pack({'C': sorted(C.items()), 'D': sorted(D.items())}))

    def test_10_finite_queue_even_for_large_ratio(self):
        g, r, body = example('TRIANGLE', F(2, 5), F(100))
        self.assertLess(audit.queue(g, r['shape'], 4096)[3], 30)

    def test_11_all_later_fields_are_zero(self):
        g, r, body = example()
        t = F(r['shape']['duration']) + 123
        for length, (pp, qq) in zip([F(g['t1']), F(g['t2'])], kernel.field_terms(g)):
            p, pt = kernel.spatial_polynomial(pp, r['shape'], t, length / 2)
            q, qt = kernel.spatial_polynomial(qq, r['shape'], t, length / 2)
            self.assertFalse(any(p))
            self.assertEqual(q, [F(-1), F(0), F(0)])

    def test_12_geometry_mismatch_refused(self):
        g = geometry()
        s = kernel.shape(g, 'BOX')
        with self.assertRaises(AssertionError):
            kernel.analyze(geometry(ratio=F(3)), s, P)

    def test_13_wrong_normalization_refused(self):
        g = geometry()
        g['Z1'] = '100'
        with self.assertRaises(AssertionError):
            kernel.shape(g, 'BOX')

    def test_14_snapshot_energy_and_work(self):
        g, r, body = example('TRIANGLE')
        for s in r['snapshots']:
            self.assertEqual(F(s['energy']) + F(s['boundary_work']), F(1, 2))

    def test_15_initial_and_final_energy(self):
        g, r, body = example()
        self.assertEqual(F(r['snapshots'][0]['energy']), F(1, 2))
        self.assertTrue(all(F(s['energy']) == 0 for s in r['snapshots'][4:]))

    def test_16_rest_does_not_remove_earlier_pressure(self):
        g, r, body = example()
        self.assertEqual(F(r['residual_energy']), 0)
        self.assertGreater(F(r['global_pressure_peak']), 0)

    def test_17_quadratic_peak_inside_time_cell(self):
        g, r, body = example('TRIANGLE')
        t = F(r['pressure_peak_time'])
        cell = next(c for c in body['time_cells'] if F(c['start']) < t < F(c['end']))
        self.assertLess(F(cell['p'][2]), 0)

    def test_18_radial_peak_certificate_monotone(self):
        g, r, body = example('TRIANGLE')
        self.assertTrue(all(F(c['radial_derivative_lower']) >= 0 for c in body['pressure_certificate']['regions']))

    def test_19_false_pulse_mass_refused(self):
        g, r, body = example()
        fake = deepcopy(r['shape'])
        fake['pulses'][0][1] = str(F(fake['pulses'][0][1]) + 1)
        with self.assertRaises(AssertionError):
            audit.queue(g, fake, 4096)

    def test_20_false_spatial_field_refused(self):
        g, r, body = example()
        fake = deepcopy(body)
        fake['snapshots'][0]['sections'][0]['cells'][0]['p'][0] = '1'
        with self.assertRaises(AssertionError):
            audit.verify_profile(r, fake, g, P)

    def test_21_false_work_refused(self):
        g, r, body = example()
        fake = deepcopy(body)
        fake['time_cells'][0]['work_increment'] = '1'
        with self.assertRaises(AssertionError):
            audit.verify_profile(r, fake, g, P)

    def test_22_missing_radial_region_refused(self):
        g, r, body = example()
        fake = deepcopy(body)
        fake['pressure_certificate']['regions'].pop()
        with self.assertRaises(AssertionError):
            audit.verify_profile(r, fake, g, P)

    def test_23_missing_time_cell_refused(self):
        g, r, body = example()
        fake = deepcopy(body)
        fake['time_cells'].pop(0)
        with self.assertRaises(AssertionError):
            audit.verify_profile(r, fake, g, P)

    def test_24_physical_robustness_not_promoted(self):
        for key in ['physical_validation', 'physical_geometry_or_valve_calibrated', 'robust_to_geometry_error',
                'dimensional_surge_or_Joules', 'native_valve_tank_consumer_admission']:
            self.assertIs(P['limits'][key], False)


if __name__ == '__main__':
    unittest.main()
