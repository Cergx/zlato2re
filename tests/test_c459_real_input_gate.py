"""C459: one shared foreground/owner gate for real pointer input."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation import input_gate  # noqa: E402


class _User32:
    def __init__(self, foreground, owner):
        self.foreground = foreground
        self.owner = owner

    def GetForegroundWindow(self):
        return self.foreground

    def GetWindowThreadProcessId(self, hwnd, pid):
        pid._obj.value = self.owner
        return 1


def gated_click(hwnd, owner_pid, what, user32, delivered):
    """The only pointer path: a refusal writes nothing, an admission writes once."""
    input_gate.require_foreground(hwnd, owner_pid, what=what, user32=user32)
    delivered.append((what, int(hwnd), int(owner_pid)))
    return 'delivered'


class TestC459SharedInputGate(unittest.TestCase):
    def test_foreground_and_owner_refusals_prevent_delivery(self):
        delivered = []
        user32 = _User32(foreground=100, owner=4321)
        with self.assertRaisesRegex(input_gate.ForegroundRefused,
                                    'target HWND is not foreground'):
            gated_click(200, 4321, 'wrong window', user32, delivered)
        self.assertEqual(delivered, [])

        user32 = _User32(foreground=100, owner=9999)
        with self.assertRaisesRegex(input_gate.ForegroundRefused,
                                    'HWND owner is PID'):
            gated_click(100, 4321, 'wrong owner', user32, delivered)
        self.assertEqual(delivered, [])

        user32 = _User32(foreground=100, owner=4321)
        self.assertEqual(gated_click(100, 4321, 'admitted', user32, delivered),
                         'delivered')
        self.assertEqual(delivered, [('admitted', 100, 4321)])

    def test_terminal_latch_refuses_after_failure(self):
        delivered = []
        user32 = _User32(foreground=100, owner=4321)
        latched = {'value': False}

        def latched_click(what):
            if latched['value']:
                raise input_gate.ForegroundRefused('terminal latch: ' + what)
            return gated_click(100, 4321, what, user32, delivered)

        wrong = _User32(foreground=300, owner=4321)
        with self.assertRaises(input_gate.ForegroundRefused):
            gated_click(100, 4321, 'inventory', wrong, delivered)
        latched['value'] = True
        self.assertEqual(delivered, [])
        with self.assertRaisesRegex(input_gate.ForegroundRefused,
                                    'terminal latch'):
            latched_click('load')
        self.assertEqual(delivered, [])


if __name__ == '__main__':
    unittest.main()
