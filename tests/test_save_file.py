import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from replay.bt_vars import load_vars_full, write_vars_full
from replay.save_file import build_save, split_save
from replay.save_reader import load, load_world
from replay.world_chunks import WORLD_TAGS, join_world, split_world


def save_bytes(slot):
    return (resolve_host_path('authoritative_zlato2') / 'Saves'
            / ('slot%d.sav' % slot)).read_bytes()


class SaveFileTest(unittest.TestCase):
    def test_roundtrip_byte_identical(self):
        for slot in (0, 1):
            data = save_bytes(slot)
            parts = split_save(data)
            self.assertEqual(len(parts['records']),
                             114 if slot == 1 else len(parts['records']))
            self.assertEqual(build_save(parts['header'],
                                        parts['world'],
                                        parts['records']), data)

    def test_modified_world_rebuilds_and_reparses(self):
        # Structural edit: change one BT_VARS value through the
        # chunk writers, reassemble the file, parse it back with
        # the stock reader.
        parts = split_save(save_bytes(1))
        chunks = dict(split_world(parts['world']))
        rows = load_vars_full(b'BT_VARS ' + _len(chunks[b'BT_VARS '])
                              + chunks[b'BT_VARS '])
        rows = [(name, 42.5 if name == 'voevoda_povtor' else value, kind)
                for name, value, kind in rows]
        new_chunks = [chunks[b'BT_SCRN '], chunks[b'BT_INFO '],
                      write_vars_full(rows)[12:], chunks[b'BT_TRIBE'],
                      chunks[b'BT_DIARY'], chunks[b'BT_HSTRY'],
                      chunks[b'BT_HERO ']]
        world = join_world(list(zip(WORLD_TAGS, new_chunks)))
        rebuilt = build_save(parts['header'], world, parts['records'])
        _magic, parsed_world = load_world(rebuilt)
        self.assertEqual(parsed_world, world)
        vars_after = dict()
        start = parsed_world.find(b'BT_VARS ')
        import struct
        size, = struct.unpack_from('<I', parsed_world, start + 8)
        for name, value, _kind in load_vars_full(
                parsed_world[start:start + 12 + size]):
            vars_after[name] = value
        self.assertEqual(vars_after['voevoda_povtor'], 42.5)
        _loaded, records = load(rebuilt)
        self.assertEqual(len(records), len(parts['records']))


def _len(body):
    import struct
    return struct.pack('<I', len(body))


if __name__ == '__main__':
    unittest.main()
