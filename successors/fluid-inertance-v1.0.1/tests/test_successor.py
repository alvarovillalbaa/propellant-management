import ast
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import study
import shared
sys.path.insert(0, str(shared.PARENT / 'tests'))
from test_column import fixture


class ResolutionControls(unittest.TestCase):
    def test_only_registered_numerical_resolution_changes(self):
        before = study.admission.load(shared.PARENT / 'protocol.json')
        after = study.admission.load(HERE / 'protocol.json')
        allowed = {'version', 'registration', 'deviation', 'primary_log_steps_per_unit', 'reference_log_steps_per_unit'}
        self.assertEqual({k: v for k, v in before.items() if k not in allowed}, {k: v for k, v in after.items() if k not in allowed})
        self.assertEqual(after['primary_log_steps_per_unit'], [1024, 2048, 4096])
        self.assertEqual(after['reference_log_steps_per_unit'], [1024, 2048])
        self.assertEqual(Path(shared.original.column.__file__).resolve(), shared.PARENT / 'column.py')

    def test_successor_grid_passes_the_authored_stiff_control(self):
        from fractions import Fraction as F
        p, _, _, _ = fixture(F(1, 100), constant=True)
        settings = study.admission.load(HERE / 'protocol.json')
        rows = [shared.original.column.integrate(p, rate) for rate in settings['primary_log_steps_per_unit']]
        for row in rows[:-1]:
            self.assertTrue(all(v['pass'] for v in study.aggregate_differences(row, rows[-1], settings).values()))


if __name__ == '__main__': unittest.main()
