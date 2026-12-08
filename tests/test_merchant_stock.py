"""Merchant stock tests (row 23): warehouse money table."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.item_labels import load_item_labels
from replay.merchant_stock import load_merchant_stock


class MerchantStockTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = load_merchant_stock('inv014_money')

    def test_header(self):
        self.assertEqual(self.stock['header'],
                         {'regenerate_chance': [75], 'chance_decrease': [2],
                          'quantity_decrease': [1]})

    def test_fifteen_money_rows(self):
        rows = self.stock['rows']
        self.assertEqual(len(rows), 15)
        self.assertTrue(all(r['tech'] == 'MON_1_0_1' for r in rows))
        self.assertEqual(rows[0]['nums'],
                         {'min_level': -100, 'max_level': 10, 'chance': 100,
                          'min_qty': 50, 'max_qty': 100})
        self.assertEqual(rows[-1]['nums']['max_qty'], 720)

    def test_weapon_trader_parse(self):
        stock = load_merchant_stock('inv008_weapon_trader')
        self.assertEqual(stock['header']['regenerate_chance'], [75])
        self.assertEqual(len(stock['rows']), 582)
        knives = [r for r in stock['rows'] if r['tech'] == 'SWR_3_1_1']
        self.assertEqual(len(knives), 1)
        self.assertEqual(knives[0]['nums']['min_level'], 1)

    def test_level_thresholds_ascend(self):
        levels = [r['nums']['min_level'] for r in self.stock['rows']]
        self.assertEqual(levels, sorted(levels))

    def test_label_joins(self):
        labels = load_item_labels()
        by_tech = {v['tech']: v['lit'] for v in labels.values()}
        self.assertEqual(by_tech['MON_1_0_1'], 'Деньги')


if __name__ == '__main__':
    unittest.main()
