"""T2: authored synthetic mathematical fixtures; no services or databases."""

from copy import deepcopy
import sys
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts'))
from prepare import case
from propellant_management import simulate
from propellant_management.contracts import validate_result
from propellant_management.observer import Observer
from propellant_management.slosh import advance, exact_free
from propellant_management.slosh import frequency
import math


class LiquidFixtures(unittest.TestCase):
    def setUp(self): self.c=case('pilot',0,'sine',.5,1.,0.,0.,0)

    def run_case(self): return simulate(self.c,'reference','observer')

    def test_closed_system_mass_energy(self):
        for b in self.c['boundary']: b.update(demand_kg_s=0.,heat_W=0.,acceleration_x_m_s2=0.)
        r=simulate(self.c);self.assertEqual(r['status'],'completed')
        self.assertEqual(r['trace'][0]['mass_before_kg'],r['trace'][-1]['mass_kg'])
        self.assertAlmostEqual(r['trace'][0]['energy_before_J'],r['trace'][-1]['energy_J'],places=6)

    def test_closed_heating_energy(self):
        self.c['config']['UA_W_K']=0.
        for b in self.c['boundary']: b.update(demand_kg_s=0.,heat_W=50.)
        r=simulate(self.c);self.assertEqual(r['status'],'completed')
        self.assertAlmostEqual(r['trace'][-1]['energy_J']-r['trace'][0]['energy_before_J'],800.,places=5)

    def test_outflow_mass_enthalpy(self):
        r=simulate(self.c)
        for b in r['trace']:
            self.assertAlmostEqual(b['mass_before_kg']-b['mass_kg'],b['flow_kg_s']*b['dt_s'],places=12)
            self.assertAlmostEqual(b['energy_J']-b['energy_before_J'],b['heat_net_J']-b['outflow_enthalpy_J'],places=5)

    def test_unit_rejection(self):
        self.c['config']['units']['pressure']='Pa_gauge';self.assertEqual(self.run_case()['status'],'failed')

    def test_gravity_frame_rejection(self):
        self.c['config']['gravity_convention']='acceleration includes gravity';self.assertEqual(self.run_case()['status'],'failed')

    def test_nonfinite_rejection(self):
        self.c['boundary'][0]['heat_W']=float('nan');self.assertEqual(self.run_case()['status'],'failed')

    def test_unknown_phase_rejection(self):
        self.c['config']['fluid']['phase']='two_phase';self.assertEqual(self.run_case()['status'],'failed')

    def test_temperature_out_of_domain(self):
        self.c['config']['initial_temperature_K']=330.;r=self.run_case()
        self.assertEqual(r['supply_status'],'indeterminate');self.assertEqual(r['trace'],[])

    def test_boundary_time_rejection(self):
        self.c['boundary'][3]['time_s']=.2;self.assertEqual(self.run_case()['status'],'failed')

    def test_negative_demand_rejection(self):
        self.c['boundary'][0]['demand_kg_s']=-1.;self.assertEqual(self.run_case()['status'],'failed')

    def test_stale_never_ready(self):
        self.c['config']['sensor_delay_s']=.6;r=self.run_case()
        self.assertTrue(all(b['assessment']['status']=='indeterminate' and not b['gate_open'] for b in r['trace']))

    def test_missing_observation(self):
        o=Observer();a=o.assess(self.c['config'],20.,293.,.003,0.,['pickup_level'])
        self.assertEqual(a['status'],'indeterminate');self.assertEqual(a['valid_interval_s'],[0.,0.])

    def test_never_ready_tradeoff(self):
        r=simulate(self.c,'reference','never')
        self.assertAlmostEqual(r['summary']['demand_mass_kg'],r['summary']['unmet_mass_kg'])
        self.assertEqual(r['summary']['confusion']['false_ready'],0)

    def test_no_future_information(self):
        original=self.run_case(); changed=deepcopy(self.c)
        for b in changed['boundary'][80:]: b['demand_kg_s']=.01
        alternate=simulate(changed,'reference','observer')
        self.assertEqual(original['trace'][:80],alternate['trace'][:80])

    def test_analytic_oscillator(self):
        y=(.001,0.);w=4.;z=.05
        for _ in range(2000): y=advance(y,w,z,0.,.005)
        self.assertAlmostEqual(y[0],exact_free(10.,.001,0.,w,z),places=10)

    def test_readiness_contract(self):
        r=self.run_case();validate_result(r)
        bad=deepcopy(r);bad['trace'][0]['assessment']['measurement_age_s']=-1.
        with self.assertRaises(ValueError):validate_result(bad)

    def test_linear_domain_failure_retained(self):
        self.c['config']['fill_fraction']=.15
        w=frequency(.5,.4*.15)
        for b in self.c['boundary']:b['acceleration_x_m_s2']=.1*math.sin(w*b['time_s'])
        r=simulate(self.c);self.assertEqual(r['status'],'failed');self.assertEqual(r['supply_status'],'indeterminate')


if __name__=='__main__':unittest.main()
