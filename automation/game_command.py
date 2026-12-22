"""Short, foreground-gated commands for an already open disposable game."""
from __future__ import annotations

import argparse
import ctypes as C
import ctypes.wintypes as W
import json
import math
from pathlib import Path
import time
from uuid import UUID, uuid4

from automation.control_state import read_control_state, require_control_ready
from automation.host_paths import ROOT, assert_writable_target, is_within, resolve_host_path
from automation.input_gate import ForegroundRefused
from automation.lifecycle import enumerate_windows, focus as focus_window
from automation.native_pointer import NativePointer, hold_input, wait_checked
from automation.render_capture import _INPUT, _KEYBDINPUT

KEYS = {"SPACE": (0x20, 0x39), "J": (0x4A, 0x24), "I": (0x49, 0x17),
        "ENTER": (0x0D, 0x1C), "ESC": (0x1B, 0x01),
        "LEFT": (0x25, 0x4B), "UP": (0x26, 0x48),
        "RIGHT": (0x27, 0x4D), "DOWN": (0x28, 0x50),
        "F5": (0x74, 0x3F), "F9": (0x78, 0x43)}
KEYS.update({digit: (ord(digit), scan) for scan, digit in enumerate("1234567890", 2)})


def game_windows(rows, executable):
    return [row for row in rows if row.get("process_path")
            and Path(row["process_path"]).resolve() == executable
            and row["class"] == "GX-Class" and not row["parent_hwnd"]]


def select_window(rows, pid, hwnd):
    candidates = [row for row in rows if (pid is None or row["pid"] == pid)
                  and (hwnd is None or row["hwnd"] == hwnd)]
    if len(candidates) != 1:
        raise RuntimeError(f"expected one identified game window, found {len(candidates)}")
    return candidates[0]


def validated_steps(steps):
    if not isinstance(steps, list) or not 1 <= len(steps) <= 5:
        raise ValueError("supply one to five steps")
    allowed = {"click": {"x", "y"}, "hover": {"x", "y", "seconds"},
               "drag": {"x1", "y1", "x2", "y2"},
               "key": {"key"}, "wait": {"seconds"}, "frame": set()}
    result = []
    for step in steps:
        if not isinstance(step, dict) or not isinstance(step.get("action"), str):
            raise ValueError("each step needs an action")
        action = step["action"]
        if action not in allowed or step.keys() - {"action"} - allowed[action]:
            raise ValueError(f"invalid fields for {action!r}")
        if action in ("click", "hover") and any(type(step.get(axis)) is not int for axis in ("x", "y")):
            raise ValueError(f"{action} needs integer client coordinates x and y")
        if action == "drag" and any(type(step.get(axis)) is not int for axis in ("x1", "y1", "x2", "y2")):
            raise ValueError("drag needs integer client coordinates x1, y1, x2 and y2")
        if action == "key" and (not isinstance(step.get("key"), str) or step["key"].upper() not in KEYS):
            raise ValueError("unsupported key: use Space, J, I, Enter, Esc, arrows, F5, F9, or a digit")
        if action in ("wait", "hover"):
            seconds = step.get("seconds", 0.25)
            if type(seconds) not in (int, float) or not math.isfinite(seconds) or not 0 <= seconds <= 8:
                raise ValueError("wait or hover time must be between 0 and 8 seconds")
            step = step | {"seconds": seconds}
        result.append(step)
    return result


def wait_for_focus(check, *, request_focus=None, wait=time.sleep, clock=time.monotonic,
                   timeout=10.0):
    deadline = clock() + timeout
    recovered = False
    next_request = None
    while True:
        try:
            check()
            return recovered
        except ForegroundRefused:
            recovered = True
            now = clock()
            left = deadline - now
            if left <= 0:
                raise
            if request_focus is not None and (next_request is None or now >= next_request):
                request_focus()
                next_request = now + 1.0
                continue
            wait(min(left, 0.5))


def request_game_focus(pointer, record, *, startup=False):
    owner = W.DWORD()
    thread = pointer.user32.GetWindowThreadProcessId(pointer.hwnd, C.byref(owner))
    if not thread or owner.value != pointer.owner_pid:
        raise RuntimeError("game window owner changed before requesting focus")
    if startup and "allow_set_foreground_window" not in record:
        # A launcher with foreground rights can grant them to the verified
        # game. Success here does not mean the window actually has focus.
        allow = pointer.user32.AllowSetForegroundWindow
        allow.argtypes = [W.DWORD]
        allow.restype = W.BOOL
        record["allow_set_foreground_window"] = bool(allow(owner.value))
    accepted = bool(pointer.user32.SetForegroundWindow(pointer.hwnd))
    if not accepted:
        accepted = focus_window(pointer.hwnd)
    record.setdefault("focus_requests", []).append(accepted)


def scan_key(pointer, key, record):
    vk, scan = KEYS[key.upper()]
    pointer.check()
    if pointer.user32.GetAsyncKeyState(vk) & 0x8000:
        raise RuntimeError(f"key {key} is already down")
    record.update(vk=vk, scan=scan)

    def send(up):
        if not up:
            pointer.check()
        event = _INPUT()
        event.type = 1
        event.ki = _KEYBDINPUT(0, scan, 0x8 | (0x2 if up else 0), 0, 0)
        count = pointer.user32.SendInput(1, C.byref(event), C.sizeof(event))
        if up and count == 0:
            count = pointer.user32.SendInput(1, C.byref(event), C.sizeof(event))
        return int(count)

    hold_input(send, lambda seconds: wait_checked(pointer.check, seconds), record, 0.15)


