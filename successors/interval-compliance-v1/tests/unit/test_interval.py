"""Distinct analytic balances,oscillators and directed-arithmetic identities."""
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from arithmetic import I,pi,trig
import physics as p

class TestInterval(unittest.TestCase):
    def test_01_exact_fraction_add(self):self.assertTrue((I(F(1,7))+I(F(2,7))).contains(F(3,7)))
    def test_02_signed_product(self):
        x=I(-2,3)*I(-4,5);self.assertEqual(x.dump(),['-12','15'])
    def test_03_square_through_zero(self):self.assertEqual(I(-2,3).square().dump(),['0','9'])
    def test_04_division_through_zero_refused(self):
        with self.assertRaises(ValueError):I(1)/I(-1,1)
    def test_05_negation_preserves_long_decimal(self):
        text='1.'+'23456789'*8;x=I(text);self.assertEqual((-x).hi.copy_abs(),x.lo)
    def test_06_log_exp_inverse(self):
        x=I(F(7,5));self.assertTrue(x.ln().exp().contains(F(7,5)))
    def test_07_sqrt_contains_rational(self):self.assertTrue(I(F(4,9)).sqrt().contains(F(2,3)))
    def test_08_Machin_tangent_identity(self):
        x,y=F(1,5),F(1,239);t=4*x*(1-x*x)/(1-6*x*x+x**4);self.assertEqual((t-y)/(1+t*y),1)
    def test_09_pi_digits(self):
        known=F('3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679');self.assertTrue(pi().contains(known))
    def test_10_trig_zero_identities(self):self.assertEqual(trig(I(0)).dump(),['0','0']);self.assertEqual(trig(I(0),True).dump(),['1','1'])
    def test_11_trig_pi_over_six(self):self.assertTrue(trig(pi()/6).contains(F(1,2)))
    def test_12_trig_short_phase_guard(self):
        with self.assertRaises(ValueError):trig(I(3))
    def test_13_oscillator_equilibrium(self):
        w=I(4);a=I(F(1,5));b=(w.square()-a.square()).sqrt();eta,v=p.oscillate([I(F(1,100)),I(0)],(w,a,b),F(1,100),F(1,10));self.assertTrue(eta.contains(F(1,100)));self.assertTrue(v.contains(0))
    def test_14_zero_damping_cosine(self):
        eta,v=p.oscillate([I(1),I(0)],(I(1),I(0),I(1)),0,F(1,2));self.assertLess(abs(float(eta.lo)-math.cos(.5)),1e-15)
    def test_15_oscillator_semigroup(self):
        coef=(I(3),I(F(3,20)),(I(9)-I(F(3,20)).square()).sqrt());a=p.oscillate([I(F(1,100)),I(0)],coef,F(-1,100),F(1,10));b=p.oscillate(a,coef,F(-1,100),F(1,10));direct=p.oscillate([I(F(1,100)),I(0)],coef,F(-1,100),F(1,5));self.assertTrue(all(x.lo<=y.hi and y.lo<=x.hi for x,y in zip(b,direct)))
    def test_16_constant_temperature_outflow(self):
        o=p.thermal(F(10),I(300),F(1),0,0,290,4,F(1,10));self.assertTrue(o['temperature'].contains(300));self.assertTrue(o['outflow_enthalpy'].contains(120));self.assertTrue(o['energy_residual'].contains(0))
    def test_17_no_flow_linear_heating(self):
        o=p.thermal(F(10),I(300),F(0),100,0,290,4,F(1,10));self.assertTrue(o['temperature'].contains(F(1201,4)));self.assertTrue(o['net_heat'].contains(10))
    def test_18_no_flow_cooling(self):
        o=p.thermal(F(10),I(300),F(0),0,4,290,4,F(1,10));expected=290+10*math.exp(-.01);self.assertLess(abs(float(o['temperature'].lo)-expected),1e-12);self.assertTrue(o['energy_residual'].contains(0))
    def test_19_variable_mass_heating_identity(self):
        o=p.thermal(F(10),I(300),F(1),100,0,290,4,F(1,10));expected=300-25*math.log(.99);self.assertLess(abs(float(o['temperature'].lo)-expected),1e-12);self.assertTrue(o['energy_residual'].contains(0))
    def test_20_variable_mass_cooling_power(self):
        o=p.thermal(F(10),I(300),F(1),0,4,290,4,F(1,10));self.assertTrue(o['temperature'].contains(F('299.9')));self.assertTrue(o['energy_residual'].contains(0))
    def test_21_thermal_monotone_hull(self):
        o=p.thermal(F(10),I(300),F(1),100,0,290,4,F(1,10));self.assertEqual(o['temperature_range'].lo,I(300).lo);self.assertEqual(o['temperature_range'].hi,o['temperature'].hi)
    def test_22_nonpositive_mass_refused(self):
        with self.assertRaises(ValueError):p.thermal(F(1),I(300),F(1),0,0,290,4,F(2))
    def test_23_positive_budget_guard(self):
        with self.assertRaises(ValueError):p.interval({},1,1,I(300),(I(0),I(0)),(),{},0,F(1,10),0,0)
    def test_24_strict_wetting(self):self.assertEqual(p.classify({'wetting':I(0)},{},('wetting',)),'INDETERMINATE');self.assertEqual(p.classify({'wetting':I(1)},{},('wetting',)),'PASS')
    def test_25_witness_dominates_cell_hull(self):self.assertEqual(p.classify({'pressure':I(-1,1)},{'pressure':{'time':'1/2'}}),'FAIL')
    def test_26_negative_outflow_refused(self):
        with self.assertRaises(ValueError):p.thermal(F(10),I(300),F(-1),0,0,290,4,F(1,10))
    @staticmethod
    def toy_config(height,pickup):
        return {'geometry':{'length_m':1,'width_m':1,'height_m':str(height),'pickup_height_m':str(pickup)},'fluid':{'density_kg_m3':1,'heat_capacity_J_kgK':4,'temperature_range_K':[288,303],'pressure_range_Pa_abs':[90000,130000]},'consumer':{'minimum_pressure_Pa_abs':90000,'temperature_range_K':[290,300]},'plenum_pressure_Pa_abs':100000,'resistance_Pa_s2_kg2':1,'UA_W_K':0}
    @staticmethod
    def toy_boundary():return {'demand_kg_s':0,'acceleration_x_m_s2':0,'heat_W':0,'ambient_temperature_K':295}
    def test_27_interior_wetting_failure_despite_passing_endpoints(self):
        cfg=self.toy_config(20,F(181,20));out,_,_=p.interval(cfg,F(10),F(10),I(295),(I(0),I(-1)),(I(1),I(0),I(1)),self.toy_boundary(),0,F(2),16,0)
        self.assertTrue(all(F(v['consumer']['wetting'][0])>0 for v in out['endpoint_margins']));self.assertEqual(out['consumer_status'],'FAIL');self.assertIn('wetting',out['consumer_witnesses'])
    def test_28_interior_domain_failure_despite_passing_endpoints(self):
        cfg=self.toy_config(F(38,3),1);out,_,_=p.interval(cfg,F(19,3),F(19,3),I(295),(I(0),I(1)),(I(1),I(0),I(1)),self.toy_boundary(),0,F(2),16,0)
        self.assertTrue(all(F(v['domain']['linear_slosh'][0])>=0 for v in out['endpoint_margins']));self.assertEqual(out['domain_status'],'FAIL');self.assertIn('linear_slosh',out['domain_witnesses'])
    def test_29_RK4_separate_heating_and_oscillator(self):
        from control import replay
        cfg=self.toy_config(20,1);cfg.update(fill_fraction=.5,initial_temperature_K=295.,damping_ratio=0.)
        cfg['geometry'].update(length_m=1.,width_m=1.,height_m=20.,pickup_height_m=1.)
        cfg['fluid'].update(density_kg_m3=1.,heat_capacity_J_kgK=4.)
        boundary=self.toy_boundary();boundary.update(acceleration_x_m_s2=.01,heat_W=100.)
        case={'config':cfg,'sample_period_s':.1,'boundary':[boundary]};out=replay(case,[{'flow_kg_s':0.}],128)[0]
        omega=math.sqrt(9.80665*math.pi*math.tanh(10*math.pi));target=-.01/(2*9.80665)
        self.assertLess(abs(float(out['temperature_K'])-295.25),1e-10)
        self.assertLess(abs(float(out['eta_m'])-target*(1-math.cos(omega*.1))),1e-12)
        self.assertLess(abs(float(out['net_heat_J'])-10.),1e-11)
    def test_30_RK4_variable_mass_cooling(self):
        from control import replay
        cfg=self.toy_config(20,1);cfg.update(fill_fraction=.5,initial_temperature_K=300.,damping_ratio=0.,UA_W_K=4.)
        cfg['geometry'].update(length_m=1.,width_m=1.,height_m=20.,pickup_height_m=1.)
        cfg['fluid'].update(density_kg_m3=1.,heat_capacity_J_kgK=4.)
        boundary=self.toy_boundary();boundary.update(ambient_temperature_K=290.)
        out=replay({'config':cfg,'sample_period_s':.1,'boundary':[boundary]},[{'flow_kg_s':1.}],128)[0]
        self.assertLess(abs(float(out['temperature_K'])-299.9),1e-10)
        self.assertLess(abs(float(out['net_heat_J'])+3.98),1e-10)

if __name__=='__main__':unittest.main()

