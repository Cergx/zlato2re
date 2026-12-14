import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.weapon_code import weapon_code


def wc(mask=0x40, bits=0, selector=5, record=(0, 0), present=True):
    return weapon_code(mask, bits, selector, record, present)


class WeaponCodeTest(unittest.TestCase):
    def test_invalid_record_throws_to_none(self):
        self.assertIsNone(wc(bits=None))

    def test_no_weapon_fixed_bit_order(self):
        # selector -1: 0x10000->8, 0x20000->9, 0x40000->10, 0x80000->11
        self.assertEqual(wc(bits=0xF0000, selector=-1), 8)
        self.assertEqual(wc(bits=0xE0000, selector=-1), 9)
        self.assertEqual(wc(bits=0xC0000, selector=-1), 10)
        self.assertEqual(wc(bits=0x80000, selector=-1), 11)
        self.assertIsNone(wc(bits=0, selector=-1))

    def test_getter_null_throws_to_none(self):
        self.assertIsNone(weapon_code(0x40, 0xF0000, 5, None, True))

    def test_absent_key_per_mask_orders(self):
        allbits = 0xF0000
        self.assertEqual(wc(mask=0x20, bits=allbits, present=False), 11)
        self.assertEqual(wc(mask=0x40, bits=allbits, present=False), 8)
        self.assertEqual(wc(mask=0x80, bits=allbits, present=False), 10)
        self.assertEqual(wc(mask=0x100, bits=allbits, present=False), 9)
        # masked-out values and bit-less records throw
        self.assertIsNone(wc(mask=0x200, bits=allbits, present=False))
        self.assertIsNone(wc(mask=0x40, bits=0, present=False))
        # mask bits outside 0x1e0 are filtered first
        self.assertEqual(wc(mask=0x40 | 0x200 | 0x1, bits=allbits,
                            present=False), 8)

    def test_switch_type0_flag_branches(self):
        self.assertEqual(wc(mask=0x100, record=(0, 0)), 9)
        self.assertEqual(wc(mask=0x80, record=(0, 0)), 10)
        self.assertIsNone(wc(mask=0x40, record=(0, 0)))
        self.assertEqual(wc(mask=0x40, record=(0, 1)), 9)
        self.assertEqual(wc(mask=0x80, record=(0, 0x10)), 8)
        self.assertEqual(wc(mask=0x20, record=(0, 0x10)), 11)
        self.assertIsNone(wc(mask=0x100, record=(0, 0x10)))

    def test_switch_type1_flag_branches(self):
        self.assertEqual(wc(mask=0x40, record=(1, 0)), 9)
        self.assertEqual(wc(mask=0x40, record=(1, 1)), 8)
        self.assertEqual(wc(mask=0x100, record=(1, 0x10)), 10)
        self.assertEqual(wc(mask=0x20, record=(1, 0x10)), 11)
        self.assertIsNone(wc(mask=0x80, record=(1, 0)))

    def test_switch_type2_and_fallback_types(self):
        self.assertEqual(wc(mask=0x80, record=(2, 0)), 10)
        self.assertEqual(wc(mask=0x20, record=(2, 0x10)), 11)
        self.assertIsNone(wc(mask=0x20, record=(2, 0)))
        for t in (3, 4, 5):
            self.assertEqual(wc(mask=0x20, record=(t, 0)), 11)
            self.assertIsNone(wc(mask=0x40, record=(t, 0)))
        self.assertEqual(wc(mask=0x20, record=(6, 0)), 8)
        self.assertEqual(wc(mask=0x40, record=(6, 0)), 10)
        self.assertEqual(wc(mask=0x40, record=(7, 0)), 9)
        self.assertEqual(wc(mask=0x40, record=(7, 1)), 8)
        self.assertEqual(wc(mask=0x40, record=(0x1C, 0)), 8)
        self.assertEqual(wc(mask=0x20, record=(0x1C, 0)), 11)
        self.assertIsNone(wc(mask=0x40, record=(99, 0)))


if __name__ == '__main__':
    unittest.main()
