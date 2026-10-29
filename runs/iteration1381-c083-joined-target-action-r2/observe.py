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

RUN = assert_writable_target(Path(__file__).resolve().parent)
PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if RUN.resolve() != (PROJECT / "runs" / "iteration1381-c083-joined-target-action-r2").resolve():
    raise RuntimeError(f"unexpected run target: {RUN}")
if any(RUN.resolve().is_relative_to(p) for p in PROTECTED):
    raise RuntimeError("run target overlaps a protected input")
if (RUN / "route-observation.json").exists() or (RUN / "execution-manifest.json").exists():
    raise FileExistsError("refusing to overwrite Iteration1381 corrected joined target-action evidence")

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
             "DRAG@770:235,DRAG@210:232,DRAG@618:693,HOVER@1:1",
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]
EXECUTION_MANIFEST = {
    "iteration": 1381,
    "named_contract": "screenshot-gated slot1 RL_5: selected source+row+0x68, one fresh screenshot-grounded pointer hover and native hit/cursor/action observation; no button or gameplay action",
    "purpose": "load the existing slot1 RL_5 save; capture a settled baseline in the same game process, wait for exactly one client-relative point bound to that baseline SHA256, then make one foreground-verified pointer-only hover and capture the hit/source/target/action fields; no button, attack, gameplay action, save, memory write, or debugger",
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
    "capture_timing": "same-process settled gameplay baseline, hash-bound point selection from that exact screenshot, then one 0.8-second pointer-only hover and immediate read-only snapshot",
    "input_scope": "three screenshot-content-gated menu drags to the existing slot1 save; one point selected only after inspecting that process's fresh baseline and bound to its SHA256; one pointer-only hover, no button event, keyboard input, gameplay action, or save",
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
CALCULATOR_GLOBAL = 0x14088E00
CALCULATOR_ROWS_GLOBAL = 0x14088DF8
SERVER_TYPE2_VTABLE = SERVER_BASE + 0x8E4A8
CLIENT_OWNER_GLOBAL = 0x12110F28
CLIENT_TYPE2_VTABLE = 0x12125B28
OBSERVATION = {"iteration": 1381, "screenshot_gates": [], "snapshots": [],
               "target_hover_performed": False, "target_action_attempted": False,
               "target_button_events_sent": 0,
               "named_contract": EXECUTION_MANIFEST["named_contract"],
               "interpretation_limit": "Hover hit/selector values, source identity, row+0x68 bytes and action fields are raw observations. A point hit does not establish hostility, legal attack admission, damage, or safe bound; no button or gameplay action is sent."}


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
        selected_party_slot = u32(handle, owner + 0x434)
        party_table = u32(handle, owner + 0x3E8)
        party_capacity = u32(handle, owner + 0x3F0)
        party_bitmap_root = u32(handle, owner + 0x3EC)
        if party_capacity > 64:
            raise RuntimeError(f"party capacity {party_capacity} exceeds observation bound 64")
        selected_party_member_present = False
        selected_entity_id = None
        if selected_party_slot != 0xFFFFFFFF and selected_party_slot < party_capacity:
            if not party_table or not party_bitmap_root:
                raise RuntimeError("selected party slot has a null party table/bitmap root")
            party_bitmap = u32(handle, party_bitmap_root)
            if not party_bitmap:
                raise RuntimeError("selected party slot has a null occupancy bitmap")
            occupied = read_exact(handle, party_bitmap + selected_party_slot // 8, 1)[0]
            selected_party_member_present = bool(occupied & (1 << (selected_party_slot % 8)))
            if selected_party_member_present:
                selected_entity_id = u32(handle, party_table + selected_party_slot * 0x10C + 0x108)
        relevant_client_ids = set(hit_ids)
        if selected_entity_id is not None:
            relevant_client_ids.add(selected_entity_id)
        for entity_id in relevant_client_ids:
            client = client_by_id.get(entity_id)
            if client is None:
                continue
            client_pointer = int(client["pointer"], 16)
            resource_pointer = u32(handle, client_pointer + 0xA5C)
            resource_name = None
            if resource_pointer:
                try:
                    resource_name = read_exact(handle, resource_pointer + 8, 260).split(bytes([0]), 1)[0].decode("cp1251", errors="replace")
                except (OSError, ValueError):
                    pass
            client["resource_pointer_raw"] = hex(resource_pointer) if resource_pointer else None
            client["resource_name_cp1251"] = resource_name
        relevant_keys = set(relevant_client_ids)
        server_type2_vtable_slots_raw = None
        if any(server_by_key.get(key) for key in relevant_keys):
            server_type2_vtable_slots_raw = {
                "plus_0x14": u32(handle, SERVER_TYPE2_VTABLE + 0x14),
                "plus_0x50": u32(handle, SERVER_TYPE2_VTABLE + 0x50)}
        for key in relevant_keys:
            for actor in server_by_key.get(key, []):
                actor_pointer = int(actor["pointer"], 16)
                actor.update({
                    "raw_actor_plus_0x1504": u32(handle, actor_pointer + 0x1504),
                    "raw_actor_plus_0x2660": u32(handle, actor_pointer + 0x2660),
                    "raw_actor_plus_0xF54": u32(handle, actor_pointer + 0xF54)})
        calculator_row_lookup = {
            "calculator_global_va": hex(CALCULATOR_GLOBAL),
            "row_table_global_va": hex(CALCULATOR_ROWS_GLOBAL),
            "status": "selected-source-unbound",
            "lookup_basis": "static selector FUN_14053e08 reads selected source Server actor+0x109c; this capture records that field and probes only the corresponding manager index",
        }
        try:
            calculator_object = u32(handle, CALCULATOR_GLOBAL)
            calculator_row_lookup["calculator_object_pointer_raw"] = hex(calculator_object)
            if calculator_object:
                calculator_vtable = u32(handle, calculator_object)
                calculator_row_lookup["calculator_vtable_raw"] = hex(calculator_vtable)
                calculator_row_lookup["selector_method_plus_0x14_raw"] = hex(u32(handle, calculator_vtable + 0x14))
                calculator_row_lookup["mask_method_plus_0x50_raw"] = hex(u32(handle, calculator_vtable + 0x50))
            source_records = server_by_key.get(selected_entity_id, []) if selected_entity_id is not None else []
            calculator_row_lookup["selected_source_server_record_count"] = len(source_records)
            if len(source_records) == 1:
                source_actor_pointer = int(source_records[0]["pointer"], 16)
                source_lookup_key = u32(handle, source_actor_pointer + 0x109C)
                calculator_row_lookup["selected_source_entity_id"] = selected_entity_id
                calculator_row_lookup["selected_source_actor_pointer_raw"] = hex(source_actor_pointer)
                calculator_row_lookup["selected_source_actor_plus_0x109c_raw"] = source_lookup_key
                manager = u32(handle, CALCULATOR_ROWS_GLOBAL)
                calculator_row_lookup["row_table_manager_pointer_raw"] = hex(manager)
                if not manager:
                    calculator_row_lookup["status"] = "row-table-manager-null"
                else:
                    count = u32(handle, manager + 0x1C)
                    array_pointer = u32(handle, manager + 0x18)
                    bitmap_pointer = u32(handle, manager + 0x20)
                    calculator_row_lookup.update({
                        "row_table_count_plus_0x1c": count,
                        "row_array_pointer_plus_0x18_raw": hex(array_pointer),
                        "row_occupancy_bitmap_plus_0x20_raw": hex(bitmap_pointer),
                    })
                    if count > 65536:
                        calculator_row_lookup["status"] = "row-table-count-over-observation-bound"
                    elif source_lookup_key >= count:
                        calculator_row_lookup["status"] = "index-out-of-range-no-entry"
                    elif not bitmap_pointer:
                        calculator_row_lookup["status"] = "row-occupancy-bitmap-null"
                    else:
                        occupancy_byte = read_exact(handle, bitmap_pointer + source_lookup_key // 8, 1)[0]
                        occupied = bool(occupancy_byte & (1 << (source_lookup_key & 7)))
                        calculator_row_lookup["row_occupancy_byte"] = occupancy_byte
                        calculator_row_lookup["row_occupied"] = occupied
                        if not occupied:
                            calculator_row_lookup["status"] = "unoccupied-no-entry"
                        elif not array_pointer:
                            calculator_row_lookup["status"] = "occupied-row-array-null"
                        else:
                            row_pointer = u32(handle, array_pointer + source_lookup_key * 4)
                            calculator_row_lookup["selected_row_pointer_raw"] = hex(row_pointer)
                            if not row_pointer:
                                calculator_row_lookup["status"] = "occupied-null-row-pointer"
                            else:
                                row_header = read_exact(handle, row_pointer, 12)
                                row_vtable, row_type = struct.unpack_from("<II", row_header, 0)[0], struct.unpack_from("<I", row_header, 8)[0]
                                row_string_pointer = u32(handle, row_pointer + 0x68)
                                row_string_source = row_string_pointer or (SERVER_BASE + 0x9224C)
                                row_string_bytes = bytearray()
                                row_string_terminated = False
                                row_string_read_error = None
                                try:
                                    for string_offset in range(0x104):
                                        string_byte = read_exact(handle, row_string_source + string_offset, 1)[0]
                                        if string_byte == 0:
                                            row_string_terminated = True
                                            break
                                        row_string_bytes.append(string_byte)
                                except (OSError, ValueError, RuntimeError) as exc:
                                    row_string_read_error = f"{type(exc).__name__}: {exc}"
                                calculator_row_lookup.update({
                                    "selected_row_header_12_bytes": row_header.hex(),
                                    "selected_row_string_pointer_plus_0x68_raw": hex(row_string_pointer),
                                    "selected_row_string_source_raw": hex(row_string_source),
                                    "selected_row_string_source_kind": "row+0x68" if row_string_pointer else "DAT_1409224c",
                                    "selected_row_string_raw_until_nul_hex": bytes(row_string_bytes).hex(),
                                    "selected_row_string_decoded_cp1251_for_inspection": bytes(row_string_bytes).decode("cp1251", errors="replace"),
                                    "selected_row_string_nul_within_0x104": row_string_terminated,
                                    "selected_row_string_read_error": row_string_read_error,
                                    "normalizer_config_DAT_14088f14_raw": hex(u32(handle, 0x14088F14)),
                                    "selected_row_vtable_raw": hex(row_vtable),
                                    "selected_row_type_plus_0x08_raw": row_type,
                                    "selected_row_class": "type6" if row_type == 6 else "other-type",
                                    "status": "row-present",
                                })
            else:
                calculator_row_lookup["status"] = "selected-source-server-record-not-unique"
        except (OSError, ValueError, RuntimeError) as exc:
            calculator_row_lookup["capture_error"] = f"{type(exc).__name__}: {exc}"
            calculator_row_lookup["status"] = "read-failed"
        return {"phase": "baseline" if point is None else "cursor-hover",
            "point_client_xy": list(point) if point is not None else None,
            "pid": row["pid"], "executable_path": row.get("executable_path"),
            "modules": modules, "owner_pointer": hex(owner),
            "host_selected_party_binding": {
                "slot_index_raw_plus_0x434": selected_party_slot,
                "party_capacity": party_capacity,
                "member_present": selected_party_member_present,
                "selected_entity_id": selected_entity_id,
                "client_entity": client_by_id.get(selected_entity_id),
                "server_type2_actor_records_by_equal_key": server_by_key.get(selected_entity_id, [])},
            "server_type2_vtable_slots_raw": server_type2_vtable_slots_raw,
            "calculator_row_lookup": calculator_row_lookup,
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
    return snap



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
            time.sleep(5.0)
            capture_frame_and_identity(hwnd,None)
    return result


def fresh_gameplay_gate(hwnd, baseline_path):
    if U.GetForegroundWindow() != hwnd:
        raise RuntimeError("owned game is not foreground; refusing pointer input")
    current = menu._grab(hwnd).convert("RGB")
    stats = menu._stats(current)
    if current.size != (1024, 768) or stats["content_ratio"] <= 0.05:
        raise RuntimeError(f"not a verified 1024x768 gameplay frame: size={current.size}, stats={stats}")
    with Image.open(baseline_path) as opened:
        baseline_image = opened.convert("RGB")
    if baseline_image.size != current.size:
        raise RuntimeError(f"baseline/client size mismatch: {baseline_image.size} != {current.size}")
    hud_box = (0, 610, 230, 768)
    hud_score = sum(ImageStat.Stat(ImageChops.difference(
        current.crop(hud_box), baseline_image.crop(hud_box))).mean) / 3
    threshold = 18.0
    if hud_score > threshold:
        failed = assert_writable_target(RUN / "failed-same-baseline-gameplay-gate.png")
        current.save(failed)
        raise RuntimeError(f"same-baseline gameplay HUD gate failed: score={hud_score}, threshold={threshold}")
    path = assert_writable_target(RUN / "same-baseline-gameplay-gate.png")
    current.save(path)
    OBSERVATION["screenshot_gates"].append({
        "expected": "same-baseline-gameplay",
        "score_rgb_mean_by_roi": {"bottom_hud": hud_score},
        "threshold": threshold,
        "path": str(path.relative_to(PROJECT)),
        "reference": str(baseline_path.relative_to(PROJECT)),
        "baseline_sha256": hashlib.sha256(baseline_path.read_bytes()).hexdigest(),
        "foreground_verified": True,
    })
    save_observation()
    return current

original_hover = menu._hover
HOVERS = iter([((1,1), "one point selected against this run's fresh baseline; target identity and hostility remain unknown")])

def gated_hover(hwnd,x,y,seconds=8.0):
    sentinel,label = next(HOVERS)
    if (x,y) != sentinel:
        raise RuntimeError(f"unexpected point-selection sentinel {(x,y)}, expected {sentinel}")
    baseline_path = assert_writable_target(RUN / "baseline.png")
    if not baseline_path.is_file() or not OBSERVATION["snapshots"]:
        raise RuntimeError("same-process settled baseline is missing")
    baseline_snapshot = OBSERVATION["snapshots"][-1]
    if baseline_snapshot.get("phase") != "baseline":
        raise RuntimeError(f"latest snapshot is not the baseline: {baseline_snapshot.get('phase')}")
    baseline_sha256 = hashlib.sha256(baseline_path.read_bytes()).hexdigest()
    baseline_relative = baseline_path.relative_to(PROJECT).as_posix()
    ready_path = assert_writable_target(RUN / "target-point-selection.ready.json")
    if ready_path.exists():
        raise FileExistsError(ready_path)
    ready_path.write_text(json.dumps({
        "iteration": 1381,
        "phase": "waiting-for-one-point",
        "baseline_path": baseline_relative,
        "baseline_sha256": baseline_sha256,
        "baseline_pid": baseline_snapshot.get("pid"),
        "foreground_hwnd": int(hwnd),
        "client_size": [1024, 768],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    selection_path = assert_writable_target(RUN / "target-point.json")
    if selection_path.exists():
        raise FileExistsError(selection_path)
    deadline = time.monotonic() + 45.0
    while not selection_path.is_file():
        if U.GetForegroundWindow() != hwnd:
            raise RuntimeError("owned game lost foreground while waiting for baseline-bound point")
        if time.monotonic() >= deadline:
            raise TimeoutError("no baseline-bound point selection arrived within 45 seconds")
        time.sleep(0.2)
    selection_bytes = selection_path.read_bytes()
    selection = json.loads(selection_bytes.decode("utf-8"))
    if not isinstance(selection, dict) or selection.get("schema") != "c083-point-selection-v1":
        raise ValueError("unexpected point selection schema")
    if selection.get("iteration") != 1381:
        raise ValueError("point selection belongs to another iteration")
    if selection.get("baseline_path") != baseline_relative:
        raise ValueError("point selection names a different baseline screenshot")
    if selection.get("baseline_sha256") != baseline_sha256:
        raise ValueError("point selection is not bound to this exact baseline screenshot")
    if selection.get("baseline_pid") != baseline_snapshot.get("pid"):
        raise ValueError("point selection does not bind to the baseline game PID")
    coords = selection.get("client_xy")
    if not isinstance(coords, list) or len(coords) != 2 or any(type(value) is not int for value in coords):
        raise ValueError(f"client_xy must contain exactly two integer coordinates: {coords!r}")
    point = (coords[0], coords[1])
    if not (0 <= point[0] < 1024 and 0 <= point[1] < 768):
        raise ValueError(f"client point is outside the gated 1024x768 client: {point}")
    label = selection.get("visual_hypothesis")
    if not isinstance(label, str) or not label.strip() or len(label) > 240:
        raise ValueError("point selection needs a bounded visual_hypothesis")
    selection_record = {**selection, "selection_sha256": hashlib.sha256(selection_bytes).hexdigest()}
    OBSERVATION["point_selection"] = selection_record
    fresh_gameplay_gate(hwnd, baseline_path)
    action = original_hover(hwnd,point[0],point[1],seconds=seconds)
    time.sleep(0.3)
    snap = capture_frame_and_identity(hwnd,point)
    snap["visible_target_hypothesis"] = label
    snap["point_selection_sha256"] = selection_record["selection_sha256"]
    snap["hover_input"] = action
    OBSERVATION["snapshots"][-1]["visible_target_hypothesis"] = label
    OBSERVATION["snapshots"][-1]["point_selection_sha256"] = selection_record["selection_sha256"]
    OBSERVATION["snapshots"][-1]["hover_input"] = action
    OBSERVATION["target_hover_performed"] = True
    OBSERVATION["target_action_attempted"] = False
    OBSERVATION["target_button_events_sent"] = 0
    save_observation()
    return action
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
    OBSERVATION["harness"] = {"return_code": harness_rc, "stdout_log": "runs/iteration1381-c083-joined-target-action-r2/harness-stdout.log",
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
