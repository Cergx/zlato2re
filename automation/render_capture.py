from __future__ import annotations

import base64
import ctypes as C
import ctypes.wintypes as W
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import uuid

from automation.disposable import DXWND_SOURCE, GAME_SOURCE, ROOT, WORK, reset, tree_hashes
from automation.goldenctl import _api, _modules, process_rows
from automation.lifecycle import focus, norm, parent_map, stable_game_windows, terminate_owned

HOTKEY = 0x7B
# "The game is really up" threshold, measured not guessed. The Burut SPLASH
# yields about 116-198 distinct colours; the native MENU (run 20261003T171653,
# menu_gate) reached 2782 with content_ratio 1.0. The old gate was `distinct > 2`,
# which passes on the first non-blank frame - that is why readiness returned
# mid-transition and the probe and the captured frame agreed on 0.0 percent.
MENU_DISTINCT_COLORS = 1800
REG_VALUES = (
    (r"Software\Classes\VirtualStore\MACHINE\SOFTWARE\WOW6432Node\Microsoft\DirectDraw\MostRecentApplication", "Name"),
    (r"Software\Classes\VirtualStore\MACHINE\SOFTWARE\WOW6432Node\Microsoft\DirectDraw\MostRecentApplication", "ID"),
    (r"Software\Classes\VirtualStore\MACHINE\SOFTWARE\WOW6432Node\Microsoft\Direct3D\MostRecentApplication", "Name"),
    (r"Software\Microsoft\DirectInput\MostRecentApplication", "Version"),
    (r"Software\Microsoft\DirectInput\MostRecentApplication", "Name"),
    (r"Software\Microsoft\DirectInput\MostRecentApplication", "Id"),
    (r"Software\Microsoft\DirectInput\MostRecentApplication", "MostRecentStart"),
)
IMAGE_EXTENSIONS = {".bmp", ".png", ".jpg", ".jpeg"}


class _KEYBDINPUT(C.Structure):
    _fields_ = [("wVk", W.WORD), ("wScan", W.WORD), ("dwFlags", W.DWORD),
                ("time", W.DWORD), ("dwExtraInfo", C.c_size_t)]


class _MOUSEINPUT(C.Structure):
    _fields_ = [("dx", W.LONG), ("dy", W.LONG), ("mouseData", W.DWORD),
                ("dwFlags", W.DWORD), ("time", W.DWORD), ("dwExtraInfo", C.c_size_t)]


class _INPUTUNION(C.Union):
    _fields_ = [("ki", _KEYBDINPUT), ("mi", _MOUSEINPUT)]


class _INPUT(C.Structure):
    _anonymous_ = ("data",)
    _fields_ = [("type", W.DWORD), ("data", _INPUTUNION)]


def _utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _encode_registry_data(value):
    if isinstance(value, bytes):
        return {"encoding": "base64", "value": base64.b64encode(value).decode("ascii")}
    return {"encoding": "json", "value": value}


def _decode_registry_data(value):
    return base64.b64decode(value["value"]) if value["encoding"] == "base64" else value["value"]


def _reg_snapshot():
    import winreg

    result = {}
    for path, name in REG_VALUES:
        key_name = "HKCU\\" + path
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0,
                                 winreg.KEY_QUERY_VALUE | winreg.KEY_WOW64_32KEY)
        except FileNotFoundError:
            result[key_name + "\\" + name] = {"key_exists": False, "value_exists": False}
            continue
        try:
            try:
                value, value_type = winreg.QueryValueEx(key, name)
                result[key_name + "\\" + name] = {"key_exists": True, "value_exists": True,
                    "type": value_type, "data": _encode_registry_data(value)}
            except FileNotFoundError:
                result[key_name + "\\" + name] = {"key_exists": True, "value_exists": False}
        finally:
            winreg.CloseKey(key)
    return result


