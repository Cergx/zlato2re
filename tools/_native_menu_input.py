"""Bounded input-contract runner: drive the GoldenLand main menu and record which keystroke changes the frame.

Launches the project-local disposable DXWnd/game, focuses the GX-Class window, waits for real content,
then sends a scripted key sequence capturing a frame after each step. Records frame hashes and pixel
deltas so each transition is an observation, not a guess. Restores HKCU and the disposable tree.
"""
from __future__ import annotations

import argparse
import ctypes as C
import ctypes.wintypes as W
import datetime as dt
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation.disposable import ROOT, WORK, reset
from automation.goldenctl import _api, process_rows
from automation.lifecycle import focus, norm, parent_map, stable_game_windows, terminate_owned
from automation.render_capture import (_INPUT, _is_child, _key_event, _profile_mapping,
                                       _reg_snapshot, _restore_registry, _validate_client)

VK = {"ESC": 0x1B, "ENTER": 0x0D, "SPACE": 0x20, "UP": 0x26, "DOWN": 0x28,
      "LEFT": 0x25, "RIGHT": 0x27, "F1": 0x70, "TAB": 0x09}
VK_SHIFTED = {"UP": 0x38, "DOWN": 0x50, "LEFT": 0x4B, "RIGHT": 0x4D, "ENTER": 0x1C, "SPACE": 0x1E}


def _utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _content_predicate(threshold=0.05):
    """A frame counts as real content only above this share of non-black sampled pixels."""
    return threshold


def _crop_box(hwnd):
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetClientRect.argtypes = [W.HWND, C.POINTER(W.RECT)]
    user32.GetClientRect.restype = W.BOOL
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.ClientToScreen.restype = W.BOOL
    user32.GetSystemMetrics.argtypes = [C.c_int]
    user32.GetSystemMetrics.restype = C.c_int
    origin, rect = W.POINT(0, 0), W.RECT()
    if not user32.GetClientRect(hwnd, C.byref(rect)) or not user32.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    return (origin.x - user32.GetSystemMetrics(76), origin.y - user32.GetSystemMetrics(77),
            origin.x + rect.right - user32.GetSystemMetrics(76),
            origin.y + rect.bottom - user32.GetSystemMetrics(77))


def _grab(hwnd):
    from PIL import ImageGrab

    return ImageGrab.grab(all_screens=True).crop(_crop_box(hwnd))


def _stats(image):
    probe = image.convert("RGB").resize((64, 48))
    pixels = list(probe.getdata())
    black = sum(pixel == (0, 0, 0) for pixel in pixels)
    bright = [max(pixel) for pixel in pixels]
    return {"sampled_pixels": len(pixels), "distinct_colors": len(set(pixels)),
            "black_ratio": round(black / len(pixels), 6),
            "content_ratio": round(1.0 - black / len(pixels), 6),
            "max_channel": max(bright), "mean_channel": round(sum(bright) / len(bright), 3)}


def _delta(previous, current):
    """Fraction of sampled pixels that changed between two frames."""
    before = previous.convert("RGB").resize((64, 48)).getdata()
    after = current.convert("RGB").resize((64, 48)).getdata()
    changed = sum(1 for a, b in zip(list(before), list(after)) if a != b)
    return {"changed_ratio": round(changed / 3072.0, 6)}


def _send(name, count=1):
    """Send a virtual key only; scan-code flags were mis-encoded and produced no game response."""
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
    user32.SendInput.restype = W.UINT
    vk = VK[name]
    sent = 0
    for _ in range(count):
        events = (_INPUT * 2)(_key_event(vk, 0), _key_event(vk, 2))
        sent += user32.SendInput(len(events), events, C.sizeof(_INPUT))
    expected = count * 2
    if sent != expected:
        raise RuntimeError(f"SendInput inserted {sent}/{expected} events for {name}")
    return {"key": name, "vk": f"0x{vk:02X}", "events": sent, "count": count}

def _click(hwnd, x=None, y=None, delay=0.08):
    """Click a client-relative point; the menu is a DirectDraw UI driven by the mouse."""
    from automation.render_capture import _MOUSEINPUT

    user32 = C.WinDLL("user32", use_last_error=True)
    user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
    user32.SendInput.restype = W.UINT
    user32.GetForegroundWindow.restype = W.HWND
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.ClientToScreen.restype = W.BOOL
    user32.SetCursorPos.argtypes = [C.c_int, C.c_int]
    user32.SetCursorPos.restype = W.BOOL
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing click: target window is not foreground")
    client_origin = W.POINT(0, 0)
    user32.ClientToScreen(hwnd, C.byref(client_origin))
    point = W.POINT(client_origin.x + (x or 0), client_origin.y + (y or 0))

    def event(flags):
        item = _INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(0, 0, 0, flags, 0, 0)
        return item

    user32.SetCursorPos(point.x, point.y)
    time.sleep(delay)
    if user32.SendInput(2, (_INPUT * 2)(event(0x0002), event(0x0004)), C.sizeof(_INPUT)) != 2:
        raise RuntimeError("SendInput inserted fewer than 2 mouse events")
    return {"key": "CLICK", "screen_point": [point.x, point.y],
            "client_point": [x or 0, y or 0], "events": 2, "count": 1}


