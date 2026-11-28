"""C393: exact PORT_ONLY L3_1 -> L3_2 source/caller handoff."""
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
from travel import (EXACT_T38_TRIGGER_SHA, LevelExit, exact_t38_handoff,
                    exits_from, load_exits, native_trigger_domain)  # noqa: E402


class TestC393ExactEdge(unittest.TestCase):
    def setUp(self):
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        self.levels = Pak(os.path.join(data, 'levels.pak'))
        self.scripts = Pak(os.path.join(data, 'scripts.pak'))
        edges, _ = load_exits(self.levels)
        matches = [e for e in exits_from('l3_1', edges)
                   if e.script_name == 'tg_exit_L3_2.scr'
                   and e.target_level.casefold() == 'l3_2']
        self.assertEqual(len(matches), 1)
        self.edge = matches[0]

    def handoff(self, edge=None):
        return exact_t38_handoff(self.levels, edge or self.edge,
                                 scripts_pak=self.scripts)

    def test_c393_valid_exact_handoff(self):
        result = self.handoff()
        self.assertEqual(self.edge.entry, 'L3_2_e_L3_1')
        self.assertEqual(result['entry'], {'name': 'L3_2_e_L3_1', 'x': 24,
                                           'y': 154, 'direction': 7})
        self.assertEqual(result['scene'].name, 'l3_2')
        self.assertIsNotNone(result['player'])
        self.assertEqual(result['domain']['asset_index'], 38)
        self.assertEqual(result['domain']['stored_origin'], [2343, 490])
        self.assertIn(tuple(result['source_point']),
                      result['domain']['active_points'])

    def test_c393_wrong_edge_and_unknown_trigger_refuse(self):
        wrong = LevelExit('l3_1', 'tg_exit_L3_1.scr', 'l3_2', 'L3_2_e_L3_1')
        with self.assertRaisesRegex(ValueError, 'unsupported edge'):
            self.handoff(wrong)
        with self.assertRaises(KeyError):
            native_trigger_domain(self.levels, 'l3_1', 'tg_exit_unknown.scr')
        self.assertIsNotNone(self.handoff()['player'])

    def test_c393_stale_trigger_and_blocked_entry_refuse_before_install(self):
        with mock.patch('travel.EXACT_T38_TRIGGER_SHA', '0' * 64):
            with self.assertRaisesRegex(ValueError, 'stale T38 trigger'):
                self.handoff()
        self.assertIsNotNone(self.handoff()['player'])
        with mock.patch.object(scene_render.Player, 'blocked',
                               lambda self, x, y: True):
            with self.assertRaisesRegex(ValueError, 'entry is blocked'):
                self.handoff()
        self.assertIsNotNone(self.handoff()['player'])


if __name__ == '__main__':
    unittest.main()
