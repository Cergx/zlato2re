"""BT_VARS var-table reader over real configured save bytes.

Native contract: evidence/product-iteration-624.json (exact two-slot decode).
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
        by_name = dict((name, (value, flags)) for name, value, flags in rows)
        self.assertEqual(by_name['LastPhrase'], (15151.0, 0))
        self.assertEqual(by_name['LastAnswer'], (13699.0, 0))
        self.assertEqual(by_name['bitch_life'], (1.0, 0))
        self.assertEqual(by_name['ZLATO'], (0.0, 0))

    def test_slot1_exact_table_with_timer(self):
        count, rows = load_vars(world_of(1))
        self.assertEqual((count, len(rows)), (945, 945))
        by_name = dict((name, (value, flags)) for name, value, flags in rows)
        self.assertEqual(by_name['svet_tipmoney_time_now'][0], 410732.0)
        self.assertEqual(by_name['LastPhrase'][1], 0)

    def test_flags2_marks_counter_vars_in_every_slot(self):
        import sys
        sys.path.insert(0, str(ROOT))
        sys.path.insert(0, str(ROOT / 'replay'))
        from save_reader import load_world, load_vars
        from automation.host_paths import resolve_host_path
        base = Path(str(resolve_host_path('authoritative_zlato2', must_exist=True))) / 'Saves'
        for slot in range(10):
            _, world = load_world((base / ('slot%d.sav' % slot)).read_bytes())
            _, rows = load_vars(world)
            flagged = [(name, value) for name, value, flags in rows if flags == 2]
            self.assertEqual([name for name, _ in flagged], ['alk', 'Kotar_povtor'])
            self.assertEqual(flagged[0][1], 0.0)
    def test_truncated_chunk_raises(self):
        _, world = load_world((Path(str(resolve_host_path('authoritative_zlato2', must_exist=True))) / 'Saves' / 'slot0.sav').read_bytes())
        with self.assertRaises(SavError):
            load_vars(world[:1000])
        with self.assertRaises(SavError):
            load_vars(b'no marker here' * 10)


if __name__ == '__main__':
    unittest.main()
