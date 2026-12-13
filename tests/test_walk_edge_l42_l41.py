"""Walk edge admission: l4_2 -> l4_1 (tg_exit_L4_1.scr), active-anchor path.

The reverse leg's stored goal (cell (0,215), stored [-1, 1937]) is
footprint-blocked; the packaged trigger domain (asset 5, representative
[42, 1945]) provides reachable active anchors. Drives the ordinary placed
terminal from the l4_1 fresh anchor: l4_1 -> l4_2 -> l4_1.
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
        '--level', 'l4_1', '--x', '170', '--y', '41']
COMMANDS = ('inspect\nexit-go tg_exit_L4_2.scr\ninspect\n'
            'exit-go tg_exit_L4_1.scr\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class WalkEdgeL42L41Test(unittest.TestCase):
    def test_supported_set_domain_and_packaged_exit(self):
        from placed_terminal import walk_target_supported
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        from travel import load_exits, exits_from, native_trigger_domain
        self.assertTrue(walk_target_supported('l4_2', 'tg_exit_L4_1.scr', 'l4_1'))
        self.assertFalse(walk_target_supported('l4_2', 'tg_exit_L4_1.scr', 'l4_2'))
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(data, 'levels.pak'))
        edges, _ = load_exits(levels)
        matches = [e for e in exits_from('l4_2', edges)
                   if e.script_name == 'tg_exit_L4_1.scr'
                   and e.target_level.casefold() == 'l4_1']
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].entry, 'L4_1_e_L4_2')
        domain = native_trigger_domain(levels, 'l4_2', 'tg_exit_L4_1.scr')
        self.assertEqual(domain['asset_index'], 5)
        self.assertEqual(domain['representative_point'], [42, 1945])

    def test_terminal_drives_reverse_leg(self):
        clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        parsed = rows(clean.stdout)
        self.assertEqual(len(parsed), 3)
        self.assertEqual([r['identity']['level'] for r in parsed],
                         ['l4_1', 'l4_2', 'l4_1'])


if __name__ == '__main__':
    unittest.main()