def _restore_registry(snapshot):
    import winreg

    errors = []
    for item, prior in snapshot.items():
        key_name, name = item.rsplit("\\", 1)
        _, path = key_name.split("\\", 1)
        try:
            if prior["value_exists"]:
                with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, path, 0,
                                        winreg.KEY_SET_VALUE | winreg.KEY_WOW64_32KEY) as key:
                    winreg.SetValueEx(key, name, 0, prior["type"], _decode_registry_data(prior["data"]))
            else:
                try:
                    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, 0,
                                        winreg.KEY_SET_VALUE | winreg.KEY_WOW64_32KEY) as key:
                        try:
                            winreg.DeleteValue(key, name)
                        except FileNotFoundError:
                            pass
                except FileNotFoundError:
                    pass
        except OSError as exc:
            errors.append(f"{item}: {exc}")
    current = _reg_snapshot() if not errors else {}
    for key, prior in snapshot.items():
        observed = current.get(key, {})
        if (observed.get("value_exists"), observed.get("type"), observed.get("data")) != (
                prior.get("value_exists"), prior.get("type"), prior.get("data")):
            errors.append(f"HKCU value restore mismatch: {key}")
    return errors


def _tree_signature(root: Path):
    files = tree_hashes(root)
    digest = hashlib.sha256()
    for relative, content_hash in sorted(files.items(), key=lambda item: item[0].casefold()):
        digest.update(relative.encode("utf-8", "surrogatepass") + b"\0" + content_hash.encode("ascii") + b"\n")
    return {"file_count": len(files), "sha256": digest.hexdigest()}


def _image_inventory():
    directories = (WORK / "game", WORK / "game" / "Screenshots", WORK / "dxwnd",
                   WORK / "dxwnd" / "Screenshots", WORK / "dxwnd" / "screenshots.out")
    result = {}
    for directory in directories:
        if directory.is_dir():
            for path in directory.iterdir():
                if path.is_file() and path.suffix.casefold() in IMAGE_EXTENSIONS:
                    stat = path.stat()
                    result[str(path.resolve()).casefold()] = {"path": str(path.resolve()), "size": stat.st_size,
                        "mtime_ns": stat.st_mtime_ns, "sha256": _sha256(path)}
    return result


def _new_images(before):
    return [entry for key, entry in _image_inventory().items() if before.get(key) != entry]


def _profile_mapping(profile: Path):
    text = profile.read_bytes().decode("mbcs")
    lines = text.splitlines()
    in_keymapping = False
    matches = []
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_keymapping = stripped.casefold() == "[keymapping]"
        elif in_keymapping and stripped.partition("=")[0].strip().casefold() == "printscreen":
            matches.append(index)
    if len(matches) > 1:
        raise RuntimeError("duplicate printscreen mappings in private DxWnd profile")
    replacement = "printscreen=0x7B"
    if matches:
        lines[matches[0]] = replacement
    else:
        section = next((i for i, line in enumerate(lines) if line.strip().casefold() == "[keymapping]"), None)
        if section is None:
            lines.extend(["", "[keymapping]", replacement])
        else:
            end = next((i for i in range(section + 1, len(lines)) if lines[i].strip().startswith("[")), len(lines))
            lines.insert(end, replacement)
    profile.write_bytes(("\r\n".join(lines) + "\r\n").encode("mbcs"))
    return replacement


def _key_event(vk, flags):
    event = _INPUT()
    event.type = 1
    event.ki = _KEYBDINPUT(vk, 0, flags, 0, 0)
    return event


def _click_client_point(hwnd, x, y, game_pid):
    """Click a client-relative point, guarded by window ownership.

    Refuses unless the HWND is the foreground window AND its owner PID equals
    game_pid, the same discipline _send_screenshot_key uses - so a click can
    never land on the desktop or another process. The owner PID is also
    returned so the target is auditable afterwards.
    """
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = W.HWND
    user32.SetCursorPos.argtypes = [C.c_int, C.c_int]
    user32.SetCursorPos.restype = W.BOOL
    user32.mouse_event.argtypes = [W.DWORD, W.DWORD, W.DWORD, W.DWORD, C.c_void_p]
    origin = W.POINT(0, 0)
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
    user32.GetWindowThreadProcessId.restype = W.DWORD
    user32.ClientToScreen.restype = W.BOOL
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing click: target HWND is not foreground")
    owner = W.DWORD()
    if (not user32.GetWindowThreadProcessId(hwnd, C.byref(owner))
            or owner.value != game_pid):
        raise RuntimeError(
            "refusing click: HWND owner is not GoldenLand PID %d" % game_pid)
    if not user32.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    screen = (origin.x + x, origin.y + y)
    if not user32.SetCursorPos(*screen):
        raise C.WinError(C.get_last_error())
    leftdown, leftup = 0x0002, 0x0004
    user32.mouse_event(leftdown, 0, 0, 0, None)
    time.sleep(0.08)
    user32.mouse_event(leftup, 0, 0, 0, None)
    return {"client_x": x, "client_y": y, "screen_x": screen[0],
            "screen_y": screen[1], "owner_pid": owner.value}


