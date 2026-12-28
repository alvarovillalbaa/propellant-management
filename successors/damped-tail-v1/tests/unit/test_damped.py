"""T1 identities and T2 mixed-boundary/oscillator decay controls."""
from fractions import Fraction as Q
import math
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
import audit
import kernel
import record
import source


def fixture(sign=1):
    geo = {'t1':'1/2','t2':'1/2','Z1':'1','Z2':'1'}
    sections = []
    for j in range(2):
        sections.append({'section':j+1, 'length':'1/2', 'Z':'1', 'cells':[
            {'start':'0','end':'1/2','p':[str(Q(j, 2)), '1', '0'],
             'Q':[str(sign*(1-Q(j, 2))), str(-sign), '0']}]})
    body = {'state_id':'fixture','profile_id':'fixture','point_id':'fixture','actual_geometry':geo,
        'actual_inertance':'1','sections':sections,'energy':'1/3','energy_fraction':'2/3','time':'0'}
    row = {k: body[k] for k in ['state_id','profile_id','point_id','actual_geometry']}
    row.update(energy='1/3',gradient_energy='1',closure_witness={'closure_time':'0'})
    return row, body


def state(sign=1):
    r, b = fixture(sign)
    return kernel.field_state(r, b)


def modal(t, kappa, a0, b0):
    w = math.pi/2
    disc = w*w-kappa*kappa/4
    if abs(disc) < 1e-12:
        c, s = 1, t
    elif disc > 0:
        r = math.sqrt(disc)
        c, s = math.cos(r*t), math.sin(r*t)/r
    else:
        r = math.sqrt(-disc)
        c, s = math.cosh(r*t), math.sinh(r*t)/r
    factor = math.exp(-kappa*t/2)
    return factor*((c+kappa*s/2)*a0+w*s*b0), factor*(-w*s*a0+(c-kappa*s/2)*b0)


