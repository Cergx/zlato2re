"""Walk chain fix: l10_1 -> l10_5 -> l21_2 and back, all active-anchor legs.

Both forward stored-cell goals were footprint-blocked (l10_1 cell (0,119)
stored [-4, 1075]; l10_5 cell (36,21) stored [435, 185]). Packaged trigger
domains (asset 1 each) provide reachable active anchors. Drives the
ordinary placed terminal from the l10_1 fresh anchor through the full
round trip l10_1 -> l10_5 -> l21_2 -> l10_5 -> l10_1.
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
            'exit-go tg_exit_L10_5.scr\ninspect\n'
            'exit-go tg_exit_L10_1.scr\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class WalkEdgeL10ChainTest(unittest.TestCase):
    def test_domains_and_supported_set(self):
        from placed_terminal import walk_target_supported
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        from travel import native_trigger_domain
        self.assertTrue(walk_target_supported('l10_1', 'tg_exit_L10_5.scr', 'l10_5'))
        self.assertTrue(walk_target_supported('l10_5', 'tg_exit_L21_2.scr', 'l21_2'))
        self.assertTrue(walk_target_supported('l10_5', 'tg_exit_L10_1.scr', 'l10_1'))
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(data, 'levels.pak'))
        self.assertEqual(
            native_trigger_domain(levels, 'l10_1', 'tg_exit_L10_5.scr')['asset_index'], 1)
        self.assertEqual(
            native_trigger_domain(levels, 'l10_5', 'tg_exit_L21_2.scr')['asset_index'], 1)

    def test_terminal_drives_round_trip(self):
        clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        parsed = rows(clean.stdout)
        self.assertEqual(len(parsed), 5)
        self.assertEqual([r['identity']['level'] for r in parsed],
                         ['l10_1', 'l10_5', 'l21_2', 'l10_5', 'l10_1'])


if __name__ == '__main__':
    unittest.main()
