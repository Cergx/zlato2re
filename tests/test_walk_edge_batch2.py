"""Walk admissions batch 2: l3_1/l3_2/l13_1 sublevel legs (stored + active).

Stored-cell legs (centres free, BFS reaches): l3_1_3, l3_2_1, l3_2_2.
Active-anchor legs (stored BFS no-route or centre blocked): l3_1_4
(asset 37), l3_2_3 (30), l13_1_1 (14), l13_2 (12), l13_1_2 (13).
Excluded: l2_2_2/l2_2_3 (centres blocked, 0 anchors free), l3_1_2
(centre blocked, 0/8 anchors).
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
CASES = (
    (['--walk', '--level', 'l3_1', '--x', '194', '--y', '64'],
     ['tg_exit_L3_1_3.scr'], 'l3_1_3'),
    (['--walk', '--level', 'l3_1', '--x', '194', '--y', '64'],
     ['tg_exit_L3_1_4.scr'], 'l3_1_4'),
    (['--walk', '--resume-checkpoint', SAVED],
     ['tg_exit_L3_2_1.scr'], 'l3_2_1'),
    (['--walk', '--resume-checkpoint', SAVED],
     ['tg_exit_L3_2_2.scr'], 'l3_2_2'),
    (['--walk', '--resume-checkpoint', SAVED],
     ['tg_exit_L3_2_3.scr'], 'l3_2_3'),
    (['--walk', '--level', 'l13_1', '--x', '34', '--y', '33'],
     ['tg_exit_L13_1_1.scr'], 'l13_1_1'),
    (['--walk', '--level', 'l13_1', '--x', '34', '--y', '33'],
     ['tg_exit_L13_2.scr'], 'l13_2'),
    (['--walk', '--level', 'l13_1', '--x', '34', '--y', '33'],
     ['tg_exit_L13_1_2.scr'], 'l13_1_2'),
)
EDGES = (
    ('l3_1', 'tg_exit_L3_1_3.scr', 'l3_1_3'),
    ('l3_1', 'tg_exit_L3_1_4.scr', 'l3_1_4'),
    ('l3_2', 'tg_exit_L3_2_1.scr', 'l3_2_1'),
    ('l3_2', 'tg_exit_L3_2_2.scr', 'l3_2_2'),
    ('l3_2', 'tg_exit_L3_2_3.scr', 'l3_2_3'),
    ('l13_1', 'tg_exit_L13_1_1.scr', 'l13_1_1'),
    ('l13_1', 'tg_exit_L13_2.scr', 'l13_2'),
    ('l13_1', 'tg_exit_L13_1_2.scr', 'l13_1_2'),
)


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


class WalkEdgeBatch2Test(unittest.TestCase):
    def test_supported_set(self):
        from placed_terminal import walk_target_supported
        for src, scr, tgt in EDGES:
            self.assertTrue(walk_target_supported(src, scr, tgt), (src, scr, tgt))
        self.assertFalse(walk_target_supported('l2_2_1', 'tg_exit_L2_2_2.scr', 'l2_2_2'))
        self.assertFalse(walk_target_supported('l2_2_1', 'tg_exit_L2_2_3.scr', 'l2_2_3'))
        # l3_1 -> l3_1_2 was excluded here at batch2 admission (46ec5b4a9)
        # but admitted later with P88 anchor pin (cc840de38,
        # evidence/walk-edge-l3_1_2-p88-admitted-20261215.json).

    def test_terminal_drives_each_leg(self):
        for argv, legs, target in CASES:
            with self.subTest(legs=legs):
                self.assertEqual(drive(argv, legs)[-1], target)


if __name__ == '__main__':
    unittest.main()