class DampedTests(unittest.TestCase):
    def test_energy_partition(self):
        s = state()
        self.assertEqual(s['energy'], Q(1, 3))
        self.assertEqual(s['pressure_energy_at_closure'], Q(1, 6))
        self.assertEqual(s['flow_energy_at_closure'], Q(1, 6))

    def test_gradient(self):
        self.assertEqual(state()['gradient_energy'], 1)

    def test_cross_integral_sign(self):
        self.assertEqual(state()['pressure_flow_cross'], Q(1, 2))
        self.assertEqual(state(-1)['pressure_flow_cross'], Q(-1, 2))

    def test_half_energy_normalization(self):
        r, b = fixture()
        b['energy'] = '2/3'
        with self.assertRaises(ValueError):
            kernel.field_state(r, b)

    def test_oriented_geometry(self):
        s = state()
        self.assertEqual((s['inertance_J'],s['pressure_weight_H'],s['primitive_Poincare_D']), (1,1,Q(1,2)))

    def test_complete_quadrature_parity(self):
        r, b = fixture()
        a, G = audit.field_state(r, b, [Q(0),Q(1),Q(3)])
        self.assertEqual(a, state())
        self.assertEqual(G, {Q(0):Q(1),Q(1):Q(5,3),Q(3):Q(4)})

    def test_direct_generator_with_negative_cross(self):
        r, b = fixture(-1)
        s, gs = audit.field_state(r, b, [Q(0),Q(1),Q(3)])
        for k in gs:
            self.assertEqual(gs[k], s['gradient_energy']+k*s['pressure_flow_cross']+k*k*s['flow_energy_at_closure'])

    def test_convex_generator_endpoints(self):
        s = state(-1)
        e = kernel.envelope(s,[0,10])
        for i in range(101):
            k = Q(i,10)
            self.assertLessEqual(s['gradient_energy']+k*s['pressure_flow_cross']+k*k*s['flow_energy_at_closure'],e['initial_generator_energy_upper'])

    def test_rate_endpoint_minimum(self):
        s = state()
        e = kernel.envelope(s,[Q(1,100),10])
        for i in range(1,1001):
            k = Q(i,100)
            self.assertGreaterEqual(k/(2+k*k*s['primitive_Poincare_D']),e['delta_lower'])

    def test_lyapunov_equivalence(self):
        D=Q(1,2)
        for k in [Q(1,100),Q(1),Q(2),Q(10),Q(1000)]:
            delta=k/(2+k*k*D)
            self.assertLess(delta*delta*D,Q(1,4))

    def test_lyapunov_dissipation_quadratic(self):
        for k in [.01,.1,1,10]:
            D=.5
            delta=k/(2+k*k*D)
            for P in [0,.1,1,10]:
                for K in [0,.1,1,10]:
                    rhs=-delta*P-(k-delta)*K+delta*k*math.sqrt(D*P*K)
                    self.assertLessEqual(rhs,-delta*(P+K)/2+1e-12)

    def test_modal_energy_decay(self):
        for kappa in [.01,.1,1,math.pi,10]:
            delta=kappa/(2+kappa*kappa*.5)
            rho=2*delta/3
            for t in [0,.1,1,5,10]:
                a,b=modal(t,kappa,.7,-.2)
                E=(a*a+b*b)/4
                self.assertLessEqual(E,3*math.exp(-rho*t)*(.7*.7+.2*.2)/4+1e-12)

    def test_modal_pressure_bound(self):
        w=math.pi/2
        for kappa in [.01,.1,1,math.pi,10]:
            E0=(.7*.7+.2*.2)/4
            G0=((w*(-.2))**2+(-w*.7-kappa*(-.2))**2)/4
            B=12*(G0+kappa*kappa*E0)
            rho=2*kappa/(3*(2+kappa*kappa*.5))
            for t in [0,.1,1,5,10]:
                a,b=modal(t,kappa,.7,-.2)
                self.assertLessEqual(a*a,B*math.exp(-rho*t)+1e-12)

    def test_virial_damped_sign(self):
        w=math.pi/2
        a,b,k=.7,-.2,.3
        V=-a*b/(2*w)
        ap,bp=w*b,-w*a-k*b
        derivative=-(ap*b+a*bp)/(2*w)
        self.assertAlmostEqual(derivative,(a*a-b*b)/2-k*V)

    def test_positive_card_exact_secondary_envelope(self):
        r,b=fixture()
        s,G=audit.field_state(r,b,[Q(1,100),Q(1,10)])
        self.assertEqual(kernel.envelope(s,[Q(1,100),Q(1,10)]),audit.envelope(s,G,[Q(1,100),Q(1,10)]))

    def test_dyadic_strict_equality_boundary(self):
        s=state()
        proof=kernel.envelope(s,[1,1])
        proof.update(pressure_squared_exponential_prefactor=Q(4),energy_decay_rate_lower=Q(1))
        out=kernel.tail(s,proof,1,100)
        self.assertEqual(out['sufficient_dyadic_step'],3)
        self.assertEqual(out['sufficient_elapsed_time'],3)
        self.assertEqual(out['tail_pressure_squared_upper'],Q(1,2))

    def test_dyadic_zero_step(self):
        s=state()
        p=kernel.envelope(s,[1,1])
        p['pressure_squared_exponential_prefactor']=Q(1,2)
        self.assertEqual(kernel.tail(s,p,1,100)['sufficient_dyadic_step'],0)

    def test_independent_search(self):
        s=state()
        p=kernel.envelope(s,[Q(1,100),Q(1,10)])
        for c in [Q(1,1000),Q(1,10),Q(1),Q(100)]:
            self.assertEqual(kernel.tail(s,p,c,100),audit.cap_proof(s,p,c,100))

    def test_positive_rate_zero_cap(self):
        s=state()
        self.assertEqual(kernel.tail(s,kernel.envelope(s,[1,2]),0,100)['status'],'NO_IDENTICALLY_ZERO_FUTURE_TAIL')

    def test_zero_state(self):
        s=state()
        for k in ['energy','pressure_energy_at_closure','flow_energy_at_closure','gradient_energy','pressure_flow_cross']:
            s[k]=Q(0)
        p=kernel.envelope(s,[1,2])
        self.assertEqual(p['pressure_squared_exponential_prefactor'],0)
        self.assertEqual(kernel.tail(s,p,0,0)['status'],'IDENTICALLY_ZERO')

    def test_lossless_recurrence_retained(self):
        s=state()
        self.assertEqual(kernel.tail(s,kernel.envelope(s,[0,0]),Q(1,10),100)['status'],'LOSSLESS_RECURRENT_CAP_VIOLATION')

    def test_lossless_upper_retained(self):
        s=state()
        self.assertEqual(kernel.tail(s,kernel.envelope(s,[0,0]),1,1)['status'],'LOSSLESS_ALL_TIME_CAP_CERTIFIED')

    def test_lossless_unresolved(self):
        s=state()
        self.assertEqual(kernel.tail(s,kernel.envelope(s,[0,0]),1,100)['status'],'LOSSLESS_EVENTUAL_CAP_UNRESOLVED')

    def test_zero_rate_family_no_false_uniform_decay(self):
        s=state()
        p=kernel.envelope(s,[0,1])
        self.assertEqual(p['energy_decay_rate_lower'],0)
        self.assertEqual(kernel.tail(s,p,1,1)['status'],'MIXED_RATE_EVENTUAL_CAP_UNRESOLVED')

    def test_zero_rate_member_obstruction(self):
        s=state()
        p=kernel.envelope(s,[0,1])
        self.assertEqual(kernel.tail(s,p,Q(1,10),100)['status'],'MIXED_RATE_EVENTUAL_CAP_REFUTED_BY_LOSSLESS_MEMBER')

    def test_odd_partition_refused(self):
        r,b=fixture()
        b['sections'][1]['cells'][0]['start']='1/10'
        with self.assertRaises(ValueError):
            kernel.field_state(r,b)

    def test_boundary_refused(self):
        r,b=fixture()
        b['sections'][1]['cells'][0]['Q']=['1','0','0']
        with self.assertRaises(ValueError):
            kernel.field_state(r,b)

    def test_false_friction_domain(self):
        for rates in [[-1,0],[2,1]]:
            with self.assertRaises(ValueError):
                kernel.envelope(state(),rates)

    def test_source_metadata_admission(self):
        recurrence,pressure=source.accepted()
        self.assertEqual((len(recurrence['points']),len(pressure),len(recurrence['point_caps'])),(850,850,3400))

    def test_one_actual_nonzero_field_admission(self):
        recurrence, pressure=source.accepted()
        row=next(r for r in recurrence['points'] if Q(r['energy'])>0)
        old=pressure[row['state_id']]
        body=source.field(row)
        primary=kernel.field_state(old,body)
        secondary, G=audit.field_state(old,body,[Q(0),Q(1,10),Q(1)])
        self.assertEqual(primary,secondary)
        for k in G:
            self.assertEqual(G[k],primary['gradient_energy']+k*primary['pressure_flow_cross']+k*k*primary['flow_energy_at_closure'])

    def test_protocol_cohort(self):
        p=record.load(HERE/'protocol.json')
        self.assertEqual((len(p['friction_cards']),len(p['pressure_caps'])),(4,4))
        self.assertEqual(p['dyadic_search_cap'],4096)

    def test_strict_json(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":1,"x":2}')


if __name__=='__main__':
    unittest.main()
