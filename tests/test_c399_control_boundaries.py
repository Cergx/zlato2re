"""C399: current-position, blocked-step and unknown-target boundaries."""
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
from walk_admission import L32_TARGET, l32_target_path_from_current  # noqa: E402


class TestC399ControlBoundaries(unittest.TestCase):
    def setUp(self):
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        self.levels = Pak(os.path.join(data, 'levels.pak'))

    def test_c399_path_starts_at_actual_current_position(self):
        start = (294, 1390)
        result = l32_target_path_from_current(self.levels, start)
        self.assertEqual(result['status'], 'PACKAGED')
        self.assertEqual(result['start'], list(start))
        self.assertGreater(result['steps'], 0)

    def test_c399_unknown_target_refuses(self):
        result = l32_target_path_from_current(
            self.levels, (294, 1390), L32_TARGET + '_other')
        self.assertEqual(result['status'], 'UNKNOWN_TARGET')
        self.assertEqual(result['path'], [])

    def test_c399_blocked_current_position_refuses(self):
        with mock.patch.object(scene_render.Player, 'blocked',
                               lambda self, x, y: True):
            result = l32_target_path_from_current(self.levels, (294, 1390))
        self.assertEqual(result['status'], 'BLOCKED_START')
        self.assertEqual(result['path'], [])
        self.assertEqual(l32_target_path_from_current(
            self.levels, (294, 1390))['status'], 'PACKAGED')


if __name__ == '__main__':
    unittest.main()
