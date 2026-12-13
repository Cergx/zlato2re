"""Bounded interactive-window lifetime checks for the native input runner."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools._native_menu_input import _wait_for_window_close


class FakeClock:
    def __init__(self):
        self.value = 0.0

    def monotonic(self):
        return self.value

    def sleep(self, seconds):
        self.value += seconds


class InteractiveSessionTest(unittest.TestCase):
    def test_wait_stops_when_owned_window_closes(self):
        clock = FakeClock()
        states = iter((True, True, False))
        result = _wait_for_window_close(lambda: next(states), 5, poll_s=1,
                                        monotonic=clock.monotonic, sleep=clock.sleep)
        self.assertEqual(result, {"window_closed": True, "timed_out": False,
                                  "elapsed_s": 2.0})

    def test_wait_times_out_at_its_bound(self):
        clock = FakeClock()
        result = _wait_for_window_close(lambda: True, 2.5, poll_s=1,
                                        monotonic=clock.monotonic, sleep=clock.sleep)
        self.assertEqual(result, {"window_closed": False, "timed_out": True,
                                  "elapsed_s": 2.5})
        self.assertEqual(clock.value, 2.5)


if __name__ == "__main__":
    unittest.main()
