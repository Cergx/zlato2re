"""Item template stats tests (row 27)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.item_stats import load_item_stats


class ItemStatsTest(unittest.TestCase):
    def test_bow_full_profile(self):
        stats = load_item_stats(713)
        self.assertEqual(stats['template_id'], 713)
        self.assertEqual(stats['weight_units'], 22)
        self.assertEqual(stats['price'], 182)
        self.assertEqual(stats['ap_cost'], 15)
        self.assertEqual(stats['attack_distance'], 80)
        self.assertEqual(stats['hit_chance'], 75)
        self.assertEqual(stats['damage'],
                         {'crushing': (2, 4), 'hacking': (5, 7),
                          'pricking': (4, 8)})

    def test_melee_profiles(self):
        sword = load_item_stats(531)
        self.assertEqual((sword['price'], sword['attack_distance']),
                         (180, 7))
        self.assertEqual(sword['damage']['crushing'], (0, 0))
        self.assertEqual(sword['damage']['hacking'], (5, 8))
        axe = load_item_stats(491)
        self.assertEqual((axe['price'], axe['attack_distance']), (112, 6))
        self.assertEqual(axe['damage']['pricking'], (0, 0))
        self.assertEqual(axe['damage']['crushing'], (1, 7))

    def test_ammo_minimal(self):
        for uid in (919, 920, 924):
            stats = load_item_stats(uid)
            self.assertEqual(stats['weight_units'], 0)
            self.assertEqual(stats['price'], 1)
            self.assertIsNone(stats['damage'])

    def test_throwing_knife_oracle(self):
        stats = load_item_stats(620)
        self.assertEqual(stats['price'], 5)
        self.assertEqual(stats['damage']['pricking'], (2, 6))
        self.assertEqual(stats['damage']['crushing'], (0, 0))

    def test_money_and_paper(self):
        self.assertEqual(load_item_stats(812)['price'], 1)
        paper = load_item_stats(971)
        self.assertEqual(paper['price'], 0)
        self.assertEqual(paper['weight_units'], 1)


if __name__ == '__main__':
    unittest.main()
