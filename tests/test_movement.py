"""PORT_ONLY movement and placement-helper invariants.

These tests exercise the port's debug Player, walk helper and heuristic
nearest_placement predicate. They do not establish native movement, trigger
distance/logic, placement meaning, or native dialogue behavior.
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

from scene_render import Pak, load_scene                # noqa: E402
from interaction import (REACH, nearest_placement,      # noqa: E402
                         dialogue_for_level)
from scene_render import Player                        # noqa: E402
from input_play import (walk_from_outside_reach,        # noqa: E402
                        _approachable)

SLICE_LEVEL = 'l93_4'


def levels_pak():
    return Pak(os.path.join(BASE, 'levels.pak'))


def scripts_pak():
    return Pak(os.path.join(BASE, 'scripts.pak'))


class TestMovementAndControls(unittest.TestCase):

    def setUp(self):
        self.pak = levels_pak()
        self.scene = load_scene(self.pak, SLICE_LEVEL, self.pak)

    def test_control_1_port_start_is_outside_heuristic_reach(self):
        seed = _approachable(self.scene)
        self.assertIsNotNone(seed, 'no port placement to approach')
        from scene_render import Player as _P
        step = _P.STEP
        sx = seed['x'] + ((REACH + 24) // step) * step
        self.assertIsNone(
            nearest_placement(self.scene, sx, seed['y']),
            'port start remains within heuristic radius %d' % REACH)

    def test_control_2_port_walk_moves_before_reaching_placement(self):
        seed = _approachable(self.scene)
        self.assertIsNotNone(seed)
        path, hit = walk_from_outside_reach(self.scene, seed)
        self.assertIsNotNone(hit, 'port walk did not reach a placement')
        self.assertGreaterEqual(len(path), 2, 'port walk is trivially short')
        self.assertNotEqual(path[0], path[-1],
                            'port walk returned to its start')

    def test_control_3_empty_space_has_no_port_placement_candidate(self):
        self.assertIsNone(nearest_placement(self.scene, 0, 0),
                          'origin unexpectedly selected a port placement')

    def test_control_4_text_candidates_contain_real_cyrillic(self):
        candidates = dialogue_for_level(scripts_pak(), SLICE_LEVEL)
        self.assertTrue(candidates, '%s resolved no text candidates' % SLICE_LEVEL)
        self.assertTrue(
            any(any(0x410 <= ord(ch) <= 0x44F for ch in text)
                for text in candidates),
            'no candidate contains real Cyrillic text')

    def test_port_placement_radius_is_euclidean(self):
        """This is the port helper's predicate, not a native trigger rule.

        nearest_placement computes dx*dx + dy*dy and accepts when that is
        <= reach*reach. The invariant verifies only this function's current
        geometric behavior, not GoldenLand's interaction distance.
        """
        from interaction import nearest_placement, REACH
        self.pak = levels_pak()
        scene = load_scene(self.pak, SLICE_LEVEL, self.pak)
        pts = [(p['x'], p['y']) for p in scene.placements[:12]]
        pts += [(0, 0), (50, 60), (300, 400)]
        for x, y in pts:
            hit = nearest_placement(scene, x, y)
            if hit is None:
                continue
            d2 = (hit['x'] - x) ** 2 + (hit['y'] - y) ** 2
            self.assertLessEqual(d2, REACH * REACH,
                                 'port helper returned distance^2=%d > %d'
                                 % (d2, REACH * REACH))
            best = min(((p['x'] - x) ** 2 + (p['y'] - y) ** 2)
                       for p in scene.placements)
            self.assertEqual(d2, best,
                             'port helper returned distance %d; nearest is %d'
                             % (d2, best))

    def test_port_radius_boundary_is_inclusive_at_an_angle_too(self):
        """The port's configurable circle includes an exact diagonal boundary."""
        from interaction import nearest_placement

        class _S:
            pass
        stub = _S()
        stub.placements = [{'flag': 0, 'id': 7, 'x': 1000, 'y': 2000}]

        radius = 100
        dx, dy = 60, 80
        self.assertEqual(dx * dx + dy * dy, radius * radius,
                         'the 3-4-5 geometry is not exact')
        self.assertIsNotNone(
            nearest_placement(stub, 1000 + dx, 2000 + dy, reach=radius),
            'point exactly on the port radius must hit')
        for bx, by in ((dx + 1, dy), (dx, dy + 1)):
            self.assertIsNone(
                nearest_placement(stub, 1000 + bx, 2000 + by, reach=radius),
                'point outside the port radius must miss')

    def test_mutation_control__port_walk_ends_at_requested_placement(self):
        """The port walk helper must terminate at its requested seed.

        If it ignored the seed it could still move and report some placement,
        so this control ensures the helper contract itself is observable.
        """
        seed = _approachable(self.scene)
        self.assertIsNotNone(seed)
        _path, hit = walk_from_outside_reach(self.scene, seed)
        self.assertIsNotNone(hit)
        self.assertEqual((hit['x'], hit['y']), (seed['x'], seed['y']),
                         'walk ended at %r, not the requested seed %r'
                         % ((hit['x'], hit['y']), (seed['x'], seed['y'])))

    def test_port_radius_boundary_pinned_on_an_isolated_stub_scene(self):
        """Pins the port's current radius predicate with no neighbours.

        A one-record stub isolates helper behavior from scene density. This
        does not assert native GoldenLand interaction distance or semantics.
        """
        from interaction import nearest_placement, REACH

        class _S:
            pass
        stub = _S()
        stub.placements = [{'flag': 0, 'id': 7, 'x': 1000, 'y': 2000}]

        self.assertIsNotNone(nearest_placement(stub, 1000 + REACH, 2000),
                             'dx == port REACH must be inside the radius')
        self.assertIsNone(nearest_placement(stub, 1000 + REACH + 1, 2000),
                          'dx == port REACH+1 must be outside the radius')
        self.assertIsNotNone(nearest_placement(stub, 1000, 2000 + REACH),
                             'dy == port REACH must be inside the radius')
        self.assertIsNone(nearest_placement(stub, 1000, 2000 + REACH + 1),
                          'dy == port REACH+1 must be outside the radius')
        step = REACH // 5
        for ax, ay in ((3, 4), (4, 3), (5, 0), (1, 1), (7, 7)):
            dx, dy = ax * step, ay * step
            d2 = dx * dx + dy * dy
            hit = nearest_placement(stub, 1000 + dx, 2000 + dy)
            self.assertEqual(hit is not None, d2 <= REACH * REACH,
                             'offset (%d,%d) norm^2=%d: helper said %s'
                             % (dx, dy, d2, hit is not None))


if __name__ == '__main__':
    unittest.main(verbosity=2)