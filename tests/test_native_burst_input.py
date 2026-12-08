"""Regression for the one-hover dialogue-scroll burst grammar."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from tools._native_menu_input import _burst_plan, _parse_step  # noqa: E402


class TestNativeBurstInput(unittest.TestCase):
    def test_burst_parses_explicit_target_and_count(self):
        self.assertEqual(_parse_step('BURST@570:315*15'),
                         ('BURST', 15, (570, 315)))

    def test_burst_plan_is_three_per_second_for_fifteen(self):
        plan = _burst_plan(15)
        self.assertEqual(plan['count'], 15)
        self.assertEqual(plan['rate_hz'], 3.0)
        self.assertAlmostEqual(plan['interval_s'], 1 / 3, places=6)
        self.assertAlmostEqual(plan['duration_s'], 14 / 3, places=6)

    def test_burst_refuses_non_fifteen(self):
        with self.assertRaises(ValueError):
            _burst_plan(7)
        with self.assertRaises(ValueError):
            _burst_plan(16)

    def test_burst_refuses_rate_above_three(self):
        with self.assertRaises(ValueError):
            _burst_plan(15, rate=4.0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
