from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
RUN = assert_writable_target(PROJECT / "runs" / "iteration1380-c083-joined-case").resolve()
BASE = PROJECT / "runs" / "iteration1377-c083-loaded-case" / "observe.py"
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if RUN != (PROJECT / "runs" / "iteration1380-c083-joined-case").resolve():
    raise RuntimeError(f"unexpected run target: {RUN}")
if any(RUN.is_relative_to(p) for p in PROTECTED):
    raise RuntimeError("run target overlaps a protected input")
if not BASE.is_file():
    raise FileNotFoundError(BASE)
if any((RUN / name).exists() for name in ("observe.py", "route-observation.json", "execution-manifest.json")):
    raise FileExistsError("refusing to overwrite Iteration1380 artifacts")

text = BASE.read_text(encoding="utf-8")
patches = []

def sub(old: str, new: str, count: int = 1) -> None:
    global text
    actual = text.count(old)
    if actual != count:
        raise RuntimeError(f"patch anchor count {actual}, expected {count}: {old!r}")
    text = text.replace(old, new)
    patches.append({"old": old, "new": new, "count": count})

sub('if RUN.resolve() != (PROJECT / "runs" / "iteration1377-c083-loaded-case").resolve():',
    'if RUN.resolve() != (PROJECT / "runs" / "iteration1380-c083-joined-case").resolve():')
sub('raise FileExistsError("refusing to overwrite Iteration1373 evidence")',
    'raise FileExistsError("refusing to overwrite Iteration1380 evidence")')
sub('''MENU_ARGV = [str(Path(menu.__file__).resolve()), "--steps",
             "DRAG@770:235,DRAG@210:232,DRAG@618:693,HOVER@672:405",
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]''',
    '''MENU_ARGV = [str(Path(menu.__file__).resolve()), "--steps",
             "DRAG@770:235,DRAG@210:232,DRAG@618:693",
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--menu-colors", "1800"]''')
sub('    "iteration": 1377,', '    "iteration": 1380,', count=1)
sub('''    "named_contract": "screenshot-gated slot1 RL_5: host-selected party binding, one hovered Client/Server target association, raw action/resource/admission fields; no gameplay action",
    "purpose": "load the existing slot1 RL_5 save; bind the current host-selected party member, hovered Client target, Server key association, raw loaded action/resource and selected calculator-admission fields; no attack, gameplay action, save, memory write, or debugger",''',
    '''    "named_contract": "screenshot-gated slot1 RL_5: selected source actor+0x109c and one DAT_14088df8 indexed row/occupancy observation, with raw calculator/action fields; no target hover or gameplay action",
    "purpose": "load the existing slot1 RL_5 save; bind the current host-selected party member and its Server actor, capture the actor+0x109c lookup key and only its indexed DAT_14088df8 row or occupancy state, plus current calculator/action fields; no target hover, attack, gameplay action, save, memory write, or debugger",''')
sub('''    "memory_access": "OpenProcess(PROCESS_QUERY_INFORMATION|PROCESS_VM_READ); ReadProcessMemory only; no debugger or writes",
    "input_scope": "three screenshot-content-gated menu drags to the existing slot1 save; one same-session pointer hover with no mouse button; no gameplay action, target click, keyboard input, or save",''',
    '''    "memory_access": "OpenProcess(PROCESS_QUERY_INFORMATION|PROCESS_VM_READ); ReadProcessMemory only; no debugger or writes",
    "capture_timing": "one same-session baseline after the gameplay visual gate and an additional 5-second settle",
    "input_scope": "three screenshot-content-gated menu drags to the existing slot1 save; no gameplay target hover, button event, keyboard input, action, or save",''')
sub('''SERVER_WORLD_GLOBAL = 0x14088DC4
SERVER_TYPE2_VTABLE = SERVER_BASE + 0x8E4A8''',
    '''SERVER_WORLD_GLOBAL = 0x14088DC4
CALCULATOR_GLOBAL = 0x14088E00
CALCULATOR_ROWS_GLOBAL = 0x14088DF8
SERVER_TYPE2_VTABLE = SERVER_BASE + 0x8E4A8''')
sub('''OBSERVATION = {"iteration": 1377, "screenshot_gates": [], "snapshots": [],
               "named_contract": EXECUTION_MANIFEST["named_contract"],
               "interpretation_limit": "Host-selected party, Client/Server identity, and action/resource/admission fields are raw observations. No hostility, attackability, damage result, or safe bound inferred; no gameplay action input."}''',
    '''OBSERVATION = {"iteration": 1380, "screenshot_gates": [], "snapshots": [],
               "target_hover_performed": False, "target_action_attempted": False,
               "target_button_events_sent": 0,
               "named_contract": EXECUTION_MANIFEST["named_contract"],
               "interpretation_limit": "Host-selected party, Client/Server identity, calculator row lookup and action/resource fields are raw observations. No current legal target, hostility, attackability, damage result, or safe bound is inferred; no gameplay target input."}''')
lookup_block = r'''        calculator_row_lookup = {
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
                                calculator_row_lookup.update({
                                    "selected_row_header_12_bytes": row_header.hex(),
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
'''
sub('        return {"phase": "baseline" if point is None else "cursor-hover",',
    lookup_block + '        return {"phase": "baseline" if point is None else "cursor-hover",')
sub('            "server_type2_vtable_slots_raw": server_type2_vtable_slots_raw,',
    '            "server_type2_vtable_slots_raw": server_type2_vtable_slots_raw,\n            "calculator_row_lookup": calculator_row_lookup,')
sub('''        if point == (618,693):
            capture_frame_and_identity(hwnd,None)''',
    '''        if point == (618,693):
            time.sleep(5.0)
            capture_frame_and_identity(hwnd,None)''')
sub('HOVERS = iter([((672,405),"visible Zemfira actor candidate")])',
    'HOVERS = iter([])')
sub('runs/iteration1377-c083-loaded-case/harness-stdout.log',
    'runs/iteration1380-c083-joined-case/harness-stdout.log')

output = assert_writable_target(RUN / "observe.py")
output.write_text(text, encoding="utf-8")
ast.parse(text, filename=str(output))
manifest = {
    "iteration": 1380,
    "base_script": str(BASE.relative_to(PROJECT)),
    "base_sha256": hashlib.sha256(BASE.read_bytes()).hexdigest(),
    "built_script": str(output.relative_to(PROJECT)),
    "built_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    "patches": patches,
    "compile_check": "ast.parse passed",
    "input_scope": "three screenshot-gated menu drags only; no hover or gameplay action",
}
assert_writable_target(RUN / "build-manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"built": str(output), "sha256": manifest["built_sha256"],
                  "patch_count": len(patches), "compile_check": manifest["compile_check"]}, indent=2))
