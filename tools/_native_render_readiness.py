"""Bounded readiness probe: does the disposable GoldenLand window render unattended, and what input advances it?

Launches the project-local disposable DXWnd/game, focuses the GX-Class window, then samples the
client-rect crop on a timeline. Records only render observations and input acknowledgements; it does
not classify gameplay state. Writes everything under runs/<id>/ and restores the disposable tree.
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
from automation.goldenctl import _api, _modules, process_rows
from automation.lifecycle import focus, norm, parent_map, stable_game_windows, terminate_owned
from automation.render_capture import _key_event, _profile_mapping, _validate_client, _is_child

VK = {"ESC": 0x1B, "ENTER": 0x0D, "SPACE": 0x20, "F1": 0x70}
MIRROR_KEYS = ("VK_MIRROR", "VK_EXTENDED")


def _utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _send_key(vk):
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
    user32.SendInput.restype = W.UINT
    from automation.render_capture import _INPUT

    events = (_key_event(vk, 0), _key_event(vk, 2))
    batch = (_INPUT * len(events))(*events)
    sent = user32.SendInput(len(events), batch, C.sizeof(_INPUT))
    if sent != len(events):
        raise RuntimeError(f"SendInput inserted {sent}/{len(events)} events for vk=0x{vk:02X}")
    return {"vk": f"0x{vk:02X}", "events": sent}


def _client_box(hwnd):
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetClientRect.argtypes = [W.HWND, C.POINTER(W.RECT)]
    user32.GetClientRect.restype = W.BOOL
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.ClientToScreen.restype = W.BOOL
    rect, origin = W.RECT(), W.POINT(0, 0)
    if not user32.GetClientRect(hwnd, C.byref(rect)) or not user32.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    return origin.x, origin.y, rect.right, rect.bottom


def _sample(hwnd, path):
    from PIL import ImageGrab

    left, top, width, height = _client_box(hwnd)
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetSystemMetrics.argtypes = [C.c_int]
    user32.GetSystemMetrics.restype = C.c_int
    box_left, box_top = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)
    image = ImageGrab.grab(all_screens=True).crop(
        (left - box_left, top - box_top, left + width - box_left, top + height - box_top))
    image.save(path)
    rgb = image.convert("RGB")
    probe = rgb.resize((64, 48))
    pixels = list(probe.getdata())
    black = sum(pixel == (0, 0, 0) for pixel in pixels)
    colors = len(set(pixels))
    bright = [max(pixel) for pixel in pixels]
    return {"path": str(path), "client_rect": [left, top, width, height],
            "sampled_pixels": len(pixels), "distinct_colors": colors,
            "black_ratio": black / len(pixels), "max_channel": max(bright),
            "mean_channel": sum(bright) / len(bright), "blank": colors <= 2}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observe-seconds", type=float, default=75.0)
    parser.add_argument("--sample-interval", type=float, default=3.0)
    parser.add_argument("--then-key", default="ENTER", choices=sorted(VK))
    parser.add_argument("--after-key-seconds", type=float, default=45.0)
    args = parser.parse_args()

    run_dir = ROOT / "runs" / (dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
                               + "-readiness-" + uuid.uuid4().hex[:8])
    (run_dir / "screenshots").mkdir(parents=True)
    manifest = {"kind": "render-readiness", "started_utc": _utc(), "run_dir": str(run_dir),
                "observation": "client-rect render timeline; blank means <=2 distinct sampled colors",
                "samples": [], "inputs": [], "phases": {}}
    save = lambda: (manifest.update(updated_utc=_utc()),
                    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8"))
    save()

    launcher = game_pid = None
    try:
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
        manifest["launcher_pid"] = launcher.pid
        save()

        game = None
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            parents = parent_map(_api())
            candidates = [row for row in process_rows()
                          if row["name"].casefold() == "goldenland.exe"
                          and row.get("executable_path")
                          and norm(row["executable_path"]) == norm(str(WORK / "game" / "GoldenLand.exe"))
                          and _is_child(row["pid"], launcher.pid, parents)]
            if candidates:
                game = candidates[0]
                break
            time.sleep(0.25)
        if not game:
            raise RuntimeError("timed out waiting for disposable GoldenLand.exe")
        game_pid = game["pid"]
        client, client_evidence = _validate_client(game_pid)
        manifest["goldenland"] = {"pid": game_pid, "image": game["executable_path"],
                                  "client_dll": client, "validation": client_evidence}
        windows, _ = stable_game_windows(game_pid, int(started * 1e9))
        matches = [w for w in windows if w.get("class") == "GX-Class"]
        if len(matches) != 1:
            raise RuntimeError(f"expected one GX-Class window, found {len(matches)}")
        window = matches[0]
        manifest["window"] = {"hwnd": window["hwnd"], "title": window["title"],
                              "class": window["class"], "client_size": window["client_size"]}
        if not focus(window["hwnd"]):
            raise RuntimeError("could not focus the GX-Class window")
        manifest["focused"] = True
        save()

        def observe(seconds, phase):
            manifest["phases"][phase] = {"seconds": seconds, "started_utc": _utc()}
            end = time.monotonic() + seconds
            index = 0
            while time.monotonic() < end:
                index += 1
                target = run_dir / "screenshots" / f"{phase}-{index:03d}.png"
                sample = _sample(window["hwnd"], target)
                sample.update(phase=phase, utc=_utc(),
                              monotonic_s=round(time.perf_counter() - started, 3))
                manifest["samples"].append(sample)
                save()
                print(json.dumps({k: sample[k] for k in
                                  ("phase", "monotonic_s", "distinct_colors", "black_ratio", "max_channel")}),
                      flush=True)
                time.sleep(args.sample_interval)

        observe(args.observe_seconds, "baseline")
        first_nonblank = next((s for s in manifest["samples"] if not s["blank"]), None)
        manifest["phases"]["baseline"]["nonblank_observed"] = bool(first_nonblank)
        if first_nonblank is None:
            manifest["inputs"].append({"key": args.then_key, "utc": _utc(),
                                       "_send": _send_key(VK[args.then_key])})
            save()
            observe(args.after_key_seconds, "after-key")
        manifest["result"] = {
            "nonblank_sample": next((s["path"] for s in manifest["samples"] if not s["blank"]), None),
            "samples": len(manifest["samples"]),
            "inputs_sent": len(manifest["inputs"]),
        }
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