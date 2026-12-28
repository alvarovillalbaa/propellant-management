import copy
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import valve
import reference
from upstream import I, physics as ph

SETTINGS={'constraint_cells':8,'energy_cells':16,'energy_residual_width_J':'1e-4','delivery_tolerance_kg':'1e-12'}


def fixture():
    config={'geometry':{'length_m':1.,'width_m':1.,'height_m':.1,'pickup_height_m':.001},
            'fill_fraction':.1,'damping_ratio':.05,'initial_temperature_K':300.,'UA_W_K':0.,
            'fluid':{'density_kg_m3':1000.,'heat_capacity_J_kgK':1000.,'temperature_range_K':[288.,303.],'pressure_range_Pa_abs':[0.,1e9]},
            'consumer':{'minimum_pressure_Pa_abs':0.,'temperature_range_K':[290.,300.]},
            'plenum_pressure_Pa_abs':101325.,'resistance_Pa_s2_kg2':1.}
    case={'config':config,'sample_period_s':.1,'boundary':[{'time_s':0.,'demand_kg_s':.01,'heat_W':0.,'ambient_temperature_K':300.,'acceleration_x_m_s2':0.}]}
    source={'slot_id':'authored','guard_depth':8,'closure':{'time_exact':'1/20'},'supply_status':'FAIL',
            'segments':[{'time_exact':['0','1/20'],'flow_kg_s_exact':'1/100','mass_after_kg_exact':'19999/2000','temperature_after_K':['300','300'],'state_after':[['0','0'],['0','0']]}],
            'initial_mass_kg_exact':'10','delivered_mass_kg_exact':'1/2000','scheduled_mass_kg_exact':'1/1000','unmet_mass_kg_exact':'1/2000'}
    return {'slot_id':'authored','case':case},source


