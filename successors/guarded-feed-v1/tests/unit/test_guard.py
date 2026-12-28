"""T2 artificial controls; no registered 13-slot study evaluation before seal."""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
from upstream import I, physics as ph
import guard
import study
from control import replay

def fixture():
    case = json.loads((HERE.parents[1] / 'examples/case.json').read_text())
    case['case_id'] = 'T2-guard-unit'; case['family'] = 'guard-unit-control'
    case['config'].update(UA_W_K=0., initial_temperature_K=295.)
    row = deepcopy(case['boundary'][0]); row.update(time_s=0., acceleration_x_m_s2=0., heat_W=0., ambient_temperature_K=295., demand_kg_s=.003)
    case['boundary'] = [row]
    return {'slot_id': 'T2-unit', 'case': case, 'policy': 'always'}

def protocol():
    return {'maximum_intervals': 16, 'energy_balance_absolute_cap_J': '1e-40', 'delivery_tolerance_kg': '1e-12'}

class GuardTests(unittest.TestCase):
    def test_exact_closed_mass(self):
        r = guard.run(fixture(), 5, protocol())
        self.assertEqual(F(r['delivered_mass_kg_exact']), F('0.0003'))
        self.assertEqual(F(r['initial_mass_kg_exact']) - F(r['final_mass_kg_exact']), F('0.0003'))
        self.assertEqual(r['supply_status'], 'PASS')
    def test_constant_temperature_energy(self):
        r = guard.run(fixture(), 5, protocol()); s = r['segments'][0]
        self.assertEqual(list(map(F, s['temperature_after_K'])), [F(295)] * 2)
        self.assertEqual(list(map(F, s['energy_residual_J'])), [F(0)] * 2)
    def test_never_keeps_full_scheduled_demand(self):
        f = fixture(); f['policy'] = 'never'; r = guard.run(f, 5, protocol())
        self.assertEqual(r['delivered_mass_kg_exact'], '0'); self.assertEqual(r['supply_status'], 'FAIL')
        self.assertEqual(r['scheduled_mass_kg_exact'], r['unmet_mass_kg_exact'])
    def test_initial_consumer_failure_closes(self):
        f = fixture(); f['case']['config']['consumer']['minimum_pressure_Pa_abs'] = 129999.
        r = guard.run(f, 5, protocol()); self.assertEqual(r['closure']['time_exact'], '0')
        self.assertEqual(r['delivered_mass_kg_exact'], '0'); self.assertTrue(r['domain_trajectory_complete'])
    def test_initial_domain_failure_stops(self):
        f = fixture(); f['case']['config']['initial_temperature_K'] = 304.
        r = guard.run(f, 5, protocol()); self.assertFalse(r['domain_trajectory_complete']); self.assertEqual(r['segments'], [])
        self.assertEqual(r['supply_status'], 'INDETERMINATE')
    def test_no_restart_after_recovery(self):
        f = fixture(); f['case']['config']['initial_temperature_K'] = 300.001
        f['case']['boundary'][0]['heat_W'] = -100.
        f['case']['boundary'] += [dict(f['case']['boundary'][0], time_s=.1)]
        r = guard.run(f, 6, protocol()); self.assertEqual(r['closure']['time_exact'], '0')
        self.assertTrue(all(F(s['flow_kg_s_exact']) == 0 for s in r['segments']))
    def test_wetting_is_strict(self):
        self.assertFalse(guard.passing({'wetting': I(0)}, {'x': I(1)}, True))
    def test_pressure_is_nonstrict(self):
        self.assertTrue(guard.passing({'pressure': I(0), 'wetting': I(1)}, {'x': I(0)}, True))
    def test_zero_flow_consumer_ignored(self):
        self.assertTrue(guard.passing({'wetting': I(-1)}, {'x': I(0)}, False))
    def test_domain_always_required(self):
        self.assertFalse(guard.passing({}, {'x': I(-1)}, False))
    def test_ambiguous_margin_not_pass(self):
        self.assertFalse(guard.passing({'pressure': I(-1, 1)}, {}, True))
    def test_bad_depth_refused(self):
        f = fixture(); m, T, s = guard.initial(f['case']); c = f['case']['config']
        with self.assertRaises(ValueError): guard.prefix(c, m, m, T, s, ph.coefficients(c), f['case']['boundary'][0], F(0), F(1, 10), 17)
    def test_negative_demand_refused(self):
        f = fixture(); f['case']['boundary'][0]['demand_kg_s'] = -.001
        with self.assertRaises(ValueError): guard.run(f, 5, protocol())
    def test_unknown_policy_refused(self):
        f = fixture(); f['policy'] = 'observer'
        with self.assertRaises(ValueError): guard.run(f, 5, protocol())
    def test_timestamp_refused(self):
        f = fixture(); f['case']['boundary'][0]['time_s'] = .001
        with self.assertRaises(ValueError): guard.run(f, 5, protocol())
    def test_liquid_card_refused(self):
        f = fixture(); f['case']['config']['fluid']['phase'] = 'gas'
        with self.assertRaises(ValueError): guard.run(f, 5, protocol())
    def test_positive_heat_balance(self):
        f = fixture(); f['case']['boundary'][0]['heat_W'] = 30.
        r = guard.run(f, 5, protocol()); s = r['segments'][0]
        self.assertGreater(F(s['temperature_after_K'][0]), F(295)); self.assertLessEqual(F(s['energy_residual_J'][0]), 0)
        self.assertGreaterEqual(F(s['energy_residual_J'][1]), 0)
    def test_separate_rk4_control(self):
        f = fixture(); f['case']['boundary'][0]['acceleration_x_m_s2'] = .025
        r = guard.run(f, 5, protocol()); control = replay(f['case'], r['segments'], 128)[0]; s = r['segments'][0]
        self.assertLess(abs(float(control['eta']) - float(F(s['state_after'][0][0]))), 1e-9)
    def test_partial_prefix_latches_and_keeps_unmet(self):
        f = fixture(); f['case']['config']['initial_temperature_K'] = 299.999999
        f['case']['boundary'][0]['heat_W'] = 100.
        r = guard.run(f, 10, protocol()); self.assertIsNotNone(r['closure'])
        self.assertTrue(0 < F(r['closure']['time_exact']) < F('0.1'))
        self.assertTrue(0 < F(r['delivered_mass_kg_exact']) < F(r['scheduled_mass_kg_exact']))
        self.assertEqual(len(r['segments']), 2); self.assertEqual(r['segments'][1]['flow_kg_s_exact'], '0')
    def test_guard_resolution_changes_policy(self):
        f = fixture(); f['case']['config']['initial_temperature_K'] = 299.999999
        f['case']['boundary'][0]['heat_W'] = 100.
        a, b = [guard.run(f, depth, protocol()) for depth in (8, 12)]
        difference = F(b['delivered_mass_kg_exact']) - F(a['delivered_mass_kg_exact'])
        self.assertTrue(0 <= difference <= F('.003') * F('.1') / 2 ** 8)
        self.assertTrue(all(r['domain_trajectory_complete'] for r in (a, b)))
    def test_switched_rk4_temperature(self):
        f = fixture(); f['case']['config']['initial_temperature_K'] = 299.999999
        f['case']['boundary'][0]['heat_W'] = 100.
        r = guard.run(f, 10, protocol()); values = replay(f['case'], r['segments'], 128)
        self.assertEqual(len(values), 2)
        for s, value in zip(r['segments'], values):
            self.assertLess(abs(float(value['temperature']) - float(F(s['temperature_after_K'][0]))), 1e-7)
    def test_duplicate_json_refused(self):
        with self.assertRaises(ValueError): study.load('{"a":1,"a":2}')
    def test_nonfinite_json_refused(self):
        with self.assertRaises(ValueError): study.load('{"a":NaN}')
    def test_decimal_energy_equilibrium(self):
        r = ph.thermal(F(20), I(295), F('0.003'), F(0), F(0), F(295), F(4180), F(1, 10))
        self.assertTrue(r['energy_residual'].contains(0)); self.assertEqual(r['net_heat'].dump(), ['0', '0'])
    def test_short_phase_refusal(self):
        from arithmetic import trig
        with self.assertRaises(ValueError): trig(I(3))

if __name__ == '__main__':
    unittest.main()
