"""P-equation port tests: measured-exact cases plus marked inferred ones."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.prob_100 import p100_base, p100_percent


class PBaseTests(unittest.TestCase):
    def test_acc_exact(self):
        self.assertAlmostEqual(p100_base(18, 9, 15), 67.36799621582031, places=5)

    def test_acc_early(self):
        self.assertAlmostEqual(p100_base(19, 0, 15), 61.857, places=3)


class PMeasuredTests(unittest.TestCase):
    def test_f15_f17_85(self):
        self.assertEqual(p100_percent(67.36799621582031, 75), 85)

    def test_f13_85(self):
        self.assertEqual(p100_percent(67.36799621582031, 75), 85)

    def test_f18_f19_43(self):
        self.assertEqual(p100_percent(67.36799621582031, 75, actormod=-42.0), 43)

    def test_f21_64(self):
        self.assertEqual(p100_percent(67.36799621582031, 75, actormod=-21.0), 64)


class PInferredTests(unittest.TestCase):
    def test_f5_f6_85_inferred_kind4(self):
        self.assertEqual(p100_percent(p100_base(19, 0, 15), 80), 85)


if __name__ == '__main__':
    unittest.main()
