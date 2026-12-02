"""Feed keyboard/mouse hook records without installing real desktop hooks."""
import ctypes as C
import sys
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from automation.operator_activity import OperatorActivityMonitor


class OperatorActivityTests(unittest.TestCase):
    def records(self):
        monitor = OperatorActivityMonitor.__new__(OperatorActivityMonitor)
        monitor._user32 = SimpleNamespace(CallNextHookEx=lambda *_: 0)
        monitor.suppress = threading.Event()
        monitor.active = threading.Event()
        monitor._lock = threading.Lock()
        return monitor

    def test_injected_flag_is_not_the_virtual_key(self):
        monitor = self.records()
        injected_j = (C.c_uint32 * 4)(0x4A, 0x24, 0x10, 0)
        physical_space = (C.c_uint32 * 4)(0x20, 0x39, 0, 0)
        monitor._on_keyboard(0, 0x100, C.addressof(injected_j))
        self.assertFalse(monitor.active.is_set())
        monitor._on_keyboard(0, 0x100, C.addressof(physical_space))
        self.assertTrue(monitor.active.is_set())

    def test_physical_mouse_data_is_not_the_injected_flag(self):
        monitor = self.records()
        injected = (C.c_uint32 * 8)(100, 100, 0, 1, 0, 0, 0, 0)
        physical_x_button = (C.c_uint32 * 8)(100, 100, 1, 0, 0, 0, 0, 0)
        monitor._on_mouse(0, 0x200, C.addressof(injected))
        self.assertFalse(monitor.active.is_set())
        monitor._on_mouse(0, 0x20B, C.addressof(physical_x_button))
        self.assertTrue(monitor.active.is_set())

    def test_dead_hook_does_not_inherit_recent_idle(self):
        monitor = self.records()
        monitor._error = None
        monitor._thread = SimpleNamespace(is_alive=lambda: False)
        with self.assertRaisesRegex(RuntimeError, 'not running'):
            monitor.require_away()


if __name__ == '__main__':
    unittest.main()