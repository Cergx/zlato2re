import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

import struct
from unittest import TestCase

from replay.physical_damage import life_steal_bonus, physical_damage_after_defense, physical_defense_factor


def f32_bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


class PhysicalDamageTests(TestCase):
    def test_live15_populated_rows_reproduce_factor_and_damage(self):
        factor = physical_defense_factor(1, 15, ((97, 18), (100, 23), (95, 29)))
        self.assertEqual((f32_bits(factor.argument), factor.percent), (0x41E8761C, 29))
        addend = life_steal_bonus(15, 54)
        damage = physical_damage_after_defense(20, factor.percent, addend)
        self.assertEqual((f32_bits(damage.argument), damage.rounded_base, addend, damage.total),
                         (0x41633334, 14, 3, 17))

    def test_empty_rows_preserve_the_c496_and_c510_results(self):
        kotar = physical_defense_factor(15, 20)
        guard = physical_defense_factor(15, 18)
        self.assertEqual((kotar.percent, guard.percent), (22, 21))
        self.assertEqual(f32_bits(guard.argument), 0x41A81894)
        self.assertEqual(physical_damage_after_defense(6, kotar.percent).total, 5)
        self.assertEqual(physical_damage_after_defense(7, guard.percent).total, 6)

    def test_life_steal_respects_skill_and_target_life_thresholds(self):
        self.assertEqual(life_steal_bonus(14, 54), 0)
        self.assertEqual(life_steal_bonus(15, 0), 0)
        self.assertEqual(life_steal_bonus(15, 1), 1)
        self.assertEqual(life_steal_bonus(15, 50), 3)

    def test_boost_needs_both_conditions(self):
        plain = physical_damage_after_defense(10, 0)
        off_config = physical_damage_after_defense(10, 0, hit_config_8c=0, dfe8_flags=0x20)
        off_flag = physical_damage_after_defense(10, 0, hit_config_8c=1, dfe8_flags=0x00)
        self.assertEqual((off_config.rounded_base, off_flag.rounded_base),
                         (plain.rounded_base, plain.rounded_base))

    def test_boost_flips_rounded_base(self):
        plain = physical_damage_after_defense(10, 0)
        boosted = physical_damage_after_defense(10, 0, hit_config_8c=1, dfe8_flags=0x20)
        self.assertEqual(plain.rounded_base, 10)
        self.assertEqual((f32_bits(boosted.argument), boosted.rounded_base),
                         (0x41380000, 12))


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
