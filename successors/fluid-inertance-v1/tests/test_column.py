from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from pathlib import Path
import math
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import admission
import column
import reference
import remainder
import study
import audit
import copy


def fixture(ratio=F(1), tau=F(1, 50), constant=False, truncated=False):
    settings = admission.load(HERE / 'protocol.json')
    hydraulic = admission.checked()[4]
    c = {'geometry': {'length_m': 1., 'width_m': 1., 'height_m': 1., 'pickup_height_m': 0.},
         'fluid': {'density_kg_m3': 1000., 'heat_capacity_J_kgK': 4000.,
                   'temperature_range_K': [250., 400.], 'pressure_range_Pa_abs': [0., 1e10]},
         'consumer': {'minimum_pressure_Pa_abs': 1000., 'temperature_range_K': [250., 400.]},
         'fill_fraction': .1, 'damping_ratio': .05, 'UA_W_K': 0.,
         'resistance_Pa_s2_kg2': 0., 'plenum_pressure_Pa_abs': 1100. - 1000. * 9.80665 * .1}
    case = {'config': c, 'sample_period_s': float(tau / 2 if truncated else tau),
            'boundary': [{'heat_W': 0., 'ambient_temperature_K': 293., 'demand_kg_s': 1., 'acceleration_x_m_s2': 0.}]}
    guard = {'closure': {'time_exact': '0'}, 'initial_mass_kg_exact': '100',
             'segments': [{'time_exact': ['-1', '0'], 'flow_kg_s_exact': '1', 'mass_after_kg_exact': '100',
                           'temperature_after_K': ['293', '293'], 'state_after': [['0', '0'], ['0', '0']]}]}
    slot = {'case': case}; seed = hydraulic.model(slot, guard)
    p = column.prepare(seed, tau, ratio, hydraulic, settings)
    if constant:
        p.update(am=0., ae=0., head0=100., K=100., kv=1., kl=0.)
        p['exact_coefficients'].update(am='0', ae='0', kv='1', kl='0')
    return p, settings, slot, guard


