"""L1_3 route differential census (port-internal, native-input bound).

Compares the exact-port native search (pathfind.find_path_to_dest,
byte-matched to RL_5 native buffers) against the terminal cardinal
planner under the same native inputs (MHDR collision + door layer):
direct route, door seal/open, unreachable target, and actor
occupancy with/without the admitted destination occupant. This is
NOT a live-native capture on L1_3 (no route buffers captured there
yet); agreement is between two port consumers of the restored
native inputs.
"""
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.host_paths import resolve_host_path  # noqa: E402
from door_layer import DoorLayer  # noqa: E402
from pak_reader import Pak  # noqa: E402
from pathfind import find_path_to_dest  # noqa: E402
from sef_text import level_inhabitants  # noqa: E402

W = H = 348
ENTRY = (279, 71)
KOTAR = 'L1_3.P1_Kotar'
INSIDE = (254, 117)  # gained only through door_sklad CG cells


def _find(layer, occ, start, dest, admitted=-1):
    found, _sm, raw = find_path_to_dest(
        W, H, occ, layer.blocked, W, H, start, dest, [(0, 0)],
        blocked_id=admitted, los=lambda a, b: True)
    return found, raw


class L13RouteCensusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        cls.levels = Pak(os.path.join(base, 'levels.pak'))
        cls.rows = level_inhabitants(cls.levels, 'l1_3')
        cls.kotar = [r for r in cls.rows if r[0] == KOTAR][0]

    def test_direct_route_entry_to_kotar(self):
        layer = DoorLayer('l1_3')
        found, raw = _find(layer, [-1] * (W * H), ENTRY, self.kotar[1])
        self.assertTrue(found)
        # Raw back-walk runs dest -> start.
        self.assertEqual(raw[-1], ENTRY)
        self.assertEqual(raw[0], self.kotar[1])

    def test_door_seal_and_open_agree(self):
        layer = DoorLayer('l1_3')
        empty = [-1] * (W * H)
        found_closed, _ = _find(layer, empty, ENTRY, INSIDE)
        self.assertFalse(found_closed)
        layer.set_state('door_sklad', 1)
        found_open, raw = _find(layer, empty, ENTRY, INSIDE)
        self.assertTrue(found_open)
        self.assertTrue(any(c in layer.doors['door_sklad']['cg']
                            for c in raw))

    def test_unreachable_blocked_destination(self):
        layer = DoorLayer('l1_3')
        # A CG cell of the closed sklad door is itself blocked.
        dest = sorted(layer.doors['door_sklad']['cg'])[0]
        self.assertTrue(layer.blocked(*dest))
        found, _ = _find(layer, [-1] * (W * H), ENTRY, dest)
        self.assertFalse(found)

    def test_actor_occupancy_admission(self):
        # SEF actors stamped as 3x3 occupancy (hero footprint model):
        # the destination occupant must be admitted (pair+0x20 rule),
        # otherwise the exact search refuses the occupied destination.
        layer = DoorLayer('l1_3')
        occ = [-1] * (W * H)
        for i, row in enumerate(self.rows):
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    occ[(row[1][1] + dy) * W + row[1][0] + dx] = 100 + i
        kid = 100 + self.rows.index(self.kotar)
        found_no, _ = _find(layer, occ, ENTRY, self.kotar[1], admitted=-1)
        self.assertFalse(found_no)
        found_yes, raw = _find(layer, occ, ENTRY, self.kotar[1],
                               admitted=kid)
        self.assertTrue(found_yes)
        self.assertEqual(raw[0], self.kotar[1])

    def test_terminal_planner_agrees_on_seal_and_kotar(self):
        from placed_terminal import PlacedSessionRefused, PlacedTerminalSession
        from walk_admission import _goal
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        goal = _goal(self.rows, KOTAR)
        plan = session._walk_plan_goal(goal, KOTAR, self.kotar[1])
        session._walk_consume(plan, KOTAR, io.StringIO())
        self.assertTrue(goal(session.walker.x, session.walker.y))
        with self.assertRaises(PlacedSessionRefused):
            session._walk_plan_goal(
                lambda x, y: (x // 12, y // 9) == INSIDE, 'inside', INSIDE)


if __name__ == '__main__':
    unittest.main()
