"""Small pre-matrix analytic controls for the weighted evaluation norm."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import kernel as k
import audit as a
UNIFORM=('1/2','1/2','1','1')
WEIGHTED=('1/2','1/2','1/2','3/2')


def overlap(x,y):return x[0]<=y[1] and y[0]<=x[1]


class GreenControls(unittest.TestCase):
    def test_hyperbolic_zero(self):self.assertEqual(k.hyperbolic(0),((1,1),(0,0)))
    def test_cosh_positive(self):self.assertGreater(k.hyperbolic(1)[0][0],1)
    def test_sinh_positive(self):self.assertGreater(k.hyperbolic(1)[1][0],1)
    def test_hyperbolic_identity(self):
        c,s=k.hyperbolic(1);self.assertLessEqual(c[0]**2-s[1]**2,1);self.assertGreaterEqual(c[1]**2-s[0]**2,1)
    def test_hyperbolic_refinement(self):
        for x in [F(1,100),F(1,2),1,4,16]:
            c,s=k.hyperbolic(x);ac,ass=a.cs(x)
            self.assertTrue(c[0]<=ac[0]<=ac[1]<=c[1]);self.assertTrue(s[0]<=ass[0]<=ass[1]<=s[1])
    def test_negative_argument(self):
        with self.assertRaises(ValueError):k.hyperbolic(-1)
    def test_large_argument(self):
        with self.assertRaises(ValueError):k.hyperbolic(17)
    def test_exp_zero(self):self.assertEqual(a.exp_positive(0),(1,1))
    def test_exp_control(self):
        lo,hi=a.exp_positive(1);self.assertTrue(2<lo<hi<3)
    def test_reservoir_evaluation(self):
        left,right,w=k.fundamentals(WEIGHTED,'1',1,F(0));self.assertEqual(k.divide(k.mul(left,right),w),(0,0))
    def test_interface_left_solution(self):
        first=k.fundamentals(WEIGHTED,'2',1,F(1,2));second=k.fundamentals(WEIGHTED,'2',2,F(0));self.assertTrue(overlap(first[0],second[0]))
    def test_interface_right_solution(self):
        first=k.fundamentals(WEIGHTED,'2',1,F(1,2));second=k.fundamentals(WEIGHTED,'2',2,F(0));self.assertTrue(overlap(first[1],second[1]))
    def test_transfer_interface_value(self):
        left,right,w=a.fundamental_states(WEIGHTED,'2',1,F(1,2));other=a.fundamental_states(WEIGHTED,'2',2,F(0));self.assertTrue(overlap(left[0],other[0][0]));self.assertTrue(overlap(right[0],other[1][0]))
    def test_transfer_wronskian(self):
        left,right,w=a.fundamental_states(WEIGHTED,'2',1,F(1,4));actual=a.plus(a.times(left[1],right[0]),a.times(left[0],right[1]));self.assertTrue(overlap(w,actual))
    def test_uniform_endpoint_formula(self):
        c,s=a.cs(F(2));expected=a.const(a.ratio(s,c),F(2));actual=a.point(UNIFORM,'2',2,F(1,2));self.assertTrue(overlap(actual,expected))
    def test_uniform_continuous_cover(self):
        card=k.green_card(UNIFORM,'1',8);c,s=a.cs(F(1));exact=a.ratio(s,c);lo,hi=map(F,card['G_sup_bounds']);self.assertTrue(lo<=exact[0]<=exact[1]<=hi)
    def test_audit_finer_cover(self):
        card=k.green_card(WEIGHTED,'1',8);lo,hi=map(F,card['G_sup_bounds']);al,ah=a.refined_card(WEIGHTED,'1',16);self.assertTrue(lo<=al<=ah<=hi)
    def test_cover_includes_interface(self):
        card=k.green_card(WEIGHTED,'1',8);x=a.point(WEIGHTED,'1',1,F(1,2));self.assertGreaterEqual(F(card['G_sup_bounds'][1]),x[1])
    def test_geometry_normalization(self):
        with self.assertRaises(ValueError):k.green_card(('1/2','1/2','1','2'),'1',4)
    def test_spectral_weight(self):self.assertEqual(F(k.green_card(UNIFORM,'2',4)['s']),F(1,4))
    def test_root_enclosure(self):
        lo,hi=map(F,k.sqrt_box(2));self.assertLessEqual(lo*lo,2);self.assertGreaterEqual(hi*hi,2)
    def test_root_zero(self):self.assertEqual(k.sqrt_box(0),['0','0'])
    def test_positive_energy_coefficient(self):
        c=k.green_card(UNIFORM,'1',4);self.assertGreater(2*(F(1,2)+F(c['s'])*2)*F(c['G_sup_bounds'][1]),0)
    def test_point_sampling_is_not_upper(self):self.assertIs(k.green_card(UNIFORM,'1',4)['point_grid_is_upper_bound'],False)


if __name__=='__main__':unittest.main()
