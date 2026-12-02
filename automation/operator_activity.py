"""Fail-closed operator-away gate for bounded desktop experiments.

The gate observes PHYSICAL keyboard/mouse input through low-level hooks and
ignores input injected by the owned harness (LL*HF_INJECTED). It therefore
does not mistake its own mouse events for operator activity.

Requires an explicit idle interval before use. Once the operator produces any
physical input, ``active`` stays set until a fresh quiet interval is observed;
callers must abort input/capture immediately and close owned processes.
"""
from __future__ import annotations

import ctypes as C
import ctypes.wintypes as W
import threading
import time


WH_KEYBOARD_LL = 13
WH_MOUSE_LL = 14
WM_QUIT = 0x0012
LLKHF_INJECTED = 0x10
LLMHF_INJECTED = 0x01
_HOOKPROC = C.WINFUNCTYPE(C.c_ssize_t, C.c_int, W.WPARAM, W.LPARAM)


class _LASTINPUTINFO(C.Structure):
    _fields_ = [("cbSize", W.UINT), ("dwTime", W.DWORD)]


class _KEYHOOK(C.Structure):
    _fields_ = [("vk", W.DWORD), ("scan", W.DWORD), ("flags", W.DWORD),
                ("time", W.DWORD), ("extra", C.c_size_t)]


class _MOUSEHOOK(C.Structure):
    _fields_ = [("pt", W.POINT), ("mouseData", W.DWORD), ("flags", W.DWORD),
                ("time", W.DWORD), ("extra", C.c_size_t)]


class OperatorActivityMonitor:
    """A dedicated hook thread; fail closed if hooks cannot be installed."""

    def __init__(self, idle_seconds=120.0):
        self.required_idle = float(idle_seconds)
        self.active = threading.Event()
        self.suppress = threading.Event()
        self._last_physical = None
        self._lock = threading.Lock()
        self._thread = None
        self._ready = threading.Event()
        self._error = None
        self._hook_ids = []
        self._callbacks = []
        self._user32 = C.WinDLL("user32", use_last_error=True)
        self._kernel32 = C.WinDLL("kernel32", use_last_error=True)
        self._user32.GetLastInputInfo.argtypes = [C.POINTER(_LASTINPUTINFO)]
        self._user32.PeekMessageW.argtypes = [C.POINTER(W.MSG), W.HWND, W.UINT, W.UINT, W.UINT]
        self._user32.PeekMessageW.restype = W.BOOL
        self._user32.GetMessageW.argtypes = [C.POINTER(W.MSG), W.HWND, W.UINT, W.UINT]
        self._user32.GetMessageW.restype = C.c_int
        self._user32.GetLastInputInfo.restype = W.BOOL
        self._user32.SetWindowsHookExW.argtypes = [C.c_int, _HOOKPROC, W.HINSTANCE, W.DWORD]
        self._user32.SetWindowsHookExW.restype = C.c_void_p
        self._user32.CallNextHookEx.argtypes = [C.c_void_p, C.c_int, W.WPARAM, W.LPARAM]
        self._user32.CallNextHookEx.restype = C.c_ssize_t
        self._user32.UnhookWindowsHookEx.argtypes = [C.c_void_p]
        self._user32.UnhookWindowsHookEx.restype = W.BOOL
        self._user32.PostThreadMessageW.argtypes = [W.DWORD, W.UINT, W.WPARAM, W.LPARAM]
        self._user32.PostThreadMessageW.restype = W.BOOL

    def _now(self):
        return time.monotonic()

    def _mark_physical(self):
        with self._lock:
            self._last_physical = self._now()
        self.active.set()

    def _on_keyboard(self, code, wparam, lparam):
        try:
            if code >= 0:
                data = C.cast(lparam, C.POINTER(_KEYHOOK)).contents
                if not (data.flags & LLKHF_INJECTED) and not self.suppress.is_set():
                    self._mark_physical()
        except Exception:
            self._error = "keyboard hook callback failed"
        return self._user32.CallNextHookEx(0, code, wparam, lparam)

    def _on_mouse(self, code, wparam, lparam):
        try:
            if code >= 0:
                data = C.cast(lparam, C.POINTER(_MOUSEHOOK)).contents
                if not (data.flags & LLMHF_INJECTED) and not self.suppress.is_set():
                    self._mark_physical()
        except Exception:
            self._error = "mouse hook callback failed"
        return self._user32.CallNextHookEx(0, code, wparam, lparam)

    def _run(self):
        try:
            info = _LASTINPUTINFO()
            info.cbSize = C.sizeof(info)
            if not self._user32.GetLastInputInfo(C.byref(info)):
                raise OSError(C.get_last_error(), "GetLastInputInfo failed")
            idle_ms = (self._kernel32.GetTickCount() - info.dwTime) & 0xFFFFFFFF
            with self._lock:
                self._last_physical = self._now() - idle_ms / 1000.0
            kb = _HOOKPROC(self._on_keyboard)
            ms = _HOOKPROC(self._on_mouse)
            self._callbacks = [kb, ms]
            hk = self._user32.SetWindowsHookExW(WH_KEYBOARD_LL, kb, None, 0)
            if not hk:
                raise OSError(C.get_last_error(), "keyboard hook install failed")
            self._hook_ids.append(hk)
            hm = self._user32.SetWindowsHookExW(WH_MOUSE_LL, ms, None, 0)
            if not hm:
                raise OSError(C.get_last_error(), "mouse hook install failed")
            self._hook_ids.append(hm)
            msg = W.MSG()
            self._user32.PeekMessageW(C.byref(msg), None, 0, 0, 0)
            self._ready.set()
            while (result := self._user32.GetMessageW(C.byref(msg), None, 0, 0)) > 0:
                self._user32.TranslateMessage(C.byref(msg))
                self._user32.DispatchMessageW(C.byref(msg))
            if result < 0:
                raise C.WinError(C.get_last_error())
        except Exception as exc:
            self._error = str(exc)
            self._ready.set()
        finally:
            for hook in self._hook_ids:
                self._user32.UnhookWindowsHookEx(hook)
            self._hook_ids = []

    def start(self):
        if self._thread is not None:
            raise RuntimeError("monitor already started")
        self._thread = threading.Thread(target=self._run, name="operator-away-gate",
                                        daemon=True)
        self._thread.start()
        if not self._ready.wait(10):
            raise RuntimeError("operator-away hook did not initialize")
        if self._error:
            raise RuntimeError(self._error)

    def idle_seconds(self):
        with self._lock:
            last = self._last_physical
        return 0.0 if last is None else max(0.0, self._now() - last)

    def require_away(self):
        if self._error or self._thread is None or not self._thread.is_alive():
            raise RuntimeError(self._error or "operator-away monitor is not running")
        if self.active.is_set() or self.idle_seconds() < self.required_idle:
            raise RuntimeError("operator-away gate refused: physical activity detected")
        return self.idle_seconds()

    def stop(self):
        if self._thread is not None:
            tid = self._thread.native_id
            if tid:
                self._user32.PostThreadMessageW(tid, WM_QUIT, 0, 0)
            self._thread.join(5)
            self._thread = None