def _move_and_click(hwnd, x, y, hold=0.35, steps=6):
    """Walk the cursor in steps, then press and hold; a bare click may be swallowed entirely."""
    from automation.render_capture import _MOUSEINPUT

    user32 = C.WinDLL("user32", use_last_error=True)
    user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
    user32.SendInput.restype = W.UINT
    user32.GetForegroundWindow.restype = W.HWND
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.ClientToScreen.restype = W.BOOL
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing input: target window is not foreground")
    origin = W.POINT(0, 0)
    user32.ClientToScreen(hwnd, C.byref(origin))
    start = W.POINT(origin.x + 8, origin.y + 8)
    end = W.POINT(origin.x + (x or 0), origin.y + (y or 0))

    def move(dx, dy):
        item = _INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(dx, dy, 0, 0x0001, 0, 0)
        return item

    def button(down):
        item = _INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(0, 0, 0, 0x0002 if down else 0x0004, 0, 0)
        return item

    user32.SetCursorPos(start.x, start.y)
    time.sleep(0.2)
    moved = 0
    for index in range(1, steps + 1):
        dx = (end.x - start.x) // steps
        dy = (end.y - start.y) // steps
        moved += user32.SendInput(1, C.pointer(move(dx, dy)), C.sizeof(_INPUT))
        time.sleep(0.08)
    user32.SetCursorPos(end.x, end.y)
    time.sleep(0.25)
    pressed = user32.SendInput(1, C.pointer(button(True)), C.sizeof(_INPUT))
    time.sleep(hold)
    released = user32.SendInput(1, C.pointer(button(False)), C.sizeof(_INPUT))
    return {"key": "DRAG", "screen_point": [end.x, end.y],
            "client_point": [x or 0, y or 0], "move_events": moved,
            "down_events": pressed, "up_events": released, "hold_s": hold, "count": 1}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--click-x", type=int, default=768)
    parser.add_argument("--click-y", type=int, default=147)
    parser.add_argument("--wait-seconds", type=float, default=150.0)
    parser.add_argument("--settle-seconds", type=float, default=2.5)
    parser.add_argument("--stable-seconds", type=float, default=6.0,
                        help="seconds of near-identical frames required before sending any key")
    parser.add_argument("--content-threshold", type=float, default=0.05)
    parser.add_argument("--steps", default="DOWN,ENTER", help="comma-separated key steps; prefix N* to repeat")
    args = parser.parse_args()

    steps = []
    for token in args.steps.split(","):
        token = token.strip()
        if not token:
            continue
        count, _, name = token.partition("*")
        if not name:
            name, count = count, ""
        steps.append((name.strip().upper(), int(count) if count else 1))

    run_dir = ROOT / "runs" / (dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
                               + "-input-" + uuid.uuid4().hex[:8])
    (run_dir / "screenshots").mkdir(parents=True)
    manifest = {"kind": "menu-input-sequence", "started_utc": _utc(), "run_dir": str(run_dir),
                "planned_steps": [f"{n}*{c}" if c > 1 else n for n, c in steps],
                "content_threshold": args.content_threshold,
                "steps": [], "note": "records frame stats and deltas; does not classify game state"}
    save = lambda: (manifest.update(updated_utc=_utc()),
                    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8"))
    save()

    launcher = game_pid = snapshot = None
    threshold = _content_predicate(args.content_threshold)
    try:
        snapshot = _reg_snapshot()
        manifest["hkcu_snapshot"] = snapshot
        reset()
        _profile_mapping(WORK / "dxwnd" / "dxwnd.ini")
        env = os.environ.copy()
        for name in ("TEMP", "TMP", "LOCALAPPDATA", "APPDATA"):
            directory = run_dir / "local" / name.casefold()
            directory.mkdir(parents=True, exist_ok=True)
            env[name] = str(directory)
        started = time.perf_counter()
        launcher = subprocess.Popen([str(WORK / "dxwnd" / "dxwnd.exe"), "/C:dxwnd.ini", "/R:1"],
                                    cwd=WORK / "dxwnd", env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        save()
        game = None
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            parents = parent_map(_api())
            candidates = [row for row in process_rows()
                          if row["name"].casefold() == "goldenland.exe" and row.get("executable_path")
                          and norm(row["executable_path"]) == norm(str(WORK / "game" / "GoldenLand.exe"))
                          and _is_child(row["pid"], launcher.pid, parents)]
            if candidates:
                game = candidates[0]
                break
            time.sleep(0.25)
        if not game:
            raise RuntimeError("timed out waiting for disposable GoldenLand.exe")
        game_pid = game["pid"]
        client, evidence = _validate_client(game_pid)
        windows, _ = stable_game_windows(game_pid, int(started * 1e9))
        matches = [w for w in windows if w.get("class") == "GX-Class"]
        if len(matches) != 1:
            raise RuntimeError(f"expected one GX-Class window, found {len(matches)}")
        hwnd = matches[0]["hwnd"]
        manifest["goldenland"] = {"pid": game_pid, "hwnd": hwnd, "title": matches[0]["title"],
                                  "client_dll": client, "validation": evidence}
        if not focus(hwnd):
            raise RuntimeError("could not focus the GX-Class window")
        user32 = C.WinDLL("user32", use_last_error=True)
        user32.GetForegroundWindow.restype = W.HWND
        if user32.GetForegroundWindow() != hwnd:
            raise RuntimeError("target window lost foreground after focus attempt")
        manifest["focused"] = True
        save()

        end = time.monotonic() + args.wait_seconds
        content = None
        while time.monotonic() < end:
            image = _grab(hwnd)
            stats = _stats(image)
            if stats["content_ratio"] > threshold:
                content = image
                manifest["content_ready"] = {"waited_s": round(time.perf_counter() - started, 3), **stats}
                break
            time.sleep(1.0)
        if content is None:
            raise RuntimeError(f"client rect never exceeded content threshold {threshold}")
        # Splash logos render with content too; wait until the frame stops changing before typing.
        stable_since, track = None, []
        while time.monotonic() < end:
            image = _grab(hwnd)
            if _delta(content, image)["changed_ratio"] < 0.002:
                stable_since = stable_since or time.monotonic()
                if time.monotonic() - stable_since >= args.stable_seconds:
                    content = image
                    break
            else:
                stable_since = None
                track.append({"monotonic_s": round(time.perf_counter() - started, 3),
                              **_stats(image)})
            content = image
            time.sleep(1.0)
        manifest["stability"] = {"stable_required_s": args.stable_seconds,
                                  "changed_samples": len(track),
                                  "reached_menu": stable_since is not None}
        baseline_path = run_dir / "screenshots" / "step-000-baseline.png"
        content.save(baseline_path)
        previous = content
        manifest["steps"].append({"index": 0, "input": None, "path": str(baseline_path),
                                  "monotonic_s": round(time.perf_counter() - started, 3),
                                  **_stats(content)})
        save()

        for index, (name, count) in enumerate(steps, start=1):
            time.sleep(args.settle_seconds)
            before = _grab(hwnd)
            if name == "DRAG":
                sent = _move_and_click(hwnd, args.click_x, args.click_y)
            elif name == "CLICK":
                sent = _click(hwnd, args.click_x, args.click_y)
            else:
                sent = _send(name, count)
            time.sleep(args.settle_seconds)
            after = _grab(hwnd)
            path = run_dir / "screenshots" / f"step-{index:03d}-{name.replace('*','x')}.png"
            after.save(path)
            record = {"index": index, "input": sent, "path": str(path),
                      "monotonic_s": round(time.perf_counter() - started, 3),
                      "delta_from_before_input": _delta(before, after),
                      "delta_from_previous_step": _delta(previous, after),
                      **_stats(after)}
            manifest["steps"].append(record)
            previous = after
            save()
            print(json.dumps({k: record[k] for k in
                              ("index", "monotonic_s", "content_ratio", "distinct_colors",
                               "delta_from_previous_step")}), flush=True)
        manifest["result"] = {"steps": len(manifest["steps"]) - 1,
                              "changed_steps": [s["index"] for s in manifest["steps"][1:]
                                                if s["delta_from_previous_step"]["changed_ratio"] > 0.01]}
        manifest["status"] = "COMPLETED"
    except Exception as exc:
        manifest["status"] = "FAILED"
        manifest["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        errors = []
        if game_pid:
            try:
                rows = [row for row in process_rows() if row["pid"] == game_pid]
                if rows and norm(rows[0].get("executable_path") or "") == norm(str(WORK / "game" / "GoldenLand.exe")):
                    terminate_owned(game_pid, str(WORK / "game" / "GoldenLand.exe"))
            except Exception as exc:
                errors.append(f"game cleanup: {exc}")
        if launcher and launcher.poll() is None:
            launcher.terminate()
            try:
                launcher.wait(timeout=10)
            except subprocess.TimeoutExpired:
                launcher.kill()
        if snapshot is not None:
            manifest["hkcu_restore_errors"] = _restore_registry(snapshot)
            manifest["hkcu_restored"] = not manifest["hkcu_restore_errors"]
        else:
            manifest["hkcu_restored"] = False

        try:
            destination = run_dir / "diagnostics"
            destination.mkdir(parents=True, exist_ok=True)
            log = WORK / "game" / "dxwnd.log"
            if log.is_file():
                data = log.read_bytes()[-4_000_000:]
                target = destination / "game-dxwnd.log.tail.txt"
                target.write_bytes(data)
                manifest["dxwnd_log_tail"] = {"path": str(target), "bytes": len(data)}
        except OSError as exc:
            errors.append(f"log preservation: {exc}")
        try:
            reset()
            manifest["disposable_reset_after"] = True
        except Exception as exc:
            manifest["disposable_reset_after"] = False
            errors.append(f"reset: {exc}")
        manifest["cleanup_errors"] = errors
        save()
    print(json.dumps({"run": str(run_dir), "status": manifest["status"],
                      "result": manifest.get("result"), "error": manifest.get("error")}, indent=2))
    return 0 if manifest["status"] == "COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())