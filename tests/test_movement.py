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
BASE = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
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

    def test_mutation_control__the_walk_ends_where_it_was_told_to(self):
        """Control: proves the walk assertion can actually fail.

        walk_from_outside_reach must terminate ON the requested placement. If
        it ignored its seed the walk would still move and still report a hit,
        so control 2 alone would pass on a broken walker.
        """
        seed = _approachable(self.scene)
        self.assertIsNotNone(seed)
        _path, hit = walk_from_outside_reach(self.scene, seed)
        self.assertIsNotNone(hit)
        self.assertEqual((hit['x'], hit['y']), (seed['x'], seed['y']),
                         'walk ended at %r, not the requested seed %r'
                         % ((hit['x'], hit['y']), (seed['x'], seed['y'])))


if __name__ == '__main__':
    unittest.main(verbosity=2)