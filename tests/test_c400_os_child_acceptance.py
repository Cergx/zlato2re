"""C400: distinct background-safe OS child proves ordinary p344 re-entry."""
import hashlib
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GATE = os.environ.get('ZLATO2RE_TK_UI') == '1'
PRODUCT = ('replay/input_play.py', 'replay/walk_admission.py',
           'replay/dialogue_entry.py', 'replay/placed_dialogue.py')
TESTS = ('tests/test_c395_destination_context.py',
         'tests/test_c398_fault_provenance.py',
         'tests/test_c399_control_boundaries.py')
ARGS = [sys.executable, '-m', 'unittest',
        'tests.test_c395_destination_context',
        'tests.test_c398_fault_provenance',
        'tests.test_c399_control_boundaries']


def hashes(levels):
    out = {}
    for path in PRODUCT + TESTS:
        with open(os.path.join(ROOT, path), 'rb') as stream:
            out[path] = hashlib.sha256(stream.read()).hexdigest()
    with open(levels, 'rb') as stream:
        out['levels.pak'] = hashlib.sha256(stream.read()).hexdigest()
    return out


class TestC400OSChild(unittest.TestCase):
    @unittest.skipUnless(GATE, 'requires ZLATO2RE_TK_UI=1')
    def test_c400_child_consumes_committed_reentry(self):
        from automation.host_paths import resolve_host_path
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = os.path.join(data, 'levels.pak')
        before = hashes(levels)
        env = dict(os.environ, ZLATO2RE_TK_UI='1')
        proc = subprocess.Popen(ARGS, cwd=ROOT, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True)
        stdout, stderr = proc.communicate(timeout=300)
        after = hashes(levels)
        self.assertEqual(proc.returncode, 0, stdout + stderr)
        self.assertEqual(after, before)
        self.assertIn('OK', stdout + stderr)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2420-c400')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'pid': proc.pid, 'argv': ARGS,
                       'actions': ['exact_t38', 'real_run_control',
                                   'p344_page', 'reply2803',
                                   'commit_podstrekatel_3',
                                   'ordinary_reentry_close_3_to_4',
                                   'stale_scene_refusal',
                                   'missing_input_refusal',
                                   'page_preserved_on_missing_input',
                                   'valid_retries'],
                       'stdout': stdout, 'stderr': stderr,
                       'hashes_before': before, 'hashes_after': after,
                       'claim': 'PORT_ONLY mocked-mainloop OS child; '
                                'no native launch, focus or pointer input'},
                      stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
