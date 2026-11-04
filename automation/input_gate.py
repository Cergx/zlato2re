"""The project's fail-closed boundary for real Windows input.

The rule is one sentence: **no input is delivered unless the target window is the
foreground window AND its owner process is the expected one.** Both checks raise
before anything is written, so a refusal is proven by the absence of input rather
than by a later inspection.

This module was extracted from `automation.render_capture`, where the same two
checks were written inline for clicks and for the screenshot hotkey, so the
retained viewer-input consumer can reuse ONE boundary instead of growing a third
copy that drifts (the C150 reviews repeatedly found run-local policy drift).
"""
from __future__ import annotations

import ctypes as C
import ctypes.wintypes as W


class ForegroundRefused(RuntimeError):
    """The target is not the foreground window, or its owner process differs."""


def _default_user32():
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = W.HWND
    user32.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
    user32.GetWindowThreadProcessId.restype = W.DWORD
    return user32


def require_foreground(hwnd, owner_pid=None, what="input", user32=None):
    """Raise `ForegroundRefused` unless `hwnd` is foreground and owned as expected.

    `owner_pid` is optional: when it is supplied the window's owning process must
    match as well, which is the check that keeps a same-titled window from a
    different process from receiving input. `user32` is injectable so the refusal
    logic itself is testable without a live desktop.
    """
    user32 = user32 or _default_user32()
    foreground = user32.GetForegroundWindow()
    if not foreground or int(foreground) != int(hwnd):
        got = int(foreground) if foreground else None
        raise ForegroundRefused(
            "refusing %s: target HWND is not foreground (expected %s, got %s)"
            % (what, hwnd, got))
    if owner_pid is not None:
        owner = W.DWORD()
        if (not user32.GetWindowThreadProcessId(
                W.HWND(int(hwnd)), C.byref(owner))
                or int(owner.value) != int(owner_pid)):
            raise ForegroundRefused(
                "refusing %s: HWND owner is PID %s, expected %s"
                % (what, getattr(owner, 'value', None), owner_pid))
    return True
