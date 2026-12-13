"""Walk edge fix: l12_2 -> l12_3 drives via active anchors (trigger_14).

The edge was admitted but its stored-cell goal (cell (0,90), stored
[-1, 808]) is footprint-blocked; the packaged trigger domain
(asset 14, representative [0, 818]) provides reachable active anchors.
Drives the ordinary placed terminal from the l12_1 fresh anchor:
l12_1 -> l12_2 -> l12_3.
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
            'exit-go tg_exit_L12_3.scr\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class WalkEdgeL122L123Test(unittest.TestCase):
    def test_packaged_domain_and_supported_set(self):
        from placed_terminal import walk_target_supported
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        from travel import native_trigger_domain
        self.assertTrue(walk_target_supported('l12_2', 'tg_exit_L12_3.scr', 'l12_3'))
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        domain = native_trigger_domain(Pak(os.path.join(data, 'levels.pak')),
                                       'l12_2', 'tg_exit_L12_3.scr')
        self.assertEqual(domain['asset_index'], 14)
        self.assertEqual(domain['representative_point'], [0, 818])

    def test_terminal_drives_l12_chain(self):
        clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        parsed = rows(clean.stdout)
        self.assertEqual(len(parsed), 2)
        self.assertEqual([r['identity']['level'] for r in parsed],
                         ['l12_2', 'l12_3'])


if __name__ == '__main__':
    unittest.main()
