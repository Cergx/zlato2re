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

    def test_info_area_key_reads_top_level_bt_info(self):
        from save_reader import load_info_area_key

        def lp(value):
            return struct.pack('<I', len(value)) + value

        def chunk(tag, body):
            return tag + struct.pack('<I', len(body)) + body

        body = (
            lp(b'Vertas') + struct.pack('<I', 0) + bytes(32)
            + lp('Храм'.encode('cp1251')) + lp(b'L1_3')
            + struct.pack('<I', 1) + bytes(8))
        world = (
            chunk(b'BT_SCRN ', b'opaque BT_INFO embedded marker')
            + chunk(b'BT_INFO ', body)
            + chunk(b'BT_VARS ', b''))
        self.assertEqual(load_info_area_key(world), 'L1_3')

    def test_info_area_key_rejects_malformed_or_ambiguous_chunks(self):
        from save_reader import load_info_area_key

        info = (
            struct.pack('<I', 1) + b'u' + struct.pack('<I', 0) + bytes(32)
            + struct.pack('<I', 1) + b'c'
            + struct.pack('<I', 2) + b'L1'
            + struct.pack('<I', 0) + bytes(8))
        chunk = lambda tag, body: (
            tag + struct.pack('<I', len(body)) + body)
        world = chunk(b'BT_INFO ', info)
        with self.assertRaises(SavError):
            load_info_area_key(world + b'BT_')
        with self.assertRaises(SavError):
            load_info_area_key(world + world)
        with self.assertRaises(SavError):
            load_info_area_key(chunk(b'BT_INFO ', info + b'x'))
        bad_ascii = bytearray(info)
        bad_ascii[4 + 1 + 4 + 32 + 4 + 1 + 4] = 0xFF
        with self.assertRaises(SavError):
            load_info_area_key(chunk(b'BT_INFO ', bytes(bad_ascii)))
        too_long = (
            info[:46] + struct.pack('<I', 0x105) + b'A' * 0x105
            + struct.pack('<I', 0) + bytes(8))
        with self.assertRaises(SavError):
            load_info_area_key(chunk(b'BT_INFO ', too_long))

    def test_each_saved_area_key_matches_a_per_level_record(self):
        from save_browser import configured_save_slots

        slots = configured_save_slots()
        self.assertEqual(
            [slot.saved_area_key for slot in slots],
            ['L1_3', 'RL_5', 'L106', 'L3_1', 'L1_2_10',
             'L1_1', 'L25_2', 'L1_3', 'L1_2', 'L1_3'])
        for slot in slots:
            self.assertIn(slot.saved_area_key, slot.level_record_names)

    def test_visited_records_and_saved_area_key_remain_distinct(self):
        from save_browser import configured_save_slots, visited_and_saved_area

        progress = visited_and_saved_area(configured_save_slots())
        by_number = {row.number: row for row in progress}
        self.assertEqual(by_number[0].visited_count, 1)
        self.assertEqual(by_number[0].saved_area_key, 'L1_3')
        self.assertEqual(by_number[8].visited_count, 2)
        # Slots 4/5 share visited counts but have distinct BT_INFO area keys.
        self.assertEqual(by_number[4].visited_count, 14)
        self.assertEqual(by_number[5].visited_count, 14)
        self.assertEqual(by_number[4].saved_area_key, 'L1_2_10')
        self.assertEqual(by_number[5].saved_area_key, 'L1_1')


    def test_dialogue_checkpoints_share_across_travel(self):
        from save_browser import dialogue_checkpoints

        by_number = {row.number: row for row in dialogue_checkpoints()}
        # Slots 0/8/9: same dialogue checkpoint despite 1/2/1 visited.
        for number in (0, 8, 9):
            self.assertEqual(by_number[number].last_phrase, 15151.0)
            self.assertEqual(by_number[number].last_answer, 13699.0)
            self.assertEqual(by_number[number].kotar_povtor, 1.0)
        # alk is 0.0 in every slot; povtor reads 1/3/6.
        self.assertTrue(all(row.alk == 0.0 for row in by_number.values()))
        self.assertEqual(by_number[1].kotar_povtor, 6.0)
        # Slots 4/5: same visited set, different dialogue progress too.
        self.assertNotEqual(
            (by_number[4].last_phrase, by_number[4].last_answer),
            (by_number[5].last_phrase, by_number[5].last_answer))

    def test_hero_chunk_span_is_exact_in_every_slot(self):
        from save_reader import load_hero, load_world

        for number in range(10):
            _magic, world = load_world(read_slot(number))
            length, body = load_hero(world)
            self.assertEqual(len(body), length)
            self.assertTrue(world.endswith(body))
        _magic, world0 = load_world(read_slot(0))
        length0, _body0 = load_hero(world0)
        self.assertEqual(length0, 2404)

    def test_hero_head_words_and_stable_prefix(self):
        import struct

        from save_reader import load_hero, load_world

        bodies = {}
        for number in (0, 7, 9):
            _magic, world = load_world(read_slot(number))
            bodies[number] = load_hero(world)[1]
        # Serializer header words (iteration 575): identical saves share
        # them, the divergent-checkpoint save does not.
        self.assertEqual(struct.unpack_from('<3I', bodies[0], 0), (279, 71, 7))
        self.assertEqual(struct.unpack_from('<3I', bodies[9], 0), (279, 71, 7))
        self.assertEqual(struct.unpack_from('<3I', bodies[7], 0), (275, 70, 3))
        # Slots 0/9 (same checkpoint) share the full [0:1864] prefix and
        # differ only in the volatile tail zone.
        self.assertEqual(bodies[0][:1864], bodies[9][:1864])
        self.assertNotEqual(bodies[0][1864:], bodies[9][1864:])

    def test_hero_shared_middle_across_same_visited(self):
        from save_reader import load_hero, load_world

        _magic, world4 = load_world(read_slot(4))
        _magic, world5 = load_world(read_slot(5))
        body4 = load_hero(world4)[1]
        body5 = load_hero(world5)[1]
        self.assertEqual(len(body4), len(body5))
        # Same 14 visited levels: per-level records are position
        # independent; per-save state lives in the head band, one
        # byte at 1856, and the tail band.
        self.assertEqual(body4[9:1856], body5[9:1856])
        self.assertEqual(body4[1857:6124], body5[1857:6124])
        self.assertNotEqual(body4[:9], body5[:9])
        self.assertNotEqual(body4[1856], body5[1856])
        self.assertNotEqual(body4[6124:], body5[6124:])

    def test_hero_tail_is_volatile(self):
        from save_reader import load_hero, load_world

        _magic, world0 = load_world(read_slot(0))
        _magic, world9 = load_world(read_slot(9))
        body0 = load_hero(world0)[1]
        body9 = load_hero(world9)[1]
        # Same checkpoint and position, yet the tail still differs: the
        # tail band is volatile (clock/random), not a position signal.
        self.assertEqual(body0[:1864], body9[:1864])
        self.assertNotEqual(body0[1864:], body9[1864:])


if __name__ == '__main__':
    unittest.main(verbosity=2)
