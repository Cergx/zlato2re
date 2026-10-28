from __future__ import annotations
import ctypes as C
import ctypes.wintypes as W
import hashlib
import io
import json
import os
import re
import struct
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
from automation.disposable import WORK
from automation.goldenctl import inspect, process_rows
from automation.lifecycle import norm
from tools import _native_menu_input as menu

RUN = assert_writable_target(Path(__file__).resolve().parent / "attempt2")
PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if RUN.resolve() != (PROJECT / "runs" / "iteration1364-c082-item-transfer" / "attempt2").resolve():
    raise RuntimeError(f"unexpected run target: {RUN}")
if any(RUN.resolve().is_relative_to(p) for p in PROTECTED):
    raise RuntimeError("run target overlaps a protected input")
if (RUN / "route-observation.json").exists() or (RUN / "execution-manifest.json").exists():
    raise FileExistsError("refusing to overwrite Iteration1364 attempt2 evidence")

WORK = resolve_host_path("runtime_work", must_exist=True).resolve()
DXWND = (WORK / "dxwnd" / "dxwnd.exe").resolve()
GAME = (WORK / "game" / "GoldenLand.exe").resolve()
CLIENT_DLL = (WORK / "game" / "Client.dll").resolve()
SERVER_DLL = (WORK / "game" / "Server.dll").resolve()
for path in (PROJECT, RUN.resolve(), WORK, DXWND, GAME, CLIENT_DLL, SERVER_DLL):
    if len(str(path)) > 240 or ".." in Path(str(path)).parts:
        raise RuntimeError(f"unbounded or non-normalized path: {path}")
    if re.search(r"(?:ghidra_proj[\\/]){2,}", str(path), re.IGNORECASE):
        raise RuntimeError(f"unexpected repeated project path segment: {path}")

MENU_ARGV = [str(Path(menu.__file__).resolve()), "--steps",
             "DRAG@770:235,DRAG@210:232,DRAG@618:693",
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]
EXECUTION_MANIFEST = {
    "iteration": 1364,
    "named_contract": "screenshot-gated slot1 RL_5: selected-party ID1 → same-session Server Hero/key1 and raw owners; hover-only mapping of live item records to visible item-icon points; no item activation until eligibility and UI action semantics are independently supported; no save",
    "purpose": "load configured slot1 RL_5; join selected party ID1 to same-session Server Hero/key1 and raw owner/item records; use foreground-gated movement-only hovers to associate visible item-icon points with exact raw owner records; do not activate an item while eligibility/action semantics remain unresolved; no save",
    "outer_process": {"argv": [str(Path(sys.executable).resolve()), str(Path(__file__).resolve())],
                      "cwd": str(PROJECT), "shell": False, "timeout_seconds": 540},
    "harness_arguments": MENU_ARGV,
    "working_directory": str(WORK),
    "resolved_paths": {"project_root": str(PROJECT), "run_target": str(RUN.resolve()),
                        "runtime_work": str(WORK), "dxwnd_executable": str(DXWND),
                        "game_executable": str(GAME), "client_module": str(CLIENT_DLL),
                        "server_module": str(SERVER_DLL)},
    "dxwnd_child_arguments": [str(DXWND), "/C:dxwnd.ini", "/R:1"],
    "dxwnd_child_cwd": str((WORK / "dxwnd").resolve()),
    "memory_access": "OpenProcess(PROCESS_QUERY_INFORMATION|PROCESS_VM_READ); ReadProcessMemory only; no debugger or writes",
    "input_scope": "three screenshot-content-gated slot1 menu drags and one HUD inventory-open drag; movement-only hovers at visible item-icon points; zero item activation/button events; no save",
    "status": "PREPARED_BEFORE_LAUNCH"
}
assert_writable_target(RUN / "execution-manifest.json").write_text(
    json.dumps(EXECUTION_MANIFEST, ensure_ascii=False, indent=2), encoding="utf-8")

