"""Packaged template price checks for Gryn's weapon candidates."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.shop_oracle import gryn_lv1_oracle


class ShopOracleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle = gryn_lv1_oracle()
        cls.by_tech = {row['tech']: row for row in cls.oracle}

    def test_row_count(self):
        self.assertEqual(len(self.oracle), 51)

    def test_knife_spot(self):
        row = self.by_tech['SWR_3_1_1']
        self.assertEqual((row['uid'], row['base_price']), (620, 5))

    def test_ammo_one_coin(self):
        for tech in ('ARW_1_0_2', 'ARW_1_0_3', 'BLT_1_0_7'):
            self.assertEqual(self.by_tech[tech]['base_price'], 1)

    def test_club_spot(self):
        row = self.by_tech['CLU_1_3_3']
        self.assertEqual((row['uid'], row['base_price']), (824, 15))
        self.assertEqual(self.by_tech['CLU_1_1_1']['base_price'], 42)

    def test_bow_spot(self):
        row = self.by_tech['BOW_1_04_1']
        self.assertEqual((row['uid'], row['base_price']), (716, 255))

    def test_excludes_currency_from_weapon_candidates(self):
        self.assertNotIn('MON_1_0_1', self.by_tech)


if __name__ == '__main__':
    unittest.main()
