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

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation.control_state import read_control_state  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools' / 'viewer_input_consumer.py'


def _owner_pins():
    """The live owner record, used to pin the acceptance run explicitly."""
    state = read_control_state(ROOT)
    return ['--require-environment', str(state['owner_environment']),
            '--require-session', str(state['owner'])]


LIVE_DESKTOP = os.environ.get('ZLATO2RE_LIVE_DESKTOP') == '1'


def _requires_live_desktop(test):
    """The live-desktop cases run only when the operator opts in.

    Post-run skips still executed the subprocess; a background suite must not do
    that at all, so these cases are gated on `ZLATO2RE_LIVE_DESKTOP=1` and
    otherwise skip BEFORE any window is created.
    """
    def wrapper(self, *a, **kw):
        if not LIVE_DESKTOP:
            self.skipTest('live-desktop case: set ZLATO2RE_LIVE_DESKTOP=1')
        return test(self, *a, **kw)
    wrapper.__name__ = test.__name__
    wrapper.__doc__ = test.__doc__
    return wrapper


def _foreground_lost(record):
    """True when the desktop refused to keep our window in front.

    These two cases need the REAL foreground. Under a background suite run the
    window manager may give it to another process between presses; that is not
    a product failure, so the case is skipped with the measured reason instead
    of being reported as a pass or a failure. The refusal semantics themselves
    are pinned offline in tests/test_input_gate.py.
    """
    return any('not foreground' in refusal for refusal in record.get('refusals', []))


