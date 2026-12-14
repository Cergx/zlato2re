"""Walk admissions: l3_3 -> l3_3_3 / l3_3_4 / l3_3_5 sublevels (stored-cell).

Source goals are footprint-free centers with healthy trigger domains
(assets 11/8/29). l3_3_1 is excluded: its destination entry
L3_3_1_e_L3_3 has a blocked debug footprint on the sublevel scene.
Drives the ordinary placed terminal from the retained c470 checkpoint
(l3_2 -> l3_1 -> l3_3 -> sublevel) for each admitted leg.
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

SAVED = os.path.join(ROOT, 'runs', 'iteration2616-c470', 'closed-save.journey')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture


def setUpModule():
    c470_fixture.ensure_closed_save()
ARGV = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
        '--resume-checkpoint', SAVED]
LEGS = (('tg_exit_L3_3_3.scr', 'l3_3_3'),
        ('tg_exit_L3_3_4.scr', 'l3_3_4'),
        ('tg_exit_L3_3_5.scr', 'l3_3_5'))


def drive(script):
    commands = ('exit-go tg_exit_L3_1.scr\nwalk -1 0 1\n'
                'exit-go tg_exit_L3_3.scr\n'
                f'exit-go {script}\ninspect\nquit\n')
    clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=commands,
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
    assert clean.returncode == 0, clean.stderr
    levels = []
    for line in clean.stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            levels.append(json.loads(line.split('> ', 1)[1])['identity']['level'])
    assert 'Refused' not in clean.stdout, clean.stdout[-2000:]
    return levels


class WalkEdgeL33SubTest(unittest.TestCase):
    def test_supported_set(self):
        from placed_terminal import walk_target_supported
        for script, target in LEGS:
            self.assertTrue(walk_target_supported('l3_3', script, target),
                            (script, target))
        self.assertFalse(walk_target_supported('l3_3', 'tg_exit_L3_3_1.scr', 'l3_3_1'))
        self.assertFalse(walk_target_supported('l3_3', 'tg_exit_L3_3_3.scr', 'l3_3_4'))

    def test_terminal_drives_each_sublevel(self):
        for script, target in LEGS:
            with self.subTest(script=script):
                levels = drive(script)
                self.assertTrue(levels, script)
                self.assertEqual(levels[-1], target)


if __name__ == '__main__':
    unittest.main()