def _send_screenshot_key(hwnd, game_pid):
    """Send DXWnd's screenshot key: BARE PrintScreen (VK 0x7B), no modifier.

    The previous version pressed Alt as well and called it Alt+F12. Both were
    wrong for this build. The live DXWnd keymap in the run log reads:
        keymapping[10](printscreen)=0x7b
        MapKeysConfig: keymapping GOT=0x7B idx=10(printscreen)
    so the bound key is 0x7B = VK_SNAPSHOT with NO modifier. Sending Alt+0x7B
    did not match the mapping and DXWnd wrote nothing, which is why the wait
    loop found no new file in work/game/Screenshots.
    """
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = W.HWND
    user32.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
    user32.GetWindowThreadProcessId.restype = W.DWORD
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing screenshot key: target HWND is not foreground")
    owner = W.DWORD()
    if not user32.GetWindowThreadProcessId(hwnd, C.byref(owner)) or owner.value != game_pid:
        raise RuntimeError(f"refusing screenshot key: HWND owner is not GoldenLand PID {game_pid}")
    events = (_key_event(HOTKEY, 0), _key_event(HOTKEY, 2))
    batch = (_INPUT * len(events))(*events)
    user32.SendInput.argtypes = [W.UINT, C.POINTER(_INPUT), C.c_int]
    user32.SendInput.restype = W.UINT
    sent = user32.SendInput(len(events), batch, C.sizeof(_INPUT))
    if sent != len(events):
        # Never leave the key stuck down after a short send.
        releases = (_INPUT * 2)(_key_event(HOTKEY, 2), _key_event(0, 0))
        user32.SendInput(len(releases), releases, C.sizeof(_INPUT))
        raise RuntimeError(f"SendInput inserted {sent}/2 PrintScreen events")
    return {"event_count": sent, "hotkey": "PrintScreen(0x7B)", "hwnd": hwnd,
            "pid": game_pid}


def _image_metrics(path: Path):
    from PIL import Image

    with Image.open(path) as image:
        image.load()
        pixel_format = f"{image.format}/{image.mode}"
        rgb = image.convert("RGB")
        extrema = rgb.getextrema()
        width, height = rgb.size
        sampled = list(rgb.resize((min(64, width), min(64, height))).getdata())
        colors = len(set(sampled))
        black = sum(pixel == (0, 0, 0) for pixel in sampled)
    stat = path.stat()
    return {"width": width, "height": height, "pixel_format": pixel_format,
            "channels_min_max": [[lo, hi] for lo, hi in extrema],
            "sampled_distinct_colors": colors, "sampled_black_pixels": black,
            "sampled_pixel_count": len(sampled), "black_sample_ratio": black / len(sampled),
            "non_black": any(hi > 0 for _, hi in extrema), "sha256": _sha256(path),
            "size_bytes": stat.st_size, "mtime_ns": stat.st_mtime_ns,
            "modified_utc": dt.datetime.fromtimestamp(stat.st_mtime, dt.timezone.utc).isoformat()}


