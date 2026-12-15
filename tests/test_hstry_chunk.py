import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from replay.hstry_chunk import read_hstry_chunk, write_hstry_chunk
from replay.save_reader import load_world


def hstry_chunk(slot):
    data = (resolve_host_path('authoritative_zlato2') / 'Saves'
            / ('slot%d.sav' % slot)).read_bytes()
    world = load_world(data)[1]
    start = world.find(b'BT_HSTRY')
    import struct
    length, = struct.unpack_from('<I', world, start + 8)
    return world[start:start + 12 + length]


class HstryChunkTest(unittest.TestCase):
    def test_slot1_roundtrip(self):
        chunk = hstry_chunk(1)
        parsed = read_hstry_chunk(chunk)
        self.assertEqual(len(parsed['first']), 17)
        self.assertEqual(len(parsed['first'][0]), 3)
        self.assertEqual(parsed['tail'], 2)
        self.assertEqual(write_hstry_chunk(parsed['first'],
                                           parsed['second'],
                                           parsed['tail']), chunk)

    def test_slot0_roundtrip(self):
        chunk = hstry_chunk(0)
        parsed = read_hstry_chunk(chunk)
        self.assertEqual(len(parsed['first']), 1)
        self.assertEqual(write_hstry_chunk(parsed['first'],
                                           parsed['second'],
                                           parsed['tail']), chunk)

    def test_synthetic_and_refusals(self):
        blob = write_hstry_chunk([[b'ab', b'cde'], []], [[b'x']], tail=2)
        parsed = read_hstry_chunk(blob)
        self.assertEqual(parsed['first'], [[b'ab', b'cde'], []])
        self.assertEqual(parsed['second'], [[b'x']])
        self.assertEqual(parsed['tail'], 2)
        with self.assertRaises(ValueError):
            read_hstry_chunk(blob[:-2])
        with self.assertRaises(ValueError):
            read_hstry_chunk(b'XX' + blob[2:])


if __name__ == '__main__':
    unittest.main()
