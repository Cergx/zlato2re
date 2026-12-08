"""Client-space pointer input without corner resets or accelerated deltas."""
from __future__ import annotations

import ctypes as C
import ctypes.wintypes as W
import time

from automation.input_gate import require_foreground
from automation.lifecycle import _user32
from automation.render_capture import _INPUT, _MOUSEINPUT


def _inside(point, box):
    x, y = point
    left, top, right, bottom = box
    return left <= x < right and top <= y < bottom


def _absolute(value, start, size):
    if not start <= value < start + size or size > 65536:
        raise ValueError(f"virtual desktop cannot address pixel {value}: {start}, {size}")
    offset = value - start
    return max(((2 * offset + 1) * 65536) // (2 * size),
               (offset * 65536 + size - 1) // size)


def wait_checked(check, seconds):
    deadline = time.monotonic() + seconds
    while True:
        check()
        left = deadline - time.monotonic()
        if left <= 0:
            return
        time.sleep(min(left, 0.02))


def hold_input(send, wait, record, seconds):
    """Release an accepted down even when the guarded wait refuses."""
    record['down_events'] = send(False)
    record['down_at'] = time.monotonic()
    if record['down_events'] != 1:
        raise RuntimeError(f"input down refused: {record['down_events']}")
    try:
        wait(seconds)
    finally:
        record['up_events'] = send(True)
        record['up_at'] = time.monotonic()
        if record['up_events'] != 1:
            raise RuntimeError(f"input release refused: {record['up_events']}")


class NativePointer:
    def __init__(self, hwnd, owner_pid=None, check=None):
        self.hwnd = hwnd
        self.user32 = _user32()
        self.check_session = check
        self.owner_pid = owner_pid
        self.user32.GetCursorPos.argtypes = [C.POINTER(W.POINT)]
        self.user32.GetCursorPos.restype = W.BOOL
        self.user32.SendInput.argtypes = [W.UINT, C.POINTER(_INPUT), C.c_int]
        self.user32.SendInput.restype = W.UINT
        self.user32.GetAsyncKeyState.argtypes = [C.c_int]
        self.user32.GetAsyncKeyState.restype = C.c_short
        self.user32.WindowFromPoint.argtypes = [W.POINT]
        self.user32.WindowFromPoint.restype = W.HWND

    def check(self):
        if self.check_session is not None:
            self.check_session()
        require_foreground(self.hwnd, self.owner_pid, user32=self.user32)

    def geometry(self):
        origin, rect = W.POINT(), W.RECT()
        if not (self.user32.GetClientRect(self.hwnd, C.byref(rect)) and
                self.user32.ClientToScreen(self.hwnd, C.byref(origin))):
            raise C.WinError(C.get_last_error())
        return origin.x, origin.y, rect.right, rect.bottom

    def cursor(self):
        pt = W.POINT()
        if not self.user32.GetCursorPos(C.byref(pt)):
            raise C.WinError(C.get_last_error())
        return pt.x, pt.y

    def _send(self, flags, x=0, y=0):
        event = _INPUT()
        event.type = 0
        event.mi = _MOUSEINPUT(x, y, 0, flags, 0, 0)
        return int(self.user32.SendInput(1, C.byref(event), C.sizeof(event)))

    def _move(self, point):
        x0, y0, w, h = (self.user32.GetSystemMetrics(index) for index in (76, 77, 78, 79))
        x, y = point
        # MOVE | MOVE_NOCOALESCE | VIRTUALDESK | ABSOLUTE, not pointer-speed dependent.
        if self._send(0xE001, _absolute(x, x0, w), _absolute(y, y0, h)) != 1:
            raise RuntimeError(f"cursor move refused: {point}")

    def place(self, target, *, steps=1, margin=0):
        self.check()
        ox, oy, width, height = geo = self.geometry()
        safe = margin, margin, width - margin, height - margin
        if steps < 1 or margin < 0 or not _inside(target, safe):
            raise ValueError(f"pointer target {target} falls outside {safe} or steps invalid")
        screen, actual = (ox + target[0], oy + target[1]), self.cursor()
        trail = [actual]
        if steps > 1 and not _inside((actual[0] - ox, actual[1] - oy), safe):
            raise RuntimeError(f"cannot start a sweep outside the safe interior: {actual}")
        for left in range(steps, 0, -1):
            if actual == screen:
                break
            next_point = tuple(p + round((q - p) / left) for p, q in zip(actual, screen))
            if next_point == actual:
                continue
            self.check()
            if self.geometry() != geo or self.cursor() != actual:
                raise RuntimeError("cursor or window moved before pointer event")
            if self.user32.WindowFromPoint(W.POINT(*next_point)) != self.hwnd:
                raise RuntimeError(f"pointer waypoint is not on the owned window: {next_point}")
            self._move(next_point)
            wait_checked(self.check, 0.06 if steps > 1 else 0.02)
            actual = self.cursor()
            trail.append(actual)
            if actual != next_point:
                raise RuntimeError(f"cursor landed at {actual}, expected {next_point}")
        return {'client_point': list(target), 'screen_point': list(screen),
                'screen_trail': trail, 'client_trail': [(x - ox, y - oy) for x, y in trail],
                'move_events': len(trail) - 1}

    def at(self, target):
        self.check()
        ox, oy, width, height = self.geometry()
        screen = ox + target[0], oy + target[1]
        if (not _inside(target, (0, 0, width, height)) or self.cursor() != screen or
                self.user32.WindowFromPoint(W.POINT(*screen)) != self.hwnd):
            raise RuntimeError(f"cursor is not still on the owned target {target}: {self.cursor()}")
        return screen

    def click_settled(self, target, *, hold=0.35, record=None):
        screen = self.at(target)
        if self.user32.GetAsyncKeyState(1) & 0x8000:
            raise RuntimeError("left mouse button was already held")
        if record is None:
            record = {}
        record.update(key='CLICK', client_point=list(target), screen_point=list(screen),
                      hold_s=hold, count=1)
        record.setdefault('move_events', 0)
        hold_input(lambda up: self._send(4 if up else 2),
                   lambda seconds: wait_checked(lambda: self.at(target), seconds), record, hold)
        if self.user32.GetAsyncKeyState(1) & 0x8000:
            raise RuntimeError("left mouse button release not observed")
        return record

    def click(self, target, *, hold=0.35, steps=1, margin=0):
        move = self.place(target, steps=steps, margin=margin)
        wait_checked(lambda: self.at(target), 0.25)
        return self.click_settled(target, hold=hold) | move

    def hover(self, target, *, seconds=8.0, steps=1, margin=0):
        move = self.place(target, steps=steps, margin=margin)
        wait_checked(lambda: self.at(target), seconds)
        return {'key': 'HOVER', 'duration_s': seconds} | move

    def drag(self, start, end, *, steps=8, margin=0):
        move = self.place(start, steps=1, margin=margin)
        self.check()
        if self.user32.GetAsyncKeyState(1) & 0x8000:
            raise RuntimeError("left mouse button was already held")
        if self._send(2) != 1:
            raise RuntimeError(f"drag press refused: {start}")
        try:
            ox, oy, width, height = self.geometry()
            if not _inside(end, (margin, margin, width - margin, height - margin)):
                raise ValueError(f"drag end {end} falls outside the safe area")
            screen_end = (ox + end[0], oy + end[1])
            for left in range(steps, 0, -1):
                actual = self.cursor()
                if actual == screen_end:
                    break
                nxt = tuple(p + round((q - p) / left) for p, q in zip(actual, screen_end))
                if nxt == actual:
                    continue
                self.check()
                self._move(nxt)
                wait_checked(self.check, 0.05)
        finally:
            if self._send(4) != 1:
                raise RuntimeError("drag release refused")
        if self.user32.GetAsyncKeyState(1) & 0x8000:
            raise RuntimeError("left mouse button release not observed")
        return {'key': 'DRAG', 'client_start': list(start), 'client_end': list(end)} | move