class ColumnControls(unittest.TestCase):
    def test_closed_form_constant_head_flow(self):
        with localcontext() as context:
            context.prec = 80
            for ratio in [F(1, 100), F(1), F(10)]:
                p, settings, _, _ = fixture(ratio, constant=True)
                response = column.integrate(p, 512); r = D.from_float(p['r'])
                radical = (r * r + 4).sqrt(); a, b = (r + radical) / 2, (r - radical) / 2
                coefficient = (1 - a) / (1 - b); speed = radical / r
                for row in response['checkpoints']:
                    s = D.from_float(row['log_opening']); exponential = (-speed * s).exp()
                    z = (a - coefficient * b * exponential) / (1 - coefficient * exponential)
                    exact = (-s).exp() * z
                    self.assertLess(abs(row['flow_kg_s'] - float(exact)), 1e-7)

    def test_constant_head_terminal_pressure_root(self):
        p, _, _, _ = fixture(F(1), constant=True)
        response = column.integrate(p, 128); bound = remainder.comparison(p)
        tail = remainder.tail(p, response['final'], bound)
        with localcontext() as context:
            context.prec = 80
            root = (D(1) + D(5).sqrt()) / 2; pressure = D(1000) + 100 * root * root
            a, b = map(F, tail['valve_inlet_left_limit_Pa_abs_exact'])
            self.assertLessEqual(D(a.numerator) / D(a.denominator), pressure)
            self.assertLessEqual(pressure, D(b.numerator) / D(b.denominator))

    def test_small_initial_time_ratio_is_not_uniform_in_valve_fraction(self):
        r, gamma = F(1, 100), F(1, 10000)
        a, b = remainder.root_interval(r * r + 4 * gamma)
        lower = (r + a) / (2 * gamma)
        self.assertGreater(gamma * lower * lower, 2)
        self.assertLessEqual(a * a, r * r + 4 * gamma)
        self.assertGreaterEqual(b * b, r * r + 4 * gamma)

    def test_dimensional_momentum_and_kinetic_power_identity(self):
        p, _, _, _ = fixture(F(1))
        y = [1.2, .001, 293.] + [0.] * 6; s = .5; piece = p['pieces'][0]
        rates = column.derivative(p, piece, s, y)
        u, _, _, _, h, q = column.coordinates(p, piece, s, y)
        qdot = p['q0'] * (rates[0] - y[0]) / p['duration']
        residual = p['head0'] * h - p['R'] * q * q - p['K'] * (q / u) ** 2
        self.assertAlmostEqual(p['inertance_m_inv'] * qdot, residual, places=10)
        self.assertAlmostEqual(p['inertance_m_inv'] * q * qdot / p['rho'], residual * q / p['rho'], places=10)

    def test_initial_kinetic_energy_is_required_in_work_balance(self):
        p, _, _, _ = fixture(F(1), constant=True); response = column.integrate(p, 512)
        self.assertLess(abs(response['mechanical_residual_J']), 1e-10)
        self.assertGreater(abs(response['mechanical_residual_J'] - p['kinetic0_J']), 1e-5)

    def test_flow_inertance_adds_pressure_above_the_resistive_budget(self):
        p, _, _, _ = fixture(F(1), constant=True)
        row = column.integrate(p, 128)['checkpoints'][-1]
        self.assertGreater(row['valve_inlet_pressure_Pa_abs'] - p['backpressure'], row['head_Pa'])

    def test_separate_dimensional_reference_matches_coupled_fixture(self):
        p, settings, slot, guard = fixture(F(1, 10)); primary = column.integrate(p, 512)
        result = reference.integrate(slot, guard, p['tau'], F(1, 10), settings, admission.checked()[5], 1024)
        differences = column.differences(primary['final'], result['final'], settings)
        self.assertTrue(all(x['pass'] for x in differences.values()), differences)
        self.assertEqual(len(primary['checkpoints']), len(result['checkpoints']))

    def test_rational_exponential_bound_is_above_exp(self):
        with localcontext() as context:
            context.prec = 80
            upper = remainder.exponential_upper(F(32))
            self.assertGreaterEqual(D(upper.numerator) / D(upper.denominator), D(-32).exp())

    def test_tail_bounds_retain_cutoff_and_avoid_false_exact_completion(self):
        p, _, _, _ = fixture(F(1), constant=True); response = column.integrate(p, 128)
        tail = remainder.tail(p, response['final'], remainder.comparison(p))
        self.assertGreater(response['final']['flow_kg_s'], 0)
        self.assertEqual(tail['zero_flow_at_full_closure_limit_kg_s'], 0)
        self.assertLess(F(tail['additional_outflow_upper_kg_exact']), F('1e-20'))
        self.assertFalse(tail['covers_accumulated_ODE_error'])

    def test_truncated_horizon_has_no_full_closure_limit(self):
        p, _, _, _ = fixture(F(1), truncated=True)
        response = column.integrate(p, 128); tail = remainder.tail(p, response['final'], remainder.comparison(p))
        self.assertEqual(tail['mode'], 'KNOWN_HORIZON_TRUNCATED')
        self.assertNotIn('zero_flow_at_full_closure_limit_kg_s', tail)
        self.assertGreater(response['final']['flow_kg_s'], 0)

    def test_passive_positive_domain_is_required(self):
        with self.assertRaises(ValueError): fixture(F(0))
        p, _, _, _ = fixture(F(1)); p['mass0'] = 1e-9
        with self.assertRaises(ValueError): remainder.comparison(p)

    def test_mesh_and_radical_inputs_are_not_silently_coerced(self):
        p, _, _, _ = fixture(F(1))
        for rate in [0, -1, True, 2.5]:
            with self.assertRaises(ValueError): column.integrate(p, rate)
        with self.assertRaises(ValueError): remainder.root_interval(F(-1))

    def test_exact_coefficient_algebra_retains_the_authored_ratio(self):
        p, _, _, _ = fixture(F(1, 100))
        inertia = F(p['exact_coefficients']['inertance_m_inv'])
        self.assertEqual(inertia * F(p['q0']) / (p['tau'] * F(p['head0'])), F(1, 100))
        self.assertEqual(float(inertia), p['inertance_m_inv'])

    def test_held_input_boundary_is_split_in_both_integrators(self):
        p, settings, slot, guard = fixture(F(1), F(1, 20))
        slot['case']['sample_period_s'] = .025
        slot['case']['boundary'].append({'heat_W': 1., 'ambient_temperature_K': 293., 'demand_kg_s': .3, 'acceleration_x_m_s2': .01})
        h = admission.checked()[4]; p = column.prepare(h.model(slot, guard), F(1, 20), F(1), h, settings)
        primary = column.integrate(p, 512)
        other = reference.integrate(slot, guard, F(1, 20), F(1), settings, admission.checked()[5], 1024)
        self.assertEqual(len(p['pieces']), 2)
        self.assertTrue(all(x['pass'] for x in column.differences(primary['final'], other['final'], settings).values()))

    def test_registered_refinement_on_constant_head_control(self):
        p, settings, _, _ = fixture(F(1, 100), constant=True)
        runs = [column.integrate(p, rate) for rate in settings['primary_log_steps_per_unit']]
        for run in runs[:-1]:
            checks = study.aggregate_differences(run, runs[-1], settings)
            self.assertTrue(all(x['pass'] for x in checks.values()), checks)

    def test_independent_algebraic_checker_accepts_coupled_certificate(self):
        p, _, _, _ = fixture(F(1)); point = column.integrate(p, 128)['final']
        bounds = remainder.comparison(p); tail = remainder.tail(p, point, bounds)
        self.assertGreater(audit.verify_comparison(p, bounds, tail, point), 20)

    def test_independent_algebraic_checker_rejects_weak_flow_barrier(self):
        p, _, _, _ = fixture(F(1)); point = column.integrate(p, 128)['final']
        bounds = remainder.comparison(p); tail = remainder.tail(p, point, bounds)
        bad = copy.deepcopy(bounds); bad['scaled_flow_upper'] = '0'
        with self.assertRaises(AssertionError): audit.verify_comparison(p, bad, tail, point)

    def test_independent_algebraic_checker_rejects_zero_remainder(self):
        p, _, _, _ = fixture(F(1)); point = column.integrate(p, 128)['final']
        bounds = remainder.comparison(p); tail = remainder.tail(p, point, bounds)
        bad = copy.deepcopy(tail); bad['remaining_time_upper_s_exact'] = '0'
        with self.assertRaises(AssertionError): audit.verify_comparison(p, bounds, bad, point)


if __name__ == '__main__': unittest.main()
