"""Bounded GoldenLand GUI-input runner that records frame changes.

Launches the project-local disposable DXWnd/game and focuses the GX-Class window.
Optionally starts clicking the client center only after the content-ready gate,
then clicks every 0.25 s until the main-menu visual gate. Point clicks use the
verified move-and-hold sequence. An optional bounded interactive hold keeps the
owned game available until it closes. Cleanup restores HKCU and the disposable
tree.
"""
from __future__ import annotations

import argparse
import ctypes as C
import ctypes.wintypes as W
import datetime as dt
import hashlib
import json
import os
import struct
import subprocess
import shutil
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation.disposable import ROOT, WORK, reset
from automation.goldenctl import _api, process_rows
from automation import game_command
from automation.input_gate import ForegroundRefused
from automation.lifecycle import focus, norm, parent_map, stable_game_windows, terminate_owned
from automation.native_pointer import NativePointer
from automation.render_capture import (_INPUT, _is_child, _key_event, _profile_mapping,
                                       _reg_snapshot, _restore_registry, _validate_client)

VK = {"0": 0x30, "1": 0x31, "2": 0x32, "3": 0x33, "4": 0x34,
      "5": 0x35, "6": 0x36, "7": 0x37, "8": 0x38, "9": 0x39,
      "ESC": 0x1B, "ENTER": 0x0D, "SPACE": 0x20, "UP": 0x26, "DOWN": 0x28,
      "LEFT": 0x25, "RIGHT": 0x27, "F1": 0x70, "F5": 0x74, "TAB": 0x09, "I": 0x49}
VK_SHIFTED = {"UP": 0x38, "DOWN": 0x50, "LEFT": 0x4B, "RIGHT": 0x4D, "ENTER": 0x1C, "SPACE": 0x1E}

BURST_COUNT_LIMIT = 15
BURST_RATE_HZ = 3.0
INTERACTIVE_SESSION_MAX_SECONDS = 1800.0



def _burst_plan(count=BURST_COUNT_LIMIT, rate=BURST_RATE_HZ):
    """Plan one hover followed by exactly 15 dialogue-scroll clicks at 3 Hz."""
    if type(count) is not int or count != BURST_COUNT_LIMIT:
        raise ValueError(f"dialogue scroll requires exactly {BURST_COUNT_LIMIT} clicks")
    if rate <= 0 or rate > BURST_RATE_HZ:
        raise ValueError(f"burst rate must be > 0 and <= {BURST_RATE_HZ}")
    interval = 1.0 / rate
    return {"count": count, "rate_hz": rate, "interval_s": interval,
            "duration_s": interval * (count - 1)}


def _utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def _wait_for_window_close(is_alive, timeout_s, poll_s=0.25,
                           monotonic=time.monotonic, sleep=time.sleep):
    """Wait for an owned window to close, without exceeding a finite bound."""
    if timeout_s < 0:
        raise ValueError("interactive timeout must be non-negative")
    if poll_s <= 0:
        raise ValueError("poll interval must be positive")
    started = monotonic()
    deadline = started + timeout_s
    alive = bool(is_alive())
    while alive:
        remaining = deadline - monotonic()
        if remaining <= 0:
            break
        sleep(min(poll_s, remaining))
        alive = bool(is_alive())
    return {"window_closed": not alive, "timed_out": alive,
            "elapsed_s": round(max(0.0, monotonic() - started), 3)}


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
    pixels = probe.get_flattened_data()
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


SCANCODE = {"0": 0x0B, "1": 0x02, "2": 0x03, "3": 0x04, "4": 0x05,
            "5": 0x06, "6": 0x07, "7": 0x08, "8": 0x09, "9": 0x0A,
            "ESC": 0x01, "BACK": 0x0E, "TAB": 0x0F, "ENTER": 0x1C, "SPACE": 0x39,
            "A": 0x1E, "D": 0x20, "W": 0x11, "S": 0x1F,
            "Q": 0x10, "E": 0x12, "R": 0x13, "F": 0x21, "C": 0x2E, "X": 0x2D, "V": 0x2F,
            "UP": 0x48, "LEFT": 0x4B, "RIGHT": 0x4D, "DOWN": 0x50, "F1": 0x3B,
            "F5": 0x3F, "I": 0x17}
EXTENDED = {"UP", "LEFT", "RIGHT", "DOWN"}
# VK_UP alone panned the camera without KEYEVENTF_EXTENDEDKEY, so the extended flag stays off.


def _scan_event(code, up):
    """DirectInput reads a 256-byte scan-code buffer, so wVk must be 0 with KEYEVENTF_SCANCODE."""
    from automation.render_capture import _KEYBDINPUT

    item = _INPUT()
    item.type = 1
    item.ki = _KEYBDINPUT(0, code, 0x0008 | (0x0002 if up else 0x0000), 0, 0)
    return item


def _send_scan(name, count=1, hold=0.0):
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
    user32.SendInput.restype = W.UINT
    code = SCANCODE[name]
    sent = 0
    for _ in range(count):
        if hold:
            user32.SendInput(1, C.pointer(_scan_event(code, False)), C.sizeof(_INPUT))
            time.sleep(hold)
            user32.SendInput(1, C.pointer(_scan_event(code, True)), C.sizeof(_INPUT))
            sent += 2
            continue
        events = (_INPUT * 2)(_scan_event(code, False), _scan_event(code, True))
        sent += user32.SendInput(len(events), events, C.sizeof(_INPUT))
    if sent != count * 2:
        raise RuntimeError(f"SendInput inserted {sent}/{count * 2} scan events for {name}")
    return {"key": name, "scancode": f"0x{code:02X}", "events": sent, "count": count}


def _window_alive(hwnd):
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.IsWindow.argtypes = [W.HWND]
    user32.IsWindow.restype = W.BOOL
    return bool(user32.IsWindow(hwnd))

def _window_title(hwnd):
    """Current window title. The game may put the level name here."""
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetWindowTextLengthW.argtypes = [W.HWND]
    user32.GetWindowTextLengthW.restype = C.c_int
    user32.GetWindowTextW.argtypes = [W.HWND, W.LPWSTR, C.c_int]
    user32.GetWindowTextW.restype = C.c_int
    n = user32.GetWindowTextLengthW(hwnd)
    if n <= 0:
        return ""
    buf = C.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    return buf.value


def _send(name, count=1):
    """Send virtual-key down/up events, including top-row dialogue digits."""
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

