import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from functools import partial

from replay.los import los_clear, los_clear_alt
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
        # (10,10)->(14,11): slope 0.25; cells trunc(minor+acc+0.5):
        # (11,10),(12,11),(13,11) — f64 0.5 const + fistp trunc,
        # fixture-arbitrated 2026-12-15 (half-even read was wrong)
        for cell in ((11, 10), (12, 11), (13, 11)):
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
        # footprint cell occupied in occupancy grid (id 0) -> blocked;
        # occupancy -1 (free) at step cells -> clear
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
                      pass_grid=[-1] * 400, collision=coll, mgr_w=20,
                      mgr_h=20, footprint=[], blocked_id=-1)
        for dest in ((14, 10), (14, 14), (6, 9)):
            found, smoothed, raw = find_path_to_dest(
                20, 20, [-1] * 400, coll, 20, 20, (10, 10), dest,
                [(0, 0)], los=los)
            self.assertTrue(found, dest)
            self.assertEqual(smoothed, [dest], dest)


class LosAltTest(unittest.TestCase):
    def test_all_octants_clear_on_open_grid(self):
        cases = [(-4, -1), (-1, -4), (-4, 1), (-1, 4),
                 (4, -1), (1, -4), (4, 1), (1, 4)]
        for dx, dy in cases:
            self.assertTrue(
                los_clear_alt((10, 10), (10 + dx, 10 + dy), **kw()),
                (dx, dy))

    def test_adjusted_slope_last_cells(self):
        # adjusted deltas shift the walk off p2: B1 last cell (6,8) not
        # (6,9); B7 last cell (14,12) not (14,11) — pins +1 adjustment
        self.assertFalse(los_clear_alt(
            (10, 10), (6, 9),
            **kw(collision=lambda x, y: (x, y) == (6, 8))))
        self.assertTrue(los_clear_alt(
            (10, 10), (6, 9),
            **kw(collision=lambda x, y: (x, y) == (6, 9))))
        self.assertFalse(los_clear_alt(
            (10, 10), (14, 11),
            **kw(collision=lambda x, y: (x, y) == (14, 12))))
        self.assertTrue(los_clear_alt(
            (10, 10), (14, 11),
            **kw(collision=lambda x, y: (x, y) == (14, 11))))

    def test_conditional_subcheck_unique_cell(self):
        # B7 slope 0.9: conditional cell (11,10) at step2 is unique
        self.assertFalse(los_clear_alt(
            (10, 10), (19, 18),
            **kw(collision=lambda x, y: (x, y) == (11, 10))))
        self.assertTrue(los_clear_alt(
            (10, 10), (19, 18),
            **kw(collision=lambda x, y: (x, y) == (11, 9))))

    def test_conditional_subcheck_b5_unique_cell(self):
        # B5 slope -0.9: conditional cell (11,10) at step2 unique;
        # asm form (base+slope)+prevAcc (decompile text disagreed)
        self.assertFalse(los_clear_alt(
            (10, 10), (19, 2),
            **kw(collision=lambda x, y: (x, y) == (11, 10))))
        self.assertTrue(los_clear_alt(
            (10, 10), (19, 2),
            **kw(collision=lambda x, y: (x, y) == (11, 11))))

    def test_zero_specials(self):
        # west dx=-1 dy=0: guard skips loop entirely
        self.assertTrue(los_clear_alt(
            (10, 10), (9, 10),
            **kw(collision=lambda x, y: (x, y) == (9, 10))))
        # east dx=1 dy=0: no steps
        self.assertTrue(los_clear_alt(
            (10, 10), (11, 10),
            **kw(collision=lambda x, y: (x, y) == (11, 10))))
        # east dx=3 dy=0: steps 1..2, endpoint excluded
        self.assertFalse(los_clear_alt(
            (10, 10), (13, 10),
            **kw(collision=lambda x, y: (x, y) == (12, 10))))
        self.assertTrue(los_clear_alt(
            (10, 10), (13, 10),
            **kw(collision=lambda x, y: (x, y) == (13, 10))))
        # south dx=0 dy=3: steps 1..2, endpoint excluded
        self.assertTrue(los_clear_alt(
            (10, 10), (10, 13),
            **kw(collision=lambda x, y: (x, y) == (10, 13))))
        self.assertFalse(los_clear_alt(
            (10, 10), (10, 13),
            **kw(collision=lambda x, y: (x, y) == (10, 11))))

    def test_footprint_polarity_native(self):
        self.assertFalse(los_clear_alt(
            (10, 10), (6, 9), **kw(footprint=[(0, 0)])))
        self.assertTrue(los_clear_alt(
            (10, 10), (6, 9),
            **kw(footprint=[(0, 0)], pass_grid=[-1] * 400)))


    def test_reach_clear_fb1c_semantics(self):
        # FUN_1401245c/FUN_1400fb1c: intermediate cells only,
        # occupancy -1/admitted passes, 0x1000 layer blocks.
        from replay.los import reach_clear

        def kw(**over):
            base = dict(width=20, height=20, pass_grid=[-1] * 400,
                        blocked1000=lambda x, y: False)
            base.update(over)
            return base

        # clear in all quadrants
        for p2 in [(16, 14), (4, 14), (16, 6), (4, 6), (10, 18), (10, 2)]:
            self.assertTrue(reach_clear((10, 10), p2, **kw()), p2)
        # endpoint excluded: blocked1000 at target does not matter
        self.assertTrue(reach_clear(
            (10, 10), (16, 14),
            **kw(blocked1000=lambda x, y: (x, y) == (16, 14))))
        # intermediate 0x1000 cell blocks (13,12) is on (10,10)->(16,14)
        self.assertFalse(reach_clear(
            (10, 10), (16, 14),
            **kw(blocked1000=lambda x, y: (x, y) == (13, 12))))
        # adjacency: |major| < 2 walks nothing
        self.assertTrue(reach_clear(
            (10, 10), (11, 10),
            **kw(blocked1000=lambda x, y: True)))
        # occupancy: foreign id blocks, admitted id passes
        pg = [-1] * 400
        pg[12 * 20 + 13] = 7
        self.assertFalse(reach_clear((10, 10), (16, 14), **kw(pass_grid=pg)))
        self.assertTrue(reach_clear(
            (10, 10), (16, 14),
            **kw(pass_grid=pg, blocked_id=7)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
