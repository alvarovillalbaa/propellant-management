"""T2: unchanged balances/trajectories and corrected sampled consumer semantics."""

from copy import deepcopy
from decimal import Decimal, localcontext
import math
import unittest
from unittest.mock import patch

import consumer_compliance
from consumer_compliance import simulate, digest
from fixtures import example, cases
from propellant_management import model as legacy


class ConsumerComplianceTests(unittest.TestCase):
    def test_301K_full_mass_delivery_is_not_consumer_compliance(self):
        result = simulate(cases()["consumer_temperature"])
        self.assertEqual(result["legacy_supply_status"], "feasible")
        self.assertEqual(result["delivered_mass_status"], "feasible")
        self.assertEqual(result["boundary_consumer_status"], "infeasible")
        self.assertEqual(result["supply_status"], "infeasible")
        self.assertIn("consumer_temperature", result["rows"][0]["start"]["constraint_failures"])

    def test_last_endpoint_cannot_hide_a_temperature_crossing(self):
        result = simulate(cases()["last_temperature_crossing"])
        self.assertEqual(result["legacy_supply_status"], "feasible")
        self.assertEqual(result["rows"][0]["start"]["status"], "feasible")
        self.assertGreater(result["rows"][0]["end"]["temperature_K"], 300.)
        self.assertEqual(result["rows"][0]["end"]["status"], "infeasible")
        self.assertEqual(result["supply_status"], "infeasible")

    def test_last_inventory_domain_exit_is_indeterminate(self):
        result = simulate(cases()["last_inventory_domain_exit"])
        self.assertEqual(result["legacy_supply_status"], "feasible")
        self.assertEqual(result["simulation_status"], "completed")
        self.assertEqual(result["rows"][-1]["start"]["status"], "feasible")
        self.assertIn("inventory_or_frozen_frequency_domain", result["rows"][-1]["end"]["domain_reasons"])
        self.assertEqual(result["supply_status"], "indeterminate")

    def test_every_model_and_policy_preserves_exact_solver_trajectory(self):
        case = example()
        for model in legacy.MODELS:
            for policy in legacy.POLICIES:
                with self.subTest(model=model, policy=policy):
                    before = legacy.simulate(case, model=model, policy=policy)
                    after = simulate(case, model=model, policy=policy)
                    self.assertEqual(after["legacy_simulation"], before)

    def test_zero_work_policy_does_not_gain_a_successful_supply_verdict(self):
        result = simulate(example(), policy="never")
        self.assertEqual(result["boundary_consumer_status"], "feasible")
        self.assertEqual(result["delivered_mass_status"], "infeasible")
        self.assertEqual(result["supply_status"], "infeasible")

    def test_pressure_wetting_and_failed_domain_are_separate(self):
        pressure = simulate(cases()["insufficient_pressure"])
        self.assertIn("consumer_pressure_margin", pressure["rows"][0]["start"]["constraint_failures"])
        self.assertEqual(pressure["supply_status"], "infeasible")
        case = example()
        case["config"]["geometry"]["pickup_height_m"] = .08
        dry = simulate(case)
        self.assertIn("pickup_not_wet", dry["rows"][0]["start"]["constraint_failures"])
        self.assertEqual(dry["supply_status"], "infeasible")
        outside = simulate(cases()["outside_fluid_domain"])
        self.assertEqual(outside["simulation_status"], "failed")
        self.assertEqual(outside["audited_intervals"], 0)
        self.assertEqual(outside["scheduled_intervals"], 1)
        self.assertEqual(outside["supply_status"], "indeterminate")
        self.assertGreater(outside["legacy_simulation"]["summary"]["unexecuted_demand_mass_kg"], 0.)

    def test_independent_decimal_mass_and_enthalpy_balances_are_unchanged(self):
        result = simulate(cases()["last_temperature_crossing"])
        with localcontext() as context:
            context.prec = 40
            D = lambda value: Decimal(str(value))
            for row in result["legacy_simulation"]["trace"]:
                mass = D(row["mass_kg"])-D(row["mass_before_kg"])+D(row["flow_kg_s"])*D(row["dt_s"])
                energy = D(row["energy_J"])-D(row["energy_before_J"])-D(row["heat_net_J"])+D(row["outflow_enthalpy_J"])
                self.assertLess(abs(mass)/D(row["mass_before_kg"]), Decimal("1e-12"))
                self.assertLess(abs(energy)/D(row["energy_before_J"]), Decimal("1e-12"))

    def test_analytic_closed_heating_and_timestep_refinement_keep_the_same_verdict(self):
        case = example()
        case["config"]["UA_W_K"] = 0.
        case["boundary"][0].update(demand_kg_s=0., heat_W=50.)
        c = case["config"]
        g, f = c["geometry"], c["fluid"]
        mass = g["length_m"]*g["width_m"]*g["height_m"]*c["fill_fraction"]*f["density_kg_m3"]
        exact = c["initial_temperature_K"]+5./(mass*f["heat_capacity_J_kgK"])
        for steps in (1, 8, 16, 64):
            result = simulate(case, substeps=steps)
            self.assertAlmostEqual(result["rows"][0]["end"]["temperature_K"], exact, places=10)
            self.assertEqual(result["supply_status"], "feasible")
        crossing = cases()["last_temperature_crossing"]
        for steps in (1, 8, 16, 64):
            self.assertEqual(simulate(crossing, substeps=steps)["supply_status"], "infeasible")

    def test_only_instantaneous_reference_audit_is_claimed(self):
        result = simulate(example(), policy="observer")
        self.assertEqual(result["continuous_interval_readiness"], "not_established")
        self.assertEqual(result["operational_readiness"], "not_established")
        for row in result["rows"]:
            for name in ("start", "end"):
                point = row[name]
                self.assertEqual(point["valid_interval_s"], [point["time_s"], point["time_s"]])
        self.assertFalse(result["physical_validation"])
        self.assertEqual(result["hardware_or_operating_authority"], "none")

    def test_unsupported_identity_parameterization_and_malformed_inputs_reject(self):
        mutations = [lambda c: c["config"]["geometry"].update(orientation="inverted"),
                     lambda c: c["config"]["geometry"].update(length_m=.2, width_m=.3),
                     lambda c: c["config"]["fluid"].update(phase="two_phase"),
                     lambda c: c["config"]["fluid"].update(density_kg_m3=800.),
                     lambda c: c["config"]["units"].update(pressure="Pa_gauge"),
                     lambda c: c["config"]["consumer"].update(temperature_range_K=[]),
                     lambda c: c["config"].update(initial_temperature_K=math.nan),
                     lambda c: c["config"].update(fill_fraction=True),
                     lambda c: c["boundary"][0].update(heat_W=10**400),
                     lambda c: c["boundary"][0].update(time_s=.1)]
        for mutation in mutations:
            case = example()
            mutation(case)
            with self.subTest(case=case), self.assertRaises(ValueError):
                simulate(case)
        for options in (dict(substeps=True), dict(uncertainty_scale=-1), dict(uncertainty_scale=math.inf)):
            with self.assertRaises(ValueError):
                simulate(example(), **options)

    def test_exact_case_options_and_source_identity_are_bound_without_mutation(self):
        case = example()
        saved = deepcopy(case)
        result = simulate(case)
        self.assertEqual(case, saved)
        self.assertEqual(result["input_sha256"]["case"], digest(case))
        changed = simulate(case, substeps=32)
        self.assertNotEqual(changed["calculation_sha256"], result["calculation_sha256"])
        with patch("consumer_compliance._SOURCE_SHA256", {"src/propellant_management/model.py": "0"*64}):
            with self.assertRaisesRegex(ValueError, "source changed"):
                simulate(case)
        with patch.object(consumer_compliance.legacy, "__file__", "/unrelated/installed/propellant_management/model.py"):
            with self.assertRaisesRegex(ValueError, "module origin"):
                simulate(case)


if __name__ == "__main__":
    unittest.main()
