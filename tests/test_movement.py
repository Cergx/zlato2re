"""Movement + negative controls, asserted permanently instead of on slice runs.

input_play.controls() already asserts four negative controls and prints
"slice controls passed (4)", and walk_from_outside_reach() proves the player
can actually travel from outside trigger reach into a placement. Both only run
when the slice script is executed by hand, so nothing fails if the walk stops
moving or a control starts passing by luck.

These tests promote the same facts into the suite, and add a mutation control
so the walk assertion cannot pass vacuously.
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

    def test_control_1_start_is_outside_trigger_reach(self):
        seed = _approachable(self.scene)
        self.assertIsNotNone(seed, 'no approachable placement to walk to')
        # Walk backwards by whole player steps until out of reach.
        from scene_render import Player as _P
        STEP = _P.STEP
        sx = seed['x'] + ((REACH + 24) // STEP) * STEP
        self.assertIsNone(
            nearest_placement(self.scene, sx, seed['y']),
            'the out-of-reach start point is still within %d px' % REACH)

    def test_control_2_the_walk_actually_moves_the_player(self):
        seed = _approachable(self.scene)
        self.assertIsNotNone(seed)
        path, hit = walk_from_outside_reach(self.scene, seed)
        self.assertIsNotNone(hit, 'walk never reached the placement')
        self.assertGreaterEqual(len(path), 2, 'walk path is trivially short')
        self.assertNotEqual(path[0], path[-1],
                            'walk returned to its start; it never moved')

    def test_control_3_empty_space_does_not_trigger(self):
        self.assertIsNone(nearest_placement(self.scene, 0, 0),
                          'origin unexpectedly triggers dialogue')

    def test_control_4_prose_contains_real_cyrillic(self):
        lines = dialogue_for_level(scripts_pak(), SLICE_LEVEL)
        self.assertTrue(lines, '%s resolved no prose' % SLICE_LEVEL)
        self.assertTrue(
            any(any(0x410 <= ord(ch) <= 0x44F for ch in t) for t in lines),
            'no prose line contains real Cyrillic text')

    def test_dialogue_reach_is_a_euclidean_radius_of_REACH(self):
        """Read from the function, not inferred from probes.

        nearest_placement computes dx*dx + dy*dy and accepts when that is
        <= reach*reach. I first recorded a measured '171 by 98' boundary and
        that was an ARTEFACT: the function scans ALL placements, so a probe
        far from my target was being caught by a different, closer placement.
        The invariant below is immune to placement density - whatever it
        returns must satisfy the predicate against the QUERY point.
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
                                 'returned a placement at norm^2=%d, beyond '
                                 'REACH^2=%d' % (d2, REACH * REACH))
            # And it must genuinely be the nearest, not merely one inside.
            best = min(((p['x'] - x) ** 2 + (p['y'] - y) ** 2)
                       for p in scene.placements)
            self.assertEqual(d2, best,
                             'returned a placement at %d but the nearest is '
                             'at %d' % (d2, best))

    def test_reach_boundary_is_inclusive_at_an_angle_too(self):
        """The axis cases pin <= on the horizontal; this pins it off-axis.

        nearest_placement takes reach as a parameter, so pass one divisible
        by 5 and land a true 3-4-5 triangle exactly ON the circle: dx=60,
        dy=80 gives d2 = 10000 = reach^2, which must HIT because the code uses
        <=. One extra pixel on either axis must MISS. This cannot be faked by
        restating the predicate the way a recomputed comparison could.
        """
        from interaction import nearest_placement

        class _S:
            pass
        stub = _S()
        stub.placements = [{'flag': 0, 'id': 7, 'x': 1000, 'y': 2000}]

        R = 100
        dx, dy = 60, 80                       # 3-4-5 scaled by R // 5 = 20
        self.assertEqual(dx * dx + dy * dy, R * R,
                         'the 3-4-5 geometry is not exact')
        self.assertIsNotNone(
            nearest_placement(stub, 1000 + dx, 2000 + dy, reach=R),
            'a point exactly on the radius must hit: the code uses <=')
        for bx, by in ((dx + 1, dy), (dx, dy + 1)):
            self.assertIsNone(
                nearest_placement(stub, 1000 + bx, 2000 + by, reach=R),
                'one pixel outside the radius must miss')

    def test_mutation_control__the_walk_ends_where_it_was_told_to(self):
        """Control: proves the walk assertions can actually fail.

        walk_from_outside_reach must terminate ON the requested placement. If
        it ignored its seed it would still move and still report a hit, so
        control 2 alone would pass on a broken walker.
        """
        seed = _approachable(self.scene)
        self.assertIsNotNone(seed)
        _path, hit = walk_from_outside_reach(self.scene, seed)
        self.assertIsNotNone(hit)
        self.assertEqual((hit['x'], hit['y']), (seed['x'], seed['y']),
                         'walk ended at %r, not the requested seed %r'
                         % ((hit['x'], hit['y']), (seed['x'], seed['y'])))

    def test_reach_boundary_pinned_on_an_isolated_stub_scene(self):
        """Pins the Euclidean radius exactly, with no neighbours to invert it.

        nearest_placement scans ALL placements and returns the nearest, so a
        single-axis sweep on the live scene measures the distance to
        whichever placement is closest - that is what produced my bogus
        171-by-98 figure. A one-record stub scene isolates the predicate:
        dx = REACH hits, dx = REACH+1 returns None, and the diagonal only
        hits when its norm fits inside the radius.
        """
        from interaction import nearest_placement, REACH

        class _S:
            pass
        stub = _S()
        stub.placements = [{'flag': 0, 'id': 7, 'x': 1000, 'y': 2000}]

        self.assertIsNotNone(nearest_placement(stub, 1000 + REACH, 2000),
                             'dx == REACH must be inside the radius')
        self.assertIsNone(nearest_placement(stub, 1000 + REACH + 1, 2000),
                          'dx == REACH+1 must be outside the radius')
        self.assertIsNotNone(nearest_placement(stub, 1000, 2000 + REACH),
                             'dy == REACH must be inside the radius')
        self.assertIsNone(nearest_placement(stub, 1000, 2000 + REACH + 1),
                          'dy == REACH+1 must be outside the radius')
        # Diagonals: the predicate is on the squared distance, so assert the
        # function AGREES with dx*dx+dy*dy <= REACH*REACH rather than hardcoding
        # which side a given offset falls on. (My first attempt assumed a 3-4-5
        # scaled to REACH sits exactly on the boundary; with REACH=96 that is
        # 3*19=57, 4*19=76, giving 9025, comfortably inside 9216.)
        step = REACH // 5
        for ax, ay in ((3, 4), (4, 3), (5, 0), (1, 1), (7, 7)):
            dx, dy = ax * step, ay * step
            d2 = dx * dx + dy * dy
            hit = nearest_placement(stub, 1000 + dx, 2000 + dy)
            self.assertEqual(hit is not None, d2 <= REACH * REACH,
                             'offset (%d,%d) norm^2=%d: function said %s'
                             % (dx, dy, d2, hit is not None))


if __name__ == '__main__':
    unittest.main(verbosity=2)