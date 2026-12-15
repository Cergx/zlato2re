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

    def test_scene_carries_door_layer_opt_in(self):
        # Scene loads carry a DoorLayer for explicit consumers;
        # Player.blocked keeps the void-mask walk contract (see
        # scene_render.Player docstring / battery triage).
        grid = load_grid('l1_3')
        scene = sr.Scene('l1_3', (4176, 3132))
        scene.grid_n = 174
        scene.grid_rows = 174
        scene.mhdr_data = b'\x00' * 8 + grid[2]
        scene.door_layer = DoorLayer('l1_3')
        self.assertTrue(scene.door_layer.blocked(255, 112))
        scene.door_layer.set_state('door_sklad', 1)
        self.assertFalse(scene.door_layer.blocked(255, 112))

    def test_door_layer_clone_independence(self):
        layer = DoorLayer('l1_3')
        clone = layer.clone()
        clone.set_state('door_sklad', 1)
        self.assertTrue(clone.is_open('door_sklad'))
        self.assertFalse(layer.is_open('door_sklad'))
        clone.toggle('door_sklad')
        self.assertFalse(clone.is_open('door_sklad'))
        self.assertFalse(layer.is_open('door_sklad'))

    def test_scene_cache_door_isolation(self):
        # Regression (2026-12-16): two load_scene copies from the
        # memoized cache shared one mutable door_layer; opening
        # door_sklad in the first opened it in the second and in
        # every later fresh load.
        import os
        from automation.host_paths import resolve_host_path
        from scene_render import Pak, load_scene
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        s1 = load_scene(levels, 'l1_3', levels, scripts, None)
        s2 = load_scene(levels, 'l1_3', levels, scripts, None)
        self.assertIsNot(s1.door_layer, s2.door_layer)
        self.assertFalse(s1.door_layer.is_open('door_sklad'))
        s1.door_layer.set_state('door_sklad', 1)
        self.assertTrue(s1.door_layer.is_open('door_sklad'))
        self.assertFalse(s2.door_layer.is_open('door_sklad'))
        s3 = load_scene(levels, 'l1_3', levels, scripts, None)
        self.assertFalse(s3.door_layer.is_open('door_sklad'))

    def test_native_player_footprint_admission(self):
        # Opt-in native Player: center-cell collision via door layer.
        # l1_3 points:0 entry (279,71) admits; warehouse interior
        # cell (253,103) admits with the door irrelevant; a CG
        # passage cell neighborhood stays blocked while closed
        # because the 3x3 footprint overlaps the wall band.
        grid = load_grid('l1_3')
        scene = sr.Scene('l1_3', (4176, 3132))
        scene.grid_n = 174
        scene.grid_rows = 174
        scene.mhdr_data = b'\x00' * 8 + grid[2]
        scene.door_layer = DoorLayer('l1_3')
        px, py = 279 * 12 + 6, 71 * 9 + 4
        self.assertFalse(sr.Player(scene, px, py, native=True).blocked(px, py))
        ix, iy = 253 * 12 + 6, 103 * 9 + 4
        self.assertFalse(sr.Player(scene, ix, iy, native=True).blocked(ix, iy))
        # default Player remains the void-mask contract
        self.assertFalse(sr.Player(scene, px, py).native)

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
        # open), door_sklad key absent (starts closed), kelya1-3
        # absent from SEF entirely (no native door object: live
        # probe 2026-12-16 showed CG bits == static bits).
        from replay.tile_grid import cell_blocked
        layer = DoorLayer('l1_3')
        self.assertTrue(layer.is_open('door_mainkelya'))
        self.assertFalse(layer.is_open('door_sklad'))
        self.assertIsNone(layer.doors['door_kelya1']['state'])
        self.assertFalse(layer.is_open('door_kelya1'))
        # absent door contributes nothing: blocked == static
        cell = (167, 38)  # CG_kelya1 cell, statically free
        self.assertEqual(layer.blocked(*cell), cell_blocked(layer.grid, *cell))
        # open mainkelya clears even statically-blocked CG cells
        # (live probe: static100=2 -> live100=0)
        statics = [c for c in layer.doors['door_mainkelya']['cg']
                   if cell_blocked(layer.grid, *c)]
        self.assertTrue(statics)
        for c in statics:
            self.assertFalse(layer.blocked(*c))


if __name__ == '__main__':
    unittest.main()
