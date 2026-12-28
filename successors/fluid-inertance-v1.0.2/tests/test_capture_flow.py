import contextlib
from fractions import Fraction as F
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import study


class CaptureFlowControls(unittest.TestCase):
    def fixture(self):
        settings = dict(study.admission.load(HERE / 'protocol.json'), scheduled_rows=6, new_inertial_tails=4)
        active = {'slot_id': 'authored-workflow', 'guard_depth': 8, 'closing_duration_s_exact': '1/20',
                  'mode': 'PRESSURE_COUPLED_AREA_TAIL', 'numerical_status': 'PASS', 'response': {'final': {'outflow_kg': .01}}}
        inherited = {**active, 'closing_duration_s_exact': '0', 'mode': 'INHERITED_PARENT_SCALARS'}
        admitted = ([{'slot_id': active['slot_id']}], [{'slot_id': active['slot_id'], 'guard_depth': 8}], [], [active, inherited], None, None)
        return settings, SimpleNamespace(checked=lambda: admitted)

    def test_progress_serialization_completes_all_scheduled_rows(self):
        settings, admission = self.fixture(); output = io.StringIO()
        def one(slot, guard, parent, ratio, hydraulic, config):
            return {**study.descriptor(parent, ratio), 'mode': 'INERTIAL_COLUMN_TAIL', 'numerical_status': 'PASS'}
        with patch.object(study, 'checked', return_value=settings), patch.object(study, 'admission', admission), patch.object(study, 'one', one), contextlib.redirect_stdout(output):
            result = study.capture('authored-control')
        self.assertEqual(result['status'], 'PASS'); self.assertEqual(len(result['rows']), 6)
        self.assertEqual(result['counts']['inertial_tails'], 4)
        self.assertEqual(json.loads(output.getvalue())['rows_retained'], 5)

    def test_backend_errors_are_retained_without_dropping_rows(self):
        settings, admission = self.fixture(); output = io.StringIO()
        with patch.object(study, 'checked', return_value=settings), patch.object(study, 'admission', admission), patch.object(study, 'one', side_effect=ValueError('authored failure')), contextlib.redirect_stdout(output):
            result = study.capture('authored-control')
        self.assertEqual(result['status'], 'FAIL'); self.assertEqual(len(result['rows']), 6)
        self.assertEqual(sum(r['mode'] == 'RETAINED_NUMERICAL_OR_DOMAIN_ERROR' for r in result['rows']), 4)
        self.assertEqual(json.loads(output.getvalue())['rows_retained'], 5)

    def test_physical_settings_are_identical_to_the_resolution_parent(self):
        old = study.admission.load(HERE.parent / 'fluid-inertance-v1.0.1/protocol.json')
        new = study.admission.load(HERE / 'protocol.json')
        allowed = {'version', 'registration'}
        self.assertEqual({k: v for k, v in old.items() if k not in allowed}, {k: v for k, v in new.items() if k not in allowed})


if __name__ == '__main__': unittest.main()