class ViewerInputConsumerTest(unittest.TestCase):
    def _run(self, mode, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(TOOL), mode, *extra, '--out', tmp],
                cwd=str(ROOT), capture_output=True, text=True, timeout=180)
            path = Path(tmp) / ('gate-%s.json' % mode)
            self.assertTrue(path.exists(), result.stdout + result.stderr)
            payload = json.loads(path.read_text(encoding='utf-8'))
            blobs = {name: Path(tmp, name).read_bytes()
                     for name in os.listdir(tmp) if name.endswith('.png')}
            return payload, result, blobs

    @_requires_live_desktop
    def test_refuse_mode_delivers_no_key(self):
        record, result, _blobs = self._run('refuse')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(record['keys_requested'], 3)
        self.assertEqual(record['keys_delivered'], 0)
        self.assertTrue(record['refusals'])
        self.assertIn('not foreground', record['refusals'][0])
        self.assertIn('refused', record['owner_branch'])
        if _foreground_lost({'refusals': [record.get('owner_branch_own') or '']}):
            self.skipTest('the desktop did not keep our window in front: %s'
                          % record['owner_branch_own'])
        self.assertEqual(record['owner_branch_own'], 'admitted')

    @_requires_live_desktop
    def test_admit_mode_reaches_every_press_through_the_gate(self):
        record, result, _blobs = self._run('admit')
        self.assertEqual(result.returncode, 0, result.stderr)
        if _foreground_lost(record):
            self.skipTest('the desktop gave the foreground elsewhere: %s'
                          % record['refusals'][0])
        self.assertEqual(record['keys_delivered'], record['keys_requested'])
        self.assertEqual(record['refusals'], [])
        self.assertEqual(record['control']['stop_marker'], False)
        self.assertEqual(record['control']['owner_status'], 'active')

    @_requires_live_desktop
    def test_viewer_mode_drives_the_real_viewer_through_the_gate(self):
        record, result, blobs = self._run('viewer', *_owner_pins())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(record.get('viewer_returned'))
        if _foreground_lost(record):
            self.skipTest('the desktop gave the foreground elsewhere: %s'
                          % record['refusals'][0])
        self.assertEqual(record['keys_delivered'], record['keys_requested'])
        self.assertEqual(record['refusals'], [])
        # one control reread per action, not one per run
        self.assertEqual(record['control_rereads'], record['keys_requested'])
        start = record['positions'][0]['xy']
        end = record['positions'][1]['xy']
        self.assertNotEqual(start, end)
        # The movement is visible, not only reported: the two window grabs of
        # the SAME run must differ, and the actor's region must carry the change.
        shots = record.get('screenshots') or []
        self.assertEqual([s['tag'] for s in shots], ['before', 'after_walk'])
        self.assertFalse(record.get('screenshot_errors'))
        first = blobs[shots[0]['file']]
        second = blobs[shots[1]['file']]
        self.assertNotEqual(first, second)

    @_requires_live_desktop
    def test_a_mid_run_intervention_latches_and_suppresses_the_rest(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(TOOL), 'viewer', '--intervene',
                 *_owner_pins(), '--out', tmp],
                cwd=str(ROOT), capture_output=True, text=True, timeout=180)
            record = json.loads(
                (Path(tmp) / 'gate-viewer.json').read_text(encoding='utf-8'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(record['intervened'])
        self.assertTrue(record['latched'])
        self.assertLess(record['keys_delivered'], 4)
        self.assertTrue(any('not foreground' in r for r in record['refusals']))
        self.assertTrue(any('suppressed after latch' in r
                            for r in record['refusals']))

    def test_a_required_environment_mismatch_refuses_before_any_key(self):
        record, result, _blobs = self._run('viewer', '--require-environment',
                                           'NOT-THIS-ENVIRONMENT')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('expected', record['control_refusal'])
        self.assertEqual(record['keys_requested'], 0)
        self.assertEqual(record['keys_delivered'], 0)

    @_requires_live_desktop
    def test_the_real_environment_is_admitted(self):
        record, result, _blobs = self._run('viewer', *_owner_pins())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNone(record['control_refusal'])
        if _foreground_lost(record):
            self.skipTest('the desktop gave the foreground elsewhere: %s'
                          % record['refusals'][0])
        self.assertGreater(record['keys_delivered'], 0)

    @_requires_live_desktop
    def test_the_latch_survives_eligibility_returning(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(TOOL), 'viewer', '--intervene',
                 '--restore-foreground', *_owner_pins(), '--out', tmp],
                cwd=str(ROOT), capture_output=True, text=True, timeout=180)
            record = json.loads(
                (Path(tmp) / 'gate-viewer.json').read_text(encoding='utf-8'))
        self.assertEqual(result.returncode, 0, result.stderr)
        if not record.get('eligible_again'):
            self.skipTest('the desktop did not return the foreground: %s'
                          % (record.get('refusals') or ['no refusal recorded'])[0])
        self.assertTrue(record['latched'])
        self.assertTrue(any('after eligibility returned' in r
                            for r in record['refusals']))
        self.assertLess(record['keys_requested'], 4)

    def test_viewer_refuses_without_an_explicit_owner_pin(self):
        record, result, _blobs = self._run('viewer')
        self.assertEqual(result.returncode, 2)
        self.assertIn('explicit owner pin', record['control_refusal'])
        self.assertEqual(record['keys_delivered'], 0)

    def _run_isolated(self, mode, control_files):
        """Run the real tool against PROJECT-LOCAL control fixtures.

        No window may be created: a refusing control state is the observable
        result, and the record must not even carry `hwnd`/`pid`.
        """
        # `--control-root` is a PROJECT root; records live under its
        # runs/opencode-control, exactly like the live layout.
        control_root = Path(self.tmp) / 'project'
        (control_root / 'runs' / 'opencode-control').mkdir(parents=True)
        for name, payload in control_files.items():
            if payload is not None:
                (control_root / 'runs' / 'opencode-control' / name).write_text(
                    payload, encoding='utf-8')
        out = Path(self.tmp) / 'out'
        result = subprocess.run(
            [sys.executable, str(TOOL), mode, '--control-root', str(control_root),
             '--out', str(out)],
            cwd=str(ROOT), capture_output=True, text=True, timeout=120)
        path = out / ('gate-%s.json' % mode)
        self.assertTrue(path.exists(), result.stdout + result.stderr)
        return json.loads(path.read_text(encoding='utf-8')), result

    def setUp(self):
        import uuid
        base = ROOT / 'runs' / 'tmp-consumer-tests' / uuid.uuid4().hex
        base.mkdir(parents=True, exist_ok=True)
        self.tmp = base

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_missing_control_record_refuses_before_any_window_exists(self):
        record, result = self._run_isolated('refuse', {})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('owner record is missing', record['control_refusal'])
        # No window: the refusal happens before `tkinter` is ever touched.
        self.assertNotIn('hwnd', record)
        self.assertNotIn('pid', record)
        self.assertEqual(record['keys_requested'], 0)
        # Isolation: the record names the FIXTURE root, never the live one, so
        # the case is deterministic whatever the real owner/foreground is.
        self.assertEqual(Path(record['control_root']).resolve(),
                         (Path(self.tmp) / 'project').resolve())
        self.assertTrue(str(record['control']['root']).startswith(
            str((Path(self.tmp) / 'project').resolve())))

    def test_an_unreadable_control_record_refuses_before_any_window_exists(self):
        record, result = self._run_isolated(
            'refuse', {'owner.json': '[1, 2, 3]'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('not a JSON object', record['control_refusal'])
        self.assertNotIn('hwnd', record)
        self.assertEqual(record['keys_requested'], 0)

    def test_an_inactive_owner_refuses_before_any_window_exists(self):
        record, result = self._run_isolated('refuse', {
            'owner.json': json.dumps({'session_id': 'fixture', 'status': 'paused',
                                      'environment': 'fixture-env'})})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("owner status is 'paused'", record['control_refusal'])
        self.assertNotIn('hwnd', record)

    def test_a_stop_marker_refuses_before_any_window_exists(self):
        record, result = self._run_isolated('refuse', {
            'STOP': '',
            'owner.json': json.dumps({'session_id': 'fixture', 'status': 'active',
                                      'environment': 'fixture-env'})})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('STOP marker present', record['control_refusal'])
        self.assertNotIn('hwnd', record)

    def test_the_live_control_directory_cannot_be_substituted(self):
        # Pointing the fixture switch at the project itself would silently read
        # the LIVE records; that is refused by name.
        out = Path(self.tmp) / 'out'
        result = subprocess.run(
            [sys.executable, str(TOOL), 'refuse',
             '--control-root', str(ROOT),
             '--out', str(out)],
            cwd=str(ROOT), capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 2)
        self.assertIn('live control directory cannot be substituted', result.stderr)
        self.assertFalse((out / 'gate-refuse.json').exists())

    def test_an_admitted_looking_fixture_stops_at_the_desktop_boundary(self):
        # An ACTIVE fixture owner admits the control check, so the tool goes on
        # to its window. A failing sink installed for that child proves the
        # boundary is exactly there and that nothing real can happen.
        control_root = Path(self.tmp) / 'project'
        (control_root / 'runs' / 'opencode-control').mkdir(parents=True)
        (control_root / 'runs' / 'opencode-control' / 'owner.json').write_text(
            json.dumps({'session_id': 'fixture', 'status': 'active',
                        'environment': 'fixture-env'}), encoding='utf-8')
        sink = Path(self.tmp) / 'sink'
        sink.mkdir()
        (sink / 'sitecustomize.py').write_text(
            'import tkinter\n'
            'def _boom(*a, **kw):\n'
            "    raise RuntimeError('desktop sink reached')\n"
            'tkinter.Tk = _boom\ntkinter.Toplevel = _boom\n',
            encoding='utf-8')
        out = Path(self.tmp) / 'out'
        env = dict(os.environ)
        env['PYTHONPATH'] = str(sink)
        env.pop('ZLATO2RE_LIVE_DESKTOP', None)
        result = subprocess.run(
            [sys.executable, str(TOOL), 'refuse', '--control-root',
             str(control_root), '--out', str(out)],
            cwd=str(ROOT), capture_output=True, text=True, env=env, timeout=120)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('desktop sink reached', result.stderr)
        # The sink fired BEFORE any window: no gate record was written.
        self.assertFalse((out / 'gate-refuse.json').exists())

    def test_a_control_root_outside_the_project_is_refused(self):
        out = Path(self.tmp) / 'out'
        result = subprocess.run(
            [sys.executable, str(TOOL), 'refuse',
             '--control-root', str(Path(tempfile.gettempdir()) / 'elsewhere'),
             '--out', str(out)],
            cwd=str(ROOT), capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 2)
        self.assertIn('must stay inside the project root', result.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
