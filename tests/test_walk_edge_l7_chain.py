"""Walk admissions: l7_1 -> l7_2 (active, asset 0) and l7_2 -> l7_1 (stored-cell).

Forward stored goal (cell (0,130), stored [-2, 1171]) is footprint-blocked;
trigger domain representative [121, 1173] gives 281 unblocked anchors.
Reverse stored goal (cell (291,86), stored [3495, 777]) center is free.
Drives the ordinary placed terminal round trip from the l7_1 fresh anchor.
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
        '--level', 'l7_1', '--x', '19', '--y', '152']
COMMANDS = ('inspect\nexit-go tg_exit_L7_2.scr\ninspect\n'
            'exit-go tg_exit_L7_1.scr\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class WalkEdgeL7ChainTest(unittest.TestCase):
    def test_supported_set_and_domains(self):
        from placed_terminal import walk_target_supported
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        from travel import native_trigger_domain
        self.assertTrue(walk_target_supported('l7_1', 'tg_exit_L7_2.scr', 'l7_2'))
        self.assertTrue(walk_target_supported('l7_2', 'tg_exit_L7_1.scr', 'l7_1'))
        self.assertFalse(walk_target_supported('l7_1', 'tg_exit_L7_2.scr', 'l7_1'))
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(data, 'levels.pak'))
        fwd = native_trigger_domain(levels, 'l7_1', 'tg_exit_L7_2.scr')
        self.assertEqual(fwd['asset_index'], 0)
        self.assertEqual(fwd['representative_point'], [121, 1173])

    def test_terminal_drives_round_trip(self):
        clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        parsed = rows(clean.stdout)
        self.assertEqual(len(parsed), 3)
        self.assertEqual([r['identity']['level'] for r in parsed],
                         ['l7_1', 'l7_2', 'l7_1'])


if __name__ == '__main__':
    unittest.main()
