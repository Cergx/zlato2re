"""XP awards census tests."""
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.xp_awards import load_xp_awards


class XpAwardsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.awards = load_xp_awards()

    def test_site_count(self):
        total = sum(len(amounts) for amounts in self.awards.values())
        self.assertEqual(total, 334)

    def test_distribution_head(self):
        counts = Counter(amount for amounts in self.awards.values()
                         for amount in amounts)
        self.assertEqual(counts[500.0], 55)
        self.assertEqual(counts[50.0], 39)
        self.assertEqual(counts[100.0], 28)
        self.assertEqual(counts[40.0], 9)

    def test_warehouse_spot(self):
        member = ('scripts\\dialogs\\l1_1\\l1.p618_svet_1zav.d618.age.cs')
        self.assertIn(40.0, self.awards[member])
        ghost = 'scripts\\dialogs\\l0.p358_good_ghost.d358.age.cs'
        self.assertIn(500.0, self.awards[ghost])

    def test_amounts_positive_ints(self):
        for amounts in self.awards.values():
            for amount in amounts:
                self.assertGreater(amount, 0)
                self.assertEqual(amount, float(int(amount)))


if __name__ == '__main__':
    unittest.main()