def _click(hwnd, x=None, y=None):
    """Place the cursor directly and send one held click."""
    return _move_and_click(hwnd, x, y)


def _startup_click(hwnd, state, started):
    click_started_at = time.monotonic()
    sent = _move_and_click(hwnd, *state["client_point"])
    if (sent["down_events"], sent["up_events"]) != (1, 1):
        raise RuntimeError(f"incomplete startup mouse click: {sent}")
    elapsed = time.perf_counter() - started
    times = state["times"]
    times.append(elapsed)
    record = state["record"]
    record.update(count=len(times),
                  first_monotonic_s=round(times[0], 3),
                  last_monotonic_s=round(elapsed, 3),
                  move_events_total=record["move_events_total"] + sent["move_events"],
                  left_down_events_total=record["left_down_events_total"] + sent["down_events"],
                  left_up_events_total=record["left_up_events_total"] + sent["up_events"])
    if len(times) == 1:
        record["first_click_started_after_content_ready_s"] = round(
            click_started_at - state["content_ready_at"], 3)
        record["first_click_completed_after_content_ready_s"] = round(
            time.monotonic() - state["content_ready_at"], 3)
    state["next_click_at"] += state["interval_s"]
    now = time.monotonic()
    if state["next_click_at"] <= now:
        state["next_click_at"] = now + state["interval_s"]


def _wait_startup_clicks(hwnd, state, started, duration):
    if state is None:
        time.sleep(duration)
        return
    deadline = time.monotonic() + duration
    while time.monotonic() < deadline:
        now = time.monotonic()
        if now >= state["next_click_at"]:
            _startup_click(hwnd, state, started)
            continue
        time.sleep(min(deadline, state["next_click_at"]) - now)



def _move_and_click(hwnd, x, y, hold=0.35, steps=1):
    """Place from the actual cursor position, then send one held click."""
    return NativePointer(hwnd).click((x or 0, y or 0), hold=hold, steps=steps)

def _burst_click(hwnd, x, y, count=15, rate=BURST_RATE_HZ):
    """Hover once, then click at a fixed rate without resetting the cursor.

    This is for explicit dialogue scrolling only. State-gated reply selection
    must still click once and re-check the page; a burst can cross reply rows.
    """
    from automation.render_capture import _MOUSEINPUT

    plan = _burst_plan(count, rate)
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
    user32.SendInput.restype = W.UINT
    user32.GetForegroundWindow.restype = W.HWND
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.ClientToScreen.restype = W.BOOL
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing burst: target window is not foreground")
    origin = W.POINT(0, 0)
    if not user32.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    end = W.POINT(origin.x + x, origin.y + y)
    if not user32.SetCursorPos(end.x, end.y):
        raise C.WinError(C.get_last_error())
    time.sleep(0.2)

    def button(down):
        item = _INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(0, 0, 0, 0x0002 if down else 0x0004, 0, 0)
        return item

    times, down_total, up_total = [], 0, 0
    started = time.perf_counter()
    hold = 0.05
    for index in range(plan["count"]):
        if user32.GetForegroundWindow() != hwnd:
            raise RuntimeError("owned game lost foreground during burst")
        down = user32.SendInput(1, C.pointer(button(True)), C.sizeof(_INPUT))
        time.sleep(hold)
        up = user32.SendInput(1, C.pointer(button(False)), C.sizeof(_INPUT))
        if down != 1 or up != 1:
            raise RuntimeError(f"burst click {index + 1} incomplete: down={down} up={up}")
        down_total += down
        up_total += up
        times.append(round(time.perf_counter() - started, 3))
        if index + 1 < plan["count"]:
            remaining = plan["interval_s"] - (time.perf_counter() - started
                                              - index * plan["interval_s"])
            time.sleep(max(0.0, remaining))
    return {"key": "BURST", "screen_point": [end.x, end.y],
            "client_point": [x, y], "hover_events": 1, "move_events": 0,
            "down_events": down_total, "up_events": up_total,
            "hold_s": hold, "count": plan["count"], "rate_hz": plan["rate_hz"],
            "interval_s": round(plan["interval_s"], 4),
            "elapsed_s": round(time.perf_counter() - started, 3),
            "click_times_s": times}


def _double_click(hwnd, x, y, steps=6):
    """Move to a client point, then send two left clicks inside Windows' double-click time."""
    from automation.render_capture import _MOUSEINPUT

    user32 = C.WinDLL("user32", use_last_error=True)
    user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
    user32.SendInput.restype = W.UINT
    user32.GetForegroundWindow.restype = W.HWND
    user32.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user32.ClientToScreen.restype = W.BOOL
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing double-click: target window is not foreground")
    origin = W.POINT(0, 0)
    if not user32.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    start = W.POINT(origin.x + 8, origin.y + 8)
    end = W.POINT(origin.x + x, origin.y + y)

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
    for _ in range(steps):
        dx = (end.x - start.x) // steps
        dy = (end.y - start.y) // steps
        moved += user32.SendInput(1, C.pointer(move(dx, dy)), C.sizeof(_INPUT))
        time.sleep(0.08)
    if not user32.SetCursorPos(end.x, end.y):
        raise C.WinError(C.get_last_error())
    time.sleep(0.25)
    double_click_ms = C.c_uint()
    user32.GetDoubleClickTime.restype = W.UINT
    double_click_ms.value = user32.GetDoubleClickTime()
    gap = min(0.10, max(0.02, double_click_ms.value / 4000.0))
    counts = []
    counts.append(user32.SendInput(1, C.pointer(button(True)), C.sizeof(_INPUT)))
    time.sleep(0.04)
    counts.append(user32.SendInput(1, C.pointer(button(False)), C.sizeof(_INPUT)))
    time.sleep(gap)
    counts.append(user32.SendInput(1, C.pointer(button(True)), C.sizeof(_INPUT)))
    time.sleep(0.04)
    counts.append(user32.SendInput(1, C.pointer(button(False)), C.sizeof(_INPUT)))
    if counts != [1, 1, 1, 1]:
        raise RuntimeError(f"SendInput double-click sequence incomplete: {counts}")
    return {"key": "DOUBLE", "screen_point": [end.x, end.y],
            "client_point": [x, y], "move_events": moved,
            "button_events": counts, "double_click_time_ms": double_click_ms.value,
            "click_down_interval_ms": round((0.04 + gap) * 1000, 1)}


