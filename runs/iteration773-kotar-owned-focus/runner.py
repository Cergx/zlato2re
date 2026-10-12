from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
RUN = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from automation.host_paths import resolve_host_path

SOURCE_PROBE = ROOT / "runs/kotar-type12-phrase31ca-iter548/probe_type12.py"
SERVER_SITE = 0x1404CD28
SERVER_BASE = 0x14000000
ADD_HANDLER_START = 0x14041320
ADD_HANDLER_END = 0x140413FE
SERVER_SHA256 = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
SOURCE_PROBE_SHA256 = "cc57a01dedb54459afc285d62ad7f1ecaffb33ca8e6f6e1378f94add4124d05f"
SERVER_PATH = resolve_host_path("authoritative_zlato2", must_exist=True) / "Server.dll"
OUT = RUN / "server-item-add-events.jsonl"

project_root = resolve_host_path("project_root", must_exist=True).resolve()
protected_roots = tuple(resolve_host_path(key, must_exist=True).resolve()
                        for key in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if not RUN.resolve().is_relative_to(project_root):
    raise RuntimeError(f"run output escaped project root: {RUN}")
if any(RUN.resolve().is_relative_to(root) for root in protected_roots):
    raise RuntimeError(f"run output targets a protected input root: {RUN}")
if SOURCE_PROBE.is_file():
    probe_hash = hashlib.sha256(SOURCE_PROBE.read_bytes()).hexdigest()
    if probe_hash != SOURCE_PROBE_SHA256:
        raise RuntimeError(f"known-positive screenshot-gated observer hash mismatch: {probe_hash}")
else:
    raise FileNotFoundError(SOURCE_PROBE)
unexpected = [entry.name for entry in RUN.iterdir()
              if entry.name not in ("runner.py", "screenshots")]
if unexpected:
    raise RuntimeError(f"refusing to overwrite existing run outputs: {unexpected}")
if any((RUN / "screenshots").iterdir()):
    raise RuntimeError("refusing to overwrite preexisting run screenshots")
source_hash = hashlib.sha256(SERVER_PATH.read_bytes()).hexdigest()
if source_hash != SERVER_SHA256:
    raise RuntimeError(f"Server.dll positive-control hash mismatch: {source_hash}")
spec = importlib.util.spec_from_file_location("iteration773_kotar_probe_owned_focus", SOURCE_PROBE)
if spec is None or spec.loader is None:
    raise RuntimeError("could not load the existing screenshot-gated Kotar observer")
probe = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = probe
source_text = SOURCE_PROBE.read_text(encoding="utf-8")
# Retry03's independently viewed screen places the row at y=692, above the
# previous y=700 point. Only the stage2 reply coordinates are corrected;
# scroll arrows remain at y=700 and all later screenshot/record gates remain.
assert source_text.count('"selection_client_point": [330, 700]') == 1
assert source_text.count('_move_and_click(hwnd, 330, 700)') == 1
source_text = source_text.replace('"selection_client_point": [330, 700]', '"selection_client_point": [330, 692]')
source_text = source_text.replace('_move_and_click(hwnd, 330, 700)', '_move_and_click(hwnd, 330, 692)')
source_text = source_text.replace('"client_point": [330, 700]', '"client_point": [330, 692]')
old_foreground_guard = '        def ensure_foreground(step_name: str) -> None:\n            if int(user32.GetForegroundWindow() or 0) != hwnd:\n                raise RuntimeError(f"foreground gate failed before {step_name}; another window owns foreground")\n            if not _window_alive(hwnd):\n                raise RuntimeError(f"GX-Class window closed before {step_name}")\n'
owned_foreground_guard = '        def ensure_foreground(step_name: str) -> None:\n            if not _window_alive(hwnd):\n                raise RuntimeError(f"GX-Class window closed before {step_name}")\n            if int(user32.GetForegroundWindow() or 0) != hwnd:\n                mode = (ROOT / "AUTONOMOUS_RE_STATE.md").read_text(encoding="utf-8").splitlines()[2]\n                if not mode.startswith("Mode: `USER_AWAY_RUNTIME_ALLOWED`"):\n                    raise RuntimeError("foreground reacquisition is forbidden outside away mode")\n                owner_pid = W.DWORD()\n                user32.GetWindowThreadProcessId.argtypes = [W.HWND, C.POINTER(W.DWORD)]\n                user32.GetWindowThreadProcessId.restype = W.DWORD\n                if not user32.GetWindowThreadProcessId(hwnd, C.byref(owner_pid)) or owner_pid.value != game_pid:\n                    raise RuntimeError("foreground target HWND no longer belongs to the experiment-owned game PID")\n                owners = [row for row in process_rows() if int(row.get("pid", 0)) == game_pid]\n                if len(owners) != 1 or norm(owners[0].get("executable_path") or "") != norm(str(WORK / "game" / "GoldenLand.exe")):\n                    raise RuntimeError("foreground target process no longer has the verified disposable game image")\n                prior_foreground = int(user32.GetForegroundWindow() or 0)\n                if not focus(hwnd) or int(user32.GetForegroundWindow() or 0) != hwnd:\n                    raise RuntimeError("could not reacquire foreground for the verified experiment-owned game")\n                manifest.setdefault("foreground_reacquisitions", []).append({"utc": utc(), "step": step_name, "hwnd": hex(hwnd), "pid": game_pid, "prior_foreground_hwnd": hex(prior_foreground), "ownership_revalidated": True})\n'
assert source_text.count(old_foreground_guard) == 1
source_text = source_text.replace(old_foreground_guard, owned_foreground_guard)
exec(compile(source_text, str(SOURCE_PROBE), "exec"), probe.__dict__)

probe.RUN = RUN
probe.SHOT = RUN / "screenshots"
probe.__file__ = str(Path(__file__).resolve())
probe.PATCHES = dict(probe.PATCHES)
probe.PATCHES[SERVER_SITE] = ("server-inventory-add-primitive", True)

_original_read_pe_va = probe.read_pe_va

def read_pe_va(path: Path, address: int, preferred_base: int):
    if address >= SERVER_BASE:
        return _original_read_pe_va(SERVER_PATH, address, SERVER_BASE)
    return _original_read_pe_va(path, address, preferred_base)

probe.read_pe_va = read_pe_va
_original_save_json = probe.save_json
extension_metadata = {
    "purpose": "observe whether the exact stage-five 0x3583 choice reaches the native item-container add primitive",
    "retry_reason": "Iteration772 consumed two staged approvals, then safely aborted when another HWND owned foreground before scroll3. This cause-driven run revalidates the live HWND PID and disposable game image before reacquiring game foreground in away mode. Retain y692, complete staged approvals and all fresh screenshot/type12 gates; no concurrent headless launches during drive.",
    "source_probe": str(SOURCE_PROBE.relative_to(ROOT)).replace("\\", "/"),
    "source_probe_sha256": hashlib.sha256(SOURCE_PROBE.read_bytes()).hexdigest(),
    "server_source_key": "authoritative_zlato2/Server.dll",
    "server_sha256": source_hash,
    "server_image_base": hex(SERVER_BASE),
    "probe_site": hex(SERVER_SITE),
    "container_snapshot_layout": "FUN_1404cd28 listing lines 100-118: dereference DAT_14088df8 to manager object; object array at manager+0x18, count at +0x1c, validity bitmap at +0x20; entry container stores IDs/count/presence bitmap at +0x0c/+0x10/+0x14",
    "breakpoint_behavior": "INT3 at the known-positive Server.dll FUN_1404cd28; record __thiscall ECX receiver, [ESP+4] item ID, [ESP+8] quantity, and bounded mapped-container state before the function. Add a one-shot breakpoint at a verified return address inside FUN_14041320 to record post-mutation container state.",
    "output": str(OUT.relative_to(ROOT)).replace("\\", "/"),
}

def save_json(path: Path, data: dict) -> None:
    if path.name == "manifest.json":
        data["iteration773_inventory_probe_owned_focus"] = extension_metadata
    _original_save_json(path, data)

probe.save_json = save_json
_original_context = probe.BreakpointProbe.context

def snapshot_container(debugger, address: int) -> dict:
    if not address:
        return {"readable": False, "reason": "null receiver"}
    try:
        header = debugger.mem_read(address + 0x0C, 12)
        items_ptr, count, bitmap_ptr = struct.unpack("<III", header)
        result = {"receiver": hex(address), "item_ids_ptr": hex(items_ptr),
                  "item_count": count, "bitmap_ptr": hex(bitmap_ptr),
                  "item_slots": []}
        if count > 256:
            return {**result, "readable": False, "reason": "item-count exceeds 256-slot capture bound"}
        if count and not items_ptr:
            return {**result, "readable": False, "reason": "nonzero item-count has null ID pointer"}
        if count and not bitmap_ptr:
            return {**result, "readable": False, "reason": "nonzero item-count has null presence bitmap"}
        ids = struct.unpack("<" + "I" * count,
                            debugger.mem_read(items_ptr, count * 4)) if count else ()
        bitmap = debugger.mem_read(bitmap_ptr, (count + 7) // 8) if count and bitmap_ptr else bytes((count + 7) // 8)
        manager_address = struct.unpack("<I", debugger.mem_read(0x14088DF8, 4))[0]
        if not manager_address:
            return {**result, "readable": False, "reason": "null DAT_14088df8 manager pointer"}
        objects_ptr, manager_count, valid_ptr = struct.unpack(
            "<III", debugger.mem_read(manager_address + 0x18, 12))
        if manager_count > 1_000_000:
            return {**result, "readable": False,
                    "reason": "global item-object count exceeds 1,000,000-entry capture bound"}
        if manager_count and (not valid_ptr or not objects_ptr):
            manager = None
        else:
            manager = {"address": hex(manager_address), "item_object_count": manager_count,
                       "valid_bitmap_ptr": hex(valid_ptr), "objects_ptr": hex(objects_ptr)}
        for index, item_object_id in enumerate(ids):
            present = bool(bitmap[index >> 3] & (1 << (index & 7)))
            slot = {"slot": index, "item_object_id": item_object_id, "present": present}
            if present and manager and item_object_id < manager["item_object_count"]:
                object_valid = None
                if manager["valid_bitmap_ptr"] != "0x0":
                    vb = debugger.mem_read(int(manager["valid_bitmap_ptr"], 16) + (item_object_id >> 3), 1)[0]
                    object_valid = bool(vb & (1 << (item_object_id & 7)))
                slot["object_valid"] = object_valid
                if object_valid and manager["objects_ptr"] != "0x0":
                    item_object = struct.unpack(
                        "<I", debugger.mem_read(int(manager["objects_ptr"], 16) + item_object_id * 4, 4)
                    )[0]
                    slot["item_object"] = hex(item_object)
                    if item_object:
                        stack_limit, item_key, quantity = struct.unpack(
                            "<III", debugger.mem_read(item_object + 0x34, 4) +
                            debugger.mem_read(item_object + 0xA8, 4) +
                            debugger.mem_read(item_object + 0xB0, 4)
                        )
                        slot["stack_limit"] = stack_limit
                        slot["item_key"] = item_key
                        slot["quantity"] = quantity
            result["item_slots"].append(slot)
        result["readable"] = True
        return result
    except Exception as exc:
        return {"receiver": hex(address), "readable": False,
                "error": f"{type(exc).__name__}: {exc}"}

def append_event(event: dict) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n")
        stream.flush()


def context(debugger, tid: int):
    thread, raw_context, registers = _original_context(debugger, tid)
    eip = registers["eip"]
    pending = getattr(debugger, "pending", {})
    if tid not in pending and eip == SERVER_SITE + 1:
        try:
            stack = debugger.mem_read(registers["esp"], 12)
            return_address, item_id, quantity = struct.unpack("<III", stack)
            receiver = registers["ecx"]
            call = {"phase": "FUN_1404cd28-entry", "utc": probe.utc(),
                    "monotonic_ns": time.perf_counter_ns(), "thread_id": tid,
                    "site": hex(SERVER_SITE), "return_address": hex(return_address),
                    "receiver": hex(receiver), "item_id": item_id,
                    "quantity": quantity, "container_before": snapshot_container(debugger, receiver)}
            append_event(call)
            if ADD_HANDLER_START <= return_address < ADD_HANDLER_END:
                _, expected = read_pe_va(SERVER_PATH, return_address, SERVER_BASE)
                live = debugger.mem_read(return_address, len(expected))
                if live != expected:
                    call["return_breakpoint"] = {"armed": False,
                        "reason": "live return bytes differ from immutable Server.dll",
                        "expected": expected.hex(), "live": live.hex()}
                else:
                    dynamic = getattr(debugger, "iteration771_returns", None)
                    if dynamic is None:
                        dynamic = debugger.iteration771_returns = {}
                    dynamic[(return_address, tid)] = {"receiver": receiver,
                        "item_id": item_id, "quantity": quantity,
                        "entry_utc": call["utc"], "entry_monotonic_ns": call["monotonic_ns"]}
                    probe.PATCHES[return_address] = ("server-inventory-add-return", True)
                    debugger.source_bytes[return_address] = expected
                    with debugger.lock:
                        debugger.original.setdefault(return_address, expected[:1])
                        debugger.patched.add(return_address)
                    debugger.mem_write(return_address, b"\xCC")
                    if debugger.mem_read(return_address, 1) != b"\xCC":
                        raise RuntimeError(f"dynamic return breakpoint readback failed at {return_address:#x}")
                    call["return_breakpoint"] = {"armed": True,
                        "address": hex(return_address), "source_bytes": expected.hex()}
            append_event({"phase": "FUN_1404cd28-entry-breakpoint-arm-result",
                          "utc": probe.utc(), "thread_id": tid,
                          "site": hex(SERVER_SITE), "call": call})
        except Exception as exc:
            append_event({"phase": "FUN_1404cd28-entry-observation-error",
                          "utc": probe.utc(), "thread_id": tid,
                          "error": f"{type(exc).__name__}: {exc}"})
    else:
        dynamic = getattr(debugger, "iteration771_returns", {})
        return_address = eip - 1
        key = (return_address, tid)
        saved = dynamic.pop(key, None) if tid not in pending else None
        if saved is not None:
            probe.PATCHES[return_address] = ("server-inventory-add-return", False)
            append_event({"phase": "FUN_1404cd28-return", "utc": probe.utc(),
                          "monotonic_ns": time.perf_counter_ns(), "thread_id": tid,
                          "site": hex(return_address), **saved,
                          "container_after": snapshot_container(debugger, saved["receiver"])})
    return thread, raw_context, registers

probe.BreakpointProbe.context = context

if __name__ == "__main__":
    result = probe.main()
    print(json.dumps({"result": result, "run": str(RUN),
                      "server_event_lines": sum(1 for _ in OUT.open("r", encoding="utf-8")) if OUT.exists() else 0},
                     ensure_ascii=False), flush=True)
    raise SystemExit(result)
