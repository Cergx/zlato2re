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

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
from automation.disposable import WORK
from automation.goldenctl import inspect, process_rows
from automation.lifecycle import norm
from tools import _native_menu_input as menu

RUN = assert_writable_target(Path(__file__).resolve().parent)
PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if RUN.resolve() != (PROJECT / "runs" / "iteration1173-c050-d143-live-join/attempt-03").resolve():
    raise RuntimeError(f"unexpected run target: {RUN}")
if any(RUN.resolve().is_relative_to(p) for p in PROTECTED):
    raise RuntimeError("run target overlaps a protected input")
if (RUN / "route-observation.json").exists() or (RUN / "execution-manifest.json").exists():
    raise FileExistsError("refusing to overwrite Iteration1173 evidence")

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
             "DRAG@770:235,DRAG@210:322,DRAG@618:693,HOVER@0:0",
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.0", "--menu-colors", "1800"]
EXECUTION_MANIFEST = {
    "iteration": 1173,
    "named_contract": "fresh screenshot-derived cursor candidates; cursor hit pointer -> Client ID2 -> unique Server actor key2; at most one gated click",
    "purpose": "load the existing slot2 candidate save; content-gate the menu transitions; derive a bounded cursor-only scan from the fresh gameplay screenshot; click only after a fresh unique Client ID2/Server key2 numeric join",
    "outer_process": {"argv": [str(Path(sys.executable).resolve()), str(Path(__file__).resolve())],
                      "cwd": str(PROJECT), "shell": False, "timeout_seconds": 420},
    "harness_arguments": MENU_ARGV,
    "working_directory": str(WORK),
    "resolved_paths": {"project_root": str(PROJECT), "run_target": str(RUN.resolve()),
                        "runtime_work": str(WORK), "dxwnd_executable": str(DXWND),
                        "game_executable": str(GAME), "client_module": str(CLIENT_DLL),
                        "server_module": str(SERVER_DLL)},
    "dxwnd_child_arguments": [str(DXWND), "/C:dxwnd.ini", "/R:1"],
    "dxwnd_child_cwd": str((WORK / "dxwnd").resolve()),
    "memory_access": "OpenProcess(PROCESS_QUERY_INFORMATION|PROCESS_VM_READ); ReadProcessMemory only; no debugger or writes",
    "input_scope": "three screenshot-content-gated proven slot1 menu drags; bounded cursor-only scan derived from the fresh gameplay screenshot; at most one left hold, only after a fresh unique Client ID2/Server key2 numeric association is proven; no save",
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
        gate_threshold = 1.2 if expected in ("load", "slot1", "slot2") else 18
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
OBSERVATION = {"iteration": 1173, "screenshot_gates": [], "snapshots": [],
               "named_contract": EXECUTION_MANIFEST["named_contract"],
               "interpretation_limit": "Pointer identity and Client-ID-to-Server-key equality only. Action/resource fields remain raw; no destination, dialogue, attackability, or movement semantics inferred."}


def save_observation():
    assert_writable_target(RUN / "route-observation.json").write_text(
        json.dumps(OBSERVATION, ensure_ascii=False, indent=2), encoding="utf-8")


def slot2_row_metrics(image):
    if image.size != (1024, 768):
        return {"dark_text_fraction": 0.0, "row2_minus_row1_mean": -999.0}
    row1 = image.crop((55, 200, 375, 265)).convert("L")
    row2 = image.crop((55, 290, 375, 355)).convert("L")
    dark = sum(row2.histogram()[:80]) / (row2.width * row2.height)
    delta = ImageStat.Stat(row2).mean[0] - ImageStat.Stat(row1).mean[0]
    return {"dark_text_fraction": dark, "row2_minus_row1_mean": delta}


def state_score(image, expected):
    if image.size != (1024, 768):
        return [999.0]
    if expected == "slot2":
        metrics = slot2_row_metrics(image)
        return [0.0] if metrics["dark_text_fraction"] >= 0.03 and metrics["row2_minus_row1_mean"] > 3 else [999.0]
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
        threshold = 1.2 if expected in ("load", "slot1", "slot2") else 18
        if max(scores) <= threshold:
            path = assert_writable_target(RUN / f"gate-{len(OBSERVATION['screenshot_gates']):02d}-{expected}.png")
            image.save(path)
            gate_record = {"expected": expected, "score_rgb_mean_by_roi": scores,
                "threshold": threshold, "path": str(path.relative_to(PROJECT)),
                "reference": ("dynamic slot-row gate: row2 text-presence >= 0.03 and row2 mean > row1 mean + 3"
                              if expected == "slot2" else str(REFERENCES[expected][0].relative_to(PROJECT))),
                "foreground_verified": True}
            if expected == "slot2":
                gate_record.update(slot2_row_metrics(image))
            OBSERVATION["screenshot_gates"].append(gate_record)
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


def hero_owner_snapshot(handle, client_by_id):
    world = u32(handle, SERVER_WORLD_GLOBAL)
    if not world:
        return {"status": "UNRESOLVED", "reason": "server world is null"}
    hero_rows = []
    actor_entries = slots(handle, world, 0x2564, 0x256C, 0x2568, "server actor table")
    for entry in actor_entries:
        ptr = entry["pointer"]
        if not ptr:
            continue
        header = struct.unpack("<6I", read_exact(handle, ptr, 0x18))
        if header[0] != SERVER_TYPE2_VTABLE or header[5] & 0x3E != 2:
            continue
        try:
            raw_name = read_exact(handle, ptr + 0x4C, 0x110)
            name = raw_name.split(b"\0", 1)[0].decode("cp1251", errors="replace")
        except OSError:
            continue
        if name == "Hero":
            hero_rows.append({"slot": entry["slot"], "pointer": ptr,
                              "header": header, "name": name})
    if len(hero_rows) != 1:
        return {"status": "UNRESOLVED", "reason": "unique Server type2 Hero actor not established",
                "candidate_count": len(hero_rows)}
    hero = hero_rows[0]
    actor_key = hero["header"][1]
    owner_key = hero["header"][4]
    if not owner_key:
        return {"status": "UNRESOLVED", "reason": "Hero actor owner key is zero",
                "actor_key": actor_key}
    client_matches = [obj for obj in client_by_id.values()
                      if obj.get("entity_id") == actor_key and obj.get("name_region_cp1251") == "Hero"]
    manager = u32(handle, 0x14088DF8)
    if not manager:
        return {"status": "UNRESOLVED", "reason": "item manager is null",
                "actor_key": actor_key, "owner_key": owner_key}
    map_count = u32(handle, manager + 0x0C)
    map_ptr = u32(handle, manager + 0x10)
    if map_count > 65536 or (map_count and not map_ptr):
        return {"status": "UNRESOLVED", "reason": "invalid current-owner map",
                "actor_key": actor_key, "owner_key": owner_key, "map_count": map_count}
    pairs = list(struct.iter_unpack("<II", read_exact(handle, map_ptr, map_count * 8))) if map_count else []
    owners = [ptr for key, ptr in pairs if key == owner_key]
    if len(owners) != 1 or not owners[0]:
        return {"status": "UNRESOLVED", "reason": "Hero owner key does not map uniquely",
                "actor_key": actor_key, "owner_key": owner_key, "owner_matches": len(owners)}
    owner = owners[0]
    owner_entries = slots(handle, owner, 0x0C, 0x10, 0x14, "Hero owner item slots")
    item_entries = slots(handle, manager, 0x18, 0x1C, 0x20, "item manager slots")
    item_ptrs = {entry["slot"]: entry["pointer"] for entry in item_entries}
    reference812 = []
    for entry in owner_entries:
        ptr = item_ptrs.get(entry["pointer"])
        if not ptr:
            continue
        raw = read_exact(handle, ptr, 0xC0)
        reference = struct.unpack_from("<I", raw, 0xA8)[0]
        amount = struct.unpack_from("<i", raw, 0xB0)[0]
        if reference == 812:
            reference812.append({"owner_slot": entry["slot"], "item_key": entry["pointer"],
                                 "item_pointer": hex(ptr), "reference_0xa8": reference,
                                 "signed_amount_0xb0": amount})
    total = sum(row["signed_amount_0xb0"] for row in reference812) & 0xFFFFFFFF
    if total & 0x80000000:
        total -= 0x100000000
    return {"status": "CAPTURED", "actor_key": actor_key, "actor_pointer": hex(hero["pointer"]),
            "actor_name": hero["name"], "owner_key_actor_plus_0x10": owner_key,
            "owner_pointer": hex(owner), "client_hero_identity_matches": len(client_matches) == 1,
            "client_hero_match_count": len(client_matches),
            "reference812_items": reference812, "reference812_signed_count": total,
            "reference_source": "live item record +0xa8 reference and signed +0xb0 amount; full occupied Hero owner list"}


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
        try:
            hero_owner = hero_owner_snapshot(handle, client_by_id)
        except Exception as exc:
            hero_owner = {"status": "UNRESOLVED", "error": f"{type(exc).__name__}: {exc}"}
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
            "hero_owner_reference812": hero_owner,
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
    result = original_drag(hwnd,x,y,**kwargs)
    if after_state:
        time.sleep(0.8)
        image = screen_gate(hwnd,after_state,timeout=60 if after_state == "gameplay" else 20)
        if point == (618,693):
            capture_frame_and_identity(hwnd,None)
    return result


original_hover = menu._hover

def _color_components(image, kind, crop):
    x0, y0, x1, y1 = crop
    px = image.load()
    pending = set()
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            r, g, b = px[xx, yy][:3]
            if kind == "blue":
                keep = b > 65 and b > 1.35 * r and b > 1.05 * g
            else:
                keep = r > 120 and b > 70 and r > 1.35 * g and b > 1.15 * g
            if keep:
                pending.add((xx, yy))
    out = []
    while pending:
        seed = pending.pop()
        stack = [seed]
        minx = maxx = seed[0]
        miny = maxy = seed[1]
        count = 0
        while stack:
            xx, yy = stack.pop()
            count += 1
            minx, maxx = min(minx, xx), max(maxx, xx)
            miny, maxy = min(miny, yy), max(maxy, yy)
            for nx in range(max(x0, xx - 1), min(x1, xx + 2)):
                for ny in range(max(y0, yy - 1), min(y1, yy + 2)):
                    q = (nx, ny)
                    if q in pending:
                        pending.remove(q)
                        stack.append(q)
        if count >= 18:
            out.append({"area": count, "bbox": [minx, miny, maxx, maxy]})
    return sorted(out, key=lambda item: item["area"], reverse=True)

def _scan_candidates(image):
    width, height = image.size
    crop = (80, 180, min(width, 800), min(height, 610))
    blue = _color_components(image, "blue", crop)
    pink = _color_components(image, "pink", crop)
    if not blue and not pink:
        raise RuntimeError("fresh gameplay screenshot contains no qualifying blue/pink actor component; no cursor scan sent")
    anchor = (blue or pink)[0]["bbox"]
    nearby = []
    for comp in pink:
        a, b, c, d = comp["bbox"]
        if a <= anchor[2] + 28 and c >= anchor[0] - 28 and b <= anchor[3] + 28 and d >= anchor[1] - 28:
            nearby.append(comp["bbox"])
    boxes = [anchor] + nearby
    core = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
    x0 = max(80, core[0] - 88)
    y0 = max(100, core[1] - 64)
    x1 = min(width - 24, core[2] + 88)
    y1 = min(height - 40, core[3] + 36)
    step = 8
    points = [(x, y) for y in range(y0 + step // 2, y1, step) for x in range(x0 + step // 2, x1, step)]
    def dist(p):
        x, y = p
        dx = max(core[0] - x, 0, x - core[2])
        dy = max(core[1] - y, 0, y - core[3])
        return (dx * dx + dy * dy, y, x)
    points.sort(key=dist)
    truncated = len(points) > 600
    points = points[:600]
    return points, {"image_size": [width, height], "crop": list(crop), "blue_components": blue[:8], "pink_components": pink[:8], "actor_color_core_bbox": core, "scan_region": [x0, y0, x1, y1], "grid_spacing_px": step, "candidate_count": len(points), "candidate_limit_applied": truncated}

def gated_hover(hwnd, x, y, seconds=0.0):
    # HOVER@0:0 is a harness trigger only. Candidate coordinates come from a
    # fresh, screenshot-content-gated frame; this observer never reuses a fixed point.
    image = screen_gate(hwnd, "gameplay")
    gate_summary = OBSERVATION["screenshot_gates"][-1].copy()
    points, geometry = _scan_candidates(image.convert("RGB"))
    baseline_rows = OBSERVATION.get("snapshots", [])
    if not baseline_rows:
        raise RuntimeError("no same-session baseline identity snapshot; refusing scan")
    baseline = baseline_rows[-1]
    client_rows = baseline.get("client_entities", [])
    target_clients = [e for e in client_rows if int(e.get("entity_id", -1)) == 2]
    if len(target_clients) != 1:
        raise RuntimeError(f"baseline Client ID2 is not unique: {len(target_clients)}")
    if target_clients[0].get("name_region_cp1251") != "Земфира":
        scan = {"target_gate": "CLIENT_ID2_NOT_ZEMFIRA_NO_CLICK", "target_click_sent": False,
                "observed_name": target_clients[0].get("name_region_cp1251")}
        OBSERVATION["screenshot_derived_hover_scan"] = scan
        OBSERVATION["status"] = "CLIENT_ID2_NOT_ZEMFIRA_NO_CLICK"
        save_observation()
        return {"key": "CLIENT_ID2_NOT_ZEMFIRA_NO_CLICK", "target_click_sent": False}
    target_ptr = int(target_clients[0]["pointer"], 16)
    server_rows = baseline.get("server_type2_actor_records_by_key", {}).get("2", [])
    if len(server_rows) != 1 or int(server_rows[0].get("actor_key", -1)) != 2:
        raise RuntimeError(f"baseline Server actor key2 is not unique: {len(server_rows)}")
    server_ptr = int(server_rows[0]["pointer"], 16)
    owner = int(baseline["owner_pointer"], 16)
    pid = int(baseline["pid"])
    ptr_to_ids = {}
    for e in client_rows:
        ptr_to_ids.setdefault(int(e["pointer"], 16), []).append(int(e["entity_id"]))
    if len(ptr_to_ids) != len(client_rows) or any(len(ids) != 1 for ids in ptr_to_ids.values()):
        raise RuntimeError("baseline Client pointer map is not one-to-one")
    handle = K.OpenProcess(0x410, False, pid)
    if not handle:
        raise RuntimeError(f"read-only OpenProcess failed for baseline pid {pid}")
    scan = {"geometry": geometry, "candidate_count": len(points), "samples": 0,
            "hit_counts_by_client_id": {}, "hit_points": [], "target_gate": "NOT_REACHED",
            "target_client_id": 2, "target_click_sent": False,
            "baseline_client_pointer": hex(target_ptr), "baseline_server_key2_pointer": hex(server_ptr)}
    OBSERVATION["screenshot_derived_hover_scan"] = scan
    OBSERVATION["fresh_gameplay_gate"] = gate_summary
    save_observation()
    target_point = None
    try:
        for i, (px, py) in enumerate(points):
            if U.GetForegroundWindow() != hwnd:
                raise RuntimeError("game lost foreground before cursor-only scan sample")
            original_hover(hwnd, px, py, 0.05)
            hit_ptr = u32(handle, owner + 0x418)
            ids = ptr_to_ids.get(hit_ptr, [])
            scan["samples"] = i + 1
            if len(ids) == 1:
                entity_id = ids[0]
                key = str(entity_id)
                scan["hit_counts_by_client_id"][key] = scan["hit_counts_by_client_id"].get(key, 0) + 1
                if len(scan["hit_points"]) < 160:
                    scan["hit_points"].append({"point": [px, py], "client_id": entity_id, "hit_pointer": hex(hit_ptr)})
                if entity_id == 2 and hit_ptr == target_ptr:
                    target_point = (px, py)
                    scan["target_gate"] = "SCREENSHOT_DERIVED_OWNER_POINTER_MATCHED_CLIENT_ID2"
                    break
            if (i + 1) % 32 == 0:
                save_observation()
        save_observation()
    finally:
        if not K.CloseHandle(handle):
            raise C.WinError(C.get_last_error())
    if target_point is None:
        scan["target_gate"] = "NO_FRESH_ID2_HOVER_HIT_NO_CLICK"
        OBSERVATION["status"] = "NO_FRESH_ID2_HIT_NO_CLICK"
        save_observation()
        return {"key": "HOVER_SCAN_NO_FRESH_ID2_HIT", "scan_samples": scan["samples"],
                "scan_candidates": len(points), "hit_counts_by_client_id": scan["hit_counts_by_client_id"],
                "target_click_sent": False}

    # Recheck current visual state and save only the JSON-safe gate record, never
    # the PIL Image object returned by screen_gate().
    screen_gate(hwnd, "gameplay")
    gate_summary = OBSERVATION["screenshot_gates"][-1].copy()
    fresh = capture_frame_and_identity(hwnd, target_point)
    fresh_hits = [e for e in fresh.get("hit_target_entities", []) if int(e.get("entity_id", -1)) == 2]
    fresh_server = fresh.get("server_type2_actor_records_by_key", {}).get("2", [])
    joined = fresh_hits[0].get("server_type2_actor_key_matches", []) if len(fresh_hits) == 1 else []
    gate = {"iteration": 1173, "target": "fresh screenshot-derived Client ID2 / numeric Server actor key2 join",
            "point_client_xy": list(target_point), "screenshot_gate": gate_summary,
            "fresh_screenshot_sha256": fresh.get("screenshot_sha256"),
            "owner_hit_pointer": fresh.get("owner_hit_target_plus_0x418"),
            "fresh_hit_client_ids": fresh.get("hit_target_client_entity_ids"),
            "baseline_client_pointer": hex(target_ptr), "baseline_server_key2_pointer": hex(server_ptr),
            "fresh_server_key2_pointer": fresh_server[0].get("pointer") if len(fresh_server) == 1 else None,
            "input_attempted": False, "button_down_sent": False, "button_up_sent": False,
            "target_click_sent": False,
            "interpretation_limit": "Pointer equality and numeric Client ID-to-Server actor key association only; field semantics are not inferred"}
    gate["passed"] = bool(
        fresh.get("hit_target_client_entity_ids") == [2]
        and len(fresh_hits) == len(fresh_server) == len(joined) == 1
        and fresh_hits[0].get("name_region_cp1251") == "Земфира"
        and int(fresh_hits[0]["pointer"], 16) == target_ptr
        and int(fresh_server[0]["pointer"], 16) == server_ptr
        and fresh.get("owner_hit_target_plus_0x418") == hex(target_ptr)
        and int(joined[0].get("actor_key", -1)) == 2)
    OBSERVATION["click_gate"] = gate
    save_observation()
    if not gate["passed"]:
        scan["target_gate"] = "FRESH_IDENTITY_GATE_FAILED_NO_CLICK"
        OBSERVATION["status"] = "FRESH_IDENTITY_GATE_FAILED_NO_CLICK"
        save_observation()
        return {"key": "ID2_FRESH_GATE_CLOSED_NO_CLICK", "point": list(target_point), "target_click_sent": False}

    gate["input_attempted"] = True
    save_observation()
    click = original_drag(hwnd, target_point[0], target_point[1], hold=0.35, steps=6)
    gate.update({"button_down_sent": click.get("down_events") == 1,
                 "button_up_sent": click.get("up_events") == 1, "target_click_sent": True,
                 "input_record": click})
    scan["target_click_sent"] = True
    scan["target_point"] = list(target_point)
    scan["target_gate"] = "PASS_FRESH_UNIQUE_ID2_KEY2_JOIN_SINGLE_CLICK"
    OBSERVATION["status"] = "SINGLE_ID2_CLICK_POST_CAPTURE_PENDING"
    save_observation()
    time.sleep(4.0)
    after = capture_frame_and_identity(hwnd, target_point)
    OBSERVATION.setdefault("event_samples", []).append({"target": "screenshot-derived ID2 / Server key2",
        "point": list(target_point), "before": fresh, "after": after,
        "wait_after_click_seconds": 4.0, "click_input": click, "raw_fields_only": True})
    OBSERVATION["status"] = "SINGLE_ID2_CLICK_CAPTURED"
    save_observation()
    return {"key": "HOVER_SCAN_ID2_IDENTITY_GATED_CLICK", "point": list(target_point),
            "scan_samples": scan["samples"], "hit_counts_by_client_id": scan["hit_counts_by_client_id"],
            "target_click_sent": True, "down_events": click.get("down_events"),
            "up_events": click.get("up_events")}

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
    OBSERVATION["harness"] = {"return_code": harness_rc, "stdout_log": "runs/iteration1173-c050-d143-live-join/attempt-03/harness-stdout.log",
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
