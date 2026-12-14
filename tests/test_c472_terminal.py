"""C472: terminal schema32 onward L3_1->L3_3 and P333 authored repeat."""
import hashlib
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVED = os.path.join(ROOT, 'runs', 'iteration2616-c470',
                     'closed-save.journey')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture


def setUpModule():
    c470_fixture.ensure_closed_save()
OUT_DIR = os.path.join(ROOT, 'runs', 'iteration2619-c472')
ARGV = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
        '--resume-checkpoint', SAVED]
COMMANDS = ('inspect\nexit-go tg_exit_L3_1.scr\ninspect\n'
            'walk -1 0 1\ninspect\nexit-go tg_exit_L3_3.scr\ninspect\n'
            'go L3_1.P333_Shantagist1\ninspect\nopen\ninspect\n'
            'choose 1\ninspect\nquit\n')
FAULT_COMMANDS = ('inspect\nexit-go tg_exit_L3_1.scr\nwalk -1 0 1\n'
                  'exit-go tg_exit_L3_3.scr\ninspect\n'
                  'exit-go tg_exit_L3_3.scr\ngo L3_1.P333_Shantagist1\n'
                  'open\nchoose 1\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


def run(commands, env=None):
    child_env = dict(os.environ)
    child_env.pop('ZLATO2RE_TEST_L31_ARRIVAL_FAULT', None)
    if env:
        child_env.update(env)
    return subprocess.run(ARGV, cwd=ROOT, text=True, input=commands,
                          env=child_env, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=180)


class C472TerminalTest(unittest.TestCase):
    def test_onward_exit_and_p333_repeat(self):
        os.makedirs(OUT_DIR, exist_ok=True)
        before = hashlib.sha256(open(SAVED, 'rb').read()).hexdigest()
        expected = {'podstrekatel_povtor': 4.0,
                    'shantazhist_povtor': 3.0, 'result': 0.0}
        clean = run(COMMANDS)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        clean_rows = rows(clean.stdout)
        self.assertEqual(len(clean_rows), 7)
        start, l31_return, stepped, l33_entry, reached, page, closed = clean_rows
        self.assertEqual(start['identity']['level'], 'l3_2')
        self.assertEqual(start['committed_overrides'], expected)
        self.assertIsNone(start['page'])
        self.assertEqual([l31_return['walker']['x'], l31_return['walker']['y']],
                         [2334, 580])
        self.assertEqual(l31_return['identity']['entry_point']['name'],
                         'L3_1_e_L3_2')
        self.assertEqual([stepped['walker']['x'], stepped['walker']['y']],
                         [2322, 580])
        self.assertIn('Exit goal reached: script=tg_exit_L3_3.scr', clean.stdout)
        self.assertIn('mask=hit', clean.stdout)
        self.assertIn('Exit handoff: L3_3 entry=L3_3_e_L3_1 x=157 y=38 '
                      'direction=5', clean.stdout)
        self.assertEqual(l33_entry['identity']['level'], 'l3_3')
        self.assertEqual(l33_entry['identity']['entry_point']['name'],
                         'L3_3_e_L3_1')
        self.assertEqual([l33_entry['walker']['x'], l33_entry['walker']['y']],
                         [1890, 346])
        self.assertEqual(l33_entry['committed_overrides'], expected)
        self.assertEqual([reached['walker']['x'], reached['walker']['y']],
                         [2010, 1318])
        self.assertEqual(reached['committed_overrides'], expected)
        self.assertIsNone(reached['page'])
        self.assertEqual(page['page'], 4648)
        self.assertEqual(page['replies'], [4649, 4650])
        self.assertEqual(closed['page'], None)
        self.assertEqual(closed['last_reply'], 4649)
        self.assertEqual(closed['committed_overrides'], expected)
        self.assertEqual(clean.stdout.count('"effect": "set-tribes-relation"'), 1)
        self.assertIn('"command_id": 50331650', clean.stdout)

        fault = run(FAULT_COMMANDS,
                    {'ZLATO2RE_TEST_L31_ARRIVAL_FAULT': 'once'})
        self.assertEqual(fault.returncode, 0, fault.stderr)
        fault_rows = rows(fault.stdout)
        self.assertEqual(len(fault_rows), 3)
        fault_start, retained, fault_after = fault_rows
        self.assertEqual([retained['walker']['x'], retained['walker']['y']],
                         [3042, 1564])
        self.assertEqual(retained['identity']['level'], 'l3_1')
        self.assertEqual(retained['committed_overrides'], expected)
        self.assertIn('L3_1 onward arrival mask read refused after 142 steps '
                      'at 3042,1564', fault.stdout)
        self.assertIn('steps=0 mask=hit', fault.stdout)
        self.assertIn('Page 4648 (L3_1.P333_Shantagist1)', fault.stdout)
        self.assertIn('choose 1=4649', fault.stdout)
        self.assertEqual(fault_after['page'], None)
        self.assertEqual(fault_after['last_reply'], 4649)
        self.assertEqual(fault_after['committed_overrides'], expected)
        self.assertEqual(fault.stdout.count('"effect": "set-tribes-relation"'), 1)

        after = hashlib.sha256(open(SAVED, 'rb').read()).hexdigest()
        self.assertEqual(after, before)
        pid = re.search(r'pid=(\d+)', clean.stdout)
        self.assertIsNotNone(pid)
        manifest = {
            'argv': ARGV, 'commands': COMMANDS,
            'fault_commands': FAULT_COMMANDS,
            'pid': int(pid.group(1)),
            'clean_stdout': clean.stdout, 'clean_stderr': clean.stderr,
            'fault_stdout': fault.stdout, 'fault_stderr': fault.stderr,
            'inspect': {'clean': clean_rows, 'fault': fault_rows},
            'effect': {'command_id': 50331650, 'effect': 'set-tribes-relation'},
            'saved_sha256': before, 'after_sha256': after,
            'files': {path: hashlib.sha256(open(
                os.path.join(ROOT, path), 'rb').read()).hexdigest()
                for path in ('replay/placed_terminal.py',
                             'tests/test_c472_terminal.py')},
        }
        with open(os.path.join(OUT_DIR, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
