"""Walk admissions: l9_3 -> l9_3_2 (active asset 32) and l9_3 -> l9_3_4 (stored).

Sublevel-internal reverse exits are TDSC-less as a class (KeyError on both
goal and domain paths, sampled l3_3_3/l7_2_3/l12_3_1/l10_1_4/l10_1_1);
l9_3 -> l9_2 is the exception with TDSC but blocked centre and zero free
anchors — admitted 2026-12-15 anyway: the scheduled exit approach
drives the loop-back despite the blocked centre (drive pin below +
P655 purchase pin in test_gryn_first_entry_generation). Also pins the
already-admitted forward l10_2 -> l10_2_1 drive.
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


def drive(argv, legs):
    full = [sys.executable, '-m', 'replay.placed_terminal'] + argv
    commands = ''.join(f'exit-go {s}\ninspect\n' for s in legs) + 'quit\n'
    clean = subprocess.run(full, cwd=ROOT, text=True, input=commands,
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
    assert clean.returncode == 0, clean.stderr
    assert 'Refused' not in clean.stdout, clean.stdout[-2000:]
    levels = []
    for line in clean.stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            levels.append(json.loads(line.split('> ', 1)[1])['identity']['level'])
    return levels


class WalkEdgeL93SubTest(unittest.TestCase):
    def test_supported_set(self):
        from placed_terminal import walk_target_supported
        self.assertTrue(walk_target_supported('l9_3', 'tg_exit_L9_3_2.scr', 'l9_3_2'))
        self.assertTrue(walk_target_supported('l9_3', 'tg_exit_L9_3_4.scr', 'l9_3_4'))
        self.assertTrue(walk_target_supported('l10_2', 'tg_exit_L10_2_1.scr', 'l10_2_1'))
        self.assertTrue(walk_target_supported('l9_3', 'tg_exit_L9_2.scr', 'l9_2'))

    def test_terminal_drives(self):
        l9 = ['--walk', '--level', 'l9_1', '--x', '199', '--y', '76']
        self.assertEqual(
            drive(l9, ['tg_exit_L9_2.scr', 'tg_exit_L9_3.scr',
                       'tg_exit_L9_3_2.scr'])[-1], 'l9_3_2')
        self.assertEqual(
            drive(l9, ['tg_exit_L9_2.scr', 'tg_exit_L9_3.scr',
                       'tg_exit_L9_3_4.scr'])[-1], 'l9_3_4')
        # l9_3 -> l9_2 exit-GO leg refuses on the blocked centre
        # (stored goal cell (0,128) blocked under port footprint);
        # the edge is driven via exit-select instead — pinned by
        # test_walk_p655l9_l9_2_loopback_generated purchase test.
        refused = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal'] + l9,
            cwd=ROOT, text=True,
            input=('exit-go tg_exit_L9_2.scr\n'
                   'exit-go tg_exit_L9_3.scr\n'
                   'exit-go tg_exit_L9_2.scr\nquit\n'),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(refused.returncode, 0, refused.stderr)
        self.assertIn('source exit goal cell (0, 128)', refused.stdout)
        l10 = ['--walk', '--level', 'l10_1', '--x', '210', '--y', '125']
        self.assertEqual(
            drive(l10, ['tg_exit_L10_5.scr', 'tg_exit_L21_2.scr',
                        'tg_exit_L10_2_1.scr', 'tg_exit_L10_2.scr',
                        'tg_exit_L10_2_1.scr'])[-1], 'l10_2_1')


if __name__ == '__main__':
    unittest.main()
