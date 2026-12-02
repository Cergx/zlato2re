"""Exercise native pointer geometry, gesture and failure ordering without desktop I/O."""
import ctypes.wintypes as W
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from automation.native_pointer import NativePointer, _absolute, hold_input


class ModelPointer(NativePointer):
    def __init__(self, x=108, y=131):
        self.hwnd = 1
        self.position = (x, y)
        self.available = True
        self.off_by_one = False
        self.sent = []
        self.hover_window = self.hwnd
        self.down = False
        self.user32 = SimpleNamespace(WindowFromPoint=lambda _: self.hover_window,
                                      GetAsyncKeyState=lambda _: 0x8000 if self.down else 0)

    def check(self):
        if not self.available:
            raise RuntimeError('foreground or operator gate refused')

    def geometry(self):
        return 8, 31, 1024, 768

    def cursor(self):
        return self.position

    def _move(self, point):
        self.sent.append(point)
        x, y = point
        self.position = x + self.off_by_one, y

    def _send(self, flags, x=0, y=0):
        self.sent.append(flags)
        self.down = flags == 2
        return 1


class NativePointerTest(unittest.TestCase):
    def test_direct_and_settled_click_have_no_corner_or_second_move(self):
        pointer = ModelPointer()
        hover = pointer.hover((902, 648), seconds=0, margin=24)
        click = pointer.click_settled((902, 648), hold=0)
        self.assertEqual(pointer.sent, [(910, 679), 2, 4])
        self.assertEqual(hover['client_trail'], [(100, 100), (902, 648)])
        self.assertEqual(click['move_events'], 0)
        self.assertFalse(pointer.down)

    def test_reverse_sweep_is_monotone_and_stays_away_from_edges(self):
        pointer = ModelPointer(910, 679)
        action = pointer.place((858, 627), steps=6, margin=24)
        trail = action['client_trail']
        self.assertEqual((trail[0], trail[-1]), ((902, 648), (858, 627)))
        self.assertEqual(len(pointer.sent), 6)
        for (x0, y0), (x, y) in zip(trail, trail[1:]):
            self.assertTrue(858 <= x <= x0 and 627 <= y <= y0)

    def test_foreign_window_edge_start_and_out_of_bounds_deliver_nothing(self):
        pointer = ModelPointer()
        pointer.available = False
        with self.assertRaisesRegex(RuntimeError, 'gate refused'):
            pointer.click((902, 648))
        pointer.available = True
        pointer.hover_window = 2
        with self.assertRaisesRegex(RuntimeError, 'not on the owned'):
            pointer.place((902, 648))
        pointer.hover_window = 1
        with self.assertRaisesRegex(ValueError, 'outside'):
            pointer.place((10, 648), margin=24)
        pointer.position = (9, 39)
        with self.assertRaisesRegex(RuntimeError, 'safe interior'):
            pointer.place((902, 648), steps=6, margin=24)
        self.assertEqual(pointer.sent, [])

    def test_landing_mismatch_stops_before_down(self):
        pointer = ModelPointer()
        pointer.off_by_one = True
        with self.assertRaisesRegex(RuntimeError, 'landed at'):
            pointer.click((902, 648))
        self.assertEqual(pointer.sent, [(910, 679)])

    def test_release_runs_when_gate_changes_inside_hold(self):
        for expected in [([False, True], 1), ([False], 0)]:
            with self.subTest(down_result=expected[1]):
                sent, record = [], {}
                def send(up):
                    sent.append(up)
                    return int(up or expected[1])
                def refuse(_):
                    raise RuntimeError('operator active')
                with self.assertRaisesRegex(RuntimeError, 'operator active' if expected[1] else 'down refused'):
                    hold_input(send, refuse, record, 0.15)
                self.assertEqual(sent, expected[0])
                if expected[1]:
                    self.assertEqual(record['up_events'], 1)

    def test_absolute_pixels_on_offset_virtual_desktop(self):
        for start, width in ((-1920, 4480), (0, 1024), (-784, 2201)):
            self.assertEqual([_absolute(x, start, width) * width // 65536 + start
                              for x in range(start, start + width)], list(range(start, start + width)))


if __name__ == '__main__':
    unittest.main()