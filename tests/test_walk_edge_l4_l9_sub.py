"""Walk admissions: l4_2 sublevels (active) and l9_2 sublevels (stored-cell).

l4_2_1/l4_2_3 stored goals are lattice-unreachable; trigger domains
(assets 18/16, all anchors free) carry them via the active path.
l9_2_3/l9_3 stored goals drive directly; their trigger domains raise
(palette colour absent) so no active fallback exists. l9_2_1 (no route,
no domain) and l9_2_4 (goal centre blocked, no domain) stay excluded.
The l10_2 -> l10_1 reciprocal (admitted 2026-12-15, merchant-empty
destination pinned by reachability only) drives here too.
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


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


def drive(level, x, y, legs):
    argv = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
            '--level', level, '--x', str(x), '--y', str(y)]
    commands = ''.join(f'exit-go {s}\ninspect\n' for s in legs) + 'quit\n'
    clean = subprocess.run(argv, cwd=ROOT, text=True, input=commands,
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
    assert clean.returncode == 0, clean.stderr
    assert 'Refused' not in clean.stdout, clean.stdout[-2000:]
    return [r['identity']['level'] for r in rows(clean.stdout)]


class WalkEdgeL4L9SubTest(unittest.TestCase):
    def test_supported_set(self):
        from placed_terminal import walk_target_supported
        for src, scr, tgt in (
                ('l4_2', 'tg_exit_L4_2_1.scr', 'l4_2_1'),
                ('l4_2', 'tg_exit_L4_2_3.scr', 'l4_2_3'),
                ('l9_2', 'tg_exit_L9_2_1.scr', 'l9_2_1'),
                ('l9_2', 'tg_exit_L9_2_3.scr', 'l9_2_3'),
                ('l9_2', 'tg_exit_L9_3.scr', 'l9_3')):
            self.assertTrue(walk_target_supported(src, scr, tgt), (src, scr, tgt))
        # l9_2_1 admitted with the walk-breadth session (P174 pin);
        # l9_2_4 remains unsupported.
        self.assertFalse(walk_target_supported('l9_2', 'tg_exit_L9_2_4.scr', 'l9_2_4'))
        self.assertTrue(walk_target_supported('l10_2', 'tg_exit_L10_1.scr', 'l10_1'))
        for src, scr, tgt in (
                ('l10_5', 'tg_exit_L10_1.scr', 'l10_1'),
                ('rl_24', 'tg_exit_L10_1.scr', 'l10_1'),
                ('l14_1', 'tg_exit_L41.scr', 'l41'),
                ('l41', 'tg_exit_RL_40.scr', 'rl_40'),
                ('rl_40', 'tg_exit_RL_24.scr', 'rl_24')):
            self.assertTrue(walk_target_supported(src, scr, tgt), (src, scr, tgt))

    def test_terminal_drives_l10_loopback(self):
        # Reachability-only pin (l10_1 has no registered merchant):
        # anchor l10_1 -> tg_exit_L10_2 -> tg_exit_L10_1 exit-go.
        self.assertEqual(
            drive('l10_1', 210, 125,
                  ['tg_exit_L10_2.scr', 'tg_exit_L10_1.scr'])[-1], 'l10_1')

    def test_terminal_drives_remaining_reciprocals(self):
        # Last five in-universe reciprocal edges (merchant-empty
        # destinations, reachability pins). l10_5 loop-back drives
        # clean on exit-go; the rl/l41/l14 legs refuse exit-go on
        # blocked stored goals (same class as l9_3) and drive via
        # exit-select representative points.
        self.assertEqual(
            drive('l10_1', 210, 125,
                  ['tg_exit_L10_5.scr', 'tg_exit_L10_1.scr'])[-1], 'l10_1')

        def drive_select(legs):
            argv = [sys.executable, '-m', 'replay.placed_terminal',
                    '--walk', '--level', 'l10_1', '--x', '210', '--y', '125']
            commands = ''.join(
                f'exit-select {s} {x} {y}\ninspect\n' for s, x, y in legs)
            clean = subprocess.run(argv, cwd=ROOT, text=True,
                                   input=commands + 'quit\n',
                                   stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=600)
            assert clean.returncode == 0, clean.stderr
            assert 'Refused' not in clean.stdout, clean.stdout[-2000:]
            return [r['identity']['level'] for r in rows(clean.stdout)]

        self.assertEqual(drive_select([
            ('tg_exit_RL_24.scr', 2765, 1897),
            ('tg_exit_L10_1.scr', 0, 540)])[-1], 'l10_1')
        self.assertEqual(drive_select([
            ('tg_exit_RL_24.scr', 2765, 1897),
            ('tg_exit_RL_40.scr', 923, 0),
            ('tg_exit_L41.scr', 1704, 0),
            ('tg_exit_L14_1.scr', 2014, 975),
            ('tg_exit_L41.scr', 3, 1822)])[-1], 'l41')
        self.assertEqual(drive_select([
            ('tg_exit_RL_24.scr', 2765, 1897),
            ('tg_exit_RL_40.scr', 923, 0),
            ('tg_exit_L41.scr', 1704, 0),
            ('tg_exit_RL_40.scr', 1002, 1130)])[-1], 'rl_40')
        self.assertEqual(drive_select([
            ('tg_exit_RL_24.scr', 2765, 1897),
            ('tg_exit_RL_40.scr', 923, 0),
            ('tg_exit_RL_24.scr', 0, 859)])[-1], 'rl_24')

    def test_terminal_drives_each_sublevel(self):
        cases = (
            ('l4_1', 170, 41, ['tg_exit_L4_2.scr', 'tg_exit_L4_2_1.scr'], 'l4_2_1'),
            ('l4_1', 170, 41, ['tg_exit_L4_2.scr', 'tg_exit_L4_2_3.scr'], 'l4_2_3'),
            ('l9_1', 199, 76, ['tg_exit_L9_2.scr', 'tg_exit_L9_2_3.scr'], 'l9_2_3'),
            ('l9_1', 199, 76, ['tg_exit_L9_2.scr', 'tg_exit_L9_3.scr'], 'l9_3'),
        )
        for level, x, y, legs, target in cases:
            with self.subTest(legs=legs):
                self.assertEqual(drive(level, x, y, legs)[-1], target)


if __name__ == '__main__':
    unittest.main()
