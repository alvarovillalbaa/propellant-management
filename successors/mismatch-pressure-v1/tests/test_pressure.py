import copy
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import audit
import kernel
import record


def fixture():
    g=dict(t1='1/2',t2='1/2',Z1='1',Z2='1',total_transit='1',ratio='1',split='1/2')
    row=dict(state_id='control',profile_id='control:BOX',point_id='control',actual_geometry=g,residual_energy_fraction='1/3',mismatch_pressure_bound=False,field_binding={})
    sections=[dict(section=i+1,length='1/2',Z='1',cells=[dict(start='0',end='1/2',p=[str(F(i,2)),'1','0'],Q=['0','0','0'])]) for i in range(2)]
    body=dict(state_id='control',profile_id='control:BOX',point_id='control',actual_geometry=g,sections=sections,energy='1/6',energy_fraction='1/3',actual_inertance='1',time='4')
    return row,body


class Pressure(unittest.TestCase):
    def test_constant_integral(self):self.assertEqual(kernel.square_integral([F(3)],F(1),F(2)),9)
    def test_quadratic_integral(self):self.assertEqual(kernel.square_integral([F(0),F(0),F(1)],F(0),F(1)),F(1,5))
    def test_quadratic_interior_max(self):self.assertEqual(kernel.maximum([F(0),F(2),F(-1)],F(0),F(2)),(F(1),F(1)))
    def test_negative_interior_max(self):self.assertEqual(kernel.maximum([F(0),F(-2),F(1)],F(0),F(2)),(F(1),F(1)))
    def test_exact_square_root(self):self.assertEqual(kernel.root(F(9,16)),(F(3,4),F(3,4)))
    def test_exact_fourth_root(self):self.assertEqual(kernel.root(F(81,256),4),(F(3,4),F(3,4)))
    def test_zero_root(self):self.assertEqual(kernel.root(F(0),4),(F(0),F(0)))
    def test_irrational_fourth_root(self):
        a,b=kernel.root(F(2),4,64);self.assertLessEqual(a**4,2);self.assertGreaterEqual(b**4,2);self.assertEqual(b-a,F(1,1<<64))
    def test_negative_root_refused(self):
        with self.assertRaises(AssertionError):kernel.root(F(-1))
    def test_hyperbolic_origin(self):self.assertEqual(kernel.cs(F(0)),((F(1),F(1)),(F(0),F(0))))
    def test_hyperbolic_independent_enclosure(self):
        for x in [F(1,16),F(1),F(16)]:
            for primary,check in zip(kernel.cs(x),audit.hyper(x),strict=True):self.assertLessEqual(primary[0],check[0]);self.assertGreaterEqual(primary[1],check[1])
    def test_hyperbolic_domain(self):
        with self.assertRaises(AssertionError):kernel.cs(F(17))
    def test_uniform_kernel(self):
        c=kernel.green(('1/2','1/2','1','1'),'1');lo,hi=[float(F(x)) for x in c['G_sup_bounds']];self.assertAlmostEqual((lo+hi)/2,math.tanh(1),14)
    def test_left_interior_branch(self):self.assertEqual(kernel.green(('1/2','1/2','4/3','2/3'),'16')['left_branch'],'INTERIOR_MAXIMUM')
    def test_left_endpoint_branch(self):self.assertEqual(kernel.green(('1/2','1/2','2/3','4/3'),'16')['left_branch'],'INTERFACE_MAXIMUM')
    def test_independent_kernel_maxima(self):
        for g,k in [(('1/2','1/2','4/3','2/3'),'4'),(('1/2','1/2','2/3','4/3'),'16'),(('1/4','3/4','2','2/3'),'1/16')]:
            c=kernel.green(g,k);branch,box=audit.kernel_interval(g,k);lo,hi=map(F,c['G_sup_bounds']);self.assertEqual(c['left_branch'],branch);self.assertLessEqual(lo,box[0]);self.assertLessEqual(box[1],hi)
    def test_kernel_nonunit_transit(self):
        c=kernel.green(('1','1','1/2','1/2'),'1');lo,hi=[float(F(x)) for x in c['G_sup_bounds']];self.assertAlmostEqual((lo+hi)/2,math.tanh(1)/4,14)
    def test_geometry_refusal(self):
        with self.assertRaises(AssertionError):kernel.green(('1','1','1','1'),'1')
    def test_field_known_invariants(self):
        row,body=fixture();d=kernel.field_state(row,body);self.assertEqual((d['energy'],d['gradient_energy'],d['closure_pressure_max']),('1/6','1/2','1'))
    def test_independent_field_quadrature(self):
        row,body=fixture();self.assertEqual(kernel.field_state(row,body),audit.field_values(row,body))
    def test_interior_jump_refused(self):
        row,body=fixture();body['sections'][1]['cells'][0]['p'][0]='1/3'
        with self.assertRaises(AssertionError):kernel.field_state(row,body)
    def test_reservoir_trace_refused(self):
        row,body=fixture();body['sections'][0]['cells'][0]['p'][0]='1'
        with self.assertRaises(ValueError):audit.field_values(row,body)
    def test_valve_flow_refused(self):
        row,body=fixture();body['sections'][1]['cells'][0]['Q'][1]='1'
        with self.assertRaises(ValueError):audit.field_values(row,body)
    def test_partition_gap_refused(self):
        row,body=fixture();body['sections'][0]['cells'][0]['start']='1/10'
        with self.assertRaises(AssertionError):kernel.field_state(row,body)
    def test_energy_only_does_not_bound_pressure(self):
        for n in [2,4,8]:
            n=F(n);width=1/(n*n);energy=n*n*width/3;gradient=n*n/width
            self.assertEqual(energy,F(1,3));self.assertEqual(gradient,n**4)
    def test_equal_cap_fourth_power(self):
        row,body=fixture();state=kernel.field_state(row,body);cards=[kernel.green(('1/2','1/2','1','1'),'1')]*9
        d=kernel.pressure(row,state,cards,['1','0']);self.assertEqual(d['cap_decisions'],['CERTIFIED_ALL_TIME_AFTER_CLOSURE','REFUTED_AT_CLOSURE'])
    def test_duplicate_json_refused(self):
        with self.assertRaises(ValueError):record.decode('{"x":1,"x":2}')
    def test_audit_negative_root_refused(self):
        with self.assertRaises(ValueError):audit.square_root(F(-1))


if __name__=='__main__':unittest.main()
