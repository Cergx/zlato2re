"""C471: terminal schema32 resume, live-mask reverse exit, step and controls."""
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
OUT_DIR = os.path.join(ROOT, 'runs', 'iteration2618-c471')
ARGV = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
        '--resume-checkpoint', SAVED]
COMMANDS = ('inspect\nexit-go tg_exit_L3_1.scr\ninspect\n'
            'walk -1 0 1\ninspect\nquit\n')
FAULT_COMMANDS = ('inspect\nexit-go tg_exit_L3_1.scr\ninspect\n'
                  'exit-go tg_exit_L3_1.scr\ninspect\n'
                  'walk -1 0 1\ninspect\nquit\n')


def inspect_rows(stdout):
    rows = []
    for line in stdout.splitlines():
        if line.startswith('session> {'):
            rows.append(json.loads(line[len('session> '):]))
    return rows


def run(args, commands, env=None, timeout=180):
    child_env = dict(os.environ)
    child_env.pop('ZLATO2RE_TEST_P344_ARRIVAL_FAULT', None)
    if env:
        child_env.update(env)
    return subprocess.run(args, cwd=ROOT, text=True, input=commands,
                          env=child_env, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=timeout)


class C471TerminalTest(unittest.TestCase):
    def test_terminal_resume_exit_step_and_controls(self):
        os.makedirs(OUT_DIR, exist_ok=True)
        before = hashlib.sha256(open(SAVED, 'rb').read()).hexdigest()
        clean = run(ARGV, COMMANDS)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        clean_rows = inspect_rows(clean.stdout)
        self.assertEqual(len(clean_rows), 3)
        first, arrived, stepped = clean_rows
        self.assertEqual(first['identity']['level'], 'l3_2')
        self.assertEqual(first['identity']['entry_point']['name'],
                         'L3_2_e_L3_1')
        self.assertEqual(first['identity']['target'], [110, 85])
        self.assertEqual([first['walker']['x'], first['walker']['y']],
                         [1254, 823])
        expected = {'podstrekatel_povtor': 4.0,
                    'shantazhist_povtor': 3.0, 'result': 0.0}
        self.assertEqual(first['committed_overrides'], expected)
        self.assertIsNone(first['page'])
        self.assertIsNone(first['current_owner'])
        self.assertEqual(first['script_owners'], {})
        self.assertEqual(first['quest_requests'], [])
        self.assertIn('mask=hit', clean.stdout)
        self.assertIn('Exit handoff: L3_1 entry=L3_1_e_L3_2 x=194 y=64 '
                      'direction=3', clean.stdout)
        self.assertEqual(arrived['identity']['level'], 'l3_1')
        self.assertEqual(arrived['identity']['entry_point']['name'],
                         'L3_1_e_L3_2')
        self.assertEqual([arrived['walker']['x'], arrived['walker']['y']],
                         [2334, 580])
        self.assertEqual(arrived['committed_overrides'], expected)
        self.assertIsNone(arrived['page'])
        self.assertEqual([stepped['walker']['x'], stepped['walker']['y']],
                         [2322, 580])
        self.assertEqual(stepped['committed_overrides'], expected)

        fault = run(ARGV, FAULT_COMMANDS,
                    {'ZLATO2RE_TEST_P344_ARRIVAL_FAULT': 'once'})
        self.assertEqual(fault.returncode, 0, fault.stderr)
        fault_rows = inspect_rows(fault.stdout)
        self.assertEqual(len(fault_rows), 4)
        start, reached, fault_arrived, fault_step = fault_rows
        self.assertEqual([reached['walker']['x'], reached['walker']['y']],
                         [54, 1390])
        self.assertEqual(reached['identity']['level'], 'l3_2')
        self.assertEqual(reached['committed_overrides'], expected)
        self.assertIn('P344 reverse arrival mask read refused after 101 steps',  # native 8-dir
                      fault.stdout)
        self.assertIn('steps=0 mask=hit', fault.stdout)
        self.assertEqual([fault_arrived['walker']['x'],
                          fault_arrived['walker']['y']], [2334, 580])
        self.assertEqual(fault_arrived['committed_overrides'], expected)
        self.assertEqual([fault_step['walker']['x'], fault_step['walker']['y']],
                         [2322, 580])

        bad = os.path.join(OUT_DIR, 'wrong-member.journey')
        payload = json.load(open(SAVED, encoding='utf-8'))
        payload['dialogue_sha256'] = '0' * 64
        with open(bad, 'w', encoding='utf-8') as stream:
            json.dump(payload, stream)
        held_commands = ('inspect\nwalk -1 0 1\nload %s\ninspect\n'
                         'load %s\ninspect\nquit\n' % (bad, SAVED))
        held = run(ARGV, held_commands)
        self.assertEqual(held.returncode, 0, held.stderr)
        held_rows = inspect_rows(held.stdout)
        self.assertEqual(len(held_rows), 3)
        saved_row, bad_row, restored_row = held_rows
        self.assertIn('schema32 pinned P344 member digest does not match',
                      held.stdout)
        self.assertEqual([bad_row['walker']['x'], bad_row['walker']['y']],
                         [1242, 823])
        self.assertEqual(bad_row['committed_overrides'], expected)
        self.assertEqual([restored_row['walker']['x'],
                          restored_row['walker']['y']], [1254, 823])
        self.assertEqual(restored_row['committed_overrides'], expected)

        unwalk = run([sys.executable, '-m', 'replay.placed_terminal',
                      '--resume-checkpoint', SAVED], 'quit\n')
        self.assertEqual(unwalk.returncode, 2)
        self.assertIn('requires --walk', unwalk.stderr)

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
            'held_stdout': held.stdout, 'unwalk_stderr': unwalk.stderr,
            'inspect': {'clean': clean_rows, 'fault': fault_rows,
                        'held': held_rows},
            'saved_sha256': before, 'after_sha256': after,
            'files': {path: hashlib.sha256(open(
                os.path.join(ROOT, path), 'rb').read()).hexdigest()
                for path in ('replay/placed_terminal.py',
                             'replay/placed_checkpoint.py',
                             'replay/placed_session.py',
                             'tests/test_c471_terminal.py')},
        }
        with open(os.path.join(OUT_DIR, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
