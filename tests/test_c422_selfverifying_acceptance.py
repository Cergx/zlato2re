"""C422: self-verifying fresh consumer artifacts with C422 output paths."""
import hashlib
import json
import os
import subprocess
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture
OUT = os.environ.get('ZLATO2RE_C423_OUT') or os.path.join(
    ROOT, 'runs', 'iteration2479-c422')
CASES = ('tests.test_c395_destination_context',
         'tests.test_c415_tk_schema28_w',
         'tests.test_c413_ordinary_walk_p333')


def digest(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


class TestC422SelfVerifyingAcceptance(unittest.TestCase):
    def test_fresh_artifacts_match_current_sources(self):
        os.makedirs(OUT, exist_ok=True)
        started = time.time()
        results = []
        for case in CASES:
            label = case.rsplit('.', 1)[-1]
            out_dir = os.path.join(OUT, label)
            if os.path.isdir(out_dir):
                for name in os.listdir(out_dir):
                    path = os.path.join(out_dir, name)
                    if os.path.isfile(path):
                        os.remove(path)
            os.makedirs(out_dir, exist_ok=True)
            env = dict(os.environ, ZLATO2RE_TK_UI='1',
                       ZLATO2RE_C422_OUT=out_dir)
            child = subprocess.run(
                [sys.executable, '-m', 'unittest', case], cwd=ROOT, env=env,
                text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=600)
            self.assertEqual(child.returncode, 0, child.stderr)
            c470_fixture.skip_if_child_skipped(
                self, child.stdout + child.stderr)
            self.assertIn('OK', child.stdout + child.stderr)
            manifest_path = os.path.join(out_dir, 'manifest.json')
            self.assertTrue(os.path.isfile(manifest_path))
            self.assertGreaterEqual(os.path.getmtime(manifest_path), started - 2)
            with open(manifest_path, encoding='utf-8') as stream:
                manifest = json.load(stream)
            hashes = manifest.get('hashes') or manifest.get('source_hashes') or {}
            self.assertTrue(hashes, case)
            for relative, expected in hashes.items():
                normalized = relative.replace('\\', '/')
                actual_path = os.path.join(ROOT, normalized)
                self.assertTrue(os.path.isfile(actual_path), relative)
                self.assertEqual(expected, digest(actual_path), relative)
            record = {'case': case, 'out_dir': out_dir,
                      'manifest_sha256': digest(manifest_path),
                      'nested_hashes_verified': len(hashes),
                      'stdout': child.stdout, 'stderr': child.stderr}
            if label.endswith('ordinary_walk_p333'):
                log_path = os.path.join(out_dir, 'cli-choose.jsonl')
                self.assertTrue(os.path.isfile(log_path))
                with open(log_path, encoding='utf-8') as stream:
                    calls = [json.loads(line) for line in stream if line.strip()]
                self.assertEqual([call['key'] for call in calls],
                                 [10721, 10725, 4649])
                record['cli_choose_calls'] = calls
            results.append(record)
        with open(os.path.join(OUT, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'started_epoch': started, 'results': results,
                       'claim': 'PORT_ONLY self-verifying C422 consumers'},
                      stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
