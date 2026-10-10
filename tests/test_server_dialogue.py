"""Regression: server-dialogue inspector reads recorded staged windows only."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'replay'))
sys.path.insert(0, str(ROOT))

from server_dialogue import (
    COUNTER_BASE,
    DIALOG_OBJECT_GLOBAL,
    D_ANSWER_SITE,
    ENQUEUE_CALLEE,
    QUEUE_HEAD_OFFSET,
    active_slots_steady,
    evaluate_gate,
    load_staged_windows,
)


class TestServerDialogue(unittest.TestCase):
    def test_proven_addresses(self):
        self.assertEqual(D_ANSWER_SITE, 0x1403FC9C)
        self.assertEqual(ENQUEUE_CALLEE, 0x14043CF8)
        self.assertEqual(DIALOG_OBJECT_GLOBAL, 0x14088DE8)
        self.assertEqual(QUEUE_HEAD_OFFSET, 0x2CC)
        self.assertEqual(COUNTER_BASE, 0x14089744)

    def test_recorded_windows_steady_and_gated(self):
        windows = load_staged_windows(
            ROOT / 'runs/iteration642-arraywin/runtime-observation.json')
        self.assertEqual(len(windows), 3)
        self.assertTrue(active_slots_steady(windows))
        self.assertTrue(all(w.dialog_object is not None for w in windows))
        active = evaluate_gate(windows[0], 0)
        self.assertEqual(active.counter_value, '0x3')
        self.assertFalse(active.would_enqueue)

    def test_zero_slot_would_enqueue(self):
        windows = load_staged_windows(
            ROOT / 'runs/iteration642-arraywin/runtime-observation.json')
        idle = evaluate_gate(windows[0], 3)
        self.assertEqual(idle.counter_value, '0x0')
        self.assertTrue(idle.would_enqueue)

    def test_farewell_run_identical(self):
        before = load_staged_windows(
            ROOT / 'runs/iteration642-arraywin/runtime-observation.json')
        after = load_staged_windows(
            ROOT / 'runs/iteration643-farewellwin/runtime-observation.json')
        # Even slots are per-entry states (stable); odd slots are heap
        # pointers and differ per launch. Pin only the states.
        self.assertEqual(before[0].counter_window[::2], after[0].counter_window[::2])

if __name__ == '__main__':
    unittest.main()
