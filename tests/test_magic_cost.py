import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.magic_cost import (SCHOOL_NAMES, SCHOOL_SKILL, SPECF_TIME_PERMANENT,
                               SPECF_VALUE_CHANGE_ABSOLUTE,
                               SPECF_VALUE_CHANGE_RELATIVE, health_current_damage,
                               special_value, spell_ap_cost, spell_ep_cost,
                               spell_scale)

# Hand-derived from the asm (see replay/magic_cost.py): truncation toward
# zero (CW chop + fistpl), sarl halving, thresholds EP>=10 / AP>=15.
# Cergx-like inputs: intel 11, skill17 1 -> scale 13*0.01f+1 = 1.1299999969.


class MagicCostTest(unittest.TestCase):
    def test_school_tables(self):
        self.assertEqual(SCHOOL_NAMES,
                         {0: 'GOD', 1: 'LIGHT', 2: 'NATURE', 3: 'ELEMENTALS',
                          4: 'SHADOW', 5: 'DARK'})
        self.assertEqual(SCHOOL_SKILL, {0: 0, 1: 2, 2: 5, 3: 1, 4: 4, 5: 3})

    def test_scale(self):
        self.assertAlmostEqual(spell_scale(11, 1), 1.13, places=6)
        self.assertAlmostEqual(spell_scale(10, 0), 1.1, places=6)
        self.assertEqual(spell_scale(0, 0), 1.0)

    def test_ep_dark_boiling_blood(self):
        # magic.scr dark_boiling_blood: base_EP 0, k_EP 12, school DARK(5);
        # Cergx skill3 (dark school skill) = 1.
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, False, 0), 13)

    def test_ep_truncates_not_rounds(self):
        # 10 * 1.0999999978 = 10.999999978 -> trunc 10 (round would be 11).
        self.assertEqual(spell_ep_cost(0, 10, 5, 0, 10, 0, False, 0), 10)

    def test_ep_school_discount_threshold(self):
        self.assertEqual(spell_ep_cost(0, 12, 5, 9, 11, 1, False, 0), 13)
        self.assertEqual(spell_ep_cost(0, 12, 5, 10, 11, 1, False, 0), 6)

    def test_ep_unknown_school_no_discount(self):
        self.assertEqual(spell_ep_cost(0, 12, 9, 99, 11, 1, False, 0), 13)

    def test_ep_global_flags(self):
        # flags & 0x44 doubles (before school discounts).
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, True, 0x44), 26)
        # flags & 0x80 with DARK: trunc(13 * 0.8f) = 10.
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, True, 0x80), 10)
        # flags & 8 applies only to LIGHT.
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, True, 0x08), 13)
        self.assertEqual(spell_ep_cost(0, 12, 1, 1, 11, 1, True, 0x08), 10)
        # No global mode: flags ignored.
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, False, 0xFF), 13)

    def test_ep_minimum_one(self):
        self.assertEqual(spell_ep_cost(0, 0, 5, 0, 11, 1, False, 0), 1)

    def test_ap_global_off(self):
        # dark_boiling_blood base_AP 20, k_AP 0.
        self.assertEqual(spell_ap_cost(20, 0, 5, 1, 11, 1, False, 0), 20)
        # trunc(20 + 5*1.1299999969) = trunc(25.65) = 25.
        self.assertEqual(spell_ap_cost(20, 5, 5, 1, 11, 1, False, 0), 25)

    def test_ap_school_discount_threshold(self):
        self.assertEqual(spell_ap_cost(20, 5, 5, 14, 11, 1, False, 0), 25)
        self.assertEqual(spell_ap_cost(20, 5, 5, 15, 11, 1, False, 0), 12)

    def test_ap_global_on_formula_and_flags(self):
        # trunc(20 + (5*11)*0.1f) = trunc(25.50000008) = 25; no halving.
        self.assertEqual(spell_ap_cost(20, 5, 5, 99, 11, 1, True, 0), 25)
        # flags & 0x10: +7.
        self.assertEqual(spell_ap_cost(20, 5, 5, 0, 11, 1, True, 0x10), 32)
        # flags & 0x100, school != SHADOW(4): +6.
        self.assertEqual(spell_ap_cost(20, 5, 5, 0, 11, 1, True, 0x100), 31)
        self.assertEqual(spell_ap_cost(20, 5, 4, 0, 11, 1, True, 0x100), 25)

    def test_ap_minima(self):
        self.assertEqual(spell_ap_cost(0, 0, 5, 0, 11, 1, False, 0), 1)
        self.assertEqual(spell_ap_cost(0, 0, 5, 0, 11, 1, True, 0), 5)


    def test_special_value(self):
        # dark_boiling_blood IDSPEC_HEALTH_CURRENT: base -25, k 0.
        self.assertEqual(special_value(-25, 0, spell_scale(11, 1)), -25)
        # trunc toward zero, not floor: -25 + 10*1.1299999969 = -13.7 -> -13.
        self.assertEqual(special_value(-25, 10, spell_scale(11, 1)), -13)
        # 5 + 10*1.0999999978 = 15.999999978 -> trunc 15 (round would be 16).
        self.assertEqual(special_value(5, 10, spell_scale(10, 0)), 15)


    def test_health_current_relative_percent(self):
        # dark_boiling_blood: amount -25 (k 0), flags PERMANENT|RELATIVE.
        # Relative = percent mode: delta = LIFE - round(LIFE*(1-25*0.01f)).
        flags = SPECF_TIME_PERMANENT | SPECF_VALUE_CHANGE_RELATIVE
        amount = special_value(-25, 0, spell_scale(11, 1))
        self.assertEqual(health_current_damage(80, amount, flags), 20)
        self.assertEqual(health_current_damage(71, amount, flags), 18)

    def test_health_current_absolute_flat(self):
        # ABSOLUTE (0x40) is flat: delta = 25 regardless of current.
        flags = SPECF_TIME_PERMANENT | SPECF_VALUE_CHANGE_ABSOLUTE
        self.assertEqual(health_current_damage(80, -25, flags), 25)
        self.assertEqual(health_current_damage(71, -25, flags), 25)


if __name__ == '__main__':
    unittest.main()
