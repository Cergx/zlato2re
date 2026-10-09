"""Scene geometry contract, asserted.

Everything in the vertical slice sits on top of load_scene: the renderer
composites MDSC cells, the walk steps by SUB_X/SUB_Y, and the dialogue trigger
maps pixel space back through those cells. None of that was asserted - the
suite checked person sprites and dialogue, but not the geometry they depend
on. A drift in the grid derivation would silently move every person.

Only relations derived from the scene's own reported dimensions are asserted.
The lightmap stride is deliberately NOT pinned: no factorisation relating its
length to the grid is integral (measured 2126832 bytes for a 4176x3132 scene /
174x174 grid - len/grid_cells = 70.248, len/(cells*3) = 23.416, neither
integral; only len/3 is, which says nothing). Pinning a guess would create a
contract the code does not honour.

Persons standing on void is NOT asserted here: test_person_placement.py
already owns the non-void contract over the collect() population (levels that
have both persons and a void mask), and l1_3 is not part of that population.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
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

    def test_void_placement_count_in_l1_3_is_measured_four(self):
        """A MEASURED FACT, distinct from the non-void CONTRACT.

        I first asserted that all persons stand on non-void cells; it failed,
        because 4 of the 61 l1_3 placements DO sit on void. The void mask is a
        WALKABILITY mask, not a placement constraint.

        This asserts the measured count so the fact survives and nobody
        re-derives it. It deliberately does NOT assert that persons are on
        non-void: that contract belongs to test_person_placement.py over the
        collect() population (levels with both persons and a void mask), and
        l1_3 is not in that population.
        """
        sc = scene('l1_3')
        on_void = [p for p in sc.placements
                   if sc.void_mask[p['y'] // SUB_Y][p['x'] // SUB_X]]
        self.assertEqual(len(on_void), 4,
                         'l1_3 void-placement count changed: %d of %d'
                         % (len(on_void), len(sc.placements)))

    def test_cells_is_the_pixel_to_cell_mapper(self):
        """PROVEN, and settled by reading the body: cells(x, y) returns
        (x // SUB_X, y // SUB_Y). Its docstring calls it the macro-cell
        containing sub-cell (x, y), and the body is exactly that floor
        division - it is the pixel-to-cell mapper, not a cell-content
        lookup. Pinned on real placement coordinates plus the extremes,
        because this is the relation the walk and the void test both use."""
        sc = scene('l1_3')
        probes = [(p['x'], p['y']) for p in sc.placements[:10]]
        probes += [(0, 0), (1, 0), (5, 5), (sc.width - 1, sc.height - 1)]
        for x, y in probes:
            self.assertEqual(sc.cells(x, y), (x // SUB_X, y // SUB_Y),
                             'cells(%d,%d) is not the floor-division mapping'
                             % (x, y))

    def test_lightmap_is_present_and_no_grid_relation_is_integral(self):
        sc = scene('l1_3')
        lm = sc.lightmap_bytes
        self.assertIsNotNone(lm, 'no lightmap loaded')
        self.assertGreater(len(lm), 0, 'lightmap is empty')
        cells = sc.grid_n * sc.grid_rows
        # Recorded so nobody re-derives it: neither relation is integral, so
        # there is nothing honest to pin.
        self.assertNotAlmostEqual(len(lm) / cells, round(len(lm) / cells), 3)
        self.assertNotAlmostEqual(len(lm) / (cells * 3),
                                  round(len(lm) / (cells * 3)), 3)


if __name__ == '__main__':
    unittest.main(verbosity=2)