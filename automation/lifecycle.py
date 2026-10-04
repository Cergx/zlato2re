"""Disposable lifecycle primitives; launches require an active project-local Procmon capture."""
from __future__ import annotations
import argparse
import ctypes as C
import ctypes.wintypes as W
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from automation.disposable import ROOT, WORK
from automation.goldenctl import _api, _image_path, _processes, inspect, process_rows


def norm(path):
    return os.path.normcase(os.path.abspath(path))


def parent_map(k):
    return {pid: parent for pid, _, parent in _processes(k)}


def is_child(pid, ancestor, parents):
    seen = set()
    while pid and pid not in seen:
        if pid == ancestor:
            return True
        seen.add(pid)
        pid = parents.get(pid, 0)
    return False


def _user32():
    u = C.WinDLL("user32", use_last_error=True)
    u.EnumWindows.argtypes = [C.c_void_p, W.LPARAM]; u.EnumWindows.restype = W.BOOL
    u.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]; u.GetWindowThreadProcessId.restype = W.DWORD
    u.IsIconic.argtypes = [W.HWND]; u.IsIconic.restype = W.BOOL
    u.GetSystemMetrics.argtypes = [C.c_int]; u.GetSystemMetrics.restype = C.c_int
    u.IsWindowVisible.argtypes = [W.HWND]; u.IsWindowVisible.restype = W.BOOL
    u.IsWindow.argtypes = [W.HWND]; u.IsWindow.restype = W.BOOL
    u.GetWindowTextW.argtypes = [W.HWND, W.LPWSTR, C.c_int]; u.GetWindowTextW.restype = C.c_int
    u.GetClassNameW.argtypes = [W.HWND, W.LPWSTR, C.c_int]; u.GetClassNameW.restype = C.c_int
    u.GetWindowRect.argtypes = [W.HWND, C.POINTER(W.RECT)]; u.GetWindowRect.restype = W.BOOL
    u.GetClientRect.argtypes = [W.HWND, C.POINTER(W.RECT)]; u.GetClientRect.restype = W.BOOL
    u.GetWindow.argtypes = [W.HWND, C.c_uint]; u.GetWindow.restype = W.HWND
    u.GetParent.argtypes = [W.HWND]; u.GetParent.restype = W.HWND
    u.GetWindowLongPtrW.argtypes = [W.HWND, C.c_int]; u.GetWindowLongPtrW.restype = C.c_ssize_t
    u.ShowWindow.argtypes = [W.HWND, C.c_int]; u.ShowWindow.restype = W.BOOL
    u.GetForegroundWindow.argtypes = []; u.GetForegroundWindow.restype = W.HWND
    u.SetForegroundWindow.argtypes = [W.HWND]; u.SetForegroundWindow.restype = W.BOOL
    u.AttachThreadInput.argtypes = [W.DWORD, W.DWORD, W.BOOL]; u.AttachThreadInput.restype = W.BOOL
    u.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]; u.ClientToScreen.restype = W.BOOL
    u.SetCursorPos.argtypes = [C.c_int, C.c_int]; u.SetCursorPos.restype = W.BOOL
    return u


def enumerate_windows(first_seen=None, started_ns=None):
    u = _user32()
    processes = {p["pid"]: p for p in process_rows()}
    first_seen = {} if first_seen is None else first_seen
    rows, now = [], time.perf_counter_ns()
    callback_type = C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    @callback_type
    def callback(hwnd, _):
        if not u.IsWindowVisible(hwnd):
            return True
        pid = W.DWORD()
        u.GetWindowThreadProcessId(hwnd, C.byref(pid))
        item = processes.get(pid.value, {})
        title, klass = C.create_unicode_buffer(512), C.create_unicode_buffer(256)
        u.GetWindowTextW(hwnd, title, len(title))
        u.GetClassNameW(hwnd, klass, len(klass))
        window_rect, client_rect = W.RECT(), W.RECT()
        if not u.GetWindowRect(hwnd, C.byref(window_rect)) or not u.GetClientRect(hwnd, C.byref(client_rect)):
            return True
        top_left = W.POINT(client_rect.left, client_rect.top)
        bottom_right = W.POINT(client_rect.right, client_rect.bottom)
        if not u.ClientToScreen(hwnd, C.byref(top_left)) or not u.ClientToScreen(hwnd, C.byref(bottom_right)):
            return True
        handle = int(hwnd)
        key = (pid.value, handle)
        first_seen.setdefault(key, now)
        width, height = client_rect.right - client_rect.left, client_rect.bottom - client_rect.top
        vx, vy = u.GetSystemMetrics(76), u.GetSystemMetrics(77)
        vr, vb = vx + u.GetSystemMetrics(78), vy + u.GetSystemMetrics(79)
        onscreen_width = max(0, min(bottom_right.x, vr) - max(top_left.x, vx))
        onscreen_height = max(0, min(bottom_right.y, vb) - max(top_left.y, vy))
        minimized = bool(u.IsIconic(hwnd))
        owner = u.GetWindow(hwnd, 4)
        parent = u.GetParent(hwnd)
        foreground = u.GetForegroundWindow()
        rows.append({
            "hwnd": handle, "pid": pid.value, "process_path": item.get("executable_path"),
            "parent_pid": item.get("parent_pid"), "title": title.value, "class": klass.value,
            "owner_hwnd": int(owner or 0), "parent_hwnd": int(parent or 0), "visible": True,
            "minimized": minimized, "onscreen_client_area": onscreen_width * onscreen_height,
            "window_rect": [window_rect.left, window_rect.top, window_rect.right, window_rect.bottom],
            "client_rect": [top_left.x, top_left.y, bottom_right.x, bottom_right.y],
            "client_size": [width, height], "client_area": max(0, width) * max(0, height),
            "style": hex(u.GetWindowLongPtrW(hwnd, -16) & 0xffffffff),
            "exstyle": hex(u.GetWindowLongPtrW(hwnd, -20) & 0xffffffff),
            "foreground": int(foreground or 0) == handle,
            "first_seen_relative_ns": first_seen[key] - started_ns if started_ns else 0
        })
        return True
    u.EnumWindows(callback, 0)
    return rows


def stable_game_windows(pid, started_ns, polls=8):
    first_seen, sightings = {}, {}
    latest = []
    for _ in range(polls):
        latest = enumerate_windows(first_seen, started_ns)
        candidates = [w for w in latest if w["pid"] == pid and not w["minimized"]
                      and w["onscreen_client_area"] > 0]
        current = {(w["pid"], w["hwnd"]) for w in candidates}
        for key in sightings.keys() - current:
            sightings[key] = 0
        for key in current:
            sightings[key] = sightings.get(key, 0) + 1
        time.sleep(0.25)
    return [w for w in latest if sightings.get((w["pid"], w["hwnd"]), 0) >= 3], latest


def focus(hwnd):
    u = _user32()
    k = C.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentThreadId.restype = W.DWORD
    u.ShowWindow(hwnd, 9)
    for _ in range(5):
        foreground = u.GetForegroundWindow()
        thread = u.GetWindowThreadProcessId(foreground, None) if foreground else 0
        attached = bool(thread and u.AttachThreadInput(k.GetCurrentThreadId(), thread, True))
        try:
            u.SetForegroundWindow(hwnd)
        finally:
            if attached:
                u.AttachThreadInput(k.GetCurrentThreadId(), thread, False)
        if u.GetForegroundWindow() == hwnd:
            return True
        time.sleep(0.1)
    return False


