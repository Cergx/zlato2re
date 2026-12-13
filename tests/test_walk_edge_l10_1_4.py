"""Walk admission: l10_2 -> l10_1_4 (tg_exit_L10_1_4.scr, sublevel parent binding).

l10_1_4 has no levels\\lvl\\l10_1_4.lvl; walk mode binds the parent l10_1
geometry. The sole SEF_ONLY_TRAVEL contract for this edge governs the
nonwalking journey path and must not block the walk path. Drives the
ordinary placed terminal l10_1 -> l10_5 -> l21_2 -> l10_2_1 -> l10_2 ->
l10_1_4 from the l10_1 fresh anchor.
"""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

ARGV = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
        '--level', 'l10_1', '--x', '210', '--y', '125']
COMMANDS = ('inspect\nexit-go tg_exit_L10_5.scr\ninspect\n'
            'exit-go tg_exit_L21_2.scr\ninspect\n'
            'exit-go tg_exit_L10_2_1.scr\ninspect\n'
            'exit-go tg_exit_L10_2.scr\ninspect\n'
            'exit-go tg_exit_L10_1_4.scr\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class WalkEdgeL1014Test(unittest.TestCase):
    def test_supported_set_contract_and_parent(self):
        from placed_terminal import walk_target_supported
        from placed_session import SEF_ONLY_TRAVEL, geometry_parent_level
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        self.assertTrue(walk_target_supported('l10_2', 'tg_exit_L10_1_4.scr', 'l10_1_4'))
        self.assertIn(('l10_2', 'tg_exit_L10_1_4.scr', 'l10_1_4', 'L10_1_4_e_L10_2'),
                      SEF_ONLY_TRAVEL)
        self.assertEqual(geometry_parent_level('l10_1_4'), 'l10_1')
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(data, 'levels.pak'))
        self.assertNotIn('levels\\lvl\\l10_1_4.lvl', levels.by_name)
        self.assertIn('levels\\lvl\\l10_1.lvl', levels.by_name)

    def test_terminal_drives_to_sublevel(self):
        clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        parsed = rows(clean.stdout)
        self.assertEqual(len(parsed), 6)
        self.assertEqual([r['identity']['level'] for r in parsed],
                         ['l10_1', 'l10_5', 'l21_2', 'l10_2_1', 'l10_2', 'l10_1_4'])


if __name__ == '__main__':
    unittest.main()
