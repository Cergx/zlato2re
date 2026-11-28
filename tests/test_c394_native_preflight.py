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
        self.assertFalse(state['stop_marker'])
        self.assertTrue(require_control_ready(state, environment='OMP'))

        monitor = OperatorActivityMonitor(idle_seconds=120.0)
        monitor.start()
        try:
            idle = monitor.require_away()
        finally:
            monitor.stop()
        self.assertGreater(idle, 120.0)

        fixture = os.path.join(ROOT, 'runtime', 'disposable', 'work', 'game',
                               'Saves', 'slot3.sav')
        with open(fixture, 'rb') as stream:
            slot_sha = hashlib.sha256(stream.read()).hexdigest()
        self.assertEqual(slot_sha, SLOT3_SHA)

        # Foreground is deliberately NOT consulted before launch. The next
        # predicate is an independently verified, project-local Procmon capture
        # proof; without it the owned launch and all later input are withheld.
        prepared = []
        runs = os.path.join(ROOT, 'runs')
        for name in os.listdir(runs):
            manifest = os.path.join(runs, name, 'manifest.json')
            if not os.path.isfile(manifest):
                continue
            try:
                with open(manifest, encoding='utf-8') as stream:
                    data = json.load(stream)
            except (ValueError, OSError):
                continue
            if data.get('status') == 'capture_verified':
                prepared.append(name)
        self.assertEqual(prepared, [])
        after = game_processes()
        self.assertEqual(after, before)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2404-c394')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'preflight.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'idle_seconds': idle, 'control': state,
                       'slot3_sha256': slot_sha,
                       'gate_order': ['control', 'idle', 'slot3',
                                      'owned_launch', 'owned_target',
                                      'capture_proof', 'input'],
                       'refusal': 'no capture_verified Procmon manifest; '
                                  'owned launch, foreground and input withheld',
                       'game_processes_before': before,
                       'game_processes_after': after}, stream,
                      ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
