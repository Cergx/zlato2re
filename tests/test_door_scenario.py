"""door_sklad executable scenario (l1_3): click interaction + routes.

Native mechanism (live L1_3, 2026-12-16, runs/native-l13-diff-20261216):
closed door seals the warehouse interior; approaching the front cell
alone does NOT open it (clicking beyond registers the destination but
the hero stays); clicking the door cell steps the hero to an adjacent
interaction cell and toggles the door. The former PORT_ONLY
enter-domain trigger poll is gone.
"""
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_checkpoint  # noqa: E402
from placed_terminal import PlacedSessionRefused, PlacedTerminalSession  # noqa: E402

# Deep in the component gained only through the sklad CG cells
# (flood census 2026-12-16: 696 cells; (253,103) is reachable from
# the north without the door and does not prove the seal).
INSIDE = (254, 117)
FRONT = (253, 112)


class DoorScenarioTest(unittest.TestCase):
    def test_sklad_interact_opens_route_and_close_seals(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        layer = session.walk_scene.door_layer
        self.assertFalse(layer.is_open('door_sklad'))

        def goal_cell(cell):
            return lambda x, y: (x // 12, y // 9) == cell

        with self.assertRaises(PlacedSessionRefused):
            session._walk_plan_goal(goal_cell(INSIDE), 'inside', INSIDE)

        # Approach alone does not open (native inside-deep-first).
        plan = session._walk_plan_goal(goal_cell(FRONT), 'front', FRONT)
        session._walk_consume(plan, 'front', io.StringIO())
        self.assertEqual(
            (session.walker.x // 12, session.walker.y // 9), FRONT)
        self.assertFalse(layer.is_open('door_sklad'))
        with self.assertRaises(PlacedSessionRefused):
            session._walk_plan_goal(goal_cell(INSIDE), 'inside', INSIDE)

        # Click interaction: walk to adjacent cell, toggle open.
        status = session.walk_door('door_sklad')
        self.assertIn('door_sklad=open (interact)', status)
        self.assertTrue(layer.is_open('door_sklad'))

        plan = session._walk_plan_goal(goal_cell(INSIDE), 'inside', INSIDE)
        session._walk_consume(plan, 'inside', io.StringIO())
        self.assertEqual(
            (session.walker.x // 12, session.walker.y // 9), INSIDE)

        # Interact again from inside: closes and seals us in.
        status = session.walk_door('door_sklad')
        self.assertIn('door_sklad=closed (interact)', status)
        self.assertFalse(layer.is_open('door_sklad'))
        with self.assertRaises(PlacedSessionRefused):
            session._walk_plan_goal(goal_cell(FRONT), 'exit', FRONT)

    def test_doors_snapshot_roundtrip(self):
        # Snapshot carries only states differing from SEF-initial;
        # validator normalization preserves it; application to a
        # fresh layer restores the toggled state.
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        self.assertEqual(session._walker_doors_field(), {})
        layer = session.walk_scene.door_layer
        layer.set_state('door_sklad', 1)
        field = session._walker_doors_field()
        self.assertEqual(field, {'doors': {'door_sklad': 1}})
        walker = {'level': 'l1_3', 'target': [284, 68],
                  'start': [3354, 643], 'x': 3354, 'y': 643,
                  'step': 12, 'lattice': 'cell', **field}
        normalized = placed_checkpoint._farewell_walker_block(walker)
        self.assertEqual(normalized['doors'], {'door_sklad': 1})
        other = PlacedTerminalSession(level='l1_3', target=(284, 68))
        other.walk_enable()
        other._apply_walker_doors(normalized)
        self.assertTrue(
            other.walk_scene.door_layer.is_open('door_sklad'))


if __name__ == '__main__':
    unittest.main()
