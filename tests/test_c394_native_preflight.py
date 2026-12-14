"""C394: corrected native preflight ordering; no launch without capture proof."""
import hashlib
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.control_state import read_control_state, require_control_ready  # noqa: E402
from automation.goldenctl import process_rows  # noqa: E402
from automation.operator_activity import OperatorActivityMonitor  # noqa: E402


SLOT3_SHA = 'b5aaab2dbc98b54a7a54ad913433cd9c7cfbc80f86f1c35948087504632827c4'


def game_processes():
    return [row for row in process_rows()
            if 'goldenland' in str(row.get('executable_path', '')).casefold()]


class TestC394Preflight(unittest.TestCase):
    def test_c394_ordered_preflight_and_zero_effect_refusal(self):
        before = game_processes()

        state = read_control_state(ROOT)
        try:
            ready = require_control_ready(state, environment='OMP')
        except Exception as exc:
            self.skipTest('operator control gate refused: %s' % exc)
        self.assertTrue(ready)
        self.assertFalse(state['stop_marker'])

        monitor = OperatorActivityMonitor(idle_seconds=120.0)
        monitor.start()
        try:
            try:
                idle = monitor.require_away()
            except RuntimeError as exc:
                self.skipTest(str(exc))
        finally:
            monitor.stop()
        self.assertGreater(idle, 120.0)

        fixture = os.path.join(ROOT, 'runtime', 'disposable', 'work', 'game',
                               'Saves', 'slot3.sav')
        with open(fixture, 'rb') as stream:
            slot_sha = hashlib.sha256(stream.read()).hexdigest()
        self.assertEqual(slot_sha, SLOT3_SHA)

        # Foreground is deliberately NOT consulted before launch. Prepare a
        # fresh run and require THAT run's own capture proof. prepare() only
        # writes helpers; the trusted-tool UAC confirmation is user-only.
        from automation import monitored_run
        run_id = monitored_run.prepare()
        run_dir = os.path.join(ROOT, 'runs', run_id)
        with open(os.path.join(run_dir, 'manifest.json'),
                  encoding='utf-8') as stream:
            fresh = json.load(stream)
        self.assertEqual(fresh['run_id'], run_id)
        self.assertEqual(fresh['status'], 'awaiting_procmon_uac')
        self.assertEqual(fresh['procmon']['expected_pml'],
                         os.path.join(run_dir, 'procmon', 'capture.pml'))
        self.assertEqual(fresh['cleanup'], 'not_started')
        self.assertTrue(os.path.isfile(os.path.join(
            run_dir, 'procmon', 'start-procmon-elevated.cmd')))
        after = game_processes()
        self.assertEqual(after, before)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2404-c394')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'preflight.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'idle_seconds': idle, 'control': state,
                       'slot3_sha256': slot_sha, 'run_id': run_id,
                       'fresh_manifest_status': fresh['status'],
                       'expected_pml': fresh['procmon']['expected_pml'],
                       'gate_order': ['control', 'idle', 'slot3',
                                      'fresh_prepare', 'capture_uac',
                                      'owned_launch', 'owned_target', 'input'],
                       'refusal': 'fresh run awaits trusted-tool UAC '
                                  'confirmation; no capture proof, so owned '
                                  'launch, foreground and input withheld',
                       'game_processes_before': before,
                       'game_processes_after': after}, stream,
                      ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
