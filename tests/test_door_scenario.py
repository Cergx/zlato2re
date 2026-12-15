"""door_sklad executable scenario (l1_3): trigger interaction + routes.

Closed door seals the warehouse interior component (flood-fill
census): no native route from the entry. Walking onto the packaged
open trigger (L1_3_T16_to_open_sklad) opens it; the route then
exists. Walking onto the close trigger seals it again.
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
from travel import door_trigger_domain  # noqa: E402

# Deep in the component gained only through the sklad CG cells
# (flood census 2026-12-16: 696 cells; (253,103) is reachable from
# the north without the door and does not prove the seal).
INSIDE = (254, 117)


class DoorScenarioTest(unittest.TestCase):
    def test_sklad_trigger_opens_route_and_close_seals(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        layer = session.walk_scene.door_layer
        self.assertFalse(layer.is_open('door_sklad'))

        def goal_cell(cell):
            return lambda x, y: (x // 12, y // 9) == cell

        with self.assertRaises(PlacedSessionRefused):
            session._walk_plan_goal(goal_cell(INSIDE), 'inside', INSIDE)

        open_domain = frozenset(door_trigger_domain(
            session.levels, 'l1_3', 'L1_3_T16_to_open_sklad'
        )['active_points'])
        close_domain = frozenset(door_trigger_domain(
            session.levels, 'l1_3', 'L1_3_T13_to_close_sklad'
        )['active_points'])
        # Masks overlap near the door; unambiguous pixels only.
        open_only = open_domain - close_domain
        close_only = close_domain - open_domain
        open_domain = open_only
        plan = session._walk_plan_goal(
            lambda x, y: (x, y) in open_domain, 'sklad-open', None)
        session._walk_consume(plan, 'sklad-open', io.StringIO())
        self.assertTrue(layer.is_open('door_sklad'))

        plan = session._walk_plan_goal(goal_cell(INSIDE), 'inside', INSIDE)
        session._walk_consume(plan, 'inside', io.StringIO())
        self.assertEqual(
            (session.walker.x // 12, session.walker.y // 9), INSIDE)

        plan = session._walk_plan_goal(
            lambda x, y: (x, y) in close_only,
            'sklad-close', None)
        session._walk_consume(plan, 'sklad-close', io.StringIO())
        self.assertFalse(layer.is_open('door_sklad'))
        # Walker exited through the doorway to the close-trigger side;
        # with the door sealed again the interior is unreachable.
        with self.assertRaises(PlacedSessionRefused):
            session._walk_plan_goal(goal_cell(INSIDE), 'inside-again',
                                    INSIDE)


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
