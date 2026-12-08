"""Shop oracle tests (Gryn live trip checklist)."""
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
        self.assertEqual((row['uid'], row['price']), (620, 5))

    def test_ammo_one_coin(self):
        for tech in ('ARW_1_0_2', 'ARW_1_0_3', 'BLT_1_0_7'):
            self.assertEqual(self.by_tech[tech]['price'], 1)

    def test_club_spot(self):
        row = self.by_tech['CLU_1_3_3']
        self.assertEqual((row['uid'], row['price']), (824, 15))
        self.assertEqual(self.by_tech['CLU_1_1_1']['price'], 42)

    def test_bow_spot(self):
        row = self.by_tech['BOW_1_04_1']
        self.assertEqual((row['uid'], row['price']), (716, 255))

    def test_neutral_price_equals_base(self):
        from replay.item_stats import load_item_stats
        for row in gryn_lv1_oracle():
            base = load_item_stats(row['uid'])['price']
            self.assertEqual(row['price'], base,
                             'uid %d' % row['uid'])


if __name__ == '__main__':
    unittest.main()
