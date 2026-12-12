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

    def test_accessory_template_mods(self):
        ring = load_item_stats(236)
        self.assertEqual(ring['template_mods'], ((24, 40, 65, 0), (27, 3, 65, 0)))
        self.assertIsNone(ring['damage'])
        self.assertEqual(load_item_stats(233)['template_mods'][0], (51, 3, 129, 0))
        self.assertEqual(load_item_stats(76)['template_mods'][0], (15, 50, 68, 0))
        self.assertEqual(load_item_stats(215)['template_mods'], ())
        self.assertEqual(load_item_stats(6)['template_mods'], ())
        self.assertIsNone(load_item_stats(713)['template_mods'])

    def test_dex_requirement(self):
        # props[17]: 702 gates at dex 13 natively; 742 requires 1.
        self.assertEqual(load_item_stats(702)['dex_requirement'], 13)
        self.assertEqual(load_item_stats(742)['dex_requirement'], 1)
        self.assertIsNone(load_item_stats(236)['dex_requirement'])
        self.assertEqual(load_item_stats(754)['requirements'],
                         {'attention': 16, 'strength': 1, 'wisdom': 1,
                          'constitution': 1, 'intellect': 1, 'dexterity': 1})
        self.assertEqual(load_item_stats(802)['requirements']['intellect'], 17)
        self.assertEqual(load_item_stats(799)['requirements']['wisdom'], 16)
        self.assertEqual(load_item_stats(1078)['requirements']['strength'], 16)
        self.assertEqual(load_item_stats(1092)['requirements']['attention'], 21)
        self.assertEqual(load_item_stats(310)['requirements']['constitution'], 17)
        self.assertEqual(load_item_stats(742)['requirements']['attention'], 10)

    def test_money_and_paper(self):
        self.assertEqual(load_item_stats(812)['price'], 1)
        paper = load_item_stats(971)
        self.assertEqual(paper['price'], 0)
        self.assertEqual(paper['weight_units'], 1)


if __name__ == '__main__':
    unittest.main()
