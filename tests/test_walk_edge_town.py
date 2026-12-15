"""Walk admissions: l2_1 -> l2_1_2 (active asset 48), l2_1_4, l57 (stored).

Fresh starts exist for l1_3/l2_1 via packaged claims (l1_2/l1_1 refuse).
l2_1->l2_2_1 was already destination-supported; its drive is pinned here.
l1_3 -> l1_2: the stored goal cell is admission-blocked; under native
admission the leg drives via the PORT approach rule (free neighbor
cell of the goal/mask) — pinned as the new regression.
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


def drive(level, script):
    argv = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
            '--level', level]
    clean = subprocess.run(argv, cwd=ROOT, text=True,
                           input=f'exit-go {script}\ninspect\nquit\n',
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
    assert clean.returncode == 0, clean.stderr
    levels = []
    for line in clean.stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            levels.append(json.loads(line.split('> ', 1)[1])['identity']['level'])
    return levels, clean.stdout


class WalkEdgeTownTest(unittest.TestCase):
    def test_supported_set(self):
        from placed_terminal import walk_target_supported
        self.assertTrue(walk_target_supported('l2_1', 'tg_exit_L2_1_2.scr', 'l2_1_2'))
        self.assertTrue(walk_target_supported('l2_1', 'tg_exit_L2_1_4.scr', 'l2_1_4'))
        self.assertTrue(walk_target_supported('l2_1', 'tg_exit_L57.scr', 'l57'))
        self.assertTrue(walk_target_supported('l2_1', 'tg_exit_L2_2_1.scr', 'l2_2_1'))
        self.assertTrue(walk_target_supported('l57', 'tg_exit_L2_1.scr', 'l2_1'))
        self.assertFalse(walk_target_supported('l2_1', 'tg_exit_L69.scr', 'l69'))

    def test_terminal_drives_l2_1_legs(self):
        for script, target in (('tg_exit_L2_1_2.scr', 'l2_1_2'),
                               ('tg_exit_L2_1_4.scr', 'l2_1_4'),
                               ('tg_exit_L57.scr', 'l57'),
                               ('tg_exit_L2_2_1.scr', 'l2_2_1')):
            with self.subTest(script=script):
                levels, out = drive('l2_1', script)
                self.assertNotIn('Refused', out)
                self.assertEqual(levels[-1], target)

    def test_l57_round_trip_drives(self):
        argv = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                '--level', 'l2_1']
        clean = subprocess.run(
            argv, cwd=ROOT, text=True,
            input='exit-go tg_exit_L57.scr\ninspect\n'
                  'exit-go tg_exit_L2_1.scr\ninspect\nquit\n',
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertNotIn('Refused', clean.stdout)
        levels = []
        for line in clean.stdout.splitlines():
            if line.startswith(('session> {', 'reply> {')):
                levels.append(json.loads(line.split('> ', 1)[1])['identity']['level'])
        self.assertEqual(levels, ['l57', 'l2_1'])

    def test_l1_3_leg_drives_via_approach(self):
        levels, out = drive('l1_3', 'tg_exit_L1_2.scr')
        self.assertNotIn('Refused', out)
        self.assertIn('approach', out)
        self.assertEqual(levels[-1], 'l1_2')


if __name__ == '__main__':
    unittest.main()