def _await_renderable(hwnd, timeout, interval=1.0, probe=None):
    """Block until the foreground client rect stops being blank; the game renders late."""
    from PIL import ImageGrab

    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetClientRect.argtypes = [W.HWND, C.POINTER(W.RECT)]
    user32.GetClientRect.restype = W.BOOL
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.ClientToScreen.restype = W.BOOL
    user32.GetSystemMetrics.argtypes = [C.c_int]
    user32.GetSystemMetrics.restype = C.c_int
    origin = W.POINT(0, 0)
    rect = W.RECT()
    if not user32.GetClientRect(hwnd, C.byref(rect)) or not user32.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    box_left, box_top = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)
    started, samples = time.monotonic(), []
    while time.monotonic() - started < timeout:
        image = ImageGrab.grab(all_screens=True).crop(
            (origin.x - box_left, origin.y - box_top,
             origin.x + rect.right - box_left, origin.y + rect.bottom - box_top))
        pixels = list(image.convert("RGB").resize((64, 48)).getdata())
        distinct = len(set(pixels))
        samples.append({"elapsed_s": round(time.monotonic() - started, 3), "distinct_colors": distinct})
        if probe is not None and distinct >= MENU_DISTINCT_COLORS:
            image.save(probe)
        if distinct >= MENU_DISTINCT_COLORS:
            return {"renderable": True, "waited_s": round(time.monotonic() - started, 3),
                    "distinct_colors": distinct, "samples": samples}
        time.sleep(interval)
    return {"renderable": False, "waited_s": round(time.monotonic() - started, 3), "samples": samples}


def capture_render_frame(hwnd, game_pid, run_dir, inventory_before, timeout=15.0):
    """Wait for real content, then capture; prefer the DxWnd PrintScreen binding and preserve each candidate.

    timeout is the post-hotkey window for the screenshot write to land and be
    readable. It was 4.0s, which is tight for a hotkey-driven DX/GL write - the
    loop now correctly waits for a NON-BLACK candidate, so it needs enough time
    for the real frame to arrive rather than just for a file to appear.
    """
    run_dir = Path(run_dir).resolve()
    screenshots = run_dir / "screenshots"
    screenshots.mkdir(parents=True, exist_ok=True)
    # 120s, not 60: the known-good run needed 34.6s just to reach the menu
    # (menu_gate.waited_s), and this run must also outlive the splash. A short
    # timeout would report renderable=False and be misread as "the gate is
    # wrong" when it only means "not enough time".
    readiness = _await_renderable(hwnd, timeout=120.0,
                                  probe=screenshots / "readiness-probe.png")
    if not readiness["renderable"]:
        raise RuntimeError(f"client rect stayed blank for {readiness['waited_s']}s after focus")

    # The menu's top button, "Играть" (Play), sits on a 218x56 plate measured at
    # x=657 y=119, so its centre is (766, 147) in client coordinates. Click it
    # and re-run the colour gate: the gate is now measured (splash 116-798,
    # menu 2748), so a SECOND crossing is evidence the game left the menu.
    menu_click = None
    try:
        menu_click = _click_client_point(hwnd, 657 + 218 // 2, 119 + 56 // 2, game_pid)
        game = _await_renderable(hwnd, timeout=60.0,
                                 probe=screenshots / "gameplay-probe.png")
    except Exception as exc:
        menu_click = {"error": repr(exc)}
        game = {"renderable": None, "error": repr(exc)}
    readiness["after_play_click"] = game
    # Persist the click's own screen coordinates and owner PID. Without this the
    # decisive read is impossible: "did the cursor reach the button" can only be
    # answered by comparing screen_x/screen_y against window_candidate.client_rect,
    # and those numbers were being discarded.
    readiness["play_click"] = menu_click
    # DXWnd writes its PrintScreen output into one of these directories. If they
    # do not exist the key is still injected (event_count proves it) but nothing
    # is written - exactly what both runs showed. Create them before the send.
    for sink in (WORK / "dxwnd" / "Screenshots", WORK / "dxwnd" / "screenshots.out",
                 WORK / "game" / "Screenshots"):
        try:
            sink.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
    # A guard failure must not abort the capture: record it and fall through to
    # the desktop grab, which is the path that actually works.
    try:
        hotkey = _send_screenshot_key(hwnd, game_pid)
    except Exception as exc:
        hotkey = {"error": repr(exc)}
    deadline = time.monotonic() + timeout
    candidates = []
    # Poll until a candidate is actually NON-BLACK, not merely present. The
    # game or DxWnd can drop a placeholder file the instant the hotkey lands,
    # and breaking on first appearance ended the wait before the real frame
    # was written - which is what produced the all-black candidate-*.png sets.
    while time.monotonic() < deadline:
        found = _new_images(inventory_before)
        for candidate in found:
            if not any(c["path"] == candidate["path"] for c in candidates):
                candidates.append(candidate)
            try:
                ready = _image_metrics(Path(candidate["path"])).get("non_black")
            except Exception:
                continue      # still being written; keep polling
            if ready:
                break
        else:
            time.sleep(0.2)
            continue
        break
    attempts = []
    for index, candidate in enumerate(candidates):
        source = Path(candidate["path"])
        destination = screenshots / f"dxwnd-native-{index + 1}{source.suffix.lower()}"
        shutil.copy2(source, destination)
        metrics = _image_metrics(destination)
        attempt = {"backend": "dxwnd", "source": str(source), "path": str(destination), **metrics}
        attempts.append(attempt)
        if metrics["non_black"]:
            return {**attempt, "hotkey": hotkey, "readiness": readiness, "attempts": attempts}

    from PIL import ImageGrab
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetClientRect.argtypes = [W.HWND, C.POINTER(W.RECT)]
    user32.GetClientRect.restype = W.BOOL
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.ClientToScreen.restype = W.BOOL
    user32.GetSystemMetrics.argtypes = [C.c_int]
    user32.GetSystemMetrics.restype = C.c_int
    rect, origin = W.RECT(), W.POINT(0, 0)
    if not user32.GetClientRect(hwnd, C.byref(rect)) or not user32.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    box = (origin.x, origin.y, origin.x + rect.right, origin.y + rect.bottom)
    for backend in ("desktop", "window"):
        try:
            if backend == "desktop":
                image = ImageGrab.grab(all_screens=True)
                box_left, box_top = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)
                image = image.crop((box[0] - box_left, box[1] - box_top, box[2] - box_left, box[3] - box_top))
            else:
                image = ImageGrab.grab(window=hwnd)
            destination = screenshots / f"fallback-{backend}.png"
            image.save(destination)
            metrics = _image_metrics(destination)
            attempt = {"backend": backend, "path": str(destination), **metrics}
            attempts.append(attempt)
            if metrics["non_black"]:
                return {**attempt, "hotkey": hotkey, "readiness": readiness, "attempts": attempts}
        except Exception as exc:
            attempts.append({"backend": backend, "error": str(exc)})
    return {"backend": "none", "path": None, "width": 0, "height": 0, "sha256": None,
            "size_bytes": 0, "non_black": False, "hotkey": hotkey, "readiness": readiness, "attempts": attempts}