class ClosingControls(unittest.TestCase):
    def test_zero_time_integral(self):
        box=valve.reciprocal_mass_integral(F(10),F(1),F(2),F(0))
        self.assertEqual(box.dump(),['0','0'])

    def test_integral_distinct_exact_series(self):
        for t in [F(1,100),F(1,20),F(1,10)]:
            box=valve.reciprocal_mass_integral(F(10),F(1),F(2),t)
            lo,hi=reference.integral(F(10),F(1),F(2),t)
            self.assertLessEqual(F(box.lo),hi);self.assertGreaterEqual(F(box.hi),lo)
            self.assertLess(hi-lo,F('1e-40'))

    def test_integral_constant_mass_limit(self):
        box=valve.reciprocal_mass_integral(F(10),F(0),F(1),F(0))
        self.assertTrue(box.contains(0))

    def test_integral_monotone_time(self):
        a=valve.reciprocal_mass_integral(F(10),F(1),F(2),F(1,20))
        b=valve.reciprocal_mass_integral(F(10),F(1),F(2),F(1,10))
        self.assertLess(a.hi,b.lo)

    def test_integral_refuses_invalid_flow_or_inventory(self):
        for values in [(0,1,1,F(1,10)),(10,1,0,F(1,10)),(10,1,2,1),(1,1,1,1)]:
            with self.assertRaises(ValueError):valve.reciprocal_mass_integral(*map(F,values))

    def test_atan_domain(self):
        from decimal import Decimal as D
        for x in ['-0.01','0.251']:
            with self.assertRaises(ValueError):valve.atan_point(D(x))

    def test_constant_temperature_exact(self):
        T=valve.ramp_temperature(F(10),I(300),F(1),F(2),F(0),F(0),F(300),F(1000),F(1,10))
        self.assertEqual(T.dump(),['300','300'])

    def test_nonzero_conductance_equilibrium(self):
        T=valve.ramp_temperature(F(10),I(302),F(1),F(2),F(4),F(2),F(300),F(1000),F(1,10))
        self.assertEqual(T.dump(),['302','302'])

    def test_heating_matches_integral_solution(self):
        J=valve.reciprocal_mass_integral(F(10),F(1),F(2),F(1,10))
        T=valve.ramp_temperature(F(10),I(300),F(1),F(2),F(100),F(0),F(300),F(1000),F(1,10))
        expected=I(300)+J/10
        self.assertEqual(T.dump(),expected.dump())

    def test_credited_partial_demand_exact(self):
        self.assertEqual(valve.credited_mass(F(2),F(2),F(1),F(1)),F(3,4))
        self.assertEqual(valve.credited_mass(F(2),F(0),F(1),F(1)),F(1))

    def test_censored_tail_does_not_extrapolate_inputs(self):
        slot,source=fixture();row=valve.run(slot,source,F(1,10),SETTINGS)
        self.assertFalse(row['closing_complete_within_known_horizon'])
        self.assertEqual(F(row['additional_outflow_kg_exact']),F(3,8000))
        self.assertEqual(F(row['final_flow_kg_s_exact']),F(1,200))
        self.assertEqual(row['new_tail_segments'][-1]['time_exact'][1],'1/10')

    def test_closed_tail_mass_and_zero_after_deadline(self):
        slot,source=fixture();row=valve.run(slot,source,F(1,50),SETTINGS)
        self.assertTrue(row['closing_complete_within_known_horizon'])
        self.assertEqual(F(row['additional_outflow_kg_exact']),F(1,10000))
        self.assertEqual(F(row['new_tail_segments'][-1]['flow_start_kg_s_exact']),0)
        self.assertEqual(F(row['final_mass_kg_exact']),F(10)-F(1,2000)-F(1,10000))

    def test_instantaneous_baseline_inherited(self):
        slot,source=fixture();row=valve.run(slot,source,F(0),SETTINGS)
        self.assertEqual(row['mode'],'INHERITED_INSTANTANEOUS')
        self.assertEqual(row['new_tail_segments'],[])

    def test_initial_closed_valve_never_invents_ramp(self):
        slot,source=fixture();source['closure']['time_exact']='0';source['segments']=[]
        row=valve.run(slot,source,F(1,10),SETTINGS)
        self.assertEqual(row['mode'],'INHERITED_NO_ACTIVE_CLOSURE')

    def test_energy_and_independent_RK4(self):
        slot,source=fixture();slot['case']['config']['UA_W_K']=2.;slot['case']['boundary'][0]['heat_W']=20.
        row=valve.run(slot,source,F(1,50),SETTINGS)
        ref=reference.replay(slot['case'],valve.active_seed(source),row['new_tail_segments'],256)
        for r,control in zip(row['new_tail_segments'],ref):
            self.assertTrue(I(*r['energy_residual_J']).contains(0))
            self.assertEqual(r['energy_width_diagnostic'],'RESOLVED')
            self.assertLess(abs(float(control['temperature'])-float(F(r['temperature_after_K'][0]))),1e-8)
            self.assertLess(abs(float(control['mass'])-float(F(r['mass_after_kg_exact']))),1e-10)

    def test_strict_wetting_at_zero_flow_endpoint_is_not_witness(self):
        slot,source=fixture();c=slot['case']['config'];c['geometry']['pickup_height_m']=.00995
        row,_=valve.segment(c,F(10),F(10),I(300),(I(0),I(0)),ph.coefficients(c),slot['case']['boundary'][0],F(1),F(10),F(1,10),F(0),SETTINGS)
        self.assertNotIn('wetting',row['consumer_witnesses'])

    def test_temperature_failure_is_not_safe_delivery(self):
        slot,source=fixture();c=slot['case']['config']
        row,_=valve.segment(c,F(10),F(10),I(301),(I(0),I(0)),ph.coefficients(c),slot['case']['boundary'][0],F(1),F(10),F(1,10),F(0),SETTINGS)
        self.assertEqual(row['consumer_status'],'FAIL')
        self.assertIn('temperature_high',row['consumer_witnesses'])


if __name__=='__main__':unittest.main()
