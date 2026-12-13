"""Walk edge admission: l12_3 -> l12_2 (tg_exit_L12_2.scr), stored-cell path.

Drives the ordinary placed terminal from the l12_1 fresh anchor through the
full l12 chain and back: l12_1 -> l12_2 -> l12_3 -> l12_2. The reverse leg's
stored goal cell (156,154) center is footprint-free and lattice-reachable
from the l12_3 arrival anchor, unlike the border-trigger edges.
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
        '--level', 'l12_1', '--x', '37', '--y', '43']
COMMANDS = ('exit-go tg_exit_L12_2.scr\ninspect\n'
            'exit-go tg_exit_L12_3.scr\ninspect\n'
            'exit-go tg_exit_L12_2.scr\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class WalkEdgeL123L122Test(unittest.TestCase):
    def test_supported_set_and_packaged_exit(self):
        from placed_terminal import walk_target_supported
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        from travel import load_exits, exits_from
        self.assertTrue(walk_target_supported('l12_3', 'tg_exit_L12_2.scr', 'l12_2'))
        self.assertFalse(walk_target_supported('l12_3', 'tg_exit_L12_2.scr', 'l12_3'))
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        edges, _ = load_exits(Pak(os.path.join(data, 'levels.pak')))
        matches = [e for e in exits_from('l12_3', edges)
                   if e.script_name == 'tg_exit_L12_2.scr'
                   and e.target_level.casefold() == 'l12_2']
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].entry, 'L12_2_e_L12_3')

    def test_terminal_drives_full_chain_and_back(self):
        clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        parsed = rows(clean.stdout)
        self.assertEqual(len(parsed), 3)
        self.assertEqual([r['identity']['level'] for r in parsed],
                         ['l12_2', 'l12_3', 'l12_2'])


if __name__ == '__main__':
    unittest.main()