def _hover(hwnd, x, y, seconds=8.0):
    """Place directly on a client point and verify that the cursor stays there."""
    return NativePointer(hwnd).hover((x, y), seconds=seconds)


def _npc_head(image, center=None, radius=90, exclude_left=80):
    """Locate Zemfira's magenta top and return the head point above it.

    Native dialogue needs a click on the character sprite, and the sprite
    drifts as the hero walks and as a removed member re-joins. The magenta
    signature (r>150, b>110, g<110, r-g>60, b-g>40) identifies her clothing
    and not the party-portrait frame, the hero, or the green villagers.
    Returns (x, y, hits) or (None, None, 0) when no pixel matches.
    """
    width, height = image.size
    left, right = exclude_left, width
    top, bottom = 0, height
    if center is not None:
        cx, cy = center
        left = max(exclude_left, cx - radius)
        right = min(width, cx + radius)
        top = max(0, cy - radius)
        bottom = min(height, cy + radius)
    points = []
    for y in range(top, bottom):
        for x in range(left, right):
            r, g, b = image.getpixel((x, y))
            if r > 150 and b > 110 and g < 110 and r - g > 60 and b - g > 40:
                points.append((x, y))
    if len(points) < 8:
        return None, None, len(points)
    points.sort(key=lambda p: p[1])
    head_band = points[: max(3, len(points) // 6)]
    # Click the sprite's body centroid: a point above the head resolves to
    # ground and the game walks the hero instead of opening the dialogue.
    head_x = sum(p[0] for p in points) // len(points)
    head_y = sum(p[1] for p in points) // len(points)
    return head_x, max(head_y, 0), len(points)


def _scan_process(handle, needle, max_hits=200):
    """Return addresses where `needle` appears in committed readable regions."""
    k = C.WinDLL("kernel32", use_last_error=True)
    k.VirtualQueryEx.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t]
    k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t,
                                    C.POINTER(C.c_size_t)]
    k.ReadProcessMemory.restype = W.BOOL

    class MBI(C.Structure):
        _fields_ = [("BaseAddress", C.c_void_p), ("AllocationBase", C.c_void_p),
                    ("AllocationProtect", W.DWORD), ("PartitionId", W.WORD),
                    ("RegionSize", C.c_size_t), ("State", W.DWORD),
                    ("Protect", W.DWORD), ("Type", W.DWORD)]

    found = []
    address = 0
    chunks = 0
    while address < 0x80000000 and len(found) < max_hits and chunks < 20000:
        mbi = MBI()
        if not k.VirtualQueryEx(handle, C.c_void_p(address), C.byref(mbi), C.sizeof(mbi)):
            break
        base = mbi.BaseAddress or 0
        size = int(mbi.RegionSize or 0)
        if size <= 0:
            break
        readable = (mbi.State == 0x1000) and (mbi.Protect & 0x02 or mbi.Protect & 0x04
                                              or mbi.Protect & 0x20 or mbi.Protect & 0x40)
        if readable:
            offset = 0
            while offset < size and len(found) < max_hits:
                take = min(0x10000, size - offset)
                buf = C.create_string_buffer(take)
                read = C.c_size_t(0)
                if k.ReadProcessMemory(handle, C.c_void_p(base + offset), buf, take,
                                       C.byref(read)) and read.value:
                    data = buf.raw[: read.value]
                    chunks += 1
                    start = 0
                    while True:
                        index = data.find(needle, start)
                        if index < 0:
                            break
                        found.append(base + offset + index)
                        start = index + 1
                        if len(found) >= max_hits:
                            break
                offset += take
        address = base + size
    return found, chunks


