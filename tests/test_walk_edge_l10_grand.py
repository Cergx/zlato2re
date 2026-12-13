"""Walk admissions: l21_2 -> l10_2_1, l10_2_1 -> l10_2, l10_2 -> l10_1 return.

Drives the ordinary placed terminal through the full l10 loop from the
l10_1 fresh anchor: l10_1 -> l10_5 -> l21_2 -> l10_2_1 -> l10_2 -> l10_1.
The two new reverse legs use the stored-cell goal (centers footprint-free);
the l10_2 return uses active anchors (trigger_2, stored goal blocked).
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
            'exit-go tg_exit_L10_1.scr\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class WalkEdgeL10GrandTest(unittest.TestCase):
    def test_supported_set_and_return_domain(self):
        from placed_terminal import walk_target_supported
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        from travel import native_trigger_domain
        self.assertTrue(walk_target_supported('l21_2', 'tg_exit_L10_2_1.scr', 'l10_2_1'))
        self.assertTrue(walk_target_supported('l10_2_1', 'tg_exit_L10_2.scr', 'l10_2'))
        self.assertTrue(walk_target_supported('l10_2', 'tg_exit_L10_1.scr', 'l10_1'))
        self.assertFalse(walk_target_supported('l21_2', 'tg_exit_L10_2_1.scr', 'l10_5'))
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        domain = native_trigger_domain(Pak(os.path.join(data, 'levels.pak')),
                                       'l10_2', 'tg_exit_L10_1.scr')
        self.assertEqual(domain['asset_index'], 2)
        self.assertEqual(domain['representative_point'], [0, 2450])

    def test_terminal_drives_grand_tour(self):
        clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        parsed = rows(clean.stdout)
        self.assertEqual(len(parsed), 6)
        self.assertEqual([r['identity']['level'] for r in parsed],
                         ['l10_1', 'l10_5', 'l21_2', 'l10_2_1', 'l10_2', 'l10_1'])


if __name__ == '__main__':
    unittest.main()
