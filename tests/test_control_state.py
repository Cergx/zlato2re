"""The control-state boundary refuses STOP, missing, unreadable and inactive owners."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from automation import control_state  # noqa: E402


class ControlStateTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        base = self.root / 'runs' / 'opencode-control'
        base.mkdir(parents=True)
        self.base = base

    def tearDown(self):
        self._tmp.cleanup()

    def write_owner(self, payload):
        (self.base / 'owner.json').write_text(json.dumps(payload), encoding='utf-8')

    def test_a_readable_active_owner_admits(self):
        self.write_owner({'session_id': 'abc', 'status': 'active',
                          'environment': 'OMP'})
        state = control_state.read_control_state(self.root)
        self.assertEqual(state['owner'], 'abc')
        self.assertTrue(control_state.require_control_ready(state))

    def test_a_stop_marker_refuses_even_for_an_active_owner(self):
        self.write_owner({'session_id': 'abc', 'status': 'active'})
        (self.base / 'STOP').write_text('', encoding='utf-8')
        state = control_state.read_control_state(self.root)
        with self.assertRaises(control_state.ControlRefused) as caught:
            control_state.require_control_ready(state)
        self.assertIn('STOP', str(caught.exception))

    def test_a_missing_owner_record_refuses(self):
        state = control_state.read_control_state(self.root)
        self.assertFalse(state['owner_file_present'])
        with self.assertRaises(control_state.ControlRefused) as caught:
            control_state.require_control_ready(state)
        self.assertIn('missing', str(caught.exception))

    def test_an_unreadable_owner_record_refuses(self):
        (self.base / 'owner.json').write_text('{not json', encoding='utf-8')
        state = control_state.read_control_state(self.root)
        self.assertIsNotNone(state['owner_error'])
        with self.assertRaises(control_state.ControlRefused) as caught:
            control_state.require_control_ready(state)
        self.assertIn('unreadable', str(caught.exception))

    def test_an_inactive_owner_refuses(self):
        self.write_owner({'session_id': 'abc', 'status': 'stopped'})
        with self.assertRaises(control_state.ControlRefused) as caught:
            control_state.require_control_ready(
                control_state.read_control_state(self.root))
        self.assertIn("'stopped'", str(caught.exception))

    def test_a_json_value_that_is_not_an_object_refuses_by_name(self):
        for payload in ('[1, 2, 3]', '"a string"', '7'):
            (self.base / 'owner.json').write_text(payload, encoding='utf-8')
            state = control_state.read_control_state(self.root)
            with self.assertRaises(control_state.ControlRefused) as caught:
                control_state.require_control_ready(state)
            self.assertIn('not a JSON object', str(caught.exception))

    def test_an_environment_mismatch_refuses(self):
        self.write_owner({'session_id': 'abc', 'status': 'active',
                          'environment': 'OMP'})
        state = control_state.read_control_state(self.root)
        self.assertTrue(control_state.require_control_ready(
            state, environment='OMP', session='abc'))
        with self.assertRaises(control_state.ControlRefused) as caught:
            control_state.require_control_ready(state, environment='OPENCODE')
        self.assertIn("'OPENCODE'", str(caught.exception))

    def test_a_session_mismatch_refuses(self):
        self.write_owner({'session_id': 'abc', 'status': 'active'})
        state = control_state.read_control_state(self.root)
        with self.assertRaises(control_state.ControlRefused) as caught:
            control_state.require_control_ready(state, session='other')
        self.assertIn("'other'", str(caught.exception))

    def test_the_real_control_directory_is_readable(self):
        """The live records must satisfy the same rule the tests pin."""
        state = control_state.read_control_state()
        self.assertIn('stop_marker', state)
        self.assertTrue(state['owner_file_present'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
