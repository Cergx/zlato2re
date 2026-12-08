import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

"""C460: refuse every unqualified effect through the live driver gate."""
import ctypes
import os
import unittest

from tests import c459_physical_reader as drv


class _User32:
    foreground = 100
    pid = os.getpid()
    thread = 7
    tick = 1000

    def GetForegroundWindow(self):
        return self.foreground

    def GetWindowThreadProcessId(self, hwnd, out):
        out._obj.value = self.pid
        return self.thread

    def GetLastInputInfo(self, out):
        out._obj.dwTime = self.tick
        return 1


def _control(**over):
    state = {'stop_marker': False, 'owner_file_present': True,
             'owner_status': 'active', 'owner_environment': 'OMP',
             'owner': 's', 'owner_error': None}
    state.update(over)
    return state


class C460EffectGateTest(unittest.TestCase):
    def setUp(self):
        self.user32 = drv.user32
        drv.user32 = _User32()
        drv.STATE.update({'session': 's', 'baseline': 1000,
                          'latched': False,
                          'effects': {'delivered': 0, 'refused': 0}})
        drv.read_control_state = lambda root: _control()

    def tearDown(self):
        drv.user32 = self.user32

    def _refused(self, **control):
        drv.read_control_state = lambda root: _control(**control)
        with self.assertRaises(Exception):
            drv.gate(100, 'probe')
        self.assertTrue(drv.STATE['latched'])
        before = drv.STATE['effects']['delivered']
        with self.assertRaises(RuntimeError):
            drv.mark_input()
        self.assertEqual(drv.STATE['effects']['delivered'], before)
        drv.STATE['latched'] = False

    def test_admitted_then_every_refusal_latches_without_delivery(self):
        drv.gate(100, 'admitted')
        drv.mark_input()
        self.assertEqual(drv.STATE['effects']['delivered'], 1)

        drv.STATE['session'] = 'wrong'
        self._refused()
        drv.STATE['session'] = 's'

        drv.user32.foreground = 200
        self._refused()
        drv.user32.foreground = 100

        drv.user32.pid = os.getpid() + 1
        self._refused(owner='s')
        drv.user32.pid = os.getpid()

        self._refused(stop_marker=True)
        drv.STATE['baseline'] = 1001
        self._refused()
        drv.STATE['baseline'] = 1000

        drv.gate(100, 'restored')
        drv.mark_input()
        self.assertEqual(drv.STATE['effects']['delivered'], 2)


if __name__ == '__main__':
    unittest.main()