def _vars_pointer_sample(pid, keys=(("L23_zevfira_povtor", 10.0), ("HeroHasParty", 2.0)),
                         window=96):
    """Follow pointers to the variable-name strings and look for the value nearby.

    The live table is not the BT_VARS byte layout (iteration 1467), so this
    second hypothesis treats each name as a string and searches for a 4-byte
    pointer to it, then reads the window around the referrer for the expected
    double. Read-only: PROCESS_VM_READ only.
    """
    k = C.WinDLL("kernel32", use_last_error=True)
    k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t,
                                    C.POINTER(C.c_size_t)]
    k.ReadProcessMemory.restype = W.BOOL
    handle = _process_open_read(pid)
    report = {"pid": pid, "sampler": "pointer-to-name follow, PROCESS_VM_READ only",
              "keys": []}
    try:
        for name, expected in keys:
            addrs, chunks = _scan_process(handle, name.encode("ascii"), max_hits=64)
            entry = {"name": name, "expected": expected, "string_addresses":
                     [hex(a) for a in addrs[:16]], "string_hits": len(addrs),
                     "pointer_hits": [], "string_scan_chunks": chunks}
            for addr in addrs[:16]:
                pointers, pchunks = _scan_process(handle, struct.pack("<I", addr),
                                                  max_hits=64)
                entry["pointer_scan_chunks"] = entry.get("pointer_scan_chunks", 0) + pchunks
                for ref in pointers:
                    read_from = max(ref - window // 2, 0)
                    buf = C.create_string_buffer(window)
                    read = C.c_size_t(0)
                    if not k.ReadProcessMemory(handle, C.c_void_p(read_from), buf, window,
                                               C.byref(read)):
                        continue
                    data = buf.raw[: read.value]
                    values = []
                    for off in range(0, max(1, len(data) - 8), 4):
                        value = struct.unpack_from("<d", data, off)[0]
                        if abs(value) < 1e7 and value == value:
                            values.append((off, round(value, 4)))
                    match = ([(off, v) for off, v in values if abs(v - expected) < 1e-6]
                             if expected is not None else [])
                    entry["pointer_hits"].append({
                        "name_string": hex(addr), "referrer": hex(ref),
                        "matches": match, "plausible_values": values[:8]})
                    if len(entry["pointer_hits"]) >= 24:
                        break
            report["keys"].append(entry)
    finally:
        C.WinDLL("kernel32").CloseHandle(handle)
    return report


def _roster_container_sample(pid, name="L2_1.P143_Zemfira", window=64):
    """Two-level pointer follow from a person name toward its container.

    Level 1: bytes equal to the name string address (a record referencing the
    name). Level 2: bytes equal to a level-1 referrer (a list holding that
    record). Each level-2 referrer window is dumped so a count or size field
    can be inspected. Read-only: PROCESS_VM_READ only.
    """
    k = C.WinDLL("kernel32", use_last_error=True)
    k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t,
                                    C.POINTER(C.c_size_t)]
    k.ReadProcessMemory.restype = W.BOOL
    handle = _process_open_read(pid)
    report = {"pid": pid, "sampler": "two-level pointer follow, PROCESS_VM_READ only",
              "name": name, "levels": []}
    try:
        names, chunks = _scan_process(handle, name.encode("ascii"), max_hits=4)
        report["name_addresses"] = [hex(a) for a in names]
        report["name_scan_chunks"] = chunks
        level1 = []
        for addr in names:
            refs, _ = _scan_process(handle, struct.pack("<I", addr), max_hits=4)
            level1.extend((addr, ref) for ref in refs)
        report["level1"] = [{"name": hex(a), "record": hex(r)} for a, r in level1]
        for addr, record in level1[:4]:
            refs, _ = _scan_process(handle, struct.pack("<I", record), max_hits=4)
            for ref in refs:
                read_from = max(ref - window // 2, 0)
                buf = C.create_string_buffer(window + 16)
                read = C.c_size_t(0)
                if not k.ReadProcessMemory(handle, C.c_void_p(read_from), buf,
                                           window + 16, C.byref(read)):
                    continue
                data = buf.raw[: read.value]
                dwords = [struct.unpack_from("<I", data, off)[0]
                          for off in range(0, max(1, len(data) - 4), 4)]
                report["levels"].append({
                    "name": hex(addr), "record": hex(record), "container_hit": hex(ref),
                    "window_start": hex(read_from),
                    "dwords": [hex(v) for v in dwords[:64]],
                    "small_ints": [v for v in dwords if 0 < v < 32],
                    "raw_hex": data[:window].hex()})
    finally:
        C.WinDLL("kernel32").CloseHandle(handle)
    return report


def _process_open_read(pid):
    """Open a process for read-only sampling: VM_READ + query, no write rights."""
    k = C.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
    k.OpenProcess.restype = W.HANDLE
    handle = k.OpenProcess(0x0410, False, pid)  # PROCESS_QUERY_INFORMATION | PROCESS_VM_READ
    if not handle:
        raise C.WinError(C.get_last_error())
    return handle


def _vars_sample(pid, names=("L23_zevfira_povtor", "HeroHasParty", "LastPhrase")):
    """Find the variable-table entries in the live process by their name bytes.

    BT_VARS stores [u32 len][ASCII name][double value][u32 flags], so a name
    hit lets the value be read without any prior offset knowledge. Read-only:
    the handle carries PROCESS_VM_READ and nothing else can be written.
    """
    k = C.WinDLL("kernel32", use_last_error=True)
    k.VirtualQueryEx.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t]
    k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t,
                                    C.POINTER(C.c_size_t)]
    k.ReadProcessMemory.restype = W.BOOL
    handle = _process_open_read(pid)

    class MBI(C.Structure):
        _fields_ = [("BaseAddress", C.c_void_p), ("AllocationBase", C.c_void_p),
                    ("AllocationProtect", W.DWORD), ("PartitionId", W.WORD),
                    ("RegionSize", C.c_size_t), ("State", W.DWORD),
                    ("Protect", W.DWORD), ("Type", W.DWORD)]

    needles = [n.encode("ascii") for n in names]
    hits = []
    address = 0
    read_chunks = 0
    scanned_bytes = 0
    try:
        while address < 0x80000000:
            mbi = MBI()
            got = k.VirtualQueryEx(handle, C.c_void_p(address), C.byref(mbi), C.sizeof(mbi))
            if not got:
                break
            base = mbi.BaseAddress or 0
            size = int(mbi.RegionSize or 0)
            if size <= 0:
                break
            readable = (mbi.State == 0x1000) and (mbi.Protect & 0x02 or mbi.Protect & 0x04
                                                  or mbi.Protect & 0x20 or mbi.Protect & 0x40)
            if readable:
                offset = 0
                while offset < size and read_chunks < 20000:
                    take = min(0x10000, size - offset)
                    buf = C.create_string_buffer(take)
                    read = C.c_size_t(0)
                    ok = k.ReadProcessMemory(handle, C.c_void_p(base + offset), buf, take,
                                             C.byref(read))
                    if ok and read.value:
                        data = buf.raw[: read.value]
                        scanned_bytes += len(data)
                        read_chunks += 1
                        for needle in needles:
                            start = 0
                            while True:
                                index = data.find(needle, start)
                                if index < 0:
                                    break
                                entry = {"name": needle.decode("ascii"),
                                         "address": hex(base + offset + index),
                                         "region_base": hex(base), "protect": mbi.Protect}
                                value_at = index + len(needle)
                                length_ok = index >= 4 and struct.unpack_from(
                                    "<I", data, index - 4)[0] == len(needle)
                                entry["length_prefix_ok"] = bool(length_ok)
                                if value_at + 8 <= len(data):
                                    value = struct.unpack_from("<d", data, value_at)[0]
                                    entry["value"] = round(value, 6)
                                    entry["plausible"] = bool(
                                        length_ok and abs(value) < 1e7
                                        and value == value)
                                else:
                                    entry["value"] = None
                                    entry["plausible"] = False
                                hits.append(entry)
                                start = index + 1
                        # the value may straddle a chunk boundary for the last bytes
                    offset += take
            address = base + size
    finally:
        C.WinDLL("kernel32").CloseHandle(handle)
    return {"pid": pid, "sampler": "name-anchored BT_VARS scan, PROCESS_VM_READ only",
            "read_chunks": read_chunks, "scanned_bytes": scanned_bytes, "hits": hits}


def _dialogue_open(image, min_run=100):
    """A dialogue page draws a long light border line across the page top.

    Calibrated on real frames: pages 886 and 15090 have a 317-pixel contiguous
    light run at y=514 starting at x=297; gameplay frames peak at 0-4 pixels.
    Counting light pixels in a band false-positives on bright sand.
    """
    width, height = image.size
    band = image.crop((40, 495, width - 40, min(565, height))).convert("L")
    data = band.load()
    w, h = band.size
    for y in range(h):
        run = 0
        for x in range(w):
            if data[x, y] >= 190:
                run += 1
                if run >= min_run:
                    return True
            else:
                run = 0
    return False


def _parse_step(token):
    """`NAME`, `NAME*count`, or a client-relative CLICK/HOVER/DOUBLE point."""
    name, _, count = token.partition("*")
    target = None
    if "@" in name:
        name, _, coords = name.partition("@")
        target = tuple(int(part) for part in coords.split(":"))
    count = int(count) if count else 1
    if count < 1:
        raise ValueError(f"step count must be positive: {token}")
    return name.strip().upper(), count, target

