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


def last_input_tick(user32=None):
    """The desktop's last-input timestamp, for attended-session intervention checks."""
    user32 = user32 or _default_user32()

    class _LASTINPUTINFO(C.Structure):
        _fields_ = [("cbSize", W.UINT), ("dwTime", W.DWORD)]

    info = _LASTINPUTINFO()
    info.cbSize = C.sizeof(_LASTINPUTINFO)
    getter = user32.GetLastInputInfo
    # A real WinDLL function accepts argtypes; a stub may not, and the call
    # itself is what matters.
    try:
        getter.argtypes = [C.POINTER(_LASTINPUTINFO)]
        getter.restype = W.BOOL
    except (AttributeError, TypeError):
        pass
    if not getter(C.byref(info)):
        raise C.WinError(C.get_last_error())
    return int(info.dwTime)


def require_no_new_input(baseline_tick, what="input", user32=None):
    """Refuse when the operator (or anything else) typed since `baseline_tick`.

    A bounded experiment must not fight the person at the keyboard: a changed
    last-input timestamp means the desktop was used, so the run stops instead of
    injecting keys into whatever now has focus.
    """
    current = last_input_tick(user32=user32)
    if current != int(baseline_tick):
        raise ForegroundRefused(
            "refusing %s: desktop input changed since the run started "
            "(baseline %s, now %s)" % (what, baseline_tick, current))
    return True


def require_foreground(hwnd, owner_pid=None, what="input", user32=None,
                       owner_tid=None, title_prefix=None):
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
    if owner_pid is not None or owner_tid is not None:
        # `GetWindowThreadProcessId` writes the PID into the out-param and
        # RETURNS the creating thread id; zero means the call failed.
        owner = W.DWORD()
        thread = user32.GetWindowThreadProcessId(W.HWND(int(hwnd)),
                                                 C.byref(owner))
        if not thread:
            raise ForegroundRefused(
                "refusing %s: the window has no owner process" % what)
        if owner_pid is not None and int(owner.value) != int(owner_pid):
            raise ForegroundRefused(
                "refusing %s: HWND owner is PID %s, expected %s"
                % (what, owner.value, owner_pid))
        if owner_tid is not None and int(thread) != int(owner_tid):
            raise ForegroundRefused(
                "refusing %s: window thread is %s, expected %s"
                % (what, int(thread), owner_tid))
    if title_prefix is not None:
        buffer = C.create_unicode_buffer(256)
        user32.GetWindowTextW(W.HWND(int(hwnd)), buffer, 256)
        if not buffer.value.startswith(title_prefix):
            raise ForegroundRefused(
                "refusing %s: window title %r does not start with %r"
                % (what, buffer.value[:60], title_prefix))
    return True
