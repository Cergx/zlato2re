"""C418: both placed-reply consumers remain green on the shared transaction."""
import hashlib
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture
OUT = os.path.join(ROOT, 'runs', 'iteration2467-c418')
CASES = ('tests.test_c395_destination_context',
         'tests.test_c415_tk_schema28_w')


class TestC418DualConsumer(unittest.TestCase):
    def test_ordinary_and_journey_reply_consumers(self):
        os.makedirs(OUT, exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1')
        results = []
        for case in CASES:
            child = subprocess.run(
                [sys.executable, '-m', 'unittest', case], cwd=ROOT, env=env,
                text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=300)
            self.assertEqual(child.returncode, 0, child.stderr)
            c470_fixture.skip_if_child_skipped(
                self, child.stdout + child.stderr)
            self.assertIn('OK', child.stdout + child.stderr)
            results.append({'case': case, 'argv': ['-m', 'unittest', case],
                            'returncode': child.returncode,
                            'stdout': child.stdout, 'stderr': child.stderr})
        hashes = {}
        for relative in ('replay/input_play.py', 'replay/placed_session.py',
                         'replay/placed_terminal.py', 'tests/test_c395_destination_context.py',
                         'tests/test_c415_tk_schema28_w.py', __file__):
            path = relative if os.path.isabs(relative) else os.path.join(
                ROOT, relative)
            with open(path, 'rb') as stream:
                hashes[relative] = hashlib.sha256(stream.read()).hexdigest()
        with open(os.path.join(OUT, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'results': results, 'hashes': hashes,
                       'claim': 'PORT_ONLY dual placed-reply consumer acceptance'},
                      stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