def _recover_shell_toast_focus(game_hwnd, game_pid, user32):
    """Restart only a verified notification host, then restore the owned game HWND."""
    user32.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
    user32.GetWindowThreadProcessId.restype = W.DWORD
    foreground = user32.GetForegroundWindow()
    owner_pid = W.DWORD()
    user32.GetWindowThreadProcessId(foreground, C.byref(owner_pid))
    game_owner = W.DWORD()
    user32.GetWindowThreadProcessId(game_hwnd, C.byref(game_owner))
    title = _window_title(foreground) if foreground else ""
    result = {"attempted": False, "foreground_hwnd": int(foreground or 0),
              "foreground_pid": owner_pid.value, "foreground_title": title,
              "game_hwnd_owner_pid": game_owner.value}
    if game_owner.value != game_pid:
        result["reason"] = "game HWND owner changed"
        return result
    if title not in ("Новое уведомление", "New notification"):
        result["reason"] = "foreground is not a notification window"
        return result

    kernel32 = C.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
    kernel32.OpenProcess.restype = W.HANDLE
    handle = kernel32.OpenProcess(0x0001 | 0x1000, False, owner_pid.value)
    if not handle:
        result.update(attempted=True, error=f"OpenProcess: {C.get_last_error()}")
        return result
    try:
        size = W.DWORD(32768)
        image = C.create_unicode_buffer(size.value)
        query = kernel32.QueryFullProcessImageNameW
        query.argtypes = [W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD)]
        query.restype = W.BOOL
        if not query(handle, 0, image, C.byref(size)):
            result.update(attempted=True,
                          error=f"QueryFullProcessImageNameW: {C.get_last_error()}")
            return result
        parts = [part.casefold() for part in Path(image.value).parts]
        verified_host = (Path(image.value).name.casefold() == "shellexperiencehost.exe"
                         and "systemapps" in parts
                         and any(part.startswith("shellexperiencehost_") for part in parts))
        result.update(attempted=True, image_path=image.value,
                      verified_shell_experience_host=verified_host)
        if not verified_host:
            result["reason"] = "foreground owner is not a verified ShellExperienceHost"
            return result

        kernel32.TerminateProcess.argtypes = [W.HANDLE, W.UINT]
        kernel32.TerminateProcess.restype = W.BOOL
        if not kernel32.TerminateProcess(handle, 0):
            result["error"] = f"TerminateProcess: {C.get_last_error()}"
            return result
        kernel32.GetExitCodeProcess.argtypes = [W.HANDLE, C.POINTER(W.DWORD)]
        kernel32.GetExitCodeProcess.restype = W.BOOL
        user32.IsWindow.argtypes = [W.HWND]
        user32.IsWindow.restype = W.BOOL
        deadline = time.monotonic() + 2.0
        exit_code = W.DWORD(259)
        old_window_valid = True
        while time.monotonic() < deadline:
            kernel32.GetExitCodeProcess(handle, C.byref(exit_code))
            old_window_valid = bool(user32.IsWindow(foreground))
            if exit_code.value != 259 and not old_window_valid:
                break
            time.sleep(0.05)
        result.update(terminated=True, process_exit_code=exit_code.value,
                      old_window_invalid=not old_window_valid)
        if exit_code.value == 259 or old_window_valid:
            result["error"] = "notification host or HWND remained live after bounded wait"
            return result
    finally:
        kernel32.CloseHandle(handle)

    user32.ShowWindow.argtypes = [W.HWND, C.c_int]
    user32.ShowWindow.restype = W.BOOL
    user32.SetForegroundWindow.argtypes = [W.HWND]
    user32.SetForegroundWindow.restype = W.BOOL
    result["show_window"] = bool(user32.ShowWindow(game_hwnd, 9))
    result["set_foreground_window"] = bool(user32.SetForegroundWindow(game_hwnd))
    result["focus_helper_returned"] = bool(focus(game_hwnd))
    result["foreground_after"] = int(user32.GetForegroundWindow() or 0)
    result["focused"] = result["foreground_after"] == int(game_hwnd)
    return result




def _acquire_game_focus(pointer, manifest, *, timeout=10.0, save=None):
    """Use the same bounded, owner-checked recovery as interactive commands."""
    user32 = pointer.user32
    initial = user32.GetForegroundWindow()
    record = manifest["focus_attempt"] = {
        "initial_foreground_hwnd": int(initial or 0),
        "already_foreground": initial == pointer.hwnd,
        "confirmed": False, "focus_requests": [],
    }

    started = time.monotonic()

    def request():
        game_command.request_game_focus(pointer, record, startup=True)
        record.setdefault("foreground_after_request", []).append(
            int(user32.GetForegroundWindow() or 0))
        if (save and time.monotonic() - started >= 10 and
                "pending_s" not in record and user32.GetForegroundWindow() != pointer.hwnd):
            record["pending_s"] = round(time.monotonic() - started, 3)
            save()
            print(json.dumps({"event": "GAME_FOCUS_PENDING", "pid": pointer.owner_pid,
                              "hwnd": pointer.hwnd, "run": manifest["run_dir"]}), flush=True)

    try:
        game_command.wait_for_focus(pointer.check, request_focus=request, timeout=timeout)
        record["confirmed"] = True
    finally:
        record["foreground_hwnd"] = int(user32.GetForegroundWindow() or 0)
        record["elapsed_s"] = round(time.monotonic() - started, 3)


