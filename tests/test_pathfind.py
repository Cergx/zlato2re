import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.pathfind import find_path, find_path_to_dest


def open_grid(w, h, blocked=()):
    # Occupancy-grid semantics (asm 1401011c/14010121 + live 944
    # census): -1 = free; a blocked cell carries another occupant id.
    g = [-1] * (w * h)
    for x, y in blocked:
        g[y * w + x] = 99
    return g


def king_steps(path):
    return all(max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= 1
               for a, b in zip(path, path[1:]))


class PathfindTest(unittest.TestCase):
    def kw(self, **over):
        base = dict(width=5, height=5, pass_grid=open_grid(5, 5),
                    collision=lambda x, y: False, mgr_w=5, mgr_h=5,
                    start=(1, 1), dest=(3, 1), footprint=[(0, 0)],
                    blocked_id=-1, budget=400, mode=1)
        base.update(over)
        return base

    def test_budget10_hand_trace(self):
        # round1 generates (2,1) f57514, (1,2) f57418, (2,2) f57518;
        # head (1,2) g10; budget 10 <= 10 -> success after first pop
        found, path, final = find_path(**self.kw(budget=10))
        self.assertTrue(found)
        self.assertEqual(path, [(1, 2), (1, 1)])
        self.assertEqual(final, (1, 2))

    def test_open_grid_budget_exhaustion_path_shape(self):
        # 5x5 exhausts its frontier below g=400 (native fail); use a
        # grid large enough for the budget to hit first
        w = h = 30
        found, path, final = find_path(**self.kw(
            width=w, height=h, pass_grid=open_grid(w, h),
            mgr_w=w, mgr_h=h, start=(15, 15), dest=(17, 15)))
        self.assertTrue(found)
        self.assertEqual(path[-1], (15, 15))
        self.assertEqual(path[0], final)
        self.assertGreaterEqual(len(path), 2)
        self.assertTrue(king_steps(path))

    def test_small_grid_frontier_empty_is_failure(self):
        found, path, final = find_path(**self.kw())
        self.assertFalse(found)

    def test_wall_gap(self):
        w = h = 40
        blocked = [(20, y) for y in range(39)]  # gap at y=39
        found, path, final = find_path(**self.kw(
            width=w, height=h, pass_grid=open_grid(w, h, blocked),
            mgr_w=w, mgr_h=h, start=(10, 20), dest=(30, 20)))
        self.assertTrue(found)
        self.assertEqual(path[-1], (10, 20))
        self.assertTrue(king_steps(path))
        for x, y in path:
            self.assertFalse(x == 20 and y < 39)

    def test_unreachable_frontier_empty(self):
        ring = [(2, 2), (3, 2), (4, 2), (2, 3), (4, 3), (2, 4), (3, 4), (4, 4)]
        found, path, final = find_path(**self.kw(
            pass_grid=open_grid(5, 5, ring), dest=(3, 3), budget=10 ** 9))
        self.assertFalse(found)
        self.assertEqual(path, [])
        self.assertIsNone(final)

    def test_collision_blocks_all_directions(self):
        found, path, final = find_path(**self.kw(
            collision=lambda x, y: True))
        self.assertFalse(found)

    def test_zero_row_column_never_generated(self):
        # west/north-west/south-west blocks skip when cand0.x == 0, so
        # column x=0 is unreachable from (1,1) with footprint [(0,0)];
        # budget exhaustion on a large grid still "succeeds" (ff28)
        w = h = 60
        found, path, final = find_path(**self.kw(
            width=w, height=h, pass_grid=open_grid(w, h),
            mgr_w=w, mgr_h=h, start=(30, 30), dest=(0, 30)))
        self.assertTrue(found)
        self.assertNotIn((0, 30), path)
        self.assertTrue(all(x > 0 for x, y in path))

    def test_blocked_id_suppresses_cells(self):
        # Occupied by an id that is neither -1 (free) nor pair+0x20
        # (blocked_id here): every footprint cell is suppressed.
        g = [7] * 900
        found, path, final = find_path(**self.kw(
            width=30, height=30, pass_grid=g, mgr_w=30, mgr_h=30,
            start=(15, 15), dest=(17, 15), budget=10))
        self.assertFalse(found)
        # The same cells are admitted when blocked_id names them.
        found, path, final = find_path(**self.kw(
            width=30, height=30, pass_grid=g, mgr_w=30, mgr_h=30,
            start=(15, 15), dest=(17, 15), blocked_id=7, budget=10))
        self.assertTrue(found)

    def test_two_cell_footprint(self):
        found, path, final = find_path(**self.kw(
            footprint=[(0, 0), (1, 0)], budget=10))
        self.assertTrue(found)
        self.assertEqual(path[-1], (1, 1))


class TwinTest(unittest.TestCase):
    def kw(self, **over):
        base = dict(width=5, height=5, pass_grid=open_grid(5, 5),
                    collision=lambda x, y: False, mgr_w=5, mgr_h=5,
                    start=(1, 1), dest=(3, 1), footprint=[(0, 0)],
                    blocked_id=-1)
        base.update(over)
        return base

    def test_dest_pop_found_and_raw_chain(self):
        found, smoothed, raw = find_path_to_dest(**self.kw())
        self.assertTrue(found)
        self.assertEqual(raw[0], (3, 1))
        self.assertEqual(raw[-1], (1, 1))
        self.assertTrue(king_steps(raw))

    def test_smooth_always_true_los(self):
        found, smoothed, raw = find_path_to_dest(
            **self.kw(los=lambda a, b: True))
        self.assertTrue(found)
        self.assertEqual(smoothed, [(3, 1)])

    def test_smooth_adjacent_only_los(self):
        def los(a, b):
            return max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= 1
        found, smoothed, raw = find_path_to_dest(**self.kw(los=los))
        self.assertTrue(found)
        self.assertEqual(smoothed, list(reversed(raw))[1:])

    def test_smooth_no_progress_refuses(self):
        # A predicate rejecting every candidate (including kept
        # itself) violates the native smoothing precondition; the
        # port must fail closed, not loop forever.
        with self.assertRaises(ValueError):
            find_path_to_dest(**self.kw(los=lambda a, b: False))

    def test_footprint_gate_is_center_based(self):
        # ffd4/twin asm: footprint cells only GATE the direction
        # block (any occupied footprint cell aborts it); visited/
        # frontier key on the cand0 center. Center (2,4) has an
        # occupied footprint cell (3,5) from every approach, so it
        # must never be generated even though (2,4) itself is free.
        grid = open_grid(9, 9)
        grid[5 * 9 + 3] = 9
        found, smoothed, raw = find_path_to_dest(
            9, 9, grid, lambda x, y: False, 9, 9, (1, 4), (5, 4),
            [(0, 0), (1, 1)], blocked_id=-1,
            los=lambda a, b: True)
        self.assertTrue(found)
        self.assertNotIn((2, 4), raw)

    def test_unreachable_dest_fails(self):
        ring = [(2, 2), (3, 2), (4, 2), (2, 3), (4, 3), (2, 4), (3, 4), (4, 4)]
        found, smoothed, raw = find_path_to_dest(**self.kw(
            pass_grid=open_grid(5, 5, ring), dest=(3, 3)))
        self.assertFalse(found)
        self.assertEqual(raw, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