REFERENCES = {
    "menu": (PROJECT / "runs/iteration858-id3-life-transition/screenshots/step-000-main-menu.png",
             [(650,120,885,175),(650,200,885,255),(640,300,885,355)]),
    "load": (PROJECT / "runs/iteration858-id3-life-transition/screenshots/step-001-load-menu.png",
             [(55,108,375,177)]),
    "slot1": (PROJECT / "runs/iteration858-id3-life-transition/screenshots/step-002-slot1-selected.png",
              [(55,190,375,269)]),
    "gameplay": (PROJECT / "runs/iteration858-id3-life-transition/screenshots/baseline-before-ground-step.png",
                 [(95,180,390,370),(645,372,780,550),(0,610,230,768)])}
IMAGES = {k: Image.open(path).convert("RGB") for k,(path,_) in REFERENCES.items()}
CALIBRATION = {}
for expected, (path, boxes) in REFERENCES.items():
    if not path.is_file():
        raise FileNotFoundError(path)
    for other, (other_path, _) in REFERENCES.items():
        if not other_path.is_file():
            raise FileNotFoundError(other_path)
        scores = [sum(ImageStat.Stat(ImageChops.difference(
            IMAGES[expected].crop(box), IMAGES[other].crop(box))).mean) / 3 for box in boxes]
        CALIBRATION.setdefault(expected, {})[other] = scores
        gate_threshold = 1.2 if expected in ("load", "slot1") else 18
        if expected != other and max(scores) <= gate_threshold:
            raise RuntimeError(f"screenshot gates fail to distinguish {expected} from {other}: {scores}; threshold={gate_threshold}")

U = C.WinDLL("user32", use_last_error=True)
U.GetForegroundWindow.restype = W.HWND
K = C.WinDLL("kernel32", use_last_error=True)
K.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]; K.OpenProcess.restype = W.HANDLE
K.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
K.ReadProcessMemory.restype = W.BOOL
K.CloseHandle.argtypes = [W.HANDLE]; K.CloseHandle.restype = W.BOOL
SERVER_SHA256 = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
SERVER_BASE = 0x14000000
SERVER_IMAGE_SIZE = 638976
SERVER_WORLD_GLOBAL = 0x14088DC4
SERVER_TYPE2_VTABLE = SERVER_BASE + 0x8E4A8
CLIENT_OWNER_GLOBAL = 0x12110F28
CLIENT_TYPE2_VTABLE = 0x12125B28
OBSERVATION = {"iteration": 1364, "screenshot_gates": [], "snapshots": [],
               "named_contract": EXECUTION_MANIFEST["named_contract"],
               "interpretation_limit": "Same-session actor and raw owner/item records plus movement-only visible-item hover mapping; item eligibility and carried/equipped/action semantics remain unresolved, and this run sends no item activation input."}


def save_observation():
    assert_writable_target(RUN / "route-observation.json").write_text(
        json.dumps(OBSERVATION, ensure_ascii=False, indent=2), encoding="utf-8")


def state_score(image, expected):
    if image.size != (1024, 768):
        return [999.0]
    ref, boxes = REFERENCES[expected]
    return [sum(ImageStat.Stat(ImageChops.difference(image.crop(box), IMAGES[expected].crop(box))).mean) / 3
            for box in boxes]


def screen_gate(hwnd, expected, timeout=35):
    deadline = time.monotonic() + timeout
    while True:
        if U.GetForegroundWindow() != hwnd:
            raise RuntimeError("owned game is not foreground; refusing input/focus repair")
        image = menu._grab(hwnd).convert("RGB")
        scores = state_score(image, expected)
        threshold = 1.2 if expected in ("load", "slot1") else 18
        if max(scores) <= threshold:
            path = assert_writable_target(RUN / f"gate-{len(OBSERVATION['screenshot_gates']):02d}-{expected}.png")
            image.save(path)
            OBSERVATION["screenshot_gates"].append({"expected": expected, "score_rgb_mean_by_roi": scores,
                "threshold": threshold, "path": str(path.relative_to(PROJECT)),
                "reference": str(REFERENCES[expected][0].relative_to(PROJECT)),
                "foreground_verified": True})
            save_observation()
            return image
        if time.monotonic() >= deadline:
            path = assert_writable_target(RUN / f"failed-gate-{expected}.png")
            image.save(path)
            raise RuntimeError(f"screenshot-content gate failed for {expected}: {scores}")
        time.sleep(0.5)