def _owned_game(launcher_pid):
    parents = parent_map(_api())
    return next((row for row in process_rows()
                 if row["name"].casefold() == "goldenland.exe"
                 and row.get("executable_path")
                 and norm(row["executable_path"]) == norm(str(WORK / "game" / "GoldenLand.exe"))
                 and _is_child(row["pid"], launcher_pid, parents)), None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", default=None,
                        help="comma-separated steps: KEY, SCAN:KEY, CLICK@x:y*count, BURST@x:y*15 (exact dialogue scroll), HOVER@x:y, or DOUBLE@x:y; DRAG remains accepted")
    parser.add_argument("--click-x", type=int, default=768)
    parser.add_argument("--click-y", type=int, default=147)
    parser.add_argument("--wait-seconds", type=float, default=150.0)
    parser.add_argument("--interactive-seconds", type=float, default=0.0,
                        help="after scripted steps, wait for the owned window to close (max 1800 s); with no --steps, send no input")
    parser.add_argument("--settle-seconds", type=float, default=1.0,
                        help="wait after each action before its screenshot; 0 captures immediately")
    parser.add_argument("--startup-center-clicks", action="store_true",
                        help="after the content-ready gate, click the client center every 0.25 s until the main-menu visual gate")
    parser.add_argument("--hover-seconds", type=float, default=8.0,
                        help="time to hold each HOVER target before capture")
    parser.add_argument("--menu-colors", type=int, default=1800,
                        help="distinct-color gate that identifies the main menu")
    parser.add_argument("--content-threshold", type=float, default=0.05)
    parser.add_argument("--alt-f4-control", action="store_true",
                        help="press Alt+F4 at the end; profile maps it to altf4=0x73, so a closed window proves input delivery")
    parser.add_argument("--recover-shell-toast", action="store_true",
                        help="restart only a verified ShellExperienceHost notification that blocks the owned game window")
    args = parser.parse_args()
    if not 0 <= args.interactive_seconds <= INTERACTIVE_SESSION_MAX_SECONDS:
        parser.error(f"--interactive-seconds must be between 0 and {INTERACTIVE_SESSION_MAX_SECONDS:g}")
    step_text = args.steps if args.steps is not None else (
        "" if args.interactive_seconds else "DOWN,ENTER")
    steps = [_parse_step(token.strip()) for token in step_text.split(",") if token.strip()]


    run_dir = ROOT / "runs" / (dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
                               + "-input-" + uuid.uuid4().hex[:8])
    (run_dir / "screenshots").mkdir(parents=True)
    manifest = {
        "kind": "menu-input-sequence",
        "started_utc": _utc(),
        "run_dir": str(run_dir),
        "planned_steps": [
            (f"{name}@{target[0]}:{target[1]}" if target else name)
            + (f"*{count}" if count != 1 else "")
            for name, count, target in steps
        ],
        "content_threshold": args.content_threshold,
        "settle_seconds": args.settle_seconds,
        "interactive_seconds": args.interactive_seconds,
        "startup_clicks": None,
        "steps": [],
        "note": "menu readiness uses a distinct-color gate; interactive hold is bounded and closes with the owned window",
    }
    save = lambda: (manifest.update(updated_utc=_utc()),
                    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8"))
    save()

    launcher = game_pid = snapshot = None
    startup_click_state = None
    startup_menu_gate_s = None
    tree_before = {}
    threshold = _content_predicate(args.content_threshold)
    try:
        snapshot = _reg_snapshot()
        manifest["hkcu_snapshot"] = snapshot
        reset()
        tree_before = {str(path.resolve()).casefold(): (path.stat().st_size, path.stat().st_mtime_ns)
                       for path in (WORK / "game").rglob("*") if path.is_file()}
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
            game = _owned_game(launcher.pid)
            if game:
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
        pointer = NativePointer(hwnd, owner_pid=game_pid)
        manifest["startup_window"] = {key: matches[0].get(key) for key in
                                      ("style", "exstyle", "owner_hwnd", "client_size", "window_rect")}
        try:
            # GX-Class can exist well before the first rendered frame.
            _acquire_game_focus(pointer, manifest, timeout=min(60.0, args.wait_seconds), save=save)
        except ForegroundRefused:
            if not args.recover_shell_toast:
                raise
            manifest["focus_recovery"] = _recover_shell_toast_focus(
                hwnd, game_pid, pointer.user32)
            pointer.check()
            manifest["focus_attempt"]["confirmed_after_recovery"] = True
        pointer.check()
        manifest["focused"] = True
        save()

        end = time.monotonic() + args.wait_seconds
        content = None
        startup_click_state = None
        while time.monotonic() < end:
            pointer.check()
            image = _grab(hwnd)
            stats = _stats(image)
            if stats["content_ratio"] > threshold:
                content_ready_at = time.monotonic()
                content_ready_elapsed_s = time.perf_counter() - started
                content = image
                manifest["content_ready"] = {
                    "waited_s": round(content_ready_elapsed_s, 3),
                    "monotonic_s": round(content_ready_elapsed_s, 3), **stats}
                break
            _wait_startup_clicks(hwnd, startup_click_state, started, 1.0)
        if content is None:
            raise RuntimeError(f"client rect never exceeded content threshold {threshold}")
        if args.startup_center_clicks:
            if time.monotonic() >= end:
                raise RuntimeError("content gate passed after the startup-click wait window")
            left, top, right, bottom = _crop_box(hwnd)
            center = [(right - left) // 2, (bottom - top) // 2]
            startup_record = {
                "start_condition": f"content_ratio>{threshold}",
                "content_ready_monotonic_s": round(content_ready_elapsed_s, 3),
                "interval_target_s": 0.25,
                "input_method": "direct placement if needed, LEFTDOWN, 0.35 s hold, LEFTUP",
                "left_down_events_per_click": 1,
                "left_up_events_per_click": 1,
                "hold_s_per_click": 0.35,
                "move_events_total": 0,
                "left_down_events_total": 0,
                "left_up_events_total": 0,
                "client_point": center,
                "count": 0,
            }
            manifest["startup_clicks"] = startup_record
            startup_click_state = {
                "interval_s": 0.25, "client_point": center,
                "content_ready_at": content_ready_at,
                "next_click_at": time.monotonic(), "times": [],
                "record": startup_record,
            }
            _startup_click(hwnd, startup_click_state, started)
        # The menu animates (falling rain), so frame-stability never fires. Gate on visual
        # complexity instead: the 20261003T152725 timeline measured splash ~500 distinct colors,
        # the main menu ~2700.
        manifest["menu_gate"] = {"criterion": f"distinct_colors>={args.menu_colors}"}
        while time.monotonic() < end:
            pointer.check()
            image = _grab(hwnd)
            stats = _stats(image)
            if stats["distinct_colors"] >= args.menu_colors:
                content = image
                startup_menu_gate_s = time.perf_counter() - started
                manifest["menu_gate"].update(waited_s=round(startup_menu_gate_s, 3), **stats)
                break
            content = image
            _wait_startup_clicks(hwnd, startup_click_state, started, 1.0)
        if stats["distinct_colors"] < args.menu_colors:
            raise RuntimeError(f"main menu never reached {args.menu_colors} distinct colors")
        baseline_path = run_dir / "screenshots" / "step-000-baseline.png"
        content.save(baseline_path)
        previous = content
        manifest["steps"].append({"index": 0, "input": None, "path": str(baseline_path),
                                  "monotonic_s": round(time.perf_counter() - started, 3),
                                  **_stats(content)})
        save()

        for index, (name, count, target) in enumerate(steps, start=1):
            pointer.check()
            if name in ("HOVER", "DOUBLE", "BURST") and target is None:
                raise ValueError(f"{name} requires an explicit client point: {name}@x:y")
            before = _grab(hwnd)
            before_path = None
            if name == "HOVER":
                before_path = run_dir / "screenshots" / f"step-{index:03d}-before-hover.png"
                before.save(before_path)
            x, y = target if target else (args.click_x, args.click_y)
            if name in ("CLICK", "DRAG"):
                clicks = [_click(hwnd, x, y) for _ in range(count)]
                sent = (clicks[0] if count == 1 else {
                    "key": "CLICK", "client_point": [x or 0, y or 0],
                    "count": count, "clicks": clicks,
                })
            elif name == "BURST":
                if count != BURST_COUNT_LIMIT:
                    raise ValueError(f"dialogue scroll requires exactly {BURST_COUNT_LIMIT} clicks: {name}*{count}")
                sent = _burst_click(hwnd, x, y, count)
            elif name == "DOUBLE":
                sent = _double_click(hwnd, x, y)
            elif name == "SAMPLE8":
                base = [8, 11, 20, 13, 9, 7, 11, 51, 19389, 13, 91]
                needle = b"".join(struct.pack("<i", v) for v in base)
                k = C.WinDLL("kernel32", use_last_error=True)
                k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p,
                                                C.c_size_t, C.POINTER(C.c_size_t)]
                k.ReadProcessMemory.restype = W.BOOL
                handle = _process_open_read(game_pid)
                report = {"sampler": "neighbourhood dword scan, PROCESS_VM_READ only",
                          "window": "0x1800 bytes around each base address", "rows": []}
                try:
                    addrs, _chunks = _scan_process(handle, needle, max_hits=4)
                    for addr in addrs:
                        start = max(addr - 0xC00, 0)
                        size = 0x1800
                        buf = C.create_string_buffer(size)
                        read = C.c_size_t(0)
                        if not k.ReadProcessMemory(handle, C.c_void_p(start), buf, size,
                                                   C.byref(read)):
                            continue
                        data = buf.raw[: read.value]
                        hits = []
                        for off in range(0, max(1, len(data) - 4), 4):
                            value = struct.unpack_from("<i", data, off)[0]
                            if value in (15, 22, 14, 11, 9, 47):
                                hits.append({"offset": hex(start + off), "value": value})
                        report["rows"].append({"base": hex(addr), "hits": hits[:24],
                                               "hit_count": len(hits)})
                finally:
                    C.WinDLL("kernel32").CloseHandle(handle)
                manifest.setdefault("sheet_neighbourhood", []).append(report)
            elif name == "SAMPLE7":
                base = [8, 11, 20, 13, 9, 7, 11, 51, 19389, 13, 91]
                needle = b"".join(struct.pack("<i", v) for v in base)
                k = C.WinDLL("kernel32", use_last_error=True)
                k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p,
                                                C.c_size_t, C.POINTER(C.c_size_t)]
                k.ReadProcessMemory.restype = W.BOOL
                handle = _process_open_read(game_pid)
                rows = []
                try:
                    addrs, chunks = _scan_process(handle, needle, max_hits=8)
                    for addr in addrs:
                        buf = C.create_string_buffer(88)
                        read = C.c_size_t(0)
                        if k.ReadProcessMemory(handle, C.c_void_p(addr), buf, 88,
                                               C.byref(read)) and read.value:
                            data = buf.raw[: read.value]
                            rows.append({"address": hex(addr),
                                         "dwords": [struct.unpack_from("<i", data, o)[0]
                                                    for o in range(0, 44, 4)]})
                finally:
                    C.WinDLL("kernel32").CloseHandle(handle)
                sent = {"sampler": "base-sheet dump, PROCESS_VM_READ only",
                        "addresses": len(rows), "chunks": chunks, "rows": rows}
                manifest.setdefault("sheet_dumps", []).append(sent)
            elif name == "SAMPLE6":
                derived = [8, 15, 22, 14, 11, 9, 11, 47, 19389, 13, 91]
                base = [8, 11, 20, 13, 9, 7, 11, 51, 19389, 13, 91]
                handle = _process_open_read(game_pid)
                found = {}
                try:
                    for label, seq in (("derived_sheet", derived), ("base_sheet", base)):
                        needle = b"".join(struct.pack("<i", v) for v in seq)
                        addrs, chunks = _scan_process(handle, needle, max_hits=16)
                        found[label] = {"pattern": seq, "addresses": [hex(a) for a in addrs],
                                        "hits": len(addrs), "chunks": chunks}
                finally:
                    C.WinDLL("kernel32").CloseHandle(handle)
                sent = {"sampler": "11-dword sheet pattern scan, PROCESS_VM_READ only",
                        "found": found}
                manifest["sheet_pattern_sample"] = sent
            elif name == "SAMPLE5":
                sent = _roster_container_sample(game_pid, window=256)
                manifest["roster_container_wide"] = sent
                sent2 = _roster_container_sample(game_pid, name="Hero")
                manifest["hero_name_container"] = sent2
            elif name == "SAMPLE4":
                sent = _roster_container_sample(game_pid)
                manifest["roster_container_sample"] = sent
            elif name == "SAMPLE3":
                sent = _vars_pointer_sample(
                    game_pid, keys=(("L2_1.P143_Zemfira", None),))
                manifest["roster_pointer_sample"] = sent
            elif name == "SAMPLE2":
                sent = _vars_pointer_sample(game_pid)
                manifest["vars_pointer_sample"] = sent
            elif name == "SAMPLE":
                sent = _vars_sample(game_pid)
                manifest["vars_sample"] = sent
            elif name == "TALK":
                # Walk-then-talk: one click at distance moves the hero, so repeat
                # with a fresh frame until the dialogue page appears.
                sent = {"key": "TALK", "attempts": []}
                for attempt in range(4):
                    frame = before if attempt == 0 else _grab(hwnd)
                    if _dialogue_open(frame):
                        sent["dialogue_open_before_click"] = True
                        break
                    located = _npc_head(frame, center=target, radius=90 if target else 460)
                    hx, hy = (located[0], located[1]) if located[0] is not None else (x, y)
                    record = {"attempt": attempt + 1, "located": located[0] is not None,
                              "client_point": [hx, hy], "hits": located[2]}
                    # A single click: on an adjacent NPC a double-click would open
                    # the page and immediately select its first answer.
                    record.update(_click(hwnd, hx, hy))
                    sent["attempts"].append(record)
                    time.sleep(1.5)
                    if _dialogue_open(_grab(hwnd)):
                        sent["dialogue_open_after_click"] = True
                        break
                sent.setdefault("dialogue_open_after_click", False)
            elif name == "HOVER":
                sent = _hover(hwnd, x, y, args.hover_seconds)
            elif name.startswith("SCAN:"):
                sent = _send_scan(name[5:], count)
            else:
                sent = _send(name, count)
            time.sleep(args.settle_seconds)
            after = _grab(hwnd)
            label = "".join(ch if ch.isalnum() else "_" for ch in name)
            path = run_dir / "screenshots" / f"step-{index:03d}-{label}.png"
            after.save(path)
            record = {"index": index, "input": sent, "path": str(path),
                      "before_path": str(before_path) if before_path else None,
                      "window_title": _window_title(hwnd),
                      "monotonic_s": round(time.perf_counter() - started, 3),
                      "delta_from_before_input": _delta(before, after),
                      "delta_from_previous_step": _delta(previous, after),
                      "window_alive": _window_alive(hwnd),
                      **_stats(after)}
            manifest["steps"].append(record)
            previous = after
            save()
            print(json.dumps({k: record[k] for k in
                              ("index", "monotonic_s", "content_ratio", "distinct_colors",
                               "delta_from_previous_step")}), flush=True)
        if args.alt_f4_control:
            time.sleep(2.0)
            from automation.render_capture import _key_event as vk_event
            control = (_INPUT * 4)(vk_event(0x12, 0), vk_event(0x73, 0),
                                  vk_event(0x73, 2), vk_event(0x12, 2))
            user32 = C.WinDLL("user32", use_last_error=True)
            user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
            user32.SendInput.restype = W.UINT
            sent_count = user32.SendInput(len(control), control, C.sizeof(_INPUT))
            time.sleep(3.0)
            alive = _window_alive(hwnd)
            manifest["alt_f4_control"] = {"events": sent_count, "window_alive_after": alive,
                                          "proof": "injected keyboard reaches the game" if not alive
                                          else "injected keyboard did NOT close the window"}
            control_step = {"index": len(manifest["steps"]), "input": {"key": "ALT_F4"},
                            "monotonic_s": round(time.perf_counter() - started, 3),
                            "window_alive": alive}
            if alive:
                control_step.update(_stats(_grab(hwnd)))
            else:
                control_step["capture_skipped_window_closed"] = True
            manifest["steps"].append(control_step)
            save()
        manifest["result"] = {"steps": len(manifest["steps"]) - 1,
                              "changed_steps": [s["index"] for s in manifest["steps"][1:]
                                                if s.get("delta_from_previous_step", {"changed_ratio": 0})["changed_ratio"] > 0.01]}
        if args.interactive_seconds > 0:
            if _window_alive(hwnd):
                print(json.dumps({"event": "GAME_WINDOW_READY", "pid": game_pid,
                                  "hwnd": int(hwnd)}), flush=True)
            session = _wait_for_window_close(
                lambda: _window_alive(hwnd), args.interactive_seconds)
            manifest["interactive_session"] = session
            save()
            if session["timed_out"]:
                manifest["status"] = "TIMED_OUT"
                manifest["error"] = (
                    f"interactive session exceeded {args.interactive_seconds:g} seconds")
            else:
                manifest["status"] = "COMPLETED"
        else:
            manifest["status"] = "COMPLETED"
    except Exception as exc:
        manifest["status"] = "FAILED"
        manifest["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        errors = []
        if launcher is not None and game_pid is None:
            # Discovery may have failed after DXWnd spawned the game.
            try:
                child = _owned_game(launcher.pid)
                if child:
                    game_pid = child["pid"]
                    manifest["cleanup_discovered_pid"] = game_pid
            except Exception as exc:
                errors.append(f"game rediscovery: {exc}")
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
            # reset() restores the work tree from base, so anything the run wrote is only visible
            # if copied out first. Compare against a launch-time snapshot of the work tree itself;
            # baseline.json keys are external install paths and never match WORK paths.
            preserved = []
            for path in sorted((WORK / "game").rglob("*")):
                if not path.is_file():
                    continue
                stat = path.stat()
                before = tree_before.get(str(path.resolve()).casefold())
                if before == (stat.st_size, stat.st_mtime_ns):
                    continue
                relative = path.relative_to(WORK / "game")
                target = run_dir / "game-artifacts" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
                preserved.append({"source": str(path), "path": str(target), "size": stat.st_size,
                                  "mtime_ns": stat.st_mtime_ns,
                                  "change": "new" if before is None else "modified",
                                  "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
            manifest["game_artifacts"] = preserved
        except Exception as exc:
            errors.append(f"artifact preservation: {exc}")
        try:
            reset()
            manifest["disposable_reset_after"] = True
        except Exception as exc:
            manifest["disposable_reset_after"] = False
            errors.append(f"reset: {exc}")
        if startup_click_state is not None:
            times = startup_click_state["times"]
            intervals = [later - earlier for earlier, later in zip(times, times[1:])]
            startup_click_state["record"].update(
                mean_interval_s=round(sum(intervals) / len(intervals), 3) if intervals else None,
                min_interval_s=round(min(intervals), 3) if intervals else None,
                max_interval_s=round(max(intervals), 3) if intervals else None,
                stopped_at_menu_gate=startup_menu_gate_s is not None,
                menu_gate_monotonic_s=round(startup_menu_gate_s, 3)
                if startup_menu_gate_s is not None else None,
                all_clicks_pre_gate=startup_menu_gate_s is not None
                and (not times or times[-1] <= startup_menu_gate_s),
            )
        manifest["cleanup_errors"] = errors
        if errors and manifest["status"] == "COMPLETED":
            manifest.update(status="FAILED", error="; ".join(errors))
        save()
    print(json.dumps({"run": str(run_dir), "status": manifest["status"],
                      "result": manifest.get("result"), "error": manifest.get("error")}, indent=2))
    return 0 if manifest["status"] == "COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
