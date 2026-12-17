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

    def test_pair_permutation_moves_positions_not_matrix(self):
        # FUN_140168e4 inserts (name -> aux) pairs in stream order but
        # allocates the matrix rows by NUMERIC index; FUN_14016998 then
        # indexes rows by the numeric value passed in (+0x150c at the
        # consumers).  A whole-pair permutation - never a row reorder by
        # name order - keeps every name->aux mapping and every matrix
        # byte identical while changing which pair sits on which row.
        names = [(2, b'a'), (0, b'b'), (1, b'c')]
        matrix = bytes([10, 11, 12, 20, 21, 22, 30, 31, 32])
        parsed = read_tribe_chunk(write_tribe_chunk(names, matrix))
        mapping = {name: aux for aux, name in parsed['names']}
        self.assertEqual(mapping, {b'a': 2, b'b': 0, b'c': 1})
        # positional row of b is 1, aux row of b is 0: different cells
        self.assertEqual(parsed['matrix'][1 * 3 + 2], 22)
        self.assertEqual(parsed['matrix'][mapping[b'b'] * 3 + mapping[b'c']],
                         11)
        permuted = [names[1], names[2], names[0]]
        parsed2 = read_tribe_chunk(write_tribe_chunk(permuted, matrix))
        self.assertEqual(parsed2['names'], permuted)
        self.assertEqual(parsed2['matrix'], matrix)
        self.assertEqual({name: aux for aux, name in parsed2['names']},
                         mapping)
        # the b row now sits at position 0; aux indexing did not move
        self.assertEqual(parsed2['matrix'][0 * 3 + 1], 11)
        self.assertEqual(parsed2['matrix'][mapping[b'b'] * 3 + mapping[b'c']],
                         11)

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
