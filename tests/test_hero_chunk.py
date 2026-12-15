import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from replay.hero_chunk import read_hero_chunk, write_hero_chunk
from replay.save_reader import load_world


def hero_chunk(slot):
    data = (resolve_host_path('authoritative_zlato2') / 'Saves'
            / ('slot%d.sav' % slot)).read_bytes()
    world = load_world(data)[1]
    start = world.find(b'BT_HERO ')
    import struct
    length, = struct.unpack_from('<I', world, start + 8)
    return world[start:start + 12 + length]


class HeroChunkTest(unittest.TestCase):
    def test_slot0_roundtrip(self):
        chunk = hero_chunk(0)
        parsed = read_hero_chunk(chunk)
        self.assertEqual(parsed['children'], [])
        self.assertEqual(write_hero_chunk(parsed['hero'], []), chunk)

    def test_slot1_roundtrip(self):
        # Hero + Zemfira + Ilon companions, byte-identical.
        chunk = hero_chunk(1)
        parsed = read_hero_chunk(chunk)
        hero = parsed['hero']
        self.assertEqual((hero['life'], hero['ep'], hero['ap']),
                         (80, 50, 38))
        self.assertEqual(len(parsed['children']), 2)
        self.assertEqual(parsed['children'][0]['pid'],
                         b'L2_1.P143_Zemfira')
        self.assertEqual(parsed['children'][1]['pid'],
                         b'L0.P357_Evil_Ghost')
        self.assertEqual(parsed['children'][0]['pools'][1], 44)
        self.assertEqual(parsed['children'][1]['pools'][1], 99)
        self.assertEqual(write_hero_chunk(hero, parsed['children']),
                         chunk)

    def test_refusals(self):
        chunk = hero_chunk(0)
        with self.assertRaises(ValueError):
            read_hero_chunk(chunk[:-1])
        parsed = read_hero_chunk(chunk)
        parsed['hero']['copy'] = b'x'
        with self.assertRaises(ValueError):
            write_hero_chunk(parsed['hero'], [])


if __name__ == '__main__':
    unittest.main()