def read_exact(handle, address, size):
    if not (0x10000 <= address <= 0xFFFFFFFF) or size < 0 or address + size > 0x100000000 or size > 4*1024*1024:
        raise ValueError(f"out-of-bounds read {address:#x}+{size:#x}")
    buf = C.create_string_buffer(size)
    got = C.c_size_t()
    if not K.ReadProcessMemory(handle, C.c_void_p(address), buf, size, C.byref(got)) or got.value != size:
        raise OSError(C.get_last_error(), f"ReadProcessMemory {address:#x}: {got.value}/{size}")
    return bytes(buf.raw[:size])


def u32(handle, address):
    return struct.unpack("<I", read_exact(handle, address, 4))[0]


def slots(handle, manager, ptr_off, count_off, bitmap_off, label, limit=65536):
    count = u32(handle, manager + count_off)
    if count > limit:
        raise RuntimeError(f"{label} count {count} exceeds limit {limit}")
    table = u32(handle, manager + ptr_off)
    bitmap_root = u32(handle, manager + bitmap_off)
    bitmap = u32(handle, bitmap_root) if bitmap_root else 0
    if count and (not table or not bitmap):
        raise RuntimeError(f"{label} has nonzero count but a null table/bitmap")
    values = struct.unpack("<" + "I" * count, read_exact(handle, table, count * 4)) if count else ()
    bits = read_exact(handle, bitmap, (count + 7) // 8) if count else b""
    return [{"slot": i, "pointer": value} for i,value in enumerate(values)
            if bits[i >> 3] & (1 << (i & 7))]


def runtime_modules(pid):
    rows = [r for r in inspect("GoldenLand.exe") if r.get("pid") == pid]
    if len(rows) != 1:
        raise RuntimeError(f"expected exactly one inspected GoldenLand process, got {len(rows)}")
    mods = rows[0].get("modules", [])
    client = [m for m in mods if m.get("name", "").casefold() == "client.dll"]
    server = [m for m in mods if m.get("name", "").casefold() == "server.dll"]
    if len(client) != 1 or len(server) != 1:
        raise RuntimeError(f"expected one Client.dll and Server.dll, got {len(client)} and {len(server)}")
    cmod, smod = client[0], server[0]
    if norm(cmod.get("path") or "") != norm(str(CLIENT_DLL)):
        raise RuntimeError(f"Client.dll is not disposable-work module: {cmod}")
    if norm(smod.get("path") or "") != norm(str(SERVER_DLL)):
        raise RuntimeError(f"Server.dll is not disposable-work module: {smod}")
    server_hash = hashlib.sha256(Path(smod["path"]).read_bytes()).hexdigest()
    if (int(smod["base"],16) != SERVER_BASE or smod.get("image_size") != SERVER_IMAGE_SIZE
            or server_hash != SERVER_SHA256):
        raise RuntimeError(f"Server.dll identity mismatch: {smod}, sha256={server_hash}")
    return {"Client.dll": cmod, "Server.dll": {**smod, "sha256": server_hash}}


def memory_snapshot(point, screenshot_path):
    rows = [r for r in process_rows() if r.get("name", "").casefold() == "goldenland.exe"
            and norm(r.get("executable_path") or "") == norm(str(GAME))]
    if len(rows) != 1:
        raise RuntimeError(f"expected one owned disposable GoldenLand.exe, got {rows}")
    row = rows[0]
    modules = runtime_modules(row["pid"])
    handle = K.OpenProcess(0x410, False, row["pid"])
    if not handle:
        raise OSError(C.get_last_error(), "read-only OpenProcess failed")
    try:
        owner = u32(handle, CLIENT_OWNER_GLOBAL)
        if not owner:
            raise RuntimeError("Client owner DAT_12110F28 is null")
        client_entries = slots(handle, owner, 0x3D8, 0x3E0, 0x3DC, "Client object table", 4096)
        client_by_id = {}
        for entry in client_entries:
            pointer = entry["pointer"]
            if not pointer:
                continue
            header = struct.unpack("<6I", read_exact(handle, pointer, 0x18))
            vtable, entity_id, resource_key, word3, word4, flags = header
            if vtable != CLIENT_TYPE2_VTABLE or flags & 0x3E != 2:
                continue
            name = None
            try:
                name = read_exact(handle, pointer + 0x44, 260).split(b"\0",1)[0].decode("cp1251", errors="replace")
            except OSError:
                pass
            client_by_id[entity_id] = {"slot": entry["slot"], "entity_id": entity_id,
                "pointer": hex(pointer), "vtable": hex(vtable), "resource_key_raw": resource_key,
                "flags_raw": flags, "action_dword_plus_0x24_raw": u32(handle, pointer + 0x24),
                "name_region_cp1251": name}
        world = u32(handle, SERVER_WORLD_GLOBAL)
        if not world:
            raise RuntimeError("Server world DAT_14088DC4 is null")
        actor_entries = slots(handle, world, 0x2564, 0x256C, 0x2568, "Server world actor table")
        server_by_key = {}
        for entry in actor_entries:
            pointer = entry["pointer"]
            if not pointer:
                continue
            vtable, key, word2, word3, word4, flags = struct.unpack("<6I", read_exact(handle, pointer, 0x18))
            if vtable == SERVER_TYPE2_VTABLE and flags & 0x3E == 2:
                server_by_key.setdefault(key, []).append({"slot": entry["slot"],
                    "pointer": hex(pointer), "actor_key": key, "flags_raw": flags,
                    "event_receiver_plus_0x69c_raw_dwords": list(struct.unpack("<5I", read_exact(handle, pointer + 0x69c, 20))),
                    "current_LIFE_plus_0x14fc": u32(handle, pointer + 0x14fc)})
        hit_pointer = u32(handle, owner + 0x418)
        hit_ids = [entity_id for entity_id, obj in client_by_id.items()
                   if int(obj["pointer"],16) == hit_pointer]
        hit_entities = [client_by_id[i] for i in hit_ids]
        return {"phase": "baseline" if point is None else "cursor-hover",
            "point_client_xy": list(point) if point is not None else None,
            "pid": row["pid"], "executable_path": row.get("executable_path"),
            "modules": modules, "owner_pointer": hex(owner),
            "owner_hit_target_plus_0x418": hex(hit_pointer),
            "hit_target_client_entity_ids": hit_ids,
            "hit_target_entities": [{**e,"server_type2_actor_key_matches":server_by_key.get(e["entity_id"],[])}
                                     for e in hit_entities],
            "client_entities": list(client_by_id.values()),
            "server_type2_actor_count_by_key": {str(k):len(v) for k,v in server_by_key.items()},
            "server_type2_actor_records_by_key": {str(k):v for k,v in server_by_key.items()},
            "hit_target_cursor_association": {str(i):server_by_key.get(i,[]) for i in hit_ids},
            "cursor_manager_pointer": hex(u32(handle, 0x121103C4)),
            "cursor_manager_current_raw": (u32(handle, u32(handle,0x121103C4)+0x108)
                                             if u32(handle,0x121103C4) else 0xFFFFFFFF),
            "cursor_manager_pending_raw": (u32(handle, u32(handle,0x121103C4)+0x104)
                                             if u32(handle,0x121103C4) else 0xFFFFFFFF),
            "owner_selection_raw_plus_0x41c": u32(handle, owner + 0x41C),
            "owner_action_dwords_raw_plus_0x424": list(struct.unpack("<4I",read_exact(handle,owner+0x424,16))),
            "screenshot": str(screenshot_path.relative_to(PROJECT)),
            "association_contract": "pointer equality to occupied Client type2 object; matching Client entity ID to Server type2 actor +0x04 key; fields otherwise uninterpreted"}
    finally:
        if not K.CloseHandle(handle):
            raise C.WinError(C.get_last_error())


def capture_frame_and_identity(hwnd, point):
    if U.GetForegroundWindow() != hwnd:
        raise RuntimeError("owned game lost foreground before capture")
    image = menu._grab(hwnd).convert("RGB")
    stats = menu._stats(image)
    if image.size != (1024,768) or stats["content_ratio"] <= 0.05:
        raise RuntimeError(f"not a verified gameplay frame: size={image.size}, stats={stats}")
    label = "baseline" if point is None else f"hover-{point[0]}-{point[1]}"
    path = assert_writable_target(RUN / f"{label}.png")
    image.save(path)
    snap = memory_snapshot(point, path)
    snap["screenshot_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    snap["screenshot_stats"] = stats
    OBSERVATION["snapshots"].append(snap)
    save_observation()
    if point is None and not OBSERVATION.get("native_owner_capture_complete"):
        cap.capture_inventory(owner_capture_controller, hwnd)
        baseline = json.loads((RUN / "loaded-owners.json").read_text(encoding="utf-8"))
        opened = json.loads((RUN / "inventory-open.json").read_text(encoding="utf-8"))
        control = json.loads((RUN / "inventory-no-action-control.json").read_text(encoding="utf-8"))
        inventory_control = json.loads((RUN / "inventory-control.json").read_text(encoding="utf-8"))
        route_rows = snap.get("server_type2_actor_records_by_key", {}).get("1", [])
        assert len(route_rows) == 1, {"slot1_server_actor_rows": len(route_rows)}
        assert baseline["selected_party_id"] == baseline["server_actor_header"][1] == 1
        assert baseline["server_actor_pointer"] == route_rows[0]["pointer"]
        assert baseline["pid"] == snap["pid"]
        assert opened["server_actor_pointer"] == control["server_actor_pointer"] == baseline["server_actor_pointer"]
        assert opened["actor_owner_plus_10"] == control["actor_owner_plus_10"] == baseline["actor_owner_plus_10"]
        assert opened["owners"] == control["owners"]
        assert inventory_control["status"] == "CAPTURED_NO_ITEM_ACTIVATION"
        raw_rows = 0
        for owner_key, owner in baseline["owners"].items():
            for item in owner.get("items", []):
                raw = bytes.fromhex(item["raw"])
                assert len(raw) == 0xC0 and hashlib.sha256(raw).hexdigest() == item["sha256"]
                for offset, expected in ((8, item["kind"]), (0x0C, item["flags"]),
                                         (0xA4, item["index"]), (0xA8, item["reference"]),
                                         (0xAC, int(owner_key))):
                    assert struct.unpack_from("<I", raw, offset)[0] == expected
                assert struct.unpack_from("<i", raw, 0xB0)[0] == item["amount"]
                raw_rows += 1
        OBSERVATION["native_owner_capture"] = {
            "same_pid_as_route_baseline": baseline["pid"] == snap["pid"],
            "selected_party_id": baseline["selected_party_id"],
            "server_actor_key": baseline["server_actor_header"][1],
            "server_actor_pointer": baseline["server_actor_pointer"],
            "server_name_raw_decoded": baseline["server_name"],
            "actor_owner_plus_0c": baseline["actor_owner_plus_0c"],
            "actor_owner_plus_10": baseline["actor_owner_plus_10"],
            "owner_item_counts": {key: len(row.get("items", [])) for key, row in baseline["owners"].items()},
            "raw_item_records_verified": raw_rows,
            "no_action_owner_equality": opened["owners"] == control["owners"],
            "inventory_hud_gate_error": inventory_control["hud_gate_error"],
            "item_activation_inputs": 0,
            "save_write": False,
            "semantic_limit": "This pre-action capture is raw container membership only; action observations are recorded separately."
        }
        OBSERVATION["native_owner_capture_complete"] = True
        save_observation()
        action_spec = importlib.util.spec_from_file_location("iteration1364_item_action_attempt2", RUN.parent / "action.py")
        if action_spec is None or action_spec.loader is None:
            raise RuntimeError("could not load the bounded item-action observer")
        action_module = importlib.util.module_from_spec(action_spec)
        action_spec.loader.exec_module(action_module)
        action_module.run(cap, owner_capture_controller, hwnd)
        OBSERVATION["item_transfer_action_complete"] = True
        save_observation()
    return snap



def click_current_cursor(hwnd, hold=0.35):
    user32 = C.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = W.HWND
    user32.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
    user32.SendInput.restype = W.UINT
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing target press: owned game is not foreground")
    def button(down):
        item = menu._INPUT(); item.type = 0
        from automation.render_capture import _MOUSEINPUT
        item.mi = _MOUSEINPUT(0,0,0,0x0002 if down else 0x0004,0,0)
        return item
    down = user32.SendInput(1, C.pointer(button(True)), C.sizeof(menu._INPUT))
    if down != 1:
        raise RuntimeError(f"target left-down inserted {down}/1 events")
    try:
        time.sleep(hold)
    finally:
        up = user32.SendInput(1, C.pointer(button(False)), C.sizeof(menu._INPUT))
        if up != 1:
            raise RuntimeError(f"target left-up inserted {up}/1 events")
    return {"button_down":down,"button_up":up,"hold_s":hold,"cursor_movement_after_gate":False}

original_drag = menu._move_and_click
DRAGS = iter([((770,235), "menu", None), ((210,232), "load", "slot1"),
              ((618,693), "slot1", "gameplay")])

def gated_drag(hwnd, x, y, **kwargs):
    point, before_state, after_state = next(DRAGS)
    if (x,y) != point:
        raise RuntimeError(f"unexpected drag coordinate {(x,y)}, expected {point}")
    screen_gate(hwnd, before_state)
    result = checked_move_and_click(hwnd,x,y,**kwargs)
    if after_state:
        time.sleep(0.8)
        image = screen_gate(hwnd,after_state,timeout=60 if after_state == "gameplay" else 20)
        if point == (618,693):
            capture_frame_and_identity(hwnd,None)
    return result


original_hover = menu._hover

# Reuse the retained read-only native owner/item decoder; gate every real input
# against the exact foreground game HWND, owning PID/TID, GX-Class and live title.
import importlib.util
from types import SimpleNamespace
capture_spec = importlib.util.spec_from_file_location("iteration937_capture", PROJECT / "runs" / "iteration937-equipment" / "capture.py")
cap = importlib.util.module_from_spec(capture_spec)
capture_spec.loader.exec_module(cap)
U.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]
U.GetWindowThreadProcessId.restype = W.DWORD
U.GetClassNameW.argtypes = [W.HWND, W.LPWSTR, C.c_int]
U.GetClassNameW.restype = C.c_int
U.GetClientRect.argtypes = [W.HWND, C.POINTER(W.RECT)]
U.GetClientRect.restype = W.BOOL
U.ClientToScreen.argtypes = [W.HWND, C.POINTER(W.POINT)]
U.ClientToScreen.restype = W.BOOL
U.SetCursorPos.argtypes = [C.c_int, C.c_int]
U.SetCursorPos.restype = W.BOOL
U.SendInput.argtypes = [W.UINT, C.c_void_p, C.c_int]
U.SendInput.restype = W.UINT

def owned_game_pid():
    rows = [r for r in process_rows() if r.get("name", "").casefold() == "goldenland.exe"
            and norm(r.get("executable_path") or "") == norm(str(GAME))]
    if len(rows) != 1:
        raise RuntimeError(f"expected one owned disposable game process, found {len(rows)}")
    return int(rows[0]["pid"])

def foreground_identity(hwnd, phase):
    foreground = U.GetForegroundWindow()
    target_pid, foreground_pid = W.DWORD(), W.DWORD()
    target_tid = U.GetWindowThreadProcessId(hwnd, C.byref(target_pid))
    foreground_tid = U.GetWindowThreadProcessId(foreground, C.byref(foreground_pid)) if foreground else 0
    target_title = menu._window_title(hwnd)
    foreground_title = menu._window_title(foreground) if foreground else ""
    class_buffer = C.create_unicode_buffer(256)
    class_length = U.GetClassNameW(hwnd, class_buffer, len(class_buffer))
    window_class = class_buffer.value if class_length else ""
    expected_pid = owned_game_pid()
    proof = {"phase": phase, "hwnd": int(hwnd), "foreground_hwnd": int(foreground or 0),
             "target_pid": target_pid.value, "foreground_pid": foreground_pid.value,
             "target_tid": int(target_tid), "foreground_tid": int(foreground_tid),
             "target_title": target_title, "foreground_title": foreground_title,
             "window_class": window_class}
    OBSERVATION.setdefault("foreground_checks", []).append(proof)
    if (foreground != hwnd or target_pid.value != expected_pid or foreground_pid.value != expected_pid
            or not target_tid or foreground_tid != target_tid or not target_title
            or foreground_title != target_title or window_class != "GX-Class"):
        raise RuntimeError(f"foreground identity gate refused input: {proof}; expected_pid={expected_pid}")
    return proof

def checked_move_and_click(hwnd, x, y, hold=0.35, steps=6):
    from automation.render_capture import _MOUSEINPUT
    if steps <= 0:
        raise ValueError("steps must be positive")
    rect = W.RECT()
    if not U.GetClientRect(hwnd, C.byref(rect)) or not (0 <= x < rect.right and 0 <= y < rect.bottom):
        raise RuntimeError(f"click target is outside the live client rect: {(x, y)} / {rect.right, rect.bottom}")
    origin = W.POINT(0, 0)
    if not U.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    start = W.POINT(origin.x + 8, origin.y + 8)
    end = W.POINT(origin.x + x, origin.y + y)
    def mouse_event(dx, dy, flags):
        item = menu._INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(dx, dy, 0, flags, 0, 0)
        return item
    foreground_identity(hwnd, "before_initial_pointer_move")
    if not U.SetCursorPos(start.x, start.y):
        raise C.WinError(C.get_last_error())
    time.sleep(0.2)
    moved = 0
    for _ in range(1, steps + 1):
        foreground_identity(hwnd, "before_relative_pointer_move")
        dx, dy = (end.x - start.x) // steps, (end.y - start.y) // steps
        sent = U.SendInput(1, C.pointer(mouse_event(dx, dy, 0x0001)), C.sizeof(menu._INPUT))
        if sent != 1:
            raise RuntimeError(f"relative mouse movement inserted {sent}/1 events")
        moved += sent
        time.sleep(0.08)
    foreground_identity(hwnd, "before_exact_target_move")
    if not U.SetCursorPos(end.x, end.y):
        raise C.WinError(C.get_last_error())
    time.sleep(0.25)
    foreground_identity(hwnd, "immediately_before_left_down")
    pressed = U.SendInput(1, C.pointer(mouse_event(0, 0, 0x0002)), C.sizeof(menu._INPUT))
    if pressed != 1:
        raise RuntimeError(f"left-down inserted {pressed}/1 events")
    try:
        time.sleep(hold)
    finally:
        try:
            foreground_identity(hwnd, "before_left_up")
        except Exception as exc:
            OBSERVATION.setdefault("foreground_release_warnings", []).append(repr(exc))
        released = U.SendInput(1, C.pointer(mouse_event(0, 0, 0x0004)), C.sizeof(menu._INPUT))
        if released != 1:
            raise RuntimeError(f"left-up inserted {released}/1 events")
    return {"key": "CLICK", "screen_point": [end.x, end.y], "client_point": [x, y],
            "move_events": moved, "down_events": pressed, "up_events": released,
            "hold_s": hold, "count": 1, "foreground_identity_checked": True}

def checked_hover(hwnd, x, y, seconds=1.25, steps=6):
    from automation.render_capture import _MOUSEINPUT
    if steps <= 0:
        raise ValueError("steps must be positive")
    rect = W.RECT()
    if not U.GetClientRect(hwnd, C.byref(rect)) or not (0 <= x < rect.right and 0 <= y < rect.bottom):
        raise RuntimeError(f"hover target is outside the live client rect: {(x, y)} / {rect.right, rect.bottom}")
    origin = W.POINT(0, 0)
    if not U.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    start = W.POINT(origin.x + 8, origin.y + 8)
    end = W.POINT(origin.x + x, origin.y + y)
    def movement_event(dx, dy):
        item = menu._INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(dx, dy, 0, 0x0001, 0, 0)
        return item
    foreground_identity(hwnd, "before_inventory_hover_initial_pointer_move")
    if not U.SetCursorPos(start.x, start.y):
        raise C.WinError(C.get_last_error())
    time.sleep(0.2)
    moved = 0
    for _ in range(steps):
        foreground_identity(hwnd, "before_inventory_hover_relative_pointer_move")
        dx, dy = (end.x - start.x) // steps, (end.y - start.y) // steps
        sent = U.SendInput(1, C.pointer(movement_event(dx, dy)), C.sizeof(menu._INPUT))
        if sent != 1:
            raise RuntimeError(f"relative hover movement inserted {sent}/1 events")
        moved += sent
        time.sleep(0.08)
    foreground_identity(hwnd, "before_inventory_hover_exact_target_move")
    if not U.SetCursorPos(end.x, end.y):
        raise C.WinError(C.get_last_error())
    time.sleep(0.25)
    foreground_identity(hwnd, "before_inventory_hover_settle")
    time.sleep(seconds)
    return {"key": "HOVER", "screen_point": [end.x, end.y], "client_point": [x, y],
            "move_events": moved, "button_events": 0, "settle_s": seconds,
            "foreground_identity_checked": True}

class OwnerCaptureController:
    GAME = GAME
    RUN = RUN
    driver = SimpleNamespace(_grab=menu._grab, _hover=checked_hover,
                             _move_and_click=checked_move_and_click)
    @staticmethod
    def load():
        pid = owned_game_pid()
        return {"processes": {"goldenland": {"pid": pid}}}
    @staticmethod
    def check_process(pid, expected_game):
        rows = [r for r in process_rows() if r.get("name", "").casefold() == "goldenland.exe"
                and norm(r.get("executable_path") or "") == norm(str(expected_game))]
        if len(rows) != 1 or int(rows[0]["pid"]) != int(pid) or norm(str(expected_game)) != norm(str(GAME)):
            raise RuntimeError("owned game process/path changed during owner capture")
    @staticmethod
    def focus(hwnd):
        foreground_identity(hwnd, "inventory_focus_refusal_gate")
        return True

owner_capture_controller = OwnerCaptureController()

original_hover = menu._hover
HOVERS = iter([((756,451),"visible guard candidate"), ((706,412),"visible second person candidate"), ((644,500),"visible hero candidate")])

def gated_hover(hwnd,x,y,seconds=8.0):
    raise RuntimeError("Iteration1364 permits item hovers only through the exact-row action module")

menu._move_and_click = gated_drag
menu._hover = gated_hover
sys.argv = MENU_ARGV

# This file exists before any launch and records the exact paths, arrays and cwd.
OBSERVATION["reference_calibration"] = CALIBRATION
OBSERVATION["reference_sha256"] = {k: hashlib.sha256(path.read_bytes()).hexdigest()
                                    for k,(path,_) in REFERENCES.items()}
save_observation()
stdout_buffer = io.StringIO()
try:
    with redirect_stdout(stdout_buffer):
        harness_rc = menu.main()
    harness_text = stdout_buffer.getvalue()
    assert_writable_target(RUN / "harness-stdout.log").write_text(harness_text,encoding="utf-8")
    summary = None
    matches = list(re.finditer(r'\{\s*"run"\s*:', harness_text))
    if matches:
        try:
            summary, _ = json.JSONDecoder().raw_decode(harness_text[matches[-1].start():])
        except json.JSONDecodeError:
            summary = None
    OBSERVATION["harness"] = {"return_code": harness_rc, "stdout_log": (RUN.relative_to(PROJECT).as_posix() + "/harness-stdout.log"),
                              "summary": summary}
    OBSERVATION["status"] = "COMPLETED" if harness_rc == 0 else "FAILED"
except BaseException as exc:
    OBSERVATION["status"] = "FAILED"
    OBSERVATION["error"] = f"{type(exc).__name__}: {exc}"
    try:
        assert_writable_target(RUN / "harness-stdout.log").write_text(stdout_buffer.getvalue(),encoding="utf-8")
    except Exception:
        pass
finally:
    save_observation()
if OBSERVATION.get("status") != "COMPLETED":
    raise SystemExit(1)
