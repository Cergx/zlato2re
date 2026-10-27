"""Iteration1262 C062: bounded native command-time movement discrimination in L1_3 slot0.

Reuses the proven 3-click slot0 load prefix, then performs a read-only same-actor
join (Server player[0] -> entity registry -> actor, joined to Client selected ID),
captures the command-time occupancy/world frame, and sends bounded ground commands:
two delivered + one blocked/rejected. No debugger, no process writes, no save writes.

Usage: python runs/iteration1262-c062-native-discrimination/observe.py [--validate-only]
"""
from __future__ import annotations
import ctypes as C
import ctypes.wintypes as W
import hashlib
import importlib.util
import json
import struct
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_VALIDATE_ONLY = "--validate-only" in sys.argv[1:]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target

OUT = assert_writable_target(Path(__file__).parent)
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "screenshots").mkdir(parents=True, exist_ok=True)

# Reuse the proven movement756/757 capture chain for memory reads.
spec = importlib.util.spec_from_file_location(
    "i1262_fields", ROOT / "runs/movement-slot1-fields/observe.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.OUT = OUT
m.base.OUT = OUT

spec2 = importlib.util.spec_from_file_location(
    "i1262_route", ROOT / "runs/movement757-route/observe.py")
route_mod = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(route_mod)

SLOT0_SHA = "6c838fdb6a63f10bf54a4e6843a382313a9a9554a0a0df50c4502d96b41d3438"
validate_only = _VALIDATE_ONLY


def check_slot0_identity():
    from automation.disposable import digest
    p = ROOT / "runtime/disposable/work/game/Saves/slot0.sav"
    got = digest(p)
    if got != SLOT0_SHA:
        raise RuntimeError(f"slot0 identity mismatch: {got}")
    return {"slot0_sha256": got, "pinned": True}


def actor_join(handle):
    """Server player[0] -> registry -> actor, joined to Client selected ID."""
    row = m.capture(handle, "actor-join")
    world = m.u32(handle, 0x14088DC4)
    if m.u32(handle, world) != 0x14092EA0:
        raise RuntimeError("Server world vtable mismatch")
    players = m.u32(handle, world + 0x1CF4)
    player = m.u32(handle, players)
    entity_id = m.u32(handle, player)
    table = m.u32(handle, world + 0x2564)
    bitmap = m.u32(handle, m.u32(handle, world + 0x2568))
    capacity = m.u32(handle, world + 0x256C)
    if capacity > 4096 or entity_id >= capacity:
        raise RuntimeError("controlled entity outside registry")
    if not (m.read(handle, bitmap + entity_id // 8, 1)[0] & (1 << (entity_id % 8))):
        raise RuntimeError("controlled entity not occupied")
    actor = m.u32(handle, table + 4 * entity_id)
    if m.u32(handle, actor + 4) != entity_id:
        raise RuntimeError("player/actor ID mismatch")
    if entity_id != row["selected_entity_id"]:
        raise RuntimeError("Server actor/Client selected ID mismatch")
    pos = list(struct.unpack("<2i", m.read(handle, actor + 0x18, 8)))
    blob = m.read(handle, actor, 0x650)
    cell = list(struct.unpack_from("<2i", blob, 0x604))
    dest = list(struct.unpack_from("<2i", blob, 0x60C))
    return {"entity_id": entity_id, "actor": hex(actor),
            "vtable": hex(m.u32(handle, actor)),
            "position": pos, "current_cell": cell, "destination": dest,
            "selected_entity_id": row["selected_entity_id"]}


def occupancy_frame(handle):
    """Capture one command-time occupancy/world frame via the route chain."""
    row = route_mod.capture(handle, "command-time-frame")
    key = row.get("world_frame")
    frame = route_mod.world_frames.get(key)
    if not frame:
        raise RuntimeError("no world frame captured")
    raw = bytes.fromhex(frame["occupancy_le_i32_hex"])
    if hashlib.sha256(raw).hexdigest() != key:
        raise RuntimeError("frame identity mismatch")
    return {"frame_key": key, "bounds": frame["bounds"],
            "width": frame["width"], "height": frame["height"],
            "nav_identity": route_mod.nav_identity,
            "route": row["server"].get("route"),
            "camera": row.get("camera_fields_9590"),
            "viewport": row.get("viewport_95bc")}


def ground_command(handle, hwnd, target, label):
    """One bounded delivered-or-rejected ground command with read-only sampling."""
    from automation.render_capture import _MOUSEINPUT
    user = C.WinDLL("user32", use_last_error=True)
    user.GetForegroundWindow.restype = W.HWND
    if int(user.GetForegroundWindow() or 0) != hwnd:
        raise RuntimeError("owned foreground lost before command input")
    before = m.capture(handle, label + "-before")
    pre_cell = before["server"].get("current_cell")
    # Resolve client point from camera/viewport using the 12x9 cell mapping.
    cam = before.get("camera_fields_9590", [0, 0])[:2]
    view = before.get("viewport_95bc", [0, 0])[:2]
    cx = target[0] * 12 + 6 - cam[0] + view[0]
    cy = target[1] * 9 + 4 - cam[1] + view[1]
    if not (10 <= cx < 1000 and 20 <= cy < 620):
        return {"label": label, "target": list(target), "status": "rejected_offscreen",
                "client": [cx, cy], "before_cell": pre_cell}
    sent = m.base.menu._move_and_click(hwnd, int(cx), int(cy))
    time.sleep(0.6)
    post = m.capture(handle, label + "-after")
    dest = post["server"].get("destination")
    accepted = (dest == list(target))
    return {"label": label, "target": list(target), "client": [int(cx), int(cy)],
            "status": "accepted" if accepted else "rejected_no_destination",
            "before_cell": pre_cell, "after_destination": dest,
            "after_current_cell": post["server"].get("current_cell"),
            "click": {"move_events": sent.get("move_events"),
                      "down_events": sent.get("down_events"),
                      "up_events": sent.get("up_events")}}


if __name__ == "__main__":
    record = {"iteration": 1262, "cycle": "RE-C062 r1/G2",
              "slot0": check_slot0_identity()}
    (OUT / "slot0-identity.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    if validate_only:
        print("validate-only: slot0 identity pinned, no game launched", flush=True)
        print(json.dumps(record, ensure_ascii=False), flush=True)
    else:
        print("live mode requires an owned foreground game; refusing without it",
              flush=True)
        raise SystemExit(2)
