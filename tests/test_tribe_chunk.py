import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from replay.save_reader import load_world
from replay.tribe_chunk import read_tribe_chunk, write_tribe_chunk


def tribe_chunk(slot):
    data = (resolve_host_path('authoritative_zlato2') / 'Saves'
            / ('slot%d.sav' % slot)).read_bytes()
    world = load_world(data)[1]
    start = world.find(b'BT_TRIBE')
    import struct
    length, = struct.unpack_from('<I', world, start + 8)
    return world[start:start + 12 + length]


class TribeChunkTest(unittest.TestCase):
    def test_slot1_roundtrip(self):
        # FUN_140168e4 framing: 234 names + 234x234 matrix,
        # writer reproduces the packaged chunk byte-identically.
        chunk = tribe_chunk(1)
        parsed = read_tribe_chunk(chunk)
        self.assertEqual(parsed['count'], 234)
        self.assertEqual(len(parsed['names'][0][1]), 13)
        self.assertEqual(parsed['names'][1][1], b'snake')
        self.assertEqual(len(parsed['matrix']), 234 * 234)
        self.assertEqual(write_tribe_chunk(parsed['names'],
                                           parsed['matrix']), chunk)

    def test_slot0_roundtrip(self):
        chunk = tribe_chunk(0)
        parsed = read_tribe_chunk(chunk)
        self.assertEqual(write_tribe_chunk(parsed['names'],
                                           parsed['matrix']), chunk)

    def test_slot1_hero_is_a_stored_zero_group(self):
        # the 'hero' row exists with group 0: a successful lookup returns
        # a stored 0, the same value a miss leaves because FUN_140162e4
        # discards the 14007b74 success flag. 0 alone is not proof of a
        # hit; the name's presence is.
        parsed = read_tribe_chunk(tribe_chunk(1))
        self.assertEqual([aux for aux, name in parsed['names']
                          if name == b'hero'], [0])

    def test_synthetic_and_refusals(self):
        blob = write_tribe_chunk([(7, b'ab'), (9, b'cde')], b'\x01\x02\x03\x04')
        parsed = read_tribe_chunk(blob)
        self.assertEqual(parsed['names'], [(7, b'ab'), (9, b'cde')])
        self.assertEqual(parsed['matrix'], b'\x01\x02\x03\x04')
        with self.assertRaises(ValueError):
            read_tribe_chunk(blob[:-1])
        with self.assertRaises(ValueError):
            write_tribe_chunk([(1, b'x')], b'\x00\x00')


if __name__ == '__main__':
    unittest.main()
