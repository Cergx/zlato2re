"""Tile geometry tests (l1_3/l1_2)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.tile_grid import load_grid, tile_at


class TileGridTest(unittest.TestCase):
    def test_l1_3_dims_exact(self):
        width, height, payload = load_grid('l1_3')
        self.assertEqual((width, height), (174, 174))
        self.assertEqual(len(payload), 174 * 174 * 24)

    def test_l1_2_dims_exact(self):
        width, height, payload = load_grid('l1_2')
        self.assertEqual((width, height), (168, 164))
        self.assertEqual(len(payload), 168 * 164 * 24)

    def test_hero_tile_is_floor(self):
        grid = load_grid('l1_3')
        raw = tile_at(grid, 139, 35)
        self.assertEqual(raw.hex(' '),
                         '00 00 04 00 ff ff 00 00 04 00 ff ff '
                         '00 00 04 00 ff ff 00 00 04 00 ff ff')

    def test_void_tiles_differ(self):
        grid = load_grid('l1_3')
        floor = tile_at(grid, 139, 35)
        self.assertNotEqual(tile_at(grid, 0, 0), floor)
        self.assertNotEqual(tile_at(grid, 173, 173), floor)

    def test_out_of_range_refuses(self):
        grid = load_grid('l1_3')
        with self.assertRaises(IndexError):
            tile_at(grid, 174, 0)


if __name__ == '__main__':
    unittest.main()
