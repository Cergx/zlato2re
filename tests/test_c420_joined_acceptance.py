"""C420: fresh joined acceptance with copied nested consumer artifacts."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture
OUT = os.path.join(ROOT, 'runs', 'iteration2473-c420')
CASES = {
    'tests.test_c395_destination_context':
        os.path.join('runs', 'iteration2441-c405', 'manifest.json'),
    'tests.test_c415_tk_schema28_w':
        os.path.join('runs', 'iteration2465-c417', 'manifest.json'),
    'tests.test_c413_ordinary_walk_p333':
        os.path.join('runs', 'iteration2453-c413', 'manifest.json'),
}


def digest(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


class TestC420JoinedAcceptance(unittest.TestCase):
    def test_joined_acceptance_with_fresh_copies(self):
        os.makedirs(OUT, exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1')
        results = []
        for case, artifact in CASES.items():
            child = subprocess.run(
                [sys.executable, '-m', 'unittest', case], cwd=ROOT, env=env,
                text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=600)
            self.assertEqual(child.returncode, 0, child.stderr)
            c470_fixture.skip_if_child_skipped(
                self, child.stdout + child.stderr)
            self.assertIn('OK', child.stdout + child.stderr)
            source = os.path.join(ROOT, artifact)
            label = case.rsplit('.', 1)[-1]
            destination = os.path.join(OUT, label + '-manifest.json')
            shutil.copyfile(source, destination)
            results.append({'case': case, 'argv': ['-m', 'unittest', case],
                            'returncode': child.returncode,
                            'stdout': child.stdout, 'stderr': child.stderr,
                            'nested_artifact': artifact,
                            'copied_sha256': digest(destination)})
        hashes = {}
        for relative in ('replay/input_play.py', 'replay/placed_session.py',
                         'replay/placed_terminal.py', __file__):
            hashes[relative] = digest(os.path.join(ROOT, relative))
        with open(os.path.join(OUT, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'results': results, 'source_hashes': hashes,
                       'claim': 'PORT_ONLY joined exact-call/refusal/retry acceptance'},
                      stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