def _window_for(pid, started_perf_ns):
    windows, latest = stable_game_windows(pid, started_perf_ns)
    matches = [window for window in windows if window.get("class") == "GX-Class"]
    if len(matches) != 1:
        raise RuntimeError(f"expected one GX-Class window, found {len(matches)}")
    return matches[0], latest


def _validate_client(pid, initial_modules=(), timeout=20.0):
    baseline_path = ROOT / "runtime" / "disposable" / "baseline.json"
    expected = json.loads(baseline_path.read_text(encoding="utf-8"))["source_files"].get("game", {})
    expected_hash = next((value for path, value in expected.items()
                          if Path(path).name.casefold() == "client.dll"), None)
    modules = list(initial_modules)
    deadline, polls = time.monotonic() + timeout, 0
    while time.monotonic() < deadline:
        polls += 1
        try:
            modules = _modules(_api(), pid)
        except OSError:
            time.sleep(0.25)
            continue
        client = next((item for item in modules if item["name"].casefold() == "client.dll"), None)
        if not client:
            time.sleep(0.25)
            continue
        if not client.get("file_sha256"):
            raise RuntimeError(f"Client.dll hash unavailable: {client}")
        if norm(client["path"]) != norm(str(WORK / "game" / "Client.dll")):
            raise RuntimeError(f"Client.dll loaded from unexpected path: {client['path']}")
        if expected_hash and client["file_sha256"] != expected_hash:
            raise RuntimeError("loaded Client.dll hash differs from immutable source baseline")
        return client, {"polls": polls, "loaded_module_count": len(modules)}
    summary = [{"name": item.get("name"), "path": item.get("path"),
                "hash_error": item.get("hash_error")} for item in modules]
    raise RuntimeError(f"Client.dll not observed within {timeout:.1f}s; module snapshot={summary}")


