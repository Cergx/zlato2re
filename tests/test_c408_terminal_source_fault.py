"""C408: ordinary RL_5 terminal source refusal and same-command retry."""
import hashlib
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGV = [sys.executable, '-m', 'replay.placed_terminal']


class TestC408TerminalSourceFault(unittest.TestCase):
    def test_missing_source_refuses_then_same_command_retries(self):
        env = dict(os.environ, ZLATO2RE_TEST_SOURCE_FAULT='missing')
        refused = subprocess.run(
            ARGV, cwd=ROOT, env=env, text=True, input='quit\n',
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn('injected missing configured source', refused.stderr)
        self.assertNotIn('Page ', refused.stdout)
        clean = dict(os.environ)
        clean.pop('ZLATO2RE_TEST_SOURCE_FAULT', None)
        retry = subprocess.run(
            ARGV, cwd=ROOT, env=clean,
            text=True, input='inspect\nquit\n',
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=60)
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertIn('Page ', retry.stdout)
        self.assertNotIn('Refused:', retry.stdout)

        ambiguous = subprocess.run(
            ARGV, cwd=ROOT,
            env=dict(os.environ, ZLATO2RE_TEST_SOURCE_FAULT='ambiguous'),
            text=True, input='quit\n', stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=60)
        self.assertNotEqual(ambiguous.returncode, 0)
        self.assertIn('injected ambiguous configured source', ambiguous.stderr)
        self.assertNotIn('Page ', ambiguous.stdout)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2447-c408')
        os.makedirs(out_dir, exist_ok=True)
        hashes = {}
        for name in ('replay/dialogue_entry.py', 'replay/placed_session.py',
                     'replay/placed_terminal.py',
                     __file__.replace(ROOT + os.sep, '')):
            with open(os.path.join(ROOT, name), 'rb') as stream:
                hashes[name] = hashlib.sha256(stream.read()).hexdigest()
        pid = re.search(r'pid=(\d+)', retry.stdout)
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'argv': ARGV,
                       'retry_pid': int(pid.group(1)) if pid else None,
                       'actions': ['missing_source_refusal',
                                   'same_command_retry',
                                   'ambiguous_source_refusal'],
                       'refusals': {'missing': refused.stderr.strip(),
                                    'ambiguous': ambiguous.stderr.strip()},
                       'retry_stdout': retry.stdout,
                       'retry_stderr': retry.stderr,
                       'hashes': hashes,
                       'claim': 'PORT_ONLY no-area terminal subprocess'},
                      stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
