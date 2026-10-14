"""Behavior of the native-backed seeded empty-owner first fill."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'replay'))
from inventory import (CurrentInventory, CurrentItem, NativeRandom32,
                       UnsupportedInventory, initialize_fresh_hero_inventory)


class Resources:
    def __init__(self, payload):
        self.payload = payload

    def read(self, _member):
        return self.payload


def initialize(*, level=0, offset=0, chance=100, low=5, high=5, limit=2,
               rng_seed=1, regeneration=0):
    script = ('level_offset %d\nregenerate_chance %d\n'
              'item "currency" 1 100 %d %d %d\n'
              % (offset, regeneration, chance, low, high)).encode()
    key = bytes(value ^ 0xaa for value in b'currency')
    sdb = b'SDB ' + struct.pack('<II', 812, len(key)) + key
    template = struct.pack('<IIIIIII', 4, 812, 0x12, 0xc0000000, limit, 0, 0)
    return initialize_fresh_hero_inventory(
        Resources(script), Resources(sdb), Resources(template),
        world_level=level, rng_seed=rng_seed)


class InventoryBehavior(unittest.TestCase):
    def test_inclusive_level_gate_uses_world_plus_one(self):
        self.assertEqual(initialize(level=-1).money, 0)
        self.assertEqual(initialize(level=0).money, 5)
        self.assertEqual(initialize(level=99).money, 5)
        self.assertEqual(initialize(level=100).money, 0)

    def test_level_offset_moves_both_bounds(self):
        self.assertEqual(initialize(level=0, offset=1).money, 0)
        self.assertEqual(initialize(level=1, offset=1).money, 5)
        self.assertEqual(initialize(level=100, offset=1).money, 5)
        self.assertEqual(initialize(level=101, offset=1).money, 0)

    def test_empty_owner_first_fill_ignores_zero_regeneration_and_caps_stacks(self):
        inventory = initialize()
        self.assertEqual([item.amount for item in inventory.items], [2, 2, 1])
        self.assertEqual(inventory.count_reference(812), 5)
        self.assertEqual(inventory.count_reference(1019), 0)
        self.assertEqual(inventory.money, 5)

    def test_no_chance_and_degenerate_range_do_not_require_random_quantity(self):
        self.assertEqual(initialize(chance=0, high=9).items, ())
        self.assertEqual(initialize(low=3, high=1).money, 3)
        self.assertEqual(initialize(chance=99).money, 5)
        with self.assertRaises(UnsupportedInventory):
            initialize(low=1, high=2)

    def test_native_crt_seed_progression_and_probability_threshold(self):
        rng = NativeRandom32(1)
        self.assertEqual([rng.next15() for _ in range(3)], [41, 18467, 6334])
        self.assertEqual(rng.state, 0x18be873a)
        self.assertFalse(NativeRandom32(1).probability(0.001))
        self.assertTrue(NativeRandom32(1).probability(0.002))
        bypass = NativeRandom32(1)
        self.assertFalse(bypass.probability(0))
        self.assertTrue(bypass.probability(2))
        self.assertEqual(bypass.state, 1)

    def test_probability_one_can_omit_first_fill_at_native_24_bit_precision(self):
        # This seed's next native state is 0x7fff0000: draw32767.
        inventory = initialize(rng_seed=0xf01bf641)
        self.assertEqual(inventory.items, ())
        self.assertEqual(inventory.rng_state_after_fill, 0x7fff0000)

    def test_fresh_fill_consumes_regeneration_draw_even_when_it_cannot_abort(self):
        inventory = initialize(regeneration=1)
        self.assertEqual(inventory.money, 5)
        self.assertEqual(inventory.rng_state_after_fill, 0xc823f683)
        no_regeneration_draw = initialize(regeneration=0)
        self.assertEqual(no_regeneration_draw.rng_state_after_fill, 0x29e2c0)

    def test_fractional_input_is_not_silently_truncated_by_integer_reader(self):
        with self.assertRaises(UnsupportedInventory):
            initialize_fresh_hero_inventory(
                Resources(b'level_offset 0.5\nitem "currency" 1 100 100 5 5\n'),
                Resources(b''), Resources(b''), world_level=1, rng_seed=1)

    def test_counts_wrap_signed_dword_and_money_filters_kind(self):
        inventory = CurrentInventory((
            CurrentItem(0x12, 812, 0x7fffffff, 0xc0000000, 0x7fffffff),
            CurrentItem(0x12, 812, 1, 0xc0000000, 1),
            CurrentItem(7, 1019, 20, 0, 20)), 0, 1)
        self.assertEqual(inventory.money, -0x80000000)
        self.assertEqual(inventory.count_reference(812), -0x80000000)
        self.assertEqual(inventory.count_reference(1019), 20)


if __name__ == '__main__':
    unittest.main()
