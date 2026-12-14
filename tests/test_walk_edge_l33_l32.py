"""Walk edge admission: l3_3 -> l3_2 (tg_exit_L3_2.scr), completing the L3 triangle.

Drives the ordinary placed terminal from the retained c470 checkpoint:
l3_2 -> l3_1 -> l3_3 -> l3_2 (new leg). Packaged exit existence and the
supported-set membership are asserted alongside the live walk.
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
COMMANDS = ('inspect\nexit-go tg_exit_L3_1.scr\ninspect\n'
            'walk -1 0 1\ninspect\nexit-go tg_exit_L3_3.scr\ninspect\n'
            'exit-go tg_exit_L3_2.scr\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class WalkEdgeL33L32Test(unittest.TestCase):
    def test_supported_set_and_packaged_exit(self):
        from placed_terminal import walk_target_supported
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        from travel import load_exits, exits_from
        self.assertTrue(walk_target_supported('l3_3', 'tg_exit_L3_2.scr', 'l3_2'))
        self.assertFalse(walk_target_supported('l3_3', 'tg_exit_L3_2.scr', 'l3_1'))
        self.assertFalse(walk_target_supported('l3_3', 'tg_exit_nope.scr', 'l3_2'))
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        edges, _ = load_exits(Pak(os.path.join(data, 'levels.pak')))
        matches = [e for e in exits_from('l3_3', edges)
                   if e.script_name == 'tg_exit_L3_2.scr'
                   and e.target_level.casefold() == 'l3_2']
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].entry, 'L3_2_e_L3_3')

    def test_terminal_drives_new_leg(self):
        child_env = dict(os.environ)
        child_env.pop('ZLATO2RE_TEST_L33_RETURN_FAULT', None)
        clean = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               env=child_env, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        parsed = rows(clean.stdout)
        self.assertEqual(len(parsed), 5)
        levels = [r['identity']['level'] for r in parsed]
        self.assertEqual(levels, ['l3_2', 'l3_1', 'l3_1', 'l3_3', 'l3_2'])


if __name__ == '__main__':
    unittest.main()
