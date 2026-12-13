"""BT_VARS var-table reader over real configured save bytes.

Saves are read-only inputs resolved through automation.host_paths.
"""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))

from automation.host_paths import resolve_host_path
from save_reader import SavError, load_vars, load_world


def world_of(slot):
    return load_world((Path(str(resolve_host_path('authoritative_zlato2', must_exist=True))) / 'Saves' / ('slot%d.sav' % slot)).read_bytes())[1]


class TestSaveVars(unittest.TestCase):
    def test_slot0_exact_table_with_live_keys(self):
        count, rows = load_vars(world_of(0))
        self.assertEqual((count, len(rows)), (878, 878))
        by_name = {name: (value, kind) for name, value, kind in rows}
        self.assertEqual(by_name['LastPhrase'], (15151.0, 1))
        self.assertEqual(by_name['LastAnswer'], (13699.0, 1))
        self.assertEqual(by_name['ZLATO'], (0.0, 1))
        self.assertEqual(by_name['bitch_life'], (1.0, 0))
        self.assertEqual(by_name['Kotar_povtor'], (1.0, 0))

    def test_slot1_exact_table_with_timer(self):
        count, rows = load_vars(world_of(1))
        self.assertEqual((count, len(rows)), (945, 945))
        self.assertEqual(rows[-1], ('svet_tipmoney_time_now', 410732.0, 0))

    def test_kind_two_is_bound_to_the_same_names_in_all_slots(self):
        for slot in range(10):
            with self.subTest(slot=slot):
                _, rows = load_vars(world_of(slot))
                self.assertEqual({name for name, _, kind in rows if kind == 2},
                                 {'fTest', 'daytime'})

    def test_empty_chunk(self):
        self.assertEqual(load_vars(b'BT_VARS ' + struct.pack('<II', 4, 0)),
                         (0, []))

    def test_truncation_residue_and_non_numeric_kinds_refuse(self):
        record = struct.pack('<iI', 1, 1) + b'x' + struct.pack('<d', 1.0)
        for payload in (b'', record[:7], record[:-1], record + b'e',
                        struct.pack('<i', 3) + record[4:]):
            chunk = b'BT_VARS ' + struct.pack('<II', 4 + len(payload), 1) + payload
            with self.subTest(payload=payload), self.assertRaises(SavError):
                load_vars(chunk)
        for world in (b'no marker here', b'BT_VARS ', b'BT_VARS ' + b'\x10\x00\x00\x00'):
            with self.subTest(world=world), self.assertRaises(SavError):
                load_vars(world)


if __name__ == '__main__':
    unittest.main()
