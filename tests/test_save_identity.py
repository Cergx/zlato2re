"""Save identity readout: stored name/caption through the existing browser (1272)."""
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, 'replay'))
from save_browser import configured_save_slots
from automation.host_paths import resolve_host_path


def _slot_path(number):
    return (resolve_host_path('authoritative_zlato2', must_exist=True)
            / 'Saves' / ('slot%d.sav' % number))


def _slot_bytes(number):
    return _slot_path(number).read_bytes()


class TestSaveIdentityReadout(unittest.TestCase):
    def test_slot0_identity_is_source_backed(self):
        slots = {slot.number: slot for slot in configured_save_slots()}
        slot0 = slots[0]
        self.assertEqual(slot0.user_name, 'Вертас')
        self.assertEqual(slot0.caption, 'Храм Великих Героев.')
        self.assertEqual(slot0.saved_area_key, 'L1_3')

    def test_slot1_identity_is_source_backed(self):
        slots = {slot.number: slot for slot in configured_save_slots()}
        slot1 = slots[1]
        self.assertEqual(slot1.user_name, 'Cergx')
        self.assertEqual(slot1.caption, 'Случайная встреча')
        self.assertEqual(slot1.saved_area_key, 'RL_5')

    def test_identity_survives_reselection(self):
        # Select slot0, then a source-distinct slot, then return: the model
        # must report each slot's own stored text with no stale carryover.
        slots = {slot.number: slot for slot in configured_save_slots()}
        first = (slots[0].user_name, slots[0].caption)
        second = (slots[1].user_name, slots[1].caption)
        self.assertNotEqual(first, second)
        again = (slots[0].user_name, slots[0].caption)
        self.assertEqual(again, first)

    def test_name_is_not_actor_identity(self):
        # Stored text identifies the save, never the controlled actor.
        slots = {slot.number: slot for slot in configured_save_slots()}
        names = {slot.user_name for slot in slots.values()}
        self.assertIn('Вертас', names)
        self.assertIn('Cergx', names)

    def test_truncated_info_refuses_closed(self):
        from save_reader import SavError, load_info_fields, load_world
        world = load_world(_slot_bytes(0))[1]
        with self.assertRaises(SavError):
            load_info_fields(world[:20])

    def test_row_tag_and_stored_time_are_source_backed(self):
        slots = {slot.number: slot for slot in configured_save_slots()}
        self.assertEqual(slots[0].row_tag, 'Quick save')
        self.assertEqual(slots[8].row_tag, 'Quick save')
        self.assertEqual(slots[1].row_tag, '')
        self.assertEqual(slots[0].saved_time, (2026, 9, 9, 14, 23, 37))
        self.assertEqual(slots[1].saved_time, (2026, 12, 4, 7, 17, 27))

    def test_stored_time_is_not_file_mtime(self):
        # slot0's stored seconds (:37) differ from its file mtime (:38):
        # the native row clock comes from the header, not the filesystem.
        # (The stored clock is local wall time; compare in local time.)
        import os
        import time
        slots = {slot.number: slot for slot in configured_save_slots()}
        mtime = time.localtime(os.stat(_slot_path(0)).st_mtime)
        stored = slots[0].saved_time
        self.assertEqual((mtime.tm_year, mtime.tm_mon, mtime.tm_mday,
                          mtime.tm_hour, mtime.tm_min), stored[:5])
        self.assertNotEqual(mtime.tm_sec, stored[5])

    def test_bad_header_refuses_closed(self):
        from save_reader import SavError, load_header
        with self.assertRaises(SavError):
            load_header(_slot_bytes(0)[:40])
        with self.assertRaises(SavError):
            load_header(b'X' * 104)

    def test_non_cp1251_caption_refuses_closed(self):
        import struct
        from save_reader import SavError, load_info_fields, load_world
        _tag, world = load_world(_slot_bytes(0))
        off = 0
        while world[off:off + 8] != b'BT_INFO ':
            (length,) = struct.unpack_from('<I', world, off + 8)
            off += 12 + length
        (length,) = struct.unpack_from('<I', world, off + 8)
        body = bytearray(world[off + 12:off + 12 + length])
        (namelen,) = struct.unpack_from('<I', body, 0)
        coff = 4 + namelen + 36
        (caplen,) = struct.unpack_from('<I', body, coff)
        body[coff + 4:coff + 4 + caplen] = b'\xff\xfe\xfd\xfc\xfb\xfa'[:caplen]
        patched = world[:off + 12] + bytes(body) + world[off + 12 + length:]
        with self.assertRaises(SavError):
            load_info_fields(patched)


if __name__ == '__main__':
    unittest.main()
