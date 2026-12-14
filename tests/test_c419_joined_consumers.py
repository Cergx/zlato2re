"""C419: ordinary viewer, Journey and CLI reply consumers share the contract."""
import hashlib
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture
OUT = os.path.join(ROOT, 'runs', 'iteration2470-c419')
CASES = ('tests.test_c395_destination_context',
         'tests.test_c415_tk_schema28_w',
         'tests.test_c413_ordinary_walk_p333')


class TestC419JoinedConsumers(unittest.TestCase):
    def test_ordinary_journey_and_cli_consumers(self):
        os.makedirs(OUT, exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1')
        results = []
        for case in CASES:
            child = subprocess.run(
                [sys.executable, '-m', 'unittest', case], cwd=ROOT, env=env,
                text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=600)
            self.assertEqual(child.returncode, 0, child.stderr)
            c470_fixture.skip_if_child_skipped(
                self, child.stdout + child.stderr)
            self.assertIn('OK', child.stdout + child.stderr)
            results.append({'case': case, 'argv': ['-m', 'unittest', case],
                            'returncode': child.returncode,
                            'stdout': child.stdout, 'stderr': child.stderr})
        hashes = {}
        for relative in ('replay/input_play.py', 'replay/placed_session.py',
                         'replay/placed_terminal.py',
                         'tests/test_c395_destination_context.py',
                         'tests/test_c415_tk_schema28_w.py',
                         'tests/test_c413_ordinary_walk_p333.py', __file__):
            with open(os.path.join(ROOT, relative), 'rb') as stream:
                hashes[relative] = hashlib.sha256(stream.read()).hexdigest()
        with open(os.path.join(OUT, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'results': results, 'hashes': hashes,
                       'claim': 'PORT_ONLY joined ordinary/Journey/CLI reply contract'},
                      stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
