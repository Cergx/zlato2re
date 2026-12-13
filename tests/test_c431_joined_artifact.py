"""C431: joined provenance for the ordinary paid ownership consumer."""
import hashlib
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get(
    'ZLATO2RE_C431_OUT', os.path.join(ROOT, 'runs', 'iteration2503-c431'))
CASE = 'tests.test_tk_journey_panel.TestTkJourneyPanel.test_zzzz_commander_payment'
SOURCE_PATHS = ('replay/input_play.py', 'replay/placed_terminal.py',
                'tests/test_tk_journey_panel.py',
                'tests/test_c431_joined_artifact.py')


def digest(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


GATE = os.environ.get('ZLATO2RE_TK_UI') == '1'


@unittest.skipUnless(GATE, 'C431 joined artifact requires ZLATO2RE_TK_UI=1 '
                           '(attended Tk harness; child runs real Tk)')
class TestC431JoinedArtifact(unittest.TestCase):
    def test_ordinary_paid_ownership_joined_artifact(self):
        os.makedirs(OUT, exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1')
        argv = [sys.executable, '-m', 'unittest', CASE]
        child = subprocess.Popen(
            argv, cwd=ROOT, env=env, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = child.communicate(timeout=600)
        self.assertEqual(child.returncode, 0, stderr)
        self.assertIn('OK', stdout + stderr)
        hashes = {}
        for relative in SOURCE_PATHS:
            source_path = os.path.join(ROOT, relative)
            self.assertTrue(os.path.isfile(source_path), relative)
            hashes[relative] = digest(source_path)
        required_keys = ('parent_pid', 'pid', 'argv', 'returncode',
                         'stdout', 'stderr', 'source_hashes_required',
                         'hashes')
        manifest = {
            'parent_pid': os.getpid(),
            'pid': child.pid,
            'argv': argv,
            'returncode': child.returncode,
            'stdout': stdout,
            'stderr': stderr,
            'source_hashes_required': list(SOURCE_PATHS),
            'required_keys': list(required_keys),
            'hashes': hashes,
            'claim': ('PORT_ONLY; ordinary paid Commander-to-P543 ownership '
                      'window, packaged reader atomicity and child lifetime'),
        }
        manifest_path = os.path.join(OUT, 'manifest.json')
        with open(manifest_path, 'w', encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)
        with open(manifest_path, encoding='utf-8') as stream:
            written = json.load(stream)
        for key in required_keys:
            self.assertIn(key, written, key)
        self.assertEqual(set(written['source_hashes_required']),
                         set(SOURCE_PATHS))
        self.assertEqual(
            written['hashes'],
            {relative: digest(os.path.join(ROOT, relative))
             for relative in SOURCE_PATHS})


if __name__ == '__main__':
    unittest.main()
