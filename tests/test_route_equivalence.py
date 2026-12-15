"""Route-equivalence harness: exact-port pathfind vs native RL_5 fixtures.

Reusable automatic comparison (no operator visual judgement): the
captured native legs (direct samples, blocked-destination control,
detour route buffers) must be reproduced by replay.pathfind with
MHDR-static collision (replay.tile_grid.cell_blocked) and the
per-leg captured occupancy snapshots. Smoothing branch is
FUN_14014d70 (los_clear): arbitrated 2026-12-15 — it reproduces all
7 native detour buffers exactly; the FUN_14012d4c twin diverges on
5 of 7 (and cannot smooth 2), so ordinary hero movement in these
captures uses the 14d70 branch.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.tile_grid import cell_blocked, load_grid
from replay.pathfind import find_path, find_path_to_dest
from replay.los import los_clear

W, H = 100, 118
FOOTPRINT = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 0), (0, 1),
             (1, -1), (1, 0), (1, 1)]


def _world(occupancy_cells, grid):
    pg = [-1] * (W * H)
    for x, y, eid in occupancy_cells:
        pg[y * W + x] = eid
    collision = lambda x, y: cell_blocked(grid, x, y)
    los = lambda a, b: los_clear(
        a, b, width=W, height=H, pass_grid=pg, collision=collision,
        mgr_w=W, mgr_h=H, footprint=FOOTPRINT, blocked_id=1)
    return pg, collision, los


class RouteEquivalenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = load_grid('rl_5')

    def _run(self, start, dest, occupancy_cells):
        pg, collision, los = _world(occupancy_cells, self.grid)
        return find_path_to_dest(W, H, pg, collision, W, H,
                                 tuple(start), tuple(dest), FOOTPRINT,
                                 blocked_id=1, los=los)

    def test_direct_samples_accepted(self):
        tr = json.loads((ROOT / 'evidence' / 'scenarios'
                         / 'slot1-rl5-terrain-routing.json'
                         ).read_text(encoding='utf-8'))
        fx = json.loads((ROOT / 'evidence' / 'scenarios'
                         / 'slot1-rl5-route-world.json'
                         ).read_text(encoding='utf-8'))
        for s in tr['direct_route_samples']:
            found, smoothed, raw = self._run(
                s['start_cell'], s['target_cell'], fx['occupancy_cells'])
            self.assertTrue(found, s['label'])
            self.assertEqual(tuple(smoothed[-1]), tuple(s['target_cell']))
            self.assertEqual(tuple(raw[-1]), tuple(s['start_cell']))

    def test_blocked_destination_rejected(self):
        tr = json.loads((ROOT / 'evidence' / 'scenarios'
                         / 'slot1-rl5-terrain-routing.json'
                         ).read_text(encoding='utf-8'))
        fx = json.loads((ROOT / 'evidence' / 'scenarios'
                         / 'slot1-rl5-route-world.json'
                         ).read_text(encoding='utf-8'))
        bdc = tr['blocked_destination_control']
        found, smoothed, raw = self._run(
            bdc['start_or_previous_destination'], bdc['target_cell'],
            fx['occupancy_cells'])
        self.assertFalse(found)
        self.assertEqual(smoothed, [])

    def test_detour_buffers_exact(self):
        dt = json.loads((ROOT / 'evidence' / 'scenarios'
                         / 'slot1-rl5-terrain-detours.json'
                         ).read_text(encoding='utf-8'))
        snaps = {s['id']: s['occupancy_cells']
                 for s in dt['occupancy_snapshots']}
        for o in dt['route_observations']:
            found, smoothed, raw = self._run(
                o['start_cell'], o['target_cell'],
                snaps[o['occupancy_snapshot_id']])
            self.assertTrue(found, o['label'])
            native = [tuple(c) for c in o['native_route_buffer'][:-1]]
            self.assertEqual([tuple(c) for c in smoothed], native,
                             o['label'])


    def test_ff28_budget_cut_and_exhaustion(self):
        # FUN_1400ff28 budget mode (battle/AI mover): g-cost budget
        # exhaustion returns success with the partial parent chain
        # to the current cell; frontier exhaustion fails. Native
        # semantics per the ffd4 header (budget test on head.g
        # BEFORE the pop).
        W2, H2 = 30, 5
        collision = lambda x, y: False
        pg = [-1] * (W2 * H2)
        kw = dict(pass_grid=pg, collision=collision, mgr_w=W2, mgr_h=H2,
                  footprint=[(0, 0)], blocked_id=-1)
        # budget above dest g-cost: success via budget hit (the
        # ff28 loop has no dest-pop exit; budget_now crosses the
        # budget during continued expansion); chain stays valid.
        found, path, final = find_path(
            W2, H2, start=(1, 2), dest=(10, 2), budget=200, **kw)
        self.assertTrue(found)
        self.assertEqual(path[-1], (1, 2))
        self.assertEqual(path[0], tuple(final))
        for a, b in zip(path, path[1:]):
            self.assertLessEqual(max(abs(a[0] - b[0]), abs(a[1] - b[1])), 1)
        # small budget: cut early, success with partial chain
        found, path, final = find_path(
            W2, H2, start=(1, 2), dest=(28, 2), budget=50, **kw)
        self.assertTrue(found)
        self.assertNotEqual(tuple(final), (28, 2))
        self.assertLess(final[0], 28)
        self.assertEqual(path[-1], (1, 2))
        self.assertEqual(path[0], tuple(final))
        # walled-off dest: frontier exhausts -> failure
        wall = lambda x, y: x == 15
        found, path, final = find_path(
            W2, H2, start=(1, 2), dest=(28, 2), budget=10 ** 9,
            **{**kw, 'collision': wall})
        self.assertFalse(found)
        self.assertEqual(path, [])


if __name__ == '__main__':
    unittest.main()
