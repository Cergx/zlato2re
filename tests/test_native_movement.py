"""Regression: native movement contract matches recorded manifests."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from native_movement import OBSERVATIONS, behavior_ids, load_manifest  # noqa: E402


class TestNativeMovement(unittest.TestCase):
    def test_six_behaviors_recorded(self):
        self.assertEqual(len(OBSERVATIONS), 6)
        self.assertEqual(len(behavior_ids()), 6)

    def test_manifests_exist_and_completed(self):
        for obs in OBSERVATIONS:
            manifest = load_manifest(_ROOT, obs.manifest)
            self.assertIn(manifest['status'],
                          ('COMPLETED_SLOT1MOVE', 'COMPLETED_REDIRECT',
                           'COMPLETED_SELMOVE', 'COMPLETED_STEPWEST',
                           'COMPLETED_SETTLED', 'COMPLETED_SCOUT'))

    def test_first_movement_diff_recorded(self):
        manifest = load_manifest(_ROOT, OBSERVATIONS[0].manifest)
        verdict = manifest['slot1_ground_verdict']
        self.assertTrue(verdict['moved'])
        self.assertGreaterEqual(verdict['diff_1_5s'], 5.0)

    def test_swallow_and_threshold_corrections_recorded(self):
        swallow = load_manifest(_ROOT, OBSERVATIONS[3].manifest)
        self.assertEqual(
            [s['moved'] for s in swallow['steps']], [True, False, False])
        settled = load_manifest(_ROOT, OBSERVATIONS[4].manifest)
        self.assertLess(settled['set_leg2']['diff_vs_leg1'], 5.0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
