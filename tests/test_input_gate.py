"""The fail-closed input boundary: refusal is the default, input the exception."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from automation import input_gate  # noqa: E402


class _Stub:
    def __init__(self, foreground, owner_pid=None):
        self._foreground = foreground
        self._owner = owner_pid

    def GetForegroundWindow(self):
        return self._foreground

    def GetWindowThreadProcessId(self, hwnd, ref):
        if self._owner is None:
            return 0
        ref._obj.value = self._owner
        return 1


class RequireForegroundTest(unittest.TestCase):
    def test_refuses_when_the_target_is_not_foreground(self):
        with self.assertRaises(input_gate.ForegroundRefused) as caught:
            input_gate.require_foreground(1234, 77, what='key p',
                                          user32=_Stub(4321, 77))
        self.assertIn('not foreground', str(caught.exception))
        self.assertIn('key p', str(caught.exception))

    def test_refuses_a_null_foreground_window(self):
        with self.assertRaises(input_gate.ForegroundRefused):
            input_gate.require_foreground(1234, 77, user32=_Stub(0, 77))

    def test_refuses_a_foreign_owner_even_in_the_foreground(self):
        with self.assertRaises(input_gate.ForegroundRefused) as caught:
            input_gate.require_foreground(1234, 77, what='click',
                                          user32=_Stub(1234, 99))
        self.assertIn('owner is PID 99', str(caught.exception))

    def test_refuses_an_unreadable_owner(self):
        with self.assertRaises(input_gate.ForegroundRefused):
            input_gate.require_foreground(1234, 77, user32=_Stub(1234, None))

    def test_admits_only_the_expected_window_and_owner(self):
        self.assertTrue(input_gate.require_foreground(
            1234, 77, what='key 2', user32=_Stub(1234, 77)))

    def test_owner_check_is_optional(self):
        self.assertTrue(input_gate.require_foreground(
            1234, None, user32=_Stub(1234, None)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
