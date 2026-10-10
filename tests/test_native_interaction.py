"""Regression: interaction matrix matches recorded run manifests."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from native_interaction import MATRIX, outcomes_for  # noqa: E402


class TestNativeInteraction(unittest.TestCase):
    def test_thirteen_rows(self):
        self.assertEqual(len(MATRIX), 13)

    def test_outcomes_for_filters(self):
        self.assertEqual(len(outcomes_for('ground-click')), 1)
        self.assertEqual(len(outcomes_for('npc-click')), 2)
        self.assertEqual(len(outcomes_for('icon-click')), 4)
        self.assertEqual(len(outcomes_for('npc-patrol')), 1)
        self.assertEqual(outcomes_for('no-such-class'), ())

    def test_every_row_names_a_real_run(self):
        import glob
        run_ids = {os.path.basename(p) for p in glob.glob(
            os.path.join(_ROOT, 'runs', 'iteration*'))}
        for row in MATRIX:
            for run_id in row.run_id.split(' / '):
                self.assertIn(run_id.strip(), run_ids,
                              'missing run dir for %r' % (row,))


if __name__ == '__main__':
    unittest.main(verbosity=2)
