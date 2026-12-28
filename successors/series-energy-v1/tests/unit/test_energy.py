"""T1 exact wave/energy identities and T2 small authored acoustic cards."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import fields
import audit


class Energy(unittest.TestCase):
    def energy(self,gamma,time,card=(Q(1,2),Q(1,2),Q(1),Q(1))):
        c,d=fields.histories(*card,max(Q(8),time))
        return fields.spatial(*card,gamma,c,d,time)
    def test_initial_base_energy(self):
        _,r=self.energy(Q(1),Q(0)); self.assertEqual(r['total_model_energy'],'1/2')
        self.assertEqual(r['perturbation_energy'],'0'); self.assertEqual(r['base_cross_term'],'0')
    def test_uniform_instantaneous_stop_conserves_energy(self):
        for t in [Q(0),Q(1,2),Q(1),Q(2),Q(4),Q(7)]:
            self.assertEqual(self.energy(Q(0),t)[1]['total_model_energy'],'1/2')
    def test_perturbation_energy_is_not_total_energy(self):
        _,r=self.energy(Q(0),Q(2))
        self.assertEqual((r['total_model_energy'],r['base_cross_term'],r['perturbation_energy']),('1/2','-2','2'))
    def test_four_transit_uniform_ramp_cancels_residual(self):
        for t in [Q(4),Q(5),Q(6),Q(8)]: self.assertEqual(self.energy(Q(4),t)[1]['total_model_energy'],'0')
    def test_two_transit_uniform_residual(self):
        self.assertEqual(self.energy(Q(2),Q(2))[1]['total_model_energy'],'1/6')
    def test_one_transit_uniform_residual(self):
        self.assertEqual(self.energy(Q(1),Q(1))[1]['total_model_energy'],'1/3')
    def test_early_nonuniform_ramp_work(self):
        card=(Q(2,5),Q(3,5),Q(3,2),Q(2,3)); gamma=Q(1,10)
        expected=Q(1,2)-card[3]*gamma/6
        for t in [gamma,gamma+1,gamma+4]: self.assertEqual(Q(self.energy(gamma,t,card)[1]['total_model_energy']),expected)
    def test_reversal_changes_early_residual_at_fixed_inertance(self):
        card=(Q(2,5),Q(3,5),Q(3,2),Q(2,3)); reverse=(card[1],card[0],card[3],card[2]); gamma=Q(1,10)
        a=Q(self.energy(gamma,gamma,card)[1]['total_model_energy']); b=Q(self.energy(gamma,gamma,reverse)[1]['total_model_energy'])
        self.assertEqual(a-b,(card[2]-card[3])*gamma/6)
    def test_interface_events_not_pruned_by_next_valve_arrival(self):
        c,d=fields.histories(Q(2,5),Q(3,5),Q(3,2),Q(2,3),Q(4))
        self.assertIn(Q(19,5),[t for t,v in c]); self.assertGreater(Q(19,5)+Q(3,5),4)
    def test_independent_queue_matches_small_authored_cards(self):
        for card in [(Q(1,2),Q(1,2),Q(1),Q(1)),(Q(2,5),Q(3,5),Q(3,2),Q(2,3))]:
            c,d=fields.histories(*card,Q(5)); x,y,n=audit.histories(*card,Q(5))
            self.assertEqual((c,d),(x,y)); self.assertGreater(n,0)
    def test_coincident_matched_impedance_arrivals(self):
        c,d=fields.histories(Q(1,2),Q(1,2),Q(1),Q(1),Q(4))
        self.assertEqual(c,[(Q(1,2),Q(1)),(Q(5,2),Q(-1))])
        self.assertEqual(d,[(Q(3,2),Q(-1)),(Q(7,2),Q(1))])
    def test_spatial_partitions_cover_both_sections(self):
        sections,_=self.energy(Q(1),Q(7,3))
        for section in sections:
            cells=section['cells']; self.assertEqual(cells[0]['start'],'0'); self.assertEqual(cells[-1]['end'],section['travel_length'])
            self.assertTrue(all(a['end']==b['start'] for a,b in zip(cells,cells[1:])))
    def test_nonpositive_card_refused(self):
        with self.assertRaises(ValueError): fields.histories(Q(0),Q(1),Q(1),Q(1),Q(4))
    def test_negative_closure_refused(self):
        with self.assertRaises(ValueError): fields.closure(Q(1),Q(-1))
    def test_step_sides_and_ramp_endpoints(self):
        self.assertEqual(fields.closure(Q(0),Q(0),True)[0],0); self.assertEqual(fields.closure(Q(0),Q(0))[0],1)
        self.assertEqual(fields.closure(Q(1,2),Q(1)),(Q(1,2),Q(1)))
        self.assertEqual(fields.closure(Q(1),Q(1))[0],1)
    def test_ramp_contraction_on_authored_snapshots(self):
        card=(Q(2,5),Q(3,5),Q(3,2),Q(2,3))
        for gamma in [Q(1,4),Q(2),Q(4)]:
            for t in [gamma/2,gamma,gamma+4]:
                e=Q(self.energy(gamma,t,card)[1]['total_model_energy'])
                self.assertLessEqual(e,Q(1,2)); self.assertGreaterEqual(e,0)


if __name__=='__main__': unittest.main()
