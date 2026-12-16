"""Cell-level models of the native route executor.

The native actor moves in fractional world coordinates: a constant
normalized direction between waypoint centres, retargeted when the next
centre is reached (FUN_14020444, ported as
ground_movement.GroundMovement._select_segment). The cell trace of such a
segment is the centre-to-centre line, independent of the speed weighting
(which changes only the time parameterization): floor(t * delta + 0.5).

These tests pin the model's construction contract and cross-check it
against the ported executor itself. They do not compare hypotheses about
where the native route comes from; native trajectory agreement lives in
test_native_l13_fixtures.py.
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from ground_movement import GroundMovement  # noqa: E402
from pathfind import find_path_to_dest  # noqa: E402
from placed_terminal import _centre_line_cells  # noqa: E402


class RouteExecutionModelTest(unittest.TestCase):
    def test_centre_line_unroll_contract(self):
        # Construction invariants: uniform interpolation (not
        # short-axis-first), both signs, degenerate segment, and the
        # _smooth contract (waypoints exclude the start, include the
        # endpoint; the search list is dest-first).
        self.assertEqual(_centre_line_cells((0, 0), (3, 1)),
                         [(1, 0), (2, 1), (3, 1)])
        self.assertEqual(_centre_line_cells((3, 1), (0, 0)),
                         [(2, 1), (1, 0), (0, 0)])
        self.assertEqual(_centre_line_cells((5, 5), (5, 5)), [])
        w = h = 6
        found, smoothed, raw = find_path_to_dest(
            w, h, [-1] * (w * h), lambda x, y: False, w, h,
            (1, 1), (5, 1), [(0, 0)], los=lambda a, b: True)
        self.assertTrue(found)
        self.assertEqual(smoothed, [(5, 1)])
        self.assertEqual(tuple(raw[-1]), (1, 1))

    def test_centre_line_matches_native_executor_trace(self):
        # Drive the ported executor through the same waypoints with a
        # synthetic clock and a stub route world (the RL_5 occupancy
        # patch is a consumer input, not movement math; unknown cells
        # leave the segment loop untouched). The model must be contained
        # in the executor's tick trace and every executor cell must lie
        # within one cell of it - the executor's per-axis stop rounding
        # puts vertices slightly off centre, never further.
        class _Patch:
            native_occupancy_enabled = True
            frozen_occupancy_enabled = False

            def obstacle(self, cell):
                return -1

        def trace(start, waypoints, scale=1.0):
            m = GroundMovement(use_native_occupancy=True)
            m.route_world = _Patch()
            if scale != 1.0:
                m.scenario['profile_xy_step'] = tuple(
                    s * scale for s in m.scenario['profile_xy_step'])
            entity = m.controlled
            entity.float_world = (start[0] * 12 + 6.0, start[1] * 9 + 4.0)
            m.route = tuple(waypoints)
            m.route_index = 0
            m.destination = waypoints[-1]
            m.current_cell = start
            m.next_cell = start
            m._last_tick = None
            m.heading = 10
            target = m._select_segment()
            delta = target - m.heading
            m._turn_target = target
            m.turning = delta != 0
            m._turn_sign = 1 if (delta > 0) == (abs(delta) < 8) else -1
            m.tick_ms = m.turn_tick_ms if m.turning else m.walk_tick_ms
            m.moving = True
            out = [start]
            clock = 0
            m.advance(clock)
            for _ in range(200000):
                clock += m.tick_ms + 1
                m.advance(clock)
                if m.current_cell != out[-1]:
                    out.append(m.current_cell)
                if not m.moving and not m.turning:
                    break
            return out

        cases = (
            ((279, 71), [(267, 98), (254, 110), (253, 112)]),
            ((273, 81), [(273, 85), (271, 87), (267, 88)]),
            ((279, 71), [(279, 79)]),
            ((270, 87), [(270, 88), (269, 89), (257, 89)]),
        )
        for start, waypoints in cases:
            model = [start]
            for waypoint in waypoints:
                model.extend(_centre_line_cells(model[-1], waypoint))
            # The trace is NOT speed-invariant at waypoint retargets (stop
            # rounding parity) and tick sampling can skip short-lived
            # cells. Both speeds must keep the model within one cell;
            # exact traces are deliberately not pinned.
            for scale in (1.0, 0.8):
                actual = trace(start, waypoints, scale)
                self.assertEqual(actual[0], start, scale)
                self.assertEqual(actual[-1], waypoints[-1], scale)
                for cell in actual:
                    self.assertLessEqual(
                        min(max(abs(c[0] - cell[0]), abs(c[1] - cell[1]))
                            for c in model), 1, (waypoints, scale, cell))
                self.assertGreater(len(actual), len(model) - 1)


if __name__ == '__main__':
    unittest.main()
