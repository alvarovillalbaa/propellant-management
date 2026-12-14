"""Authored analytic/domain controls and source-parser controls; no new data."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import kernel as k;import audit;import record
P={'maximum_bisections':48,'omega_bracket_width_rad_s':'1/10000000000'}


class SeriesControls(unittest.TestCase):
    def test_01_initial_determinant(self):self.assertEqual(k.determinant(Q(0),Q(1,4),Q(1,3),Q(2,3)),[1,1])

    def test_02_trig_zero(self):self.assertEqual(k.trig(Q(0)),[[0,0],[1,1]])

    def test_03_trig_unit_circle(self):
        for x in [Q(1,11),Q(1),Q(3,2)]:
            a,b=k.trig(x);r=[a[0]**2+b[0]**2,a[1]**2+b[1]**2];self.assertTrue(r[0]<=1<=r[1])

    def test_04_trig_domain(self):
        for x in [Q(-1),Q(8,5)]:
            with self.assertRaises(ValueError):k.trig(x)

    def test_05_cosine_independent(self):
        for x in [Q(0),Q(3,11),Q(3,2)]:
            a=k.trig(x)[1];b=audit.cosine(x);self.assertTrue(a[0]<=b[0]<=b[1]<=a[1])

    def test_06_characteristic_identity(self):
        for w,r in [(Q(1),Q(1,2)),(Q(2),Q(3,2)),(Q(4),Q(1))]:
            a=k.determinant(w,Q(1,5),Q(3,10),r);b=audit.characteristic(w,Q(1,5),Q(3,10),r);self.assertTrue(a[0]<=b[0]<=b[1]<=a[1])

    def test_07_equal_impedance_analytic(self):
        r=k.solve(Q(1,5),Q(3,10),Q(1),P);a,b=r['omega_bracket_rad_s'];pi=k.pi_bounds();self.assertTrue(a<=pi[0]<=pi[1]<=b)

    def test_08_lower_impedance_ratio_shortens_period(self):
        r=k.solve(Q(1,5),Q(3,10),Q(1,2),P);self.assertLess(r['period_interval_s'][1],2)

    def test_09_higher_impedance_ratio_lengthens_period(self):
        r=k.solve(Q(1,5),Q(3,10),Q(2),P);self.assertGreater(r['period_interval_s'][0],2)

    def test_10_time_scale(self):
        a=k.solve(Q(1,5),Q(3,10),Q(2,3),P)['omega_bracket_rad_s'];b=k.solve(Q(2,5),Q(3,5),Q(2,3),P)['omega_bracket_rad_s']
        self.assertLessEqual(max(a[0]/2,b[0]),min(a[1]/2,b[1]))

    def test_11_pi_independent(self):
        a,b=k.pi_bounds(),audit.pi_alternate();self.assertTrue(a[0]<=b[0]<=b[1]<=a[1])

    def test_12_missing_bracket_refused(self):
        with self.assertRaises(ValueError):k.solve(Q(1,5),Q(3,10),Q(1,1000000),P)

    def test_13_nonpositive_sections(self):
        for t1,t2,r in [(Q(0),Q(1),Q(1)),(Q(1),Q(-1),Q(1)),(Q(1),Q(1),Q(0))]:
            with self.assertRaises(ValueError):k.solve(t1,t2,r,P)

    def test_14_refinement_cap(self):
        with self.assertRaises(ValueError):k.solve(Q(1,5),Q(3,10),Q(1),dict(P,maximum_bisections=1))

    def test_15_literal_root_query_audit(self):
        r=k.solve(Q(1,5),Q(3,10),Q(2,3),P);self.assertEqual(audit.check_root(r,Q(1,5),Q(3,10),Q(2,3),P),len(r['queries']))

    def test_16_independent_source_parsing(self):self.assertEqual(record.pack(record.published()),record.pack(audit.parse_source()))

    def test_17_geometry_units(self):
        g=record.published()['geometry'];self.assertEqual([v['diameter_m'] for v in g],[Q(1,50),Q(2,125)]);self.assertEqual([v['length_m'] for v in g],[Q('49.3'),Q('58.9')])

    def test_18_signed_source_token(self):self.assertEqual(record.published()['tables'][2][1]['tokens'][-1],'−0.15%')

    def test_19_duplicate_JSON(self):
        with tempfile.TemporaryDirectory(prefix='ae08-series-control-') as d:
            p=Path(d)/'duplicate.json';p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):record.load(p)

    def test_20_first_record_exclusive(self):
        with tempfile.TemporaryDirectory(prefix='ae08-series-control-') as d:
            p=Path(d)/'first.json';record.write(p,{'a':Q(1,3)})
            with self.assertRaises(FileExistsError):record.write(p,{'a':Q(2,3)})
            self.assertEqual(record.load(p),{'a':'1/3'})


if __name__=='__main__':unittest.main()
