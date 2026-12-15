import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from replay.bt_vars import load_vars_full, write_vars_full
from replay.diary_blocks import read_diary_chunk, write_diary_chunk
from replay.hero_chunk import read_hero_chunk, write_hero_chunk
from replay.hstry_chunk import read_hstry_chunk, write_hstry_chunk
from replay.save_reader import load_world
from replay.tribe_chunk import read_tribe_chunk, write_tribe_chunk
from replay.world_chunks import WORLD_TAGS, join_world, split_world


def world_of(slot):
    data = (resolve_host_path('authoritative_zlato2') / 'Saves'
            / ('slot%d.sav' % slot)).read_bytes()
    return load_world(data)[1]


class WorldChunksTest(unittest.TestCase):
    def test_tiling_and_join_roundtrip(self):
        for slot in (0, 1):
            world = world_of(slot)
            parts = split_world(world)
            self.assertEqual([t for t, _b in parts], list(WORLD_TAGS))
            self.assertEqual(join_world(parts), world)

    def test_writer_composed_roundtrip(self):
        # Every framed chunk re-emitted by its own writer; SCRN and
        # INFO bodies carried opaque.
        for slot in (0, 1):
            world = world_of(slot)
            parts = dict(split_world(world))
            rebuilt = [
                (b'BT_SCRN ', parts[b'BT_SCRN ']),
                (b'BT_INFO ', parts[b'BT_INFO ']),
                (b'BT_VARS ', write_vars_full(
                    load_vars_full(b'BT_VARS ' + _len(parts[b'BT_VARS '])
                                   + parts[b'BT_VARS ']))[12:]),
                (b'BT_TRIBE', write_tribe_chunk(
                    read_tribe_chunk(b'BT_TRIBE'
                                     + _len(parts[b'BT_TRIBE'])
                                     + parts[b'BT_TRIBE'])['names'],
                    read_tribe_chunk(b'BT_TRIBE'
                                     + _len(parts[b'BT_TRIBE'])
                                     + parts[b'BT_TRIBE'])['matrix'])[12:]),
                (b'BT_DIARY', write_diary_chunk(
                    read_diary_chunk(b'BT_DIARY'
                                     + _len(parts[b'BT_DIARY'])
                                     + parts[b'BT_DIARY'])['groups'],
                    read_diary_chunk(b'BT_DIARY'
                                     + _len(parts[b'BT_DIARY'])
                                     + parts[b'BT_DIARY'])['records'])[12:]),
                (b'BT_HSTRY', write_hstry_chunk(
                    read_hstry_chunk(b'BT_HSTRY'
                                     + _len(parts[b'BT_HSTRY'])
                                     + parts[b'BT_HSTRY'])['first'],
                    read_hstry_chunk(b'BT_HSTRY'
                                     + _len(parts[b'BT_HSTRY'])
                                     + parts[b'BT_HSTRY'])['second'],
                    read_hstry_chunk(b'BT_HSTRY'
                                     + _len(parts[b'BT_HSTRY'])
                                     + parts[b'BT_HSTRY'])['tail'])[12:]),
                (b'BT_HERO ', write_hero_chunk(
                    read_hero_chunk(b'BT_HERO '
                                    + _len(parts[b'BT_HERO '])
                                    + parts[b'BT_HERO '])['hero'],
                    read_hero_chunk(b'BT_HERO '
                                    + _len(parts[b'BT_HERO '])
                                    + parts[b'BT_HERO '])['children'])[12:]),
            ]
            self.assertEqual(join_world(rebuilt), world)


def _len(body):
    import struct
    return struct.pack('<I', len(body))


if __name__ == '__main__':
    unittest.main()
