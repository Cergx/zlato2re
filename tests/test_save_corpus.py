"""Save-file corpus conformance as a suite regression.

slot1.sav walks 114 BT_PNAME records with zero residue; every slot's
world blob is BT_SCRN and every record payload is BT_PNAME with exact
decompressed lengths. Negative controls: truncated header, corrupt zlib,
and length-mismatch all raise SavError (the walk is not vacuous).
"""
import os
import struct
import sys
import unittest
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
SAVES = os.path.join(
    os.fspath(resolve_host_path('authoritative_zlato2', must_exist=True)),
    'Saves')
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from save_reader import SavError, load  # noqa: E402


def read_slot(n):
    with open(os.path.join(SAVES, 'slot%d.sav' % n), 'rb') as f:
        return f.read()


class TestSaveCorpus(unittest.TestCase):

    def test_slot1_walks_114_with_zero_residue(self):
        buf = read_slot(1)
        self.assertEqual(len(buf), 495544)
        (magic, _world), recs = load(buf)
        self.assertEqual(magic, b'BT_SCRN')
        self.assertEqual(len(recs), 114)
        for _name, _a, p in recs:
            self.assertEqual(p[:8], b'BT_PNAME')

    def test_appended_junk_raises_residue(self):
        with self.assertRaises(SavError):
            load(read_slot(1) + b'JUNK')

    def test_every_slot_world_is_btscrn(self):
        for n in range(7):
            (magic, _world), _recs = load(read_slot(n))
            self.assertEqual(magic, b'BT_SCRN', 'slot%d' % n)

    def test_truncated_header_raises(self):
        with self.assertRaises(SavError):
            load(read_slot(1)[:50])

    def test_corrupt_zlib_raises(self):
        buf = bytearray(read_slot(1))
        buf[0x70] ^= 0xFF
        with self.assertRaises(SavError):
            load(bytes(buf))

    def test_length_mismatch_raises(self):
        buf = bytearray(read_slot(1))
        struct.pack_into('<I', buf, 0x68, 999999)
        with self.assertRaises(SavError):
            load(bytes(buf))

    def test_configured_slot_browser_reports_verified_records(self):
        from save_browser import configured_save_slots

        slots = configured_save_slots()
        self.assertEqual([slot.number for slot in slots], list(range(10)))
        self.assertTrue(all(slot.file_name == 'slot%d.sav' % slot.number
                            for slot in slots))
        self.assertTrue(all(slot.world_tag == 'BT_SCRN' for slot in slots))
        self.assertEqual(slots[0].level_record_names, ('L1_3',))
        self.assertEqual(len(slots[1].level_record_names), 114)


if __name__ == '__main__':
    unittest.main(verbosity=2)
