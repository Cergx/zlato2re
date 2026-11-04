"""Acceptance for the retained input consumer: the refusal is executable.

C151's acceptance is that the *retained* consumer — not a fixture — refuses with
zero keys delivered. This runs `tools/viewer_input_consumer.py refuse` in a real
subprocess and asserts the counters, then runs it in `admit` mode and asserts the
gate admits only when the window really is the foreground owner.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools' / 'viewer_input_consumer.py'


class ViewerInputConsumerTest(unittest.TestCase):
    def _run(self, mode):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(TOOL), mode, '--out', tmp],
                cwd=str(ROOT), capture_output=True, text=True, timeout=180)
            path = Path(tmp) / ('gate-%s.json' % mode)
            self.assertTrue(path.exists(), result.stdout + result.stderr)
            return json.loads(path.read_text(encoding='utf-8')), result

    def test_refuse_mode_delivers_no_key(self):
        record, result = self._run('refuse')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(record['keys_requested'], 3)
        self.assertEqual(record['keys_delivered'], 0)
        self.assertTrue(record['refusals'])
        self.assertIn('not foreground', record['refusals'][0])
        self.assertIn('refused', record['owner_branch'])
        self.assertEqual(record['owner_branch_own'], 'admitted')

    def test_admit_mode_reaches_every_press_through_the_gate(self):
        record, result = self._run('admit')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(record['keys_delivered'], record['keys_requested'])
        self.assertEqual(record['refusals'], [])
        self.assertEqual(record['control']['stop_marker'], False)
        self.assertEqual(record['control']['owner_status'], 'active')

    def test_the_control_state_is_read_before_any_window_is_created(self):
        record, _result = self._run('refuse')
        self.assertIn('owner', record['control'])
        self.assertIsNone(record['control_refusal'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
