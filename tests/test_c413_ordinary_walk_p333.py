"""C413: ordinary --walk L3_1 -> L3_3 terminal reaches P333 (PORT_ONLY)."""
import hashlib
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGV = [sys.executable, '-m', 'replay.placed_terminal',
        '--level', 'l3_1', '--area-key', 'L3_1', '--walk']
WRONG_ARGV = [sys.executable, '-m', 'replay.placed_terminal',
              '--level', 'l3_1', '--walk']
COMMANDS = ('travel l3_3 tg_exit_L3_1.scr\n'
            'travel l3_3 tg_exit_L3_3.scr\n'
            'go L3_1.P333_Shantagist1\n'
            'open\nchoose 2\nchoose 1\ninspect\n'
            'open\nchoose 1\nquit\n')
WRONG_CONTEXT = 'walk mode supports only exact admitted edges'
WRONG_SOURCE = 'exact L3_1 -> L3_3 admission requires the L3_1 configured source'


class TestC413OrdinaryWalkP333(unittest.TestCase):
    def test_exact_edge_wrong_context_refusal_retry_and_close(self):
        out_dir = os.environ.get('ZLATO2RE_C422_OUT') or os.path.join(
            ROOT, 'runs', 'iteration2477-c422')
        os.makedirs(out_dir, exist_ok=True)
        choose_log = os.path.join(out_dir, 'cli-choose.jsonl')
        if os.path.exists(choose_log):
            os.remove(choose_log)
        child_env = dict(os.environ, ZLATO2RE_CHOOSE_LOG=choose_log)
        os.makedirs(out_dir, exist_ok=True)
        wrong_source = subprocess.run(
            WRONG_ARGV, cwd=ROOT, text=True,
            input='travel l3_3 tg_exit_L3_3.scr\nquit\n',
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        self.assertEqual(wrong_source.returncode, 0, wrong_source.stderr)
        self.assertIn(WRONG_SOURCE, wrong_source.stdout)
        self.assertNotIn('Travelled to l3_3', wrong_source.stdout)
        child = subprocess.run(
            ARGV, cwd=ROOT, text=True, input=COMMANDS,
            env=child_env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=120)
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertIn(WRONG_CONTEXT, child.stdout)
        self.assertIn('Travelled to l3_3 entry=L3_3_e_L3_1 x=157 y=38 '
                      'direction=5 script=tg_exit_L3_3.scr', child.stdout)
        self.assertIn('Arrived: speaker=L3_1.P333_Shantagist1', child.stdout)
        self.assertIn('Page 1283 (L3_1.P333_Shantagist1)', child.stdout)
        self.assertIn('Page 544 (L3_1.P333_Shantagist1)', child.stdout)
        self.assertIn('Choice 2 -> reply 10721.', child.stdout)
        self.assertIn('Choice 1 -> reply 10725.', child.stdout)
        self.assertGreaterEqual(child.stdout.count('Page 4648'), 1)
        self.assertIn('Choice 1 -> reply 4649.', child.stdout)
        self.assertGreaterEqual(child.stdout.count('set-tribes-relation'), 2)
        self.assertIn('b5aaab2dbc98b54a7a54ad913433cd9c7cfbc80f86f1c35948087504632827c4',
                      child.stdout)
        pid = re.search(r'pid=(\d+)', child.stdout)
        self.assertIsNotNone(pid)
        with open(choose_log, encoding='utf-8') as stream:
            calls = [json.loads(line) for line in stream if line.strip()]
        self.assertEqual([call['key'] for call in calls],
                         [10721, 10725, 4649])
        self.assertIn('set-tribes-relation', calls[-1]['result_repr'])
        self.assertEqual(
            calls[-1]['result_sha256'], hashlib.sha256(
                calls[-1]['result_repr'].encode('utf-8')).hexdigest())
        hashes = {}
        for path in ('replay/placed_terminal.py', 'replay/travel.py',
                     'replay/walk_admission.py',
                     'replay/placed_session.py',
                     __file__.replace(ROOT + os.sep, '')):
            with open(os.path.join(ROOT, path), 'rb') as stream:
                hashes[path] = hashlib.sha256(stream.read()).hexdigest()
        manifest = {
            'argv': ARGV, 'wrong_source_argv': WRONG_ARGV,
            'pid': int(pid.group(1)), 'wrong_source_pid': re.search(
                r'pid=(\d+)', wrong_source.stdout).group(1),
            'returncode': child.returncode,
            'wrong_source_returncode': wrong_source.returncode,
            'commands': COMMANDS,
            'wrong_context_refusal': WRONG_CONTEXT,
            'wrong_source_refusal': WRONG_SOURCE,
            'observed': {
                'entry': 'L3_3_e_L3_1 (157,38,5)',
                'walk_steps': 91, 'pages': [1283, 544, 4648],
                'replies': [10721, 10725, 4649],
                'effect': 'set-tribes-relation',
                'source_identity': 'b5aaab2d...'},
            'stdout': child.stdout, 'stderr': child.stderr,
            'wrong_source_stdout': wrong_source.stdout,
            'wrong_source_stderr': wrong_source.stderr,
            'hashes': hashes,
            'choose_calls': calls,
            'claim': 'PORT_ONLY exact ordinary --walk L3_1->L3_3 P333 lifecycle',
        }
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