def screenshot(hwnd, path):
    from PIL import ImageGrab
    rect = W.RECT()
    if not _user32().GetWindowRect(hwnd, C.byref(rect)) or rect.right <= rect.left or rect.bottom <= rect.top:
        raise RuntimeError("invalid game window bounds")
    image = ImageGrab.grab(window=int(hwnd))
    image.save(path)
    return {"path": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size": list(image.size)}


def terminate_owned(pid, path):
    k = _api()
    for candidate, _, _ in _processes(k):
        if candidate == pid:
            if norm(_image_path(k, candidate) or "") != norm(path):
                raise RuntimeError("owned PID image path changed; refusing termination")
            handle = k.OpenProcess(0x0001 | 0x1000, False, pid)
            if not handle:
                raise C.WinError(C.get_last_error())
            try:
                if not k.TerminateProcess(handle, 0):
                    raise C.WinError(C.get_last_error())
            finally:
                k.CloseHandle(handle)
            return


def active_procmon_capture(run_dir, pml_path, expected_pid=None):
    runs_root = (ROOT / "runs").resolve()
    run_dir = Path(run_dir).resolve(strict=True)
    pml_path = Path(pml_path).resolve(strict=True)
    if run_dir.parent != runs_root:
        raise RuntimeError("run directory must be a direct child of project runs/")
    if pml_path.parent != run_dir / "procmon" or pml_path.suffix.casefold() != ".pml":
        raise RuntimeError("Procmon PML must be inside <run-dir>/procmon/")
    procmon_path = (ROOT / ".vendor/sysinternals-procmon/Procmon64.exe").resolve(strict=True)
    if not procmon_path.is_file() or not pml_path.is_file():
        raise RuntimeError("project-local Procmon binary and existing PML are required")

    k = _api()

    def inventory():
        return [(pid, name, norm(_image_path(k, pid) or "")) for pid, name, _ in _processes(k)
                if name.casefold() in {"procmon64.exe", "procmon.exe", "procmon64a.exe"}]

    before = inventory()
    if len(before) != 1 or before[0][2] != norm(procmon_path):
        raise RuntimeError(f"expected one project-local Procmon process, found {before}")
    if expected_pid is not None and before[0][0] != int(expected_pid):
        raise RuntimeError(f"expected Procmon PID {expected_pid}, found {before}")
    time.sleep(1)
    after = inventory()
    if after != before or not pml_path.is_file():
        raise RuntimeError("Procmon process or expected PML changed during startup interval")
    return {"pid": before[0][0], "pml": str(pml_path), "process_path": str(procmon_path),
            "pml_exists": True, "alive_after_startup_interval": True,
            "startup_interval_seconds": 1}



def run(timeout=90, run_dir=None, procmon_pml=None):
    if os.name != "nt":
        raise RuntimeError("runtime lifecycle requires Windows")
    if run_dir is None or procmon_pml is None:
        raise RuntimeError("BLOCKED: pass a pre-created --run-dir and active --procmon-pml")
    run_dir = Path(run_dir).resolve(strict=True)
    run_started_ns = time.perf_counter_ns()
    run_started_utc = dt.datetime.now(dt.timezone.utc)
    (run_dir / "screenshots").mkdir()
    dxwnd_path = WORK / "dxwnd/dxwnd.exe"
    game_path = WORK / "game/GoldenLand.exe"
    if not dxwnd_path.is_file() or not game_path.is_file():
        raise FileNotFoundError("disposable copies missing; run automation.disposable prepare")
    manifest_path = run_dir / "manifest.json"
    prior = json.loads(manifest_path.read_text(encoding="utf-8"))
    if prior.get("status") != "capture_verified":
        raise RuntimeError(f"run manifest is not capture-verified: {prior.get('status')!r}")
    procmon = active_procmon_capture(run_dir, procmon_pml,
                                     expected_pid=prior["procmon_capture"]["pid"])
    manifest = {**prior, "started_utc": run_started_utc.isoformat(),
                "command": sys.argv, "launcher": str(dxwnd_path),
                "profile": str(WORK / "dxwnd/dxwnd.ini"), "game_root": str(WORK / "game"),
                "procmon_capture": procmon, "external_writes_observed": "raw PML active; classification pending",
                "owned_processes": [], "owned_process_tree": [], "events": [], "cleanup": "pending"}
    isolated_paths = {
        "TEMP": str(run_dir / "runtime-environment/temp"),
        "APPDATA_LOCAL": str(run_dir / "runtime-environment/appdata-local"),
        "APPDATA_ROAMING": str(run_dir / "runtime-environment/appdata-roaming"),
    }
    for path in isolated_paths.values():
        Path(path).mkdir(parents=True, exist_ok=True)
    runtime_environment = os.environ.copy()
    runtime_environment.update({
        "TEMP": isolated_paths["TEMP"], "TMP": isolated_paths["TEMP"],
        "LOCALAPPDATA": isolated_paths["APPDATA_LOCAL"],
        "APPDATA": isolated_paths["APPDATA_ROAMING"],
    })
    manifest["runtime_environment"] = {
        "isolated_paths": isolated_paths,
        "redirected_variables": ["TEMP", "TMP", "LOCALAPPDATA", "APPDATA"],
        "note": "Run-local environment variables only; Windows known-folder APIs and registry are still monitored, not redirected.",
    }
    k = _api()
    existing = [(pid, name, _image_path(k, pid)) for pid, name, _ in _processes(k) if name.casefold() == "dxwnd.exe"]
    if existing:
        raise RuntimeError(f"refusing ambiguous DXWnd launch; existing process(es): {existing}")
    dxwnd_started_ns = time.perf_counter_ns()
    proc = subprocess.Popen([str(dxwnd_path), "/C:dxwnd.ini", "/R:1"], cwd=WORK / "dxwnd",
                            env=runtime_environment, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    manifest["owned_processes"].append({"role": "dxwnd", "pid": proc.pid, "path": str(dxwnd_path),
                                        "first_seen_relative_ns": dxwnd_started_ns - run_started_ns})
    game = None
    failure = None
    try:
        deadline = time.monotonic() + timeout
        game_seen_ns = None
        while time.monotonic() < deadline:
            candidate = next((item for item in inspect("GoldenLand.exe")
                              if norm(item.get("executable_path") or "") == norm(game_path)), None)
            if candidate:
                if is_child(candidate["pid"], proc.pid, parent_map(k)):
                    game = candidate
                    game_seen_ns = time.perf_counter_ns()
                    manifest["owned_processes"].append({"role": "game", "pid": game["pid"],
                                                        "path": str(game_path),
                                                        "first_seen_relative_ns": game_seen_ns - run_started_ns})
                    break
                raise RuntimeError(f"copied-path process PID {candidate['pid']} is not owned by launched DXWnd")
            if proc.poll() is not None:
                raise RuntimeError(f"DXWnd exited before launching the copied game (exit={proc.returncode})")
            time.sleep(0.25)
        if not game:
            raise TimeoutError(f"copied GoldenLand.exe not observed within {timeout}s")
        module_deadline = time.monotonic() + 15
        client = None
        while time.monotonic() < module_deadline:
            current = next((item for item in inspect("GoldenLand.exe") if item["pid"] == game["pid"]), None)
            if current is None:
                raise RuntimeError("copied game exited before Client.dll became visible")
            game = current
            client = next((m for m in game["modules"] if m["name"].casefold() == "client.dll"), None)
            if client:
                break
            time.sleep(0.25)
        if not client:
            raise RuntimeError(f"Client.dll not observed; loaded modules: {[m['name'] for m in game['modules']]}")
        baseline = json.loads((ROOT / "runtime/disposable/baseline.json").read_text(encoding="utf-8"))
        expected_hash = baseline["game_original_hashes"]["Client.dll"]
        if norm(client["path"]) != norm(WORK / "game/Client.dll") or client.get("file_sha256") != expected_hash:
            raise RuntimeError(f"Client.dll runtime validation failed: {client}")
        manifest["validated_client"] = client
        manifest["process"] = game
        parents = parent_map(k)
        manifest["owned_process_tree"] = [
            row for row in process_rows() if is_child(row["pid"], proc.pid, parents)
        ]
        windows, all_windows = stable_game_windows(game["pid"], run_started_ns)
        for item in all_windows + windows:
            item["first_seen_monotonic_ns"] = run_started_ns + item["first_seen_relative_ns"]
            item["first_seen_utc"] = (
                run_started_utc + dt.timedelta(microseconds=item["first_seen_relative_ns"] // 1000)
            ).isoformat()
            item["owner"] = item["owner_hwnd"]
            item["parent"] = item["parent_hwnd"]
        for item in all_windows:
            if item["pid"] == game["pid"]:
                item["ownership"] = "GoldenLand.exe"
            elif item["pid"] == proc.pid:
                item["ownership"] = "DXWnd.exe"
            elif is_child(item["pid"], proc.pid, parents):
                item["ownership"] = "owned descendant"
            else:
                item["ownership"] = "other"
        manifest["window_inventory"] = all_windows
        dxwnd_windows = [item for item in all_windows if item["pid"] == proc.pid]
        manifest["dxwnd_splash_excluded"] = {
            "excluded": True, "windows": dxwnd_windows,
            "reason": "DXWnd-owned windows are not validated GoldenLand HWND candidates",
        }
        manifest["selection_evidence"] = "validated GoldenLand PID; top-level HWND, visible, non-minimized, onscreen nonzero client area, present for three consecutive 250 ms polls"
        if not windows:
            raise RuntimeError(f"no stable GoldenLand-owned window; inventory: {all_windows}")
        manifest["window_candidates"] = windows
        u = _user32()
        captures = []
        for window in windows:
            hwnd = window["hwnd"]
            stem = f"candidate-{game['pid']}-{hwnd}"
            first = screenshot(hwnd, run_dir / "screenshots" / f"{stem}-01.png")
            focused = focus(hwnd) if len(windows) == 1 else window["foreground"]
            if len(windows) == 1:
                point = W.POINT(2, 2)
                if not u.ClientToScreen(hwnd, C.byref(point)):
                    raise C.WinError(C.get_last_error())
                u.SetCursorPos(point.x, point.y)
                manifest["events"].append({"action": "focus candidate and move cursor to client origin",
                                           "monotonic_ns": time.perf_counter_ns(), "hwnd": hwnd,
                                           "focus_confirmed": focused})
            time.sleep(0.3)
            if not u.IsWindow(hwnd):
                raise RuntimeError(f"candidate HWND disappeared: {hwnd}")
            owner_pid = W.DWORD()
            u.GetWindowThreadProcessId(hwnd, C.byref(owner_pid))
            if owner_pid.value != game["pid"]:
                raise RuntimeError(f"candidate HWND ownership changed: {hwnd} -> PID {owner_pid.value}")
            current = next((p for p in inspect("GoldenLand.exe") if p["pid"] == game["pid"]), None)
            live_client = next((m for m in current["modules"] if m["name"].casefold() == "client.dll"), None) if current else None
            if (not live_client or norm(live_client["path"]) != norm(WORK / "game/Client.dll")
                    or live_client.get("file_sha256") != expected_hash):
                raise RuntimeError("Client.dll validation changed during window capture")
            refreshed = next((w for w in enumerate_windows()
                              if w["hwnd"] == hwnd and w["pid"] == game["pid"]), None)
            if (not refreshed or refreshed["minimized"] or refreshed["onscreen_client_area"] <= 0):
                raise RuntimeError(f"candidate HWND no longer has a visible onscreen client area: {hwnd}")
            second = screenshot(hwnd, run_dir / "screenshots" / f"{stem}-02.png")
            captures.append({"window_before": window, "window_after": refreshed,
                             "focus_confirmed": focused,
                             "classification": "game_surface_candidate",
                             "screenshots": [first, second]})
        manifest["captures"] = captures
        manifest["goldenland_window_candidates"] = [
            {**capture["window_before"],
             "foreground": capture["window_after"]["foreground"],
             "screenshot_path": capture["screenshots"][0]["path"],
             "screenshot_paths": [item["path"] for item in capture["screenshots"]],
             "render_surface_verified": False}
            for capture in captures
        ]
        manifest["rendered_state_verified"] = False
        manifest["render_observation"] = "Window candidates require screenshot review; no known scene classifier"
        manifest["status"] = "partial_render_unverified"
    except BaseException as exc:
        failure = exc
        manifest["status"] = "failed"
        if game:
            manifest["process"] = game
        manifest["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        cleanup_status = []
        try:
            if game:
                terminate_owned(game["pid"], game_path)
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill(); proc.wait(timeout=5)
            cleanup_status.append("owned_game_and_dxwnd_stopped")
        except BaseException as exc:
            cleanup_status.append(f"owned_cleanup_failed: {type(exc).__name__}: {exc}")
            if failure is None:
                failure = exc
                manifest["status"] = "cleanup_failed"
        try:
            post_capture = active_procmon_capture(run_dir, procmon["pml"],
                                                  expected_pid=procmon["pid"])
            manifest["procmon_capture"]["post_cleanup"] = post_capture
            cleanup_status.append("procmon_live_after_owned_cleanup")
        except BaseException as exc:
            cleanup_status.append(f"procmon_post_cleanup_check_failed: {type(exc).__name__}: {exc}")
            if failure is None:
                failure = exc
                manifest["status"] = "cleanup_failed"
        manifest["cleanup"] = "; ".join(cleanup_status)
        manifest["ended_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        (run_dir / "result.json").write_text(json.dumps({"status": manifest.get("status"),
             "cleanup": manifest["cleanup"], "run": str(run_dir.relative_to(ROOT))}, indent=2), encoding="utf-8")
        (run_dir / "stdout.log").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"run": str(run_dir.relative_to(ROOT)), "status": manifest.get("status"),
                      "cleanup": manifest["cleanup"]}, indent=2))
    if failure:
        raise failure


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="python -m automation.lifecycle")
    parser.add_argument("--timeout", type=int, default=90)
    parser.add_argument("--run-dir", type=Path,
                        help="pre-created project-local runs/<id> directory")
    parser.add_argument("--procmon-pml", type=Path,
                        help="expected PML at <run-dir>/procmon/<name>.pml with live project Procmon")
    parser.add_argument("--windows-only", action="store_true",
                        help="enumerate current visible top-level windows without launching GoldenLand")
    args = parser.parse_args()
    if args.windows_only:
        started_ns = time.perf_counter_ns()
        print(json.dumps(enumerate_windows(started_ns=started_ns), indent=2))
    else:
        run(args.timeout, args.run_dir, args.procmon_pml)
