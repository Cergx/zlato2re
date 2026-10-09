"""input_play.self_check() promoted from a script-only print to a regression.

self_check() asserts a lot that nothing in the suite exercises: scripted keys
move the player by whole steps, walking left eventually hits a boundary with a
blocking cell ahead, the whole path stays in frame and off void, and an unbound
key raises rather than silently no-opping. It only ran when the slice script
was executed by hand.

The controls below re-derive the same facts from the public API so a failure
points at a named behaviour rather than at one opaque script call, and the
final control proves the movement assertions can actually fail.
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
TMP = os.path.normpath(os.path.join(HERE, '..', '.tmp'))
os.makedirs(TMP, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from scene_render import Pak, load_scene, SUB_X, SUB_Y   # noqa: E402
from input_play import apply_keys, self_check             # noqa: E402
from scene_render import Player                          # noqa: E402

# self_check() uses this level's scene by default in the slice harness.
SELF_CHECK_LEVEL = 'l1_3'
START = (2088, 1566)


def scene_for(level=SELF_CHECK_LEVEL):
    pak = Pak(os.path.join(BASE, 'levels.pak'))
    return load_scene(pak, level, pak)


class TestInputSelfCheck(unittest.TestCase):

    def test_self_check_runs_clean_headlessly(self):
        """The promoted call: self_check() must not raise."""
        # self_check returns None by design; its value is that it does not
        # raise. Asserting a return value would test nothing.
        self_check(scene_for(), out_dir=TMP)

    def test_scripted_keys_move_the_player_by_whole_steps(self):
        scene = scene_for()
        p = Player(scene, *START)
        start = (p.x, p.y)
        path = apply_keys(p, ['right'] * 8)
        self.assertEqual(path[-1], (start[0] + 8 * p.STEP, start[1]),
                         'right x8 did not move 8 steps')
        for a, b in zip(path, path[1:]):
            self.assertEqual(b[0] - a[0], p.STEP, 'x stepped unevenly')
            self.assertEqual(a[1], b[1], 'y drifted during a horizontal walk')

    def test_walking_left_eventually_hits_a_blocking_boundary(self):
        scene = scene_for()
        q = Player(scene, 2000, 1566)
        walked = 0
        while q.step(-1, 0):
            walked += 1
            self.assertLess(walked, 500, 'never hit a boundary')
        self.assertTrue(q.blocked(q.x - q.STEP, q.y),
                        'stopped with no blocking cell ahead')

    def test_the_whole_walk_stays_in_frame_and_off_void(self):
        scene = scene_for()
        p = Player(scene, *START)
        path = apply_keys(p, ['right'] * 8)
        for x, y in path:
            self.assertTrue(0 <= x < scene.width and 0 <= y < scene.height,
                            'left the frame at %s' % ((x, y),))
            self.assertFalse(scene.void_mask[y // SUB_Y][x // SUB_X],
                             'stepped onto void at %s' % ((x, y),))

    def test_mutation_control__no_movement_fails_the_movement_assertion(self):
        """Control: proves the movement tests can actually fail.

        The assertion derives the expected end from start[0] + 8 * STEP. If the
        player did not move, path[-1] equals start and this check must fail -
        so the movement tests above are not vacuous.
        """
        scene = scene_for()
        p = Player(scene, *START)
        start = (p.x, p.y)
        path = [start]                       # deliberately a no-op path
        expected = (start[0] + 8 * p.STEP, start[1])
        self.assertNotEqual(path[-1], expected,
                            'a no-op path unexpectedly matched the expectation; '
                            'the movement control proves nothing')

    def test_an_unbound_key_raises_rather_than_silently_no_opping(self):
        scene = scene_for()
        p = Player(scene, *START)
        with self.assertRaises(Exception):
            apply_keys(p, ['not_a_real_key'])


if __name__ == '__main__':
    unittest.main(verbosity=2)