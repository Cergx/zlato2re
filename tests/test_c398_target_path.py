"""C398: bounded ordinary path from installed T38 entry to pinned p344."""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.host_paths import resolve_host_path  # noqa: E402
import scene_render  # noqa: E402
from pak_reader import Pak  # noqa: E402
from walk_admission import L32_TARGET, l32_target_path  # noqa: E402


class TestC398TargetPath(unittest.TestCase):
    def setUp(self):
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        self.levels = Pak(os.path.join(data, 'levels.pak'))

    def test_c398_exact_entry_to_p344_path(self):
        result = l32_target_path(self.levels)
        self.assertEqual(result['status'], 'PACKAGED')
        self.assertEqual(result['entry'], [24, 154, 7])
        self.assertEqual(result['target'], L32_TARGET)
        self.assertEqual(result['position'], [110, 85])
        self.assertEqual(result['start'], [294, 1390])
        self.assertEqual(len(result['path']), result['steps'] + 1)
        self.assertEqual(tuple(result['path'][0]), (294, 1390))
        self.assertLess(result['visited'], 65536)
        # Native cell-aligned steps: each move is exactly one
        # PERSON_UNIT cell step (12 px x / 9 px y), axis-aligned.
        for (x0, y0), (x1, y1) in zip(result['path'], result['path'][1:]):
            self.assertIn(abs(x1 - x0) + abs(y1 - y0),
                          scene_render.PERSON_UNIT)
        # Final point is within the port REACH of the named target, not an
        # unrelated placement or a hand-picked anchor.
        last = result['path'][-1]
        self.assertLessEqual(abs(last[0] // 12 - 110), 6)
        self.assertLessEqual(abs(last[1] // 9 - 85), 6)

    def test_c398_unknown_adjacent_target_refuses(self):
        result = l32_target_path(self.levels, L32_TARGET + '_adjacent')
        self.assertEqual(result['status'], 'UNKNOWN_TARGET')
        self.assertEqual(result['matches'], 0)
        self.assertEqual(result['path'], [])

    def test_c398_blocked_start_and_goal_controls(self):
        with mock.patch.object(scene_render.Player, 'blocked',
                               lambda self, x, y: True):
            blocked = l32_target_path(self.levels)
        self.assertEqual(blocked['status'], 'BLOCKED_START')
        self.assertEqual(blocked['path'], [])
        self.assertEqual(l32_target_path(self.levels)['status'], 'PACKAGED')


if __name__ == '__main__':
    unittest.main()
