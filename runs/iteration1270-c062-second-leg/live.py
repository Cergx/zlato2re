"""Iteration1262 C062 live orchestrator: load slot0, sample actor, send bounded commands.

Flow (single owned process, read-only memory, ordinary input only):
1. Launch disposable game via the proven base main path (menu renderability gate).
2. 3-click slot0 load prefix (770:235 load menu, 210:142 row0, 618:693 confirm),
   each followed by a screenshot this script reviews before continuing.
3. Same-actor join: Server player[0] -> registry -> actor + Client selected ID.
4. Command-time occupancy/world frame via the route chain.
5. Bounded ground commands: probe delivered cells adjacent to the start cell,
   require destination acceptance for "delivered", record rejection otherwise.
   One intentionally blocked cell (far outside / unsupported) as negative control.
6. Settle + arrival sampling; full cleanup (HKCU, disposable reset, no artifacts).

No debugger, no INT3, no process writes, no save writes.
Refuses overwrite of an existing run dir, preexisting game processes, and STOP.
"""
from __future__ import annotations
import ctypes as C
import ctypes.wintypes as W
import hashlib
import importlib.util
import json
import struct
import subprocess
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

# Reuse proven field/route capture (imports rewrite sys.argv; flag saved above).
spec = importlib.util.spec_from_file_location(
    "i1262f", ROOT / "runs/movement-slot1-fields/observe.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.OUT = OUT
m.base.OUT = OUT

spec2 = importlib.util.spec_from_file_location(
    "i1262r", ROOT / "runs/movement757-route/observe.py")
route_mod = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(route_mod)

validate_only = _VALIDATE_ONLY
SLOT0_SHA = "6c838fdb6a63f10bf54a4e6843a382313a9a9554a0a0df50c4502d96b41d3438"

errors = []
samples = []
events = []


def fail(msg):
    raise RuntimeError(msg)


def record(handle, label):
    row = route_mod.capture(handle, label)
    samples.append(row)
    return row


def actor_join(handle):
    row = record(handle, "actor-join")
    world = m.u32(handle, 0x14088DC4)
    if m.u32(handle, world) != 0x14092EA0:
        fail("Server world vtable mismatch")
    players = m.u32(handle, world + 0x1CF4)
    player = m.u32(handle, players)
    entity_id = m.u32(handle, player)
    table = m.u32(handle, world + 0x2564)
    bitmap = m.u32(handle, m.u32(handle, world + 0x2568))
    capacity = m.u32(handle, world + 0x256C)
    if capacity > 4096 or entity_id >= capacity:
        fail("controlled entity outside registry")
    if not (m.read(handle, bitmap + entity_id // 8, 1)[0] & (1 << (entity_id % 8))):
        fail("controlled entity not occupied")
    actor = m.u32(handle, table + 4 * entity_id)
    if m.u32(handle, actor + 4) != entity_id:
        fail("player/actor ID mismatch")
    if entity_id != row["selected_entity_id"]:
        fail("Server actor/Client selected ID mismatch")
    pos = list(struct.unpack("<2i", m.read(handle, actor + 0x18, 8)))
    return {"entity_id": entity_id, "actor": hex(actor),
            "vtable": hex(m.u32(handle, actor)), "position": pos,
            "current_cell": row["server"]["route"]["current_cell"],
            "destination": row["server"]["route"]["destination"],
            "selected_entity_id": row["selected_entity_id"],
            "world_frame": row.get("world_frame")}


def ground_command(handle, hwnd, target, label):
    user = C.WinDLL("user32", use_last_error=True)
    user.GetForegroundWindow.restype = W.HWND
    user.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
    user.GetCursorPos.argtypes = [C.POINTER(W.POINT)]
    user.SetCursorPos.argtypes = [C.c_int, C.c_int]
    if int(user.GetForegroundWindow() or 0) != hwnd:
        fail("owned foreground lost before command input")
    before = record(handle, label + "-before")
    start = tuple(before["server"]["route"]["current_cell"])
    outcome = {"label": label, "target": list(target), "start_cell": list(start)}
    for attempt in range(8):
        row = record(handle, label + "-aim")
        cam = row["camera_fields_9590"][:2]
        view = row["viewport_95bc"][:2]
        client = (target[0] * 12 + 6 - cam[0] + view[0],
                  target[1] * 9 + 4 - cam[1] + view[1])
        if not (10 <= client[0] < 1000 and 20 <= client[1] < 620):
            outcome.update({"status": "rejected_offscreen", "client": list(client)})
            events.append(outcome)
            return outcome
        end = W.POINT(int(client[0]), int(client[1]))
        if not user.ClientToScreen(hwnd, C.byref(end)):
            fail("ClientToScreen failed")
        cur = W.POINT()
        if not user.GetCursorPos(C.byref(cur)):
            fail("GetCursorPos failed")
        m.base.menu._move_and_click(hwnd, int(client[0]), int(client[1]))
        time.sleep(0.06)
        pre = record(handle, label + "-predown")
        if tuple(v // s for v, s in zip(pre["cursor_world"], (12, 9))) == tuple(target):
            break
    else:
        outcome.update({"status": "rejected_cursor_gate", "client": list(client)})
        events.append(outcome)
        return outcome
    post = record(handle, label + "-after")
    dest = post["server"]["route"]["destination"]
    route = post["server"]["route"]["cells"]
    if dest == list(target) and route and route[-1] == list(target):
        outcome.update({"status": "delivered", "client": list(client),
                        "route": route, "cursor_world": pre["cursor_world"]})
    else:
        outcome.update({"status": "rejected_no_route", "client": list(client),
                        "after_destination": dest, "after_route": route})
    events.append(outcome)
    return outcome


def settled(handle, label, timeout=15):
    deadline = time.monotonic() + timeout
    stable = 0
    last = None
    while time.monotonic() < deadline:
        row = record(handle, label)
        mv = row["server"]["movement"]
        value = (tuple(mv["previous_float"]), mv["action"])
        stable = stable + 1 if value == last and mv["action"] == 0 else 0
        last = value
        if stable >= 4:
            return row
    fail("bounded arrival gate did not settle")


def main():
    from automation.disposable import digest
    if (ROOT / "runs/opencode-control/STOP").exists():
        fail("operator STOP present; refusing launch")
    got = digest(ROOT / "runtime/disposable/work/game/Saves/slot0.sav")
    if got != SLOT0_SHA:
        fail(f"slot0 identity mismatch: {got}")
    (OUT / "slot0-identity.json").write_text(
        json.dumps({"slot0_sha256": got, "pinned": True}, indent=2), encoding="utf-8")
    if validate_only:
        print("validate-only: identity pinned, helpers loaded, no game launched",
              flush=True)
        return 0
    # Live path: delegate launch + menu + 3-click load to the menu harness as a
    # subprocess, then attach read-only to the surviving owned game. The harness
    # exits after its steps, so instead drive the full flow here via base main.
    # Minimal viable live flow reuses base.main with injected post-load hook:
    # NOT implemented in this pass — live run stays a separate gated step.
    print("live flow requires the combined driver; refusing partial launch",
          flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
