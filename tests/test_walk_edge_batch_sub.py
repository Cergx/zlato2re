"""Walk admissions batch: l7/l12 sublevels (stored-cell + active legs).

Stored-cell legs (centres free, BFS reaches): l7_1_2, l7_2_1, l7_2_5,
l7_2_2, l12_2_4, l12_2_3, l12_3_1. Active-anchor legs (stored BFS
no-route; trigger domains with free anchors): l7_2_9 (asset 2),
l7_2_3 (11), l7_2_10 (10), l7_2_4 (8), l12_2_1 (17), l12_2->l12_1 (13),
l12_3_2 (14). Excluded: l12_3 -> l12_2_2 (centre blocked, 0 anchors free);
sublevel-internal reverses l10_1_4->l10_2 / l10_1_1->l10_1 (no TDSC).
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

CASES = (
    # level, x, y, legs, target
    ('l7_1', 19, 152, ['tg_exit_L7_2_9.scr'], 'l7_2_9'),
    ('l7_1', 19, 152, ['tg_exit_L7_1_2.scr'], 'l7_1_2'),
    ('l7_1', 19, 152, ['tg_exit_L7_2_1.scr'], 'l7_2_1'),
    ('l7_1', 19, 152, ['tg_exit_L7_2.scr', 'tg_exit_L7_2_3.scr'], 'l7_2_3'),
    ('l7_1', 19, 152, ['tg_exit_L7_2.scr', 'tg_exit_L7_2_10.scr'], 'l7_2_10'),
    ('l7_1', 19, 152, ['tg_exit_L7_2.scr', 'tg_exit_L7_2_4.scr'], 'l7_2_4'),
    ('l7_1', 19, 152, ['tg_exit_L7_2.scr', 'tg_exit_L7_2_5.scr'], 'l7_2_5'),
    ('l7_1', 19, 152, ['tg_exit_L7_2.scr', 'tg_exit_L7_2_2.scr'], 'l7_2_2'),
    ('l12_1', 37, 43, ['tg_exit_L12_2.scr', 'tg_exit_L12_2_4.scr'], 'l12_2_4'),
    ('l12_1', 37, 43, ['tg_exit_L12_2.scr', 'tg_exit_L12_2_1.scr'], 'l12_2_1'),
    ('l12_1', 37, 43, ['tg_exit_L12_2.scr', 'tg_exit_L12_2_3.scr'], 'l12_2_3'),
    ('l12_1', 37, 43, ['tg_exit_L12_2.scr', 'tg_exit_L12_1.scr'], 'l12_1'),
    ('l12_1', 37, 43, ['tg_exit_L12_2.scr', 'tg_exit_L12_3.scr',
                      'tg_exit_L12_3_1.scr'], 'l12_3_1'),
    ('l12_1', 37, 43, ['tg_exit_L12_2.scr', 'tg_exit_L12_3.scr',
                      'tg_exit_L12_3_2.scr'], 'l12_3_2'),
)
EDGES = (
    ('l7_1', 'tg_exit_L7_2_9.scr', 'l7_2_9'),
    ('l7_1', 'tg_exit_L7_1_2.scr', 'l7_1_2'),
    ('l7_1', 'tg_exit_L7_2_1.scr', 'l7_2_1'),
    ('l7_2', 'tg_exit_L7_2_3.scr', 'l7_2_3'),
    ('l7_2', 'tg_exit_L7_2_10.scr', 'l7_2_10'),
    ('l7_2', 'tg_exit_L7_2_4.scr', 'l7_2_4'),
    ('l7_2', 'tg_exit_L7_2_5.scr', 'l7_2_5'),
    ('l7_2', 'tg_exit_L7_2_2.scr', 'l7_2_2'),
    ('l12_2', 'tg_exit_L12_2_4.scr', 'l12_2_4'),
    ('l12_2', 'tg_exit_L12_2_1.scr', 'l12_2_1'),
    ('l12_2', 'tg_exit_L12_2_3.scr', 'l12_2_3'),
    ('l12_2', 'tg_exit_L12_1.scr', 'l12_1'),
    ('l12_3', 'tg_exit_L12_3_1.scr', 'l12_3_1'),
    ('l12_3', 'tg_exit_L12_3_2.scr', 'l12_3_2'),
)


def drive(level, x, y, legs):
    argv = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
            '--level', level, '--x', str(x), '--y', str(y)]
    commands = ''.join(f'exit-go {s}\ninspect\n' for s in legs) + 'quit\n'
    clean = subprocess.run(argv, cwd=ROOT, text=True, input=commands,
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
    assert clean.returncode == 0, clean.stderr
    assert 'Refused' not in clean.stdout, clean.stdout[-2000:]
    levels = []
    for line in clean.stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            levels.append(json.loads(line.split('> ', 1)[1])['identity']['level'])
    return levels


class WalkEdgeBatchSubTest(unittest.TestCase):
    def test_supported_set(self):
        from placed_terminal import walk_target_supported
        for src, scr, tgt in EDGES:
            self.assertTrue(walk_target_supported(src, scr, tgt), (src, scr, tgt))
        # l12_2_2 admitted with the walk-breadth session (P418 pin);
        # l9_2_4 remains unsupported.
        self.assertTrue(walk_target_supported('l12_3', 'tg_exit_L12_2_2.scr', 'l12_2_2'))
        self.assertFalse(walk_target_supported('l9_2', 'tg_exit_L9_2_4.scr', 'l9_2_4'))
        # l10_1_4 -> l10_2 and l10_1_1 -> l10_1 targets are WALK_DESTINATIONS
        # (supported) but their exits have no TDSC goal: exit_source_goal
        # raises KeyError, so no drive is possible regardless of support.

    def test_terminal_drives_each_leg(self):
        for level, x, y, legs, target in CASES:
            with self.subTest(legs=legs):
                self.assertEqual(drive(level, x, y, legs)[-1], target)


if __name__ == '__main__':
    unittest.main()
