"""Native trade-price arithmetic on captured and boundary inputs."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.trade_price import (
    TradePriceError,
    load_special_price_table,
    native_durability_price_factor,
    native_trade_price_multiplier,
    native_trade_unit_price,
    parse_special_price_table,
    special_price_contribution,
)


class TradePriceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = load_special_price_table()

    def test_packaged_specials_join_captured_axe_modifiers(self):
        self.assertEqual(len(self.table), 58)
        dexterity = special_price_contribution(
            {'special_id': 9, 'amount': 2, 'flags': 0x41}, self.table)
        magic_damage = special_price_contribution(
            {'special_id': 36, 'amount': 1, 'flags': 0x41}, self.table)
        self.assertEqual((dexterity, magic_damage), (200, 30))

    def test_captured_panel_prices(self):
        mult = native_trade_price_multiplier(0, False, 0)
        self.assertEqual(native_trade_unit_price(112, (200, 30), 'buy', mult, 100), 855)
        self.assertEqual(native_trade_unit_price(112, (), 'buy', mult, 100), 280)
        # Live counter-price: same plain axe sold back to Gryn 2026-12-12
        # (slot8 panel, difference field 44; runs/regen-watch/gryn-sell-attempt-20261212.md).
        self.assertEqual(native_trade_unit_price(112, (), 'sell', mult, 100), 44)

    def test_rounding_floor_and_sell(self):
        self.assertEqual(native_durability_price_factor(0), 0.75)
        self.assertEqual(native_durability_price_factor(100), 1.0)
        self.assertEqual(native_durability_price_factor(140), 1.0)
        self.assertEqual(native_trade_unit_price(2, (), 'sell', 2.5, 0), 1)
        self.assertEqual(native_trade_unit_price(10, (), 'sell', 2.5, 100), 4)
        self.assertEqual(native_trade_unit_price(10, (), 'buy', 2.5, 100, currency=True), 1)

    def test_addon_perks_and_bad_direction(self):
        self.assertEqual(native_trade_price_multiplier(0, False, 0x410), 2.5)
        self.assertEqual(native_trade_price_multiplier(0, True, 0x10), 2.125)
        self.assertEqual(native_trade_price_multiplier(0, True, 0x400), 2.275)
        self.assertAlmostEqual(native_trade_price_multiplier(0, True, 0x410), 1.95625)
        with self.assertRaises(TradePriceError):
            native_trade_unit_price(10, (), 'transfer', 2.5)

    def test_malformed_special_table_refuses(self):
        with self.assertRaises(TradePriceError):
            parse_special_price_table('not a special table')


if __name__ == '__main__':
    unittest.main()
