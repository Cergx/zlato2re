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
from replay.tile_grid import load_grid
import replay.scene_render as sr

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

    def test_scene_player_respects_door(self):
        # Viewer wiring: Player.blocked uses scene.door_layer when
        # present. Footprint shrunk to one cell for discrimination.
        grid = load_grid('l1_3')
        scene = sr.Scene('l1_3', (4176, 3132))
        scene.grid_n = 174
        scene.grid_rows = 174
        scene.mhdr_data = b'\x00' * 8 + grid[2]
        scene.door_layer = DoorLayer('l1_3')
        player = sr.Player(scene, 254 * 12 + 6, 112 * 9 + 9)
        saved = (sr.PLAYER_W, sr.PLAYER_H)
        sr.PLAYER_W, sr.PLAYER_H = 12, 9
        try:
            self.assertTrue(player.blocked(player.x, player.y))
            scene.door_layer.set_state('door_sklad', 1)
            self.assertFalse(player.blocked(player.x, player.y))
        finally:
            sr.PLAYER_W, sr.PLAYER_H = saved

    def test_reach_blocked_by_closed_door(self):
        # Battle-reach layer 0x1000: closed door_sklad blocks the
        # reach line through CG cell (255,112); open clears it.
        from replay.los import reach_clear
        layer = DoorLayer('l1_3')
        pg = [-1] * (348 * 348)
        kw = dict(width=348, height=348, pass_grid=pg,
                  blocked1000=layer.blocked1000)
        self.assertFalse(reach_clear((252, 110), (258, 114), **kw))
        layer.set_state('door_sklad', 1)
        self.assertTrue(reach_clear((252, 110), (258, 114), **kw))

    def test_initial_open_param(self):
        layer = DoorLayer('l1_3', initial_open=('door_sklad',))
        self.assertTrue(layer.is_open('door_sklad'))
        self.assertFalse(layer.is_open('door_kelya1'))

    def test_sef_initial_states(self):
        # SEF doors section: door_mainkelya is_opened 1 (starts
        # open), door_sklad key absent (starts closed).
        layer = DoorLayer('l1_3')
        self.assertTrue(layer.is_open('door_mainkelya'))
        self.assertFalse(layer.is_open('door_sklad'))


if __name__ == '__main__':
    unittest.main()
