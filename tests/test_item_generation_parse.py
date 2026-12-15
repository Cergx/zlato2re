"""Native .itm record + sdb tech-name registry parse tests (axegen8).

Pins the FUN_0041e450-order parser on Ilon's axe (index 1618 in
sdb\\items\\tech_names.sdb): type/flags, damage tail, and the four
embedded specials rows {29,22,20,21}. Also pins the weapon-flags
derivation inputs against the live-observed Ilon mask set.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from automation.host_paths import resolve_host_path
from replay.ai_arm import weapon_flags_word
from replay.item_catalog import (ItemTemplateError, damage_pairs,
                                 parse_native_item_record,
                                 parse_sdb_string_table)
from replay.pak_reader import Pak

ILON_WEAPON_NAME = 'NPC_ONE_HANDED_AXE_AC_HPMax_CDRES_PDRES_11'


def _pak(name):
    base = resolve_host_path('authoritative_zlato2')
    return Pak(str(Path(base) / 'Data' / name))


class NativeItemParseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = _pak('items.pak')
        cls.sdb = _pak('sdb.pak')

    def test_tech_names_index_resolves_ilon_axe(self):
        table = parse_sdb_string_table(
            self.sdb.read(r'sdb\items\tech_names.sdb'))
        self.assertEqual(len(table), 1848)
        self.assertEqual(table.index(ILON_WEAPON_NAME), 1618)

    def test_ilon_axe_record_eof_exact(self):
        rec = parse_native_item_record(self.items.read(
            r'items\data\1618.itm'))
        self.assertEqual(rec['uid'], 1618)
        self.assertEqual(rec['type'], 1)
        self.assertEqual(rec['flags'], 8)
        self.assertEqual(damage_pairs(rec), ((15, 15), (17, 27), (0, 0)))
        self.assertEqual(
            rec['spec_rows'],
            ((29, 29, 0x41, 0, -1),
             (22, 15, 0x81, 0, -1),
             (20, 29, 0x41, 0, -1),
             (21, 29, 0x41, 0, -1)))

    def test_ilon_weapon_flags_match_live_masks(self):
        rec = parse_native_item_record(self.items.read(
            r'items\data\1618.itm'))
        melee, ranged, special = damage_pairs(rec)
        flags = weapon_flags_word(
            record_type=rec['type'],
            record_flags8=rec['flags'],
            has_melee=any(melee),
            has_special=any(special),
            has_ranged=any(ranged))
        # Live-trace Ilon mask set is (0x100, 0x40); flags bit 0x20 clear.
        self.assertEqual(flags, 0x140)
        self.assertFalse(flags & 0x20)

    def test_plain_axe_parses_with_no_rows(self):
        rec = parse_native_item_record(self.items.read(
            r'items\data\491.itm'))
        self.assertEqual(rec['type'], 1)
        self.assertEqual(rec['spec_rows'], ())

    def test_nonempty_third_string_record(self):
        # 502.itm: nonempty puppet/tech strings; the third string is
        # len=1 (empty content, terminator counted in the length).
        rec = parse_native_item_record(self.items.read(
            r'items\data\502.itm'))
        self.assertEqual(rec['puppet_path'],
                         r'puppet\Topory\Odnoruchnye\bio\00.bmp')
        self.assertEqual(rec['tech_path'],
                         r'T_AXE\One_handed\Bio\00.bmp')
        self.assertEqual(rec['a_path'], '')
        self.assertEqual(rec['spec_rows'], ())

    def test_truncated_record_fails_closed(self):
        raw = self.items.read(r'items\data\1618.itm')
        with self.assertRaises(ItemTemplateError):
            parse_native_item_record(raw[:-8])


if __name__ == '__main__':
    unittest.main()
