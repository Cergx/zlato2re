"""Level-threshold port tests: both live sheets plus boundaries."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.xp_level import level_threshold, xp_to_level


class ThresholdTests(unittest.TestCase):
    def test_sheet_thresholds(self):
        self.assertEqual(level_threshold(2), 100)
        self.assertEqual(level_threshold(21), 21000)
        self.assertEqual(level_threshold(20), 19000)
        self.assertEqual(level_threshold(1), 0)

    def test_sheet_levels(self):
        self.assertEqual(xp_to_level(0), 1)
        self.assertEqual(xp_to_level(19389), 20)

    def test_boundaries(self):
        self.assertEqual(xp_to_level(99), 1)
        self.assertEqual(xp_to_level(100), 2)
        self.assertEqual(xp_to_level(18999), 19)
        self.assertEqual(xp_to_level(19000), 20)
        self.assertEqual(xp_to_level(20999), 20)
        self.assertEqual(xp_to_level(21000), 21)

    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            level_threshold(0)
        with self.assertRaises(ValueError):
            xp_to_level(-1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