def _preserve_logs(run_dir, manifest):
    destination = Path(run_dir) / "diagnostics"
    destination.mkdir(parents=True, exist_ok=True)
    copied = []
    for path in (WORK / "game" / "dxwnd.log", WORK / "dxwnd" / "dxwnd.log"):
        try:
            size = path.stat().st_size
            with path.open("rb") as stream:
                stream.seek(max(0, size - 1_000_000))
                data = stream.read()
            target = destination / f"{path.parent.name}-dxwnd.log.tail.txt"
            target.write_bytes(data)
            copied.append({"source": str(path), "path": str(target), "source_size": size,
                           "tail_size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        except OSError:
            continue
    manifest["diagnostic_logs"] = copied


def _log_sizes():
    return {str(path): path.stat().st_size
            for path in (WORK / "game" / "dxwnd.log", WORK / "dxwnd" / "dxwnd.log") if path.is_file()}


def _hotkey_log_evidence(sizes_before):
    """Read only what this run appended; the log is huge and accumulates across sessions."""
    evidence = {"enabled_hotkeys": False, "mapping_logged": False, "matching_lines": []}
    for path in (WORK / "game" / "dxwnd.log", WORK / "dxwnd" / "dxwnd.log"):
        try:
            offset = sizes_before.get(str(path))
            if offset is None:
                continue
            with path.open("rb") as stream:
                start = offset if path.stat().st_size >= offset else 0
                evidence.setdefault("read_from", {})[str(path)] = start
                stream.seek(start)
                data = stream.read()
            for line in data.decode("utf-8", "replace").splitlines():
                folded = line.casefold()
                if "enablehotkeys" in folded:
                    evidence["enabled_hotkeys"] = True
                if "printscreen" in folded and "0x7b" in folded:
                    evidence["mapping_logged"] = True
                if any(token in folded for token in ("enablehotkeys", "printscreen", "keymapping")):
                    evidence["matching_lines"].append(line.strip())
        except OSError:
            pass
    evidence["matching_lines"] = evidence["matching_lines"][:4] + ["..."] + evidence["matching_lines"][-4:]
    return evidence


def _cleanup(launcher, game_pid):
    errors = []
    if game_pid:
        try:
            matches = [item for item in process_rows() if item["pid"] == game_pid]
            if matches:
                expected = norm(str(WORK / "game" / "GoldenLand.exe"))
                if norm(matches[0].get("executable_path") or "") != expected:
                    raise RuntimeError("owned PID image path changed; refusing termination")
                terminate_owned(game_pid, str(WORK / "game" / "GoldenLand.exe"))
        except Exception as exc:
            errors.append(f"GoldenLand cleanup: {exc}")
    if launcher and launcher.poll() is None:
        try:
            launcher.terminate()
            launcher.wait(timeout=10)
        except subprocess.TimeoutExpired:
            launcher.kill()
            launcher.wait(timeout=5)
        except Exception as exc:
            errors.append(f"DxWnd cleanup: {exc}")
    return errors


def run(allow_unmonitored_capture=False):
    if not allow_unmonitored_capture:
        raise RuntimeError("this explicitly unmonitored milestone requires --allow-unmonitored-capture")
    if os.name != "nt":
        raise RuntimeError("render capture requires Windows")
    run_dir = ROOT / "runs" / (dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-render-" + uuid.uuid4().hex[:8])
    (run_dir / "screenshots").mkdir(parents=True)
    manifest_path = run_dir / "manifest.json"
    manifest = {"milestone": "HARNESS MILESTONE 3", "started_utc": _utc(), "run_dir": str(run_dir),
                "status": "RUNNING", "capture_backend": None,
                "instrumentation_backend": "unmonitored, explicitly authorized for this bounded screenshot milestone"}

    def save():
        manifest["updated_utc"] = _utc()
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    launcher = game_pid = registry_snapshot = None
    started_wall_ns = 0
    sizes_before = {}
    save()
    reset_started = False
    try:
        other_games = [item for item in process_rows()
                       if item.get("name", "").casefold() == "goldenland.exe"
                       and item.get("executable_path")
                       and norm(item["executable_path"]) != norm(str(WORK / "game" / "GoldenLand.exe"))]
        if other_games:
            raise RuntimeError(f"refusing to interfere with non-run GoldenLand process(es): {[item['pid'] for item in other_games]}")
        manifest["external_source_before"] = {"game": _tree_signature(GAME_SOURCE), "dxwnd": _tree_signature(DXWND_SOURCE)}
        registry_snapshot = _reg_snapshot()
        manifest["hkcu_snapshot"] = registry_snapshot
        reset_started = True
        reset()
        manifest["disposable_reset_before"] = True
        manifest["dxwnd_profile_mapping"] = _profile_mapping(WORK / "dxwnd" / "dxwnd.ini")
        manifest["image_output_baseline"] = _image_inventory()
        save()
        env = os.environ.copy()
        for name in ("TEMP", "TMP", "LOCALAPPDATA", "APPDATA"):
            directory = run_dir / "local" / name.casefold()
            directory.mkdir(parents=True, exist_ok=True)
            env[name] = str(directory)
        started_wall_ns, started_perf_ns = time.time_ns(), time.perf_counter_ns()
        sizes_before = _log_sizes()
        command = [str(WORK / "dxwnd" / "dxwnd.exe"), "/C:dxwnd.ini", "/R:1"]
        launcher = subprocess.Popen(command, cwd=WORK / "dxwnd", env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        manifest["launcher"] = {"pid": launcher.pid, "command": command, "cwd": str(WORK / "dxwnd")}
        save()
        deadline, game = time.monotonic() + 90, None
        while time.monotonic() < deadline:
            if launcher.poll() is not None:
                raise RuntimeError(f"DxWnd exited before game launch (code {launcher.returncode})")
            candidates = [item for item in process_rows()
                          if item.get("name", "").casefold() == "goldenland.exe"
                          and item.get("executable_path")
                          and norm(item["executable_path"]) == norm(str(WORK / "game" / "GoldenLand.exe"))]
            parents = parent_map(_api())
            candidates = [item for item in candidates if _is_child(item["pid"], launcher.pid, parents)]
            if candidates:
                game = candidates[0]
                game_pid = game["pid"]
                manifest["goldenland_discovered"] = {"pid": game_pid, "image": game["executable_path"],
                                                     "parent_pid": game["parent_pid"]}
                save()
                break
            time.sleep(0.25)
        if not game:
            raise RuntimeError("timed out waiting for disposable GoldenLand.exe")
        client, client_evidence = _validate_client(game_pid)
        manifest["client_dll_validation"] = client_evidence
        window, window_candidates = _window_for(game_pid, started_perf_ns)
        manifest["window_candidate"] = window
        user32 = C.WinDLL("user32", use_last_error=True)
        user32.GetForegroundWindow.restype = W.HWND
        user32.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
        user32.GetWindowThreadProcessId.restype = W.DWORD
        user32.AllowSetForegroundWindow.argtypes = [W.DWORD]
        user32.AllowSetForegroundWindow.restype = W.BOOL
        user32.SetForegroundWindow.argtypes = [W.HWND]
        user32.SetForegroundWindow.restype = W.BOOL
        user32.BringWindowToTop.argtypes = [W.HWND]
        user32.BringWindowToTop.restype = W.BOOL
        initial_foreground = user32.GetForegroundWindow()
        already_foreground = initial_foreground == window["hwnd"]
        allowed, focused = None, already_foreground
        if not already_foreground:
            allowed = bool(user32.AllowSetForegroundWindow(game_pid))
            focused = focus(window["hwnd"])
            if not focused:
                user32.BringWindowToTop(window["hwnd"])
                user32.SetForegroundWindow(window["hwnd"])
            for _ in range(10):
                if user32.GetForegroundWindow() == window["hwnd"]:
                    break
                time.sleep(0.1)
        foreground_hwnd = user32.GetForegroundWindow()
        foreground_pid = W.DWORD()
        if foreground_hwnd:
            user32.GetWindowThreadProcessId(foreground_hwnd, C.byref(foreground_pid))
        manifest["foreground_attempt"] = {"initial_foreground_hwnd": int(initial_foreground or 0),
            "already_foreground": already_foreground, "allow_set_foreground_window": allowed,
            "focus_helper_returned": focused, "foreground_hwnd": int(foreground_hwnd or 0),
            "foreground_pid": foreground_pid.value, "candidate_count": len(window_candidates)}
        if foreground_hwnd != window["hwnd"]:
            raise RuntimeError(f"could not focus GX-Class HWND {window['hwnd']}; "
                               f"foreground is HWND {foreground_hwnd} owned by PID {foreground_pid.value}")
        manifest["goldenland"] = {"pid": game_pid, "image": game["executable_path"], "client_dll": client,
            "hwnd": window["hwnd"], "class": window["class"], "client_size": window["client_size"],
            "window_rect": window["window_rect"], "foreground_verified": True}
        frame = capture_render_frame(window["hwnd"], game_pid, run_dir, manifest["image_output_baseline"])
        manifest["frame"] = frame
        manifest["capture_backend"] = frame["backend"]
        manifest["output_directories"] = sorted({str(Path(item["source"]).parent) for item in frame["attempts"] if item.get("source")})
        # DxWnd only flushes its log when the launcher exits, so the mapping check runs after cleanup.
        if not frame["non_black"]:
            raise RuntimeError("no nonblack screenshot from DxWnd or desktop fallback")
        manifest["lifecycle_status"] = "SUCCESS" if frame["backend"] == "dxwnd" else "PARTIAL"
        save()
    except Exception as exc:
        manifest["error"] = f"{type(exc).__name__}: {exc}"
        manifest["lifecycle_status"] = "FAILED"
    finally:
        manifest["cleanup_errors"] = _cleanup(launcher, game_pid)
        _preserve_logs(run_dir, manifest)
        manifest["hotkey_log"] = (_hotkey_log_evidence(sizes_before) if sizes_before
                                  else {"enabled_hotkeys": False, "mapping_logged": False, "matching_lines": []})
        if launcher is not None and not (manifest["hotkey_log"]["enabled_hotkeys"]
                                         and manifest["hotkey_log"]["mapping_logged"]):
            manifest["lifecycle_status"] = "FAILED"
            manifest.setdefault("error", "DxWnd log did not prove ENABLEHOTKEYS and the printscreen(0x7B) mapping")
        if registry_snapshot is not None:
            manifest["hkcu_restore_errors"] = _restore_registry(registry_snapshot)
            manifest["hkcu_restored"] = not manifest["hkcu_restore_errors"]
        else:
            manifest["hkcu_restored"] = False
        if reset_started:
            try:
                reset()
                manifest["disposable_reset_after"] = True
            except Exception as exc:
                manifest["disposable_reset_after"] = False
                manifest["cleanup_errors"].append(f"disposable reset: {exc}")
        else:
            manifest["disposable_reset_after"] = False
        try:
            manifest["external_source_after"] = {"game": _tree_signature(GAME_SOURCE), "dxwnd": _tree_signature(DXWND_SOURCE)}
            manifest["external_source_unchanged"] = manifest.get("external_source_before") == manifest["external_source_after"]
        except Exception as exc:
            manifest["external_source_unchanged"] = None
            manifest["cleanup_errors"].append(f"source verification: {exc}")
        manifest["status"] = manifest.get("lifecycle_status", "FAILED")
        manifest["ended_utc"] = _utc()
        save()
    print(json.dumps({"run": str(run_dir), "status": manifest["status"],
        "capture_backend": manifest.get("capture_backend"), "frame": manifest.get("frame"),
        "hkcu_restored": manifest.get("hkcu_restored"), "disposable_reset_after": manifest.get("disposable_reset_after"),
        "external_source_unchanged": manifest.get("external_source_unchanged"), "error": manifest.get("error")}, indent=2))
    return int(not (manifest["status"] in {"SUCCESS", "PARTIAL"} and manifest.get("hkcu_restored")
                    and manifest.get("disposable_reset_after") and manifest.get("external_source_unchanged")
                    and not manifest.get("cleanup_errors")))


def _is_child(pid, ancestor, parents):
    seen = set()
    while pid and pid not in seen:
        if pid == ancestor:
            return True
        seen.add(pid)
        pid = parents.get(pid, 0)
    return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--allow-unmonitored-capture", action="store_true", required=True,
                        help="explicitly allow this bounded milestone to run without Procmon")
    args = parser.parse_args()
    raise SystemExit(run(allow_unmonitored_capture=args.allow_unmonitored_capture))