def capture_frame(pointer, file):
    from PIL import ImageGrab

    pointer.check()
    x, y, width, height = geo = pointer.geometry()
    if width <= 0 or height <= 0:
        raise RuntimeError("game client has no visible area")
    image = ImageGrab.grab(bbox=(x, y, x + width, y + height), all_screens=True)
    pointer.check()
    if pointer.geometry() != geo or image.size != (width, height):
        raise RuntimeError("game client changed during capture")
    image.save(file)
    return file.relative_to(ROOT).as_posix()


def execute(args):
    work = resolve_host_path("runtime_work")
    executable = assert_writable_target(resolve_host_path("runtime_game_executable"))
    if not is_within(executable, work):
        raise RuntimeError("game executable is outside the disposable work directory")
    control = read_control_state()
    rows = game_windows(enumerate_windows(), executable)
    if args.command == "status":
        return {"status": "ok", "stop": control["stop_marker"], "owner": control["owner_status"],
                "window_count": len(rows), "windows": [{key: row[key] for key in (
                    "pid", "hwnd", "title", "foreground", "minimized", "client_size")} for row in rows]}

    steps = validated_steps(json.loads(args.steps))
    has_input = any(step["action"] in ("click", "hover", "drag", "key") for step in steps)
    if has_input and not args.session:
        raise ValueError("input needs the current OMP session ID")
    token = uuid4() if args.request_id is None else UUID(args.request_id)
    if str(token) != (args.request_id or str(token)):
        raise ValueError("request ID must be a canonical UUID")
    run = assert_writable_target(ROOT / "runs" / "game-command" / str(token))
    ledger = run / "result.json"
    if ledger.exists():
        raise RuntimeError("request already has a result; inspect it before issuing more input")

    def check_session():
        if (run / "cancel").exists():
            raise RuntimeError("command cancelled")
        state = read_control_state()
        if has_input:
            require_control_ready(state, environment="OMP", session=args.session)
        elif state["stop_marker"]:
            raise RuntimeError("STOP marker present")

    check_session()
    chosen = select_window(rows, args.pid, args.hwnd)
    if chosen["minimized"] or chosen["onscreen_client_area"] != chosen["client_area"]:
        raise RuntimeError("game window must be visible and fully on screen")
    pointer = NativePointer(chosen["hwnd"], chosen["pid"], check_session)
    run.mkdir(parents=True, exist_ok=True)
    result = {"status": "running", "run": run.relative_to(ROOT).as_posix(),
              "pid": chosen["pid"], "hwnd": chosen["hwnd"], "steps": []}
    started = time.monotonic()
    with ledger.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False)

    def write_result():
        result["elapsed_s"] = round(time.monotonic() - started, 3)
        temporary = ledger.with_suffix(".tmp")
        temporary.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        temporary.replace(ledger)

    try:
        for index, step in enumerate(steps, 1):
            record = step | {"status": "waiting"}
            result["steps"].append(record)
            write_result()
            action = step["action"]
            sends_input = action in ("click", "hover", "drag", "key")
            recovered = wait_for_focus(
                pointer.check,
                request_focus=(lambda: request_game_focus(pointer, record)) if sends_input else None,
            )
            if recovered and sends_input:
                record["frame"] = capture_frame(pointer, run / f"frame-{index}.png")
                raise RuntimeError("game focus recovered before input; revalidate the pending action against the fresh frame")
            record["status"] = "started"
            write_result()
            if action == "click":
                point = (step["x"], step["y"])
                record.update(pointer.place(point, margin=12))
                wait_checked(lambda: pointer.at(point), 0.25)
                pointer.click_settled(point, record=record)
            elif action == "hover":
                record.update(pointer.hover((step["x"], step["y"]), seconds=step["seconds"], margin=12))
            elif action == "drag":
                record.update(pointer.drag((step["x1"], step["y1"]), (step["x2"], step["y2"]), margin=12))
            elif action == "key":
                scan_key(pointer, step["key"], record)
            elif action == "wait":
                wait_checked(pointer.check, step["seconds"])
            else:
                record["frame"] = capture_frame(pointer, run / f"frame-{index}.png")
            record["status"] = "done"
            write_result()
        result["status"] = "ok"
    except (OSError, RuntimeError, ValueError) as exc:
        record["status"] = "stopped"
        result.update(status="stopped", reason=str(exc))
    finally:
        write_result()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("status", "run"))
    parser.add_argument("--steps", default="[]")
    parser.add_argument("--session")
    parser.add_argument("--request-id")
    parser.add_argument("--pid", type=int)
    parser.add_argument("--hwnd", type=int)
    args = parser.parse_args()
    try:
        result = execute(args)
    except (OSError, RuntimeError, ValueError) as exc:
        result = {"status": "refused", "reason": str(exc)}
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result["status"] == "ok" else 2


if __name__ == "__main__":
    raise SystemExit(main())
