"""Authored T2 analytic/ODE/domain controls; no source matrix evaluated here."""
import copy
from decimal import Decimal, localcontext
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit_reference as reference
import hydraulics as h


def fixture():
    c = {'geometry': {'length_m': 1., 'width_m': 1., 'height_m': .1,
                      'pickup_height_m': .001},
         'fill_fraction': .1, 'damping_ratio': .05, 'initial_temperature_K': 300.,
         'UA_W_K': 0., 'plenum_pressure_Pa_abs': 101325.,
         'resistance_Pa_s2_kg2': 100.,
         'fluid': {'density_kg_m3': 1000., 'heat_capacity_J_kgK': 1000.,
                   'temperature_range_K': [288., 303.], 'pressure_range_Pa_abs': [0., 1e9]},
         'consumer': {'minimum_pressure_Pa_abs': 101200., 'temperature_range_K': [290., 301.]}}
    b = {'time_s': 0., 'demand_kg_s': 1., 'heat_W': 0.,
         'ambient_temperature_K': 300., 'acceleration_x_m_s2': 0.}
    slot = {'slot_id': 'authored', 'case': {'config': c, 'sample_period_s': .1,
                                         'boundary': [b]}}
    guard = {'closure': {'time_exact': '1/20'}, 'initial_mass_kg_exact': '10',
             'segments': [{'time_exact': ['0', '1/20'], 'flow_kg_s_exact': '1',
                           'mass_after_kg_exact': '10', 'temperature_after_K': ['300', '300'],
                           'state_after': [['0', '0'], ['0', '0']]}]}
    return slot, guard


