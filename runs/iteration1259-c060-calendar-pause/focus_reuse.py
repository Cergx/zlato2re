from __future__ import annotations

import ctypes as C
import datetime as dt
import json
import sys
import time
from pathlib import Path

RUN_HOME = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[2]
BASE_CAPTURE = ROOT / "runs" / "iteration1252-c060-pause-contract" / "run_capture.py"
if not BASE_CAPTURE.is_file():
    raise RuntimeError(f"missing retained gated wrapper: {BASE_CAPTURE}")
sys.path.insert(0, str(ROOT))
from tools import _native_menu_input as runner

_base_focus = runner.focus


def _focus_with_existing_foreground_grant(hwnd):
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = runner.W.HWND
    user32.GetWindowThreadProcessId.argtypes = [runner.W.HWND, C.POINTER(runner.W.DWORD)]
    user32.GetWindowThreadProcessId.restype = runner.W.DWORD
    user32.AllowSetForegroundWindow.argtypes = [runner.W.DWORD]
    user32.AllowSetForegroundWindow.restype = runner.W.BOOL
    user32.BringWindowToTop.argtypes = [runner.W.HWND]
    user32.BringWindowToTop.restype = runner.W.BOOL
    user32.SetForegroundWindow.argtypes = [runner.W.HWND]
    user32.SetForegroundWindow.restype = runner.W.BOOL

    target_pid = runner.W.DWORD()
    target_thread = user32.GetWindowThreadProcessId(hwnd, C.byref(target_pid))
    target_path = runner.norm(str(runner.WORK / "game" / "GoldenLand.exe"))
    matching = [row for row in runner.process_rows()
                if row.get("name", "").casefold() == "goldenland.exe"
                and row.get("executable_path")
                and runner.norm(row["executable_path"]) == target_path
                and int(row["pid"]) == target_pid.value]
    if not target_thread or len(matching) != 1:
        raise RuntimeError("foreground grant refused: HWND is not the unique disposable GoldenLand process")

    initial_hwnd = user32.GetForegroundWindow()
    allowed = bool(user32.AllowSetForegroundWindow(target_pid.value))
    allow_error = C.get_last_error()
    helper_returned = bool(_base_focus(hwnd))
    bring_returned = None
    set_returned = None
    if not helper_returned:
        bring_returned = bool(user32.BringWindowToTop(hwnd))
        set_returned = bool(user32.SetForegroundWindow(hwnd))
        for _ in range(10):
            if user32.GetForegroundWindow() == hwnd:
                break
            time.sleep(0.1)

    final_hwnd = user32.GetForegroundWindow()
    final_pid = runner.W.DWORD()
    if final_hwnd:
        user32.GetWindowThreadProcessId(final_hwnd, C.byref(final_pid))
    record = {
        "recorded_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "method": "existing automation.render_capture foreground-grant sequence",
        "allow_set_foreground_window_target_pid": target_pid.value,
        "allow_set_foreground_window_returned": allowed,
        "allow_set_foreground_window_last_error": allow_error,
        "base_lifecycle_focus_returned": helper_returned,
        "bring_window_to_top_returned": bring_returned,
        "fallback_set_foreground_window_returned": set_returned,
        "initial_foreground_hwnd": int(initial_hwnd or 0),
        "target_hwnd": int(hwnd),
        "target_pid": target_pid.value,
        "final_foreground_hwnd": int(final_hwnd or 0),
        "final_foreground_pid": final_pid.value,
        "foreground_verified": final_hwnd == hwnd,
        "disposable_image_match_count": len(matching),
    }
    (RUN_HOME / "foreground-attempt.json").write_text(
        json.dumps(record, indent=2), encoding="utf-8")
    return record["foreground_verified"]


runner.focus = _focus_with_existing_foreground_grant
sys.argv = [
    str(BASE_CAPTURE),
    "--steps",
    "CLICK@770:235,CLICK@210:142,CLICK@618:693,HOVER@512:300,SCAN:J,HOVER@512:300,CLICK@0:0,HOVER@512:300,SCAN:ESC,HOVER@512:300,SCAN:ESC,HOVER@512:300",
    "--wait-seconds", "180",
    "--settle-seconds", "1",
    "--hover-seconds", "15",
    "--startup-center-clicks",
]

namespace = {"__name__": "__setup__", "__file__": str(Path(__file__).resolve())}
exec(compile(BASE_CAPTURE.read_text(encoding="utf-8"), str(BASE_CAPTURE), "exec"), namespace)

_gated_click = runner._move_and_click
_gate = namespace["_gate"]


def _screenshot_gated_click(hwnd, x, y, *args, **kwargs):
    if (x, y) == (770, 235):
        _gate("main-menu-before-load", hwnd, {
            "action": "click the visible main-menu Load button",
            "client_point": [x, y],
        })
    elif (x, y) == (210, 142):
        _gate("load-page-before-slot0", hwnd, {
            "action": "select the visible populated slot0 row",
            "client_point": [x, y],
        })
    return _gated_click(hwnd, x, y, *args, **kwargs)


runner._move_and_click = _screenshot_gated_click
raise SystemExit(runner.main())
