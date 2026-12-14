"""C474: complete earned terminal L3 circuit, both return legs and step."""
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
OUT_DIR = os.path.join(ROOT, 'runs', 'iteration2621-c474')
ARGV = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
        '--resume-checkpoint', SAVED]
COMMANDS = ('inspect\nexit-go tg_exit_L3_1.scr\ninspect\n'
            'walk -1 0 1\ninspect\nexit-go tg_exit_L3_3.scr\ninspect\n'
            'go L3_1.P333_Shantagist1\nopen\nchoose 1\ninspect\n'
            'exit-go tg_exit_L3_1.scr\ninspect\n'
            'exit-go tg_exit_L3_2.scr\ninspect\nwalk -1 0 1\ninspect\nquit\n')
FAULT_COMMANDS = ('inspect\nexit-go tg_exit_L3_1.scr\nwalk -1 0 1\n'
                  'exit-go tg_exit_L3_3.scr\ngo L3_1.P333_Shantagist1\n'
                  'open\nchoose 1\nexit-go tg_exit_L3_1.scr\ninspect\n'
                  'exit-go tg_exit_L3_1.scr\ninspect\n'
                  'exit-go tg_exit_L3_2.scr\ninspect\n'
                  'walk -1 0 1\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith(('session> {', 'reply> {')):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


def run(commands, env=None):
    child_env = dict(os.environ)
    child_env.pop('ZLATO2RE_TEST_L33_RETURN_FAULT', None)
    if env:
        child_env.update(env)
    return subprocess.run(ARGV, cwd=ROOT, text=True, input=commands,
                          env=child_env, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=180)


class C474TerminalTest(unittest.TestCase):
    def test_complete_circuit_and_return_fault(self):
        os.makedirs(OUT_DIR, exist_ok=True)
        before = hashlib.sha256(open(SAVED, 'rb').read()).hexdigest()
        expected = {'podstrekatel_povtor': 4.0,
                    'shantazhist_povtor': 3.0, 'result': 0.0}
        clean = run(COMMANDS)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertIn('trigger_4', clean.stdout)
        self.assertIn('trigger_38', clean.stdout)
        clean_rows = rows(clean.stdout)
        self.assertEqual(len(clean_rows), 8)
        (start, l31, stepped, l33, closed, back_l31, back_l32,
         final_step) = clean_rows
        self.assertEqual(start['identity']['level'], 'l3_2')
        self.assertEqual([start['walker']['x'], start['walker']['y']],
                         [1254, 826])
        self.assertEqual([l31['walker']['x'], l31['walker']['y']],
                         [2334, 580])
        self.assertEqual(l31['identity']['entry_point']['name'],
                         'L3_1_e_L3_2')
        self.assertEqual([stepped['walker']['x'], stepped['walker']['y']],
                         [2322, 580])
        self.assertEqual([l33['walker']['x'], l33['walker']['y']],
                         [1890, 346])
        self.assertIn('Page 4648 (L3_1.P333_Shantagist1)', clean.stdout)
        self.assertIn('choose 1=4649', clean.stdout)
        self.assertEqual(closed['identity']['level'], 'l3_3')
        self.assertEqual(closed['last_reply'], 4649)
        self.assertIsNone(closed['page'])
        self.assertEqual(closed['committed_overrides'], expected)
        self.assertEqual(clean.stdout.count('"effect": "set-tribes-relation"'), 1)
        self.assertEqual(back_l31['identity']['level'], 'l3_1')
        self.assertEqual(back_l31['identity']['entry_point']['name'],
                         'L3_1_e_L3_3')
        self.assertEqual([back_l31['walker']['x'], back_l31['walker']['y']],
                         [2958, 1615])
        self.assertEqual(back_l31['committed_overrides'], expected)
        self.assertEqual(back_l32['identity']['level'], 'l3_2')
        self.assertEqual(back_l32['identity']['entry_point']['name'],
                         'L3_2_e_L3_1')
        self.assertEqual([back_l32['walker']['x'], back_l32['walker']['y']],
                         [294, 1390])
        self.assertEqual(back_l32['committed_overrides'], expected)
        self.assertEqual([final_step['walker']['x'], final_step['walker']['y']],
                         [282, 1390])
        self.assertEqual(final_step['committed_overrides'], expected)

        fault = run(FAULT_COMMANDS,
                    {'ZLATO2RE_TEST_L33_RETURN_FAULT': 'once'})
        self.assertEqual(fault.returncode, 0, fault.stderr)
        fault_rows = rows(fault.stdout)
        self.assertEqual(len(fault_rows), 5)
        fault_start, retained, fault_l31, fault_l32, fault_step = fault_rows
        self.assertEqual([retained['walker']['x'], retained['walker']['y']],
                         [1902, 214])
        self.assertEqual(retained['identity']['level'], 'l3_3')
        self.assertEqual(retained['committed_overrides'], expected)
        self.assertIn('L3_3 return arrival mask read refused after 101 steps '
                      'at 1902,214', fault.stdout)
        self.assertIn('steps=0 mask=hit', fault.stdout)
        self.assertEqual([fault_l31['walker']['x'], fault_l31['walker']['y']],
                         [2958, 1615])
        self.assertEqual(fault_l31['committed_overrides'], expected)
        self.assertEqual([fault_l32['walker']['x'], fault_l32['walker']['y']],
                         [294, 1390])
        self.assertEqual([fault_step['walker']['x'], fault_step['walker']['y']],
                         [282, 1390])
        self.assertEqual(fault_step['committed_overrides'], expected)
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
                             'tests/test_c474_terminal.py')},
        }
        with open(os.path.join(OUT_DIR, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
