"""Door-layer tests: native setter polarity + warehouse passage effect.

door_sklad CG cells are the only connection between the warehouse
interior component and the outside (flood-fill census 2026-12-15):
closed -> no route; open -> route exists (through the CG cells).
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.door_layer import DoorLayer
from replay.pathfind import find_path_to_dest

W = H = 348
INSIDE = (253, 103)    # warehouse interior, statically free
OUTSIDE = (262, 110)   # beyond the wall band, statically free


class DoorLayerTest(unittest.TestCase):
    def test_records_join_groups(self):
        layer = DoorLayer('l1_3')
        self.assertEqual(len(layer.doors), 5)
        sklad = layer.doors['door_sklad']
        self.assertEqual(len(sklad['cg']), 8)
        self.assertEqual(len(sklad['alt']), 168)
        self.assertEqual(sklad['open_trigger'], 'L1_3_T16_to_open_sklad')

    def test_closed_blocks_passage_open_connects(self):
        layer = DoorLayer('l1_3')
        pg = [-1] * (W * H)
        found_closed, _, _ = find_path_to_dest(
            W, H, pg, layer.blocked, W, H, INSIDE, OUTSIDE, [(0, 0)],
            blocked_id=-1, los=lambda a, b: True)
        self.assertFalse(found_closed)
        layer.set_state('door_sklad', 1)
        found_open, _, raw = find_path_to_dest(
            W, H, pg, layer.blocked, W, H, INSIDE, OUTSIDE, [(0, 0)],
            blocked_id=-1, los=lambda a, b: True)
        self.assertTrue(found_open)
        self.assertTrue(any(c in layer.doors['door_sklad']['cg']
                            for c in raw))

    def test_toggle_flips_and_reblocks(self):
        layer = DoorLayer('l1_3')
        cell = (255, 112)  # CG_sklad passage cell
        self.assertTrue(layer.blocked(*cell))
        self.assertEqual(layer.toggle('door_sklad'), 1)
        self.assertTrue(layer.is_open('door_sklad'))
        self.assertFalse(layer.blocked(*cell))
        self.assertEqual(layer.toggle('door_sklad'), 0)
        self.assertTrue(layer.blocked(*cell))

    def test_initial_open_param(self):
        layer = DoorLayer('l1_3', initial_open=('door_sklad',))
        self.assertTrue(layer.is_open('door_sklad'))
        self.assertFalse(layer.is_open('door_kelya1'))


if __name__ == '__main__':
    unittest.main()