class HydraulicControls(unittest.TestCase):
    def test_pressure_loss_identity(self):
        for a in [.001, .1, .5, 1.]:
            q = h.flow(400., a, 30., 70.)
            self.assertAlmostEqual(30. * q * q + 70. * (q / a) ** 2, 400., places=10)

    def test_separate_pressure_root(self):
        for H in [1e-8, 10., 1e5]:
            for a in [0., .001, .5, 1.]:
                self.assertAlmostEqual(h.flow(H, a, 30., 70.),
                                       reference.pressure_root(H, a, 30., 70.), places=12)

    def test_zero_opening(self):
        self.assertEqual(h.flow(100., 0., 1., 1.), 0.)

    def test_reverse_pressure_is_blocked(self):
        self.assertEqual(h.flow(-100., 1., 1., 1.), 0.)
        self.assertEqual(h.flow(0., 1., 1., 1.), 0.)

    def test_valve_only_flow_is_linear_in_area(self):
        self.assertEqual(h.flow(400., .25, 0., 100.), .5)

    def test_series_line_flow_is_not_linear_in_area(self):
        self.assertGreater(h.flow(400., .5, 30., 70.), h.flow(400., 1., 30., 70.) / 2)

    def test_pressure_unit_covariance(self):
        self.assertAlmostEqual(h.flow(400., .3, 30., 70.), h.flow(.4, .3, .03, .07))

    def test_mass_flow_unit_covariance(self):
        self.assertAlmostEqual(h.flow(400., .3, 30., 70.) * 1000,
                               h.flow(400., .3, 30e-6, 70e-6))

    def test_invalid_passive_parameters(self):
        for H, a, R, K in [(1, -1, 1, 1), (1, 2, 1, 1), (1, 1, -1, 1),
                            (1, 1, 1, 0), (1, 1, 1, -1), (math.nan, 1, 1, 1)]:
            with self.assertRaises(ValueError):
                h.flow(H, a, R, K)

    def test_constant_head_valve_only_mass(self):
        self.assertAlmostEqual(h.constant_head_mass(400., 0., 100., .1), .1)

    def test_constant_head_integral_against_midpoint(self):
        n = 8192
        numerical = math.fsum(h.flow(400., 1 - (j + .5) / n, 30., 70.) for j in range(n)) / n
        self.assertLess(abs(numerical - h.constant_head_mass(400., 30., 70., 1.)), 1e-8)

    def test_constant_head_ratio_limits(self):
        for R in [0., 1., 1e8]:
            ratio = 2 / (1 + math.sqrt(10. / (R + 10.)))
            self.assertGreaterEqual(ratio, 1.)
            self.assertLess(ratio, 2.)

    def test_initial_flow_match(self):
        slot, guard = fixture(); p = h.model(slot, guard)
        self.assertGreater(p['K'], 0.)
        self.assertAlmostEqual(h.flow(p['head0'], 1., p['R'], p['K']), p['q0'], places=14)

    def test_incompatible_open_valve_retains_negative_coefficient(self):
        slot, guard = fixture(); slot['case']['config']['resistance_Pa_s2_kg2'] = 1e9
        p = h.model(slot, guard)
        self.assertLess(p['K'], 0.)
        with self.assertRaises(ValueError):
            h.integrate(p, F(1, 50), 128)

    def test_numerical_interval_width_guard(self):
        self.assertEqual(h.midpoint(['299.9999999999999999999', '300.0000000000000000001']), 300.)
        for box in [['1', '0'], ['0', '0.0000001']]:
            with self.assertRaises(ValueError):
                h.midpoint(box)

    def test_changing_head_exact_mass_solution(self):
        slot, guard = fixture(); p = h.model(slot, guard); tau = F(1, 50)
        result = h.integrate(p, tau, 256)
        with localcontext() as context:
            context.prec = 60
            d = lambda x: Decimal(str(x))
            b = d(h.G) / d(p['area'])
            u0 = d(p['head0']).sqrt()
            integrated = d(float(tau)) / ((d(p['R']) + d(p['K'])).sqrt() + d(p['K']).sqrt())
            removed = (u0 * integrated - b * integrated ** 2 / 4)
        self.assertLess(abs(result['final']['outflow_kg'] - float(removed)), 1e-12)

    def test_no_heat_temperature_is_constant(self):
        slot, guard = fixture(); result = h.integrate(h.model(slot, guard), F(1, 50), 128)
        self.assertEqual(result['final']['temperature_K'], 300.)
        self.assertLess(abs(result['mass_residual_kg']), 1e-12)
        self.assertLess(abs(result['mechanical_residual_J']), 1e-12)

    def test_distinct_thermal_and_oscillator_ODE(self):
        slot, guard = fixture(); c = slot['case']['config']; c['UA_W_K'] = 2.
        slot['case']['boundary'][0].update(heat_W=50., acceleration_x_m_s2=.1)
        primary = h.integrate(h.model(slot, guard), F(1, 50), 256)['final']
        independent = reference.integrate(slot, guard, F(1, 50), 4096)
        for key, tolerance in [('mass_kg', 1e-9), ('temperature_K', 1e-7),
                                ('eta_m', 1e-8), ('velocity_m_s', 1e-7),
                                ('net_heat_J', 1e-4), ('outflow_enthalpy_J', 1e-4)]:
            self.assertLess(abs(primary[key] - independent[key]), tolerance)

    def test_known_horizon_is_not_extended(self):
        slot, guard = fixture(); p = h.model(slot, guard)
        result = h.integrate(p, F(1, 10), 128)
        self.assertEqual(result['checkpoints'][-1]['time_s'], .1)
        self.assertAlmostEqual(result['checkpoints'][-1]['opening'], .5)
        self.assertGreater(result['final']['flow_kg_s'], 0.)

    def test_zero_flow_at_exact_deadline(self):
        slot, guard = fixture(); result = h.integrate(h.model(slot, guard), F(1, 50), 128)
        self.assertEqual(result['checkpoints'][-1]['time_s'], .07)
        self.assertEqual(result['final']['flow_kg_s'], 0.)

    def test_service_is_limited_by_current_demand(self):
        slot, guard = fixture(); slot['case']['boundary'][0]['demand_kg_s'] = .01
        result = h.integrate(h.model(slot, guard), F(1, 50), 512)['final']
        self.assertLessEqual(result['credited_mass_kg'], .0002)
        self.assertLess(result['credited_mass_kg'], result['outflow_kg'])

    def test_source_input_boundaries_are_exact_cuts(self):
        slot, guard = fixture(); slot['case']['boundary'].append(copy.deepcopy(slot['case']['boundary'][0]))
        guard['closure']['time_exact'] = '9/100'; guard['segments'][0]['time_exact'][1] = '9/100'
        p = h.model(slot, guard)
        self.assertEqual([(a, b) for a, b, _ in h.segments(p, F(1, 20))],
                         [(F(9, 100), F(1, 10)), (F(1, 10), F(7, 50))])


if __name__ == '__main__':
    unittest.main()

