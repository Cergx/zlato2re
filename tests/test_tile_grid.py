"""Tile geometry tests (l1_3/l1_2)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.tile_grid import cell_blocked, load_cgrp, load_grid, tile_at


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
        # Column-major file order (tx*H+ty): the old row-major
        # (139, 35) is the transposed tile of (35, 139).
        grid = load_grid('l1_3')
        raw = tile_at(grid, 35, 139)
        self.assertEqual(raw.hex(' '),
                         '00 00 04 00 ff ff 00 00 04 00 ff ff '
                         '00 00 04 00 ff ff 00 00 04 00 ff ff')

    def test_void_tiles_differ(self):
        grid = load_grid('l1_3')
        floor = tile_at(grid, 35, 139)
        self.assertNotEqual(tile_at(grid, 0, 0), floor)
        self.assertNotEqual(tile_at(grid, 173, 173), floor)

    def test_static_bit_reproduces_rl5_native_fixture(self):
        # The RL_5 captured patch (native bit 0x100 << subindex
        # queried from the live game) must be reproduced exactly
        # by the offline MHDR predicate: 0 FP / 0 FN over bounds.
        import json
        fx = json.loads((ROOT / 'evidence' / 'scenarios'
                         / 'slot1-rl5-route-world.json'
                         ).read_text(encoding='utf-8'))
        truth = {tuple(c) for c in fx['terrain_blocked_cells']}
        grid = load_grid('rl_5')
        pred = {(x, y) for x in range(54, 81) for y in range(64, 91)
                if cell_blocked(grid, x, y)}
        self.assertEqual(pred, truth)

    def test_cgrp_groups_exact(self):
        groups = load_cgrp('l1_3')
        self.assertEqual(len(groups), 11)
        self.assertEqual(groups['default'], [])
        sklad = set(groups['CG_sklad'])
        self.assertEqual(len(sklad), 8)
        # Door passage cells are statically free in MHDR (the
        # closed-door layer blocks them at runtime instead).
        grid = load_grid('l1_3')
        free = [c for c in sklad if not cell_blocked(grid, *c)]
        self.assertGreaterEqual(len(free), 7)

    def test_out_of_range_refuses(self):
        grid = load_grid('l1_3')
        with self.assertRaises(IndexError):
            tile_at(grid, 174, 0)


if __name__ == '__main__':
    unittest.main()
