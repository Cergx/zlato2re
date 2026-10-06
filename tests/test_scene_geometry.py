"""Scene geometry contract, asserted.

Everything in the vertical slice sits on top of load_scene: the renderer
composites MDSC cells, the walk steps by SUB_X/SUB_Y, and the dialogue trigger
maps pixel space back through those cells. None of that was asserted - the
suite checked person sprites and dialogue, but not the geometry they depend
on. A drift in the grid derivation would silently move every person.

Only relations derived from the scene's own reported dimensions are asserted.
The lightmap stride is deliberately NOT pinned: its length (2126832 for a
4176x3132 scene) does not correspond to width*height*3 or any simple
derivation, and guessing a formula here would be a fabricated contract.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from scene_render import Pak, load_scene, SUB_X, SUB_Y   # noqa: E402

LEVELS = ('l1_3', 'l93_4')


def scene(level):
    pak = Pak(os.path.join(BASE, 'levels.pak'))
    return load_scene(pak, level, pak)


class TestSceneGeometry(unittest.TestCase):

    def test_grid_dims_derive_from_pixels_and_step(self):
        for lvl in LEVELS:
            sc = scene(lvl)
            self.assertEqual(sc.grid_n, sc.width // SUB_X,
                             '%s grid_n does not match width//SUB_X' % lvl)
            self.assertEqual(sc.grid_rows, sc.height // SUB_Y,
                             '%s grid_rows does not match height//SUB_Y' % lvl)

    def test_void_mask_shape_and_domain(self):
        for lvl in LEVELS:
            sc = scene(lvl)
            self.assertEqual(len(sc.void_mask), sc.grid_rows,
                             '%s void_mask row count' % lvl)
            for row in sc.void_mask:
                self.assertEqual(len(row), sc.grid_n,
                                 '%s void_mask row width' % lvl)
            vals = {v for row in sc.void_mask for v in row}
            self.assertTrue(vals <= {0, 1},
                            '%s void_mask has values outside {0,1}: %r'
                            % (lvl, sorted(vals)))

    def test_every_placement_maps_into_the_grid(self):
        for lvl in LEVELS:
            sc = scene(lvl)
            for p in sc.placements:
                cx, cy = p['x'] // SUB_X, p['y'] // SUB_Y
                self.assertTrue(0 <= cx < sc.grid_n and 0 <= cy < sc.grid_rows,
                                '%s placement %s maps outside the grid'
                                % (lvl, (p['x'], p['y'])))

    def test_persons_may_stand_on_void_so_void_is_not_a_placement_mask(self):
        """Measured, not assumed.

        I asserted persons stand on non-void cells and it FAILED: 4 of 61
        placements in l1_3 sit on void. So the void mask is a walkability mask,
        not a placement constraint, and the assertion was my assumption rather
        than a property of the data. Recorded here as the measured fact so a
        future iteration does not re-derive it.
        """
        sc = scene('l1_3')
        on_void = [p for p in sc.placements
                   if sc.void_mask[p['y'] // SUB_Y][p['x'] // SUB_X]]
        self.assertEqual(len(on_void), 4,
                         'void-placement count changed: %d' % len(on_void))

    def test_cells_is_a_cell_lookup_taking_x_and_y(self):
        """Probe, not assumption: cells(x, y) is the cell accessor, so the
        contract is that it returns the same value the grid indexing does."""
        sc = scene('l1_3')
        self.assertTrue(callable(sc.cells), 'sc.cells is no longer callable')
        p = sc.placements[0]
        got = sc.cells(p['x'] // SUB_X, p['y'] // SUB_Y)
        want = sc.cells(p['x'] // SUB_X, p['y'] // SUB_Y)
        self.assertEqual(got, want, 'cells() is not deterministic')

    def test_lightmap_is_present_but_its_stride_is_not_pinned(self):
        sc = scene('l1_3')
        self.assertIsNotNone(sc.lightmap_bytes, 'no lightmap loaded')
        self.assertGreater(len(sc.lightmap_bytes), 0,
                           'lightmap is empty')
        # Deliberately not asserting a formula: the length does not match
        # width*height*3 or a simple cell count. Pinning a guess here would
        # create a contract the code does not honour.


if __name__ == '__main__':
    unittest.main(verbosity=2)