from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import common
import line
import audit

def record(gamma):return common.unpack(common.pack(line.solve(Q(gamma))))

class WaveTests(unittest.TestCase):
    def test_instantaneous_first_wave(self):self.assertEqual(line.fields(0,1,0),(Q(1),Q(0)))

    def test_reservoir_reflection_is_negative(self):self.assertEqual(line.fields(3,1,0),(Q(-1),Q(0)))

    def test_instantaneous_period_is_four(self):
        for at in (Q(0),Q(1,2),Q(2),Q(7,2)):self.assertEqual(line.fields(at+4,1,0),line.fields(at,1,0))

    def test_right_continuous_front_value(self):
        self.assertEqual(line.backward(Q(2),0),-1);self.assertEqual(line.backward(Q(2)-Q(1,1000),0),1)

    def test_reservoir_pressure_is_fixed(self):
        for at in (0,Q(1,4),1,2,3,4,5):self.assertEqual(line.fields(at,0,Q(1))[0],0)

    def test_valve_flow_is_prescribed(self):
        for at in (0,Q(1,4),1,2,3,4,5):self.assertEqual(line.fields(at,1,Q(3))[1],1-line.removed(at,Q(3)))

    def test_initial_energy_is_counted(self):self.assertEqual(line.spatial(0,Q(1))[1],1)

    def test_instantaneous_closure_keeps_initial_energy(self):
        self.assertEqual(line.spatial(Q(7,4),0)[1],1)

    def test_quick_linear_close_retains_two_thirds(self):self.assertEqual(line.spatial(1,1)[1],Q(2,3))

    def test_exact_duration_cancels_residual_only(self):
        r=line.solve(4);self.assertEqual(r['residual_energy_fraction'],0);self.assertEqual(r['peak_abs_valve_pressure'],Q(1,2))

    def test_adjacent_duration_keeps_wave_energy(self):self.assertEqual(line.spatial(3,3)[1],Q(2,27))

    def test_slow_prescribed_flow_peak(self):self.assertEqual(line.solve(5)['peak_abs_valve_pressure'],Q(2,5))

    def test_same_inertance_different_transit_changes_scale(self):
        ratios=[Q(1,4),Q(1),Q(4)];peaks=[min(1,2*t)/t for t in ratios]
        self.assertEqual(peaks,[Q(2),Q(1),Q(1,4)])

    def test_invalid_space_denied(self):
        with self.assertRaises(ValueError):line.fields(0,Q(3,2),1)

    def test_negative_closure_denied(self):
        with self.assertRaises(ValueError):line.solve(-1)

class IndependentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.row=record(1)

    def test_delay_recurrence_and_shift_mesh_agree(self):
        r=audit.inspect_case(self.row,Q(1),[8,16]);self.assertEqual(len(r['mesh_checks']),2)

    def test_instantaneous_mesh_keeps_fronts(self):audit.inspect_case(record(0),Q(0),[8])

    def test_wrong_spatial_coefficient_rejected(self):
        r=deepcopy(self.row);r['snapshots'][1]['spatial_cells'][0]['pressure'][1]+=1
        with self.assertRaises(AssertionError):audit.inspect_case(r,Q(1),[])

    def test_missing_time_cell_rejected(self):
        r=deepcopy(self.row);r['boundary_cells'].pop()
        with self.assertRaises(AssertionError):audit.inspect_case(r,Q(1),[])

    def test_missing_snapshot_rejected(self):
        r=deepcopy(self.row);r['snapshots'].pop()
        with self.assertRaises(AssertionError):audit.inspect_case(r,Q(1),[])

    def test_wrong_energy_rejected(self):
        r=deepcopy(self.row);r['snapshots'][1]['energy_fraction']+=1
        with self.assertRaises(AssertionError):audit.inspect_case(r,Q(1),[])

    def test_replacing_negative_echo_rejected(self):
        r=record(0);r['boundary_cells'][1]['valve_pressure']=[Q(0),Q(0)]
        with self.assertRaises(AssertionError):audit.inspect_case(r,Q(0),[])

    def test_wrong_terminal_front_value_rejected(self):
        r=record(0);r['backward_right_at_horizon']=-1
        with self.assertRaises(AssertionError):audit.inspect_case(r,Q(0),[])

    def test_duplicate_json_key_denied(self):
        with self.assertRaises(ValueError):common.pairs([('a',1),('a',2)])

if __name__=='__main__':unittest.main()
