import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from functools import partial

from replay.los import los_clear
from replay.pathfind import find_path_to_dest


def kw(**over):
    base = dict(width=20, height=20, pass_grid=[0] * 400,
                collision=lambda x, y: False, mgr_w=20, mgr_h=20,
                footprint=[], blocked_id=-1)
    base.update(over)
    return base


class LosTest(unittest.TestCase):
    def test_all_octants_clear_on_open_grid(self):
        cases = [(-4, -1), (-1, -4), (-4, 1), (-1, 4),
                 (4, -1), (1, -4), (4, 1), (1, 4)]
        for dx, dy in cases:
            self.assertTrue(
                los_clear((10, 10), (10 + dx, 10 + dy), **kw()),
                (dx, dy))

    def test_zero_delta_clear(self):
        self.assertTrue(los_clear((10, 10), (10, 10), **kw()))

    def test_b7_traced_cells_and_endpoint_exclusion(self):
        # (10,10)->(14,11): slope 0.25; cells (11,10),(12,10),(13,11)
        for cell in ((11, 10), (12, 10), (13, 11)):
            self.assertFalse(los_clear(
                (10, 10), (14, 11),
                **kw(collision=lambda x, y, c=cell: (x, y) == c)), cell)
        # endpoint (14,11) excluded in B7
        self.assertTrue(los_clear(
            (10, 10), (14, 11),
            **kw(collision=lambda x, y: (x, y) == (14, 11))))

    def test_b1_endpoint_included(self):
        # (10,10)->(6,9): B1 steps include endpoint (6,9)
        self.assertFalse(los_clear(
            (10, 10), (6, 9),
            **kw(collision=lambda x, y: (x, y) == (6, 9))))

    def test_b5_endpoint_excluded(self):
        # (10,10)->(14,9): B5 excludes endpoint
        self.assertTrue(los_clear(
            (10, 10), (14, 9),
            **kw(collision=lambda x, y: (x, y) == (14, 9))))
        self.assertFalse(los_clear(
            (10, 10), (14, 9),
            **kw(collision=lambda x, y: (x, y) == (13, 9))))

    def test_mgr_bound_rejects(self):
        self.assertFalse(los_clear((10, 10), (14, 11), **kw(mgr_w=12)))

    def test_footprint_polarity_native(self):
        # footprint cell passable in pass grid -> blocked (native);
        # pass grid -1 at step cells -> clear
        self.assertFalse(los_clear(
            (10, 10), (14, 11), **kw(footprint=[(0, 0)])))
        self.assertTrue(los_clear(
            (10, 10), (14, 11),
            **kw(footprint=[(0, 0)], pass_grid=[-1] * 400)))

    def test_vertical_and_horizontal(self):
        self.assertTrue(los_clear((10, 10), (10, 15), **kw()))
        self.assertTrue(los_clear((10, 10), (15, 10), **kw()))
        self.assertFalse(los_clear(
            (10, 10), (15, 10),
            **kw(collision=lambda x, y: (x, y) == (12, 10))))


class TwinIntegrationTest(unittest.TestCase):
    def test_real_los_smooths_open_grid(self):
        coll = lambda x, y: False
        los = partial(los_clear, width=20, height=20,
                      pass_grid=[0] * 400, collision=coll, mgr_w=20,
                      mgr_h=20, footprint=[], blocked_id=-1)
        for dest in ((14, 10), (14, 14), (6, 9)):
            found, smoothed, raw = find_path_to_dest(
                20, 20, [0] * 400, coll, 20, 20, (10, 10), dest,
                [(0, 0)], los=los)
            self.assertTrue(found, dest)
            self.assertEqual(smoothed, [dest], dest)


if __name__ == '__main__':
    unittest.main(verbosity=2)
