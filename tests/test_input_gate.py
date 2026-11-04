"""The fail-closed input boundary: refusal is the default, input the exception."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from automation import input_gate  # noqa: E402


class _Stub:
    def __init__(self, foreground, owner_pid=None, thread=0, title='',
                 last_input=None):
        self._foreground = foreground
        self._owner = owner_pid
        self._thread = thread
        self._title = title
        self._last_input = last_input

    def GetForegroundWindow(self):
        return self._foreground

    def GetWindowThreadProcessId(self, hwnd, ref):
        if self._owner is None:
            return 0
        ref._obj.value = self._owner
        return self._thread or 1

    def GetWindowTextW(self, hwnd, buffer, size):
        buffer.value = self._title
        return len(self._title)

    def GetLastInputInfo(self, ref):
        ref._obj.dwTime = self._last_input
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

    def test_a_thread_mismatch_refuses(self):
        with self.assertRaises(input_gate.ForegroundRefused) as caught:
            input_gate.require_foreground(1234, 77, what='key p',
                                          user32=_Stub(1234, 77, thread=5),
                                          owner_tid=6)
        self.assertIn('window thread is 5, expected 6', str(caught.exception))

    def test_a_title_prefix_mismatch_refuses(self):
        with self.assertRaises(input_gate.ForegroundRefused) as caught:
            input_gate.require_foreground(
                1234, 77, what='key p',
                user32=_Stub(1234, 77, title='Something Else'),
                title_prefix='zlato2re port viewer')
        self.assertIn('does not start with', str(caught.exception))

    def test_the_expected_title_is_admitted(self):
        self.assertTrue(input_gate.require_foreground(
            1234, 77, user32=_Stub(1234, 77, title='zlato2re port viewer — l93_4'),
            title_prefix='zlato2re port viewer'))

    def test_a_changed_last_input_refuses(self):
        with self.assertRaises(input_gate.ForegroundRefused) as caught:
            input_gate.require_no_new_input(100, user32=_Stub(0, last_input=140))
        self.assertIn('desktop input changed', str(caught.exception))

    def test_an_unchanged_last_input_is_admitted(self):
        self.assertTrue(input_gate.require_no_new_input(
            100, user32=_Stub(0, last_input=100)))

    def test_owner_check_is_optional(self):
        self.assertTrue(input_gate.require_foreground(
            1234, None, user32=_Stub(1234, None)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
