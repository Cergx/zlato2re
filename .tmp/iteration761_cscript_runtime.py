from __future__ import annotations

import importlib.util
import json
import sys
import time
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.render_capture import _MOUSEINPUT
import tools._native_menu_input as N

OLD = ROOT / "runs/kotar-probe-lifetime-preflight-iter545/probe_type12.py"
RUN = ROOT / "runs/iteration761-cscript-bridge-setter-multi"
TAG7 = 0x1403A550
BRANCH_UPDATE = 0x1403D9A7
PROPERTY_SETTER = 0x140021CC

spec = importlib.util.spec_from_file_location("kotar_type12_probe", OLD)
if spec is None or spec.loader is None:
    raise RuntimeError(f"could not load existing gated probe: {OLD}")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

P.RUN = RUN
P.SHOT = RUN / "screenshots"
P.REF = ROOT / "runs/20261007T154559.654137Z-input-1f78e4c7/screenshots"
P.__file__ = str(Path(__file__).resolve())
P.DEBUG_EVENT_LOOP_TIMEOUT_SECONDS = 300.0

probe_ref = {}
original_move = P._move_and_click
call_number = 0


class StopAfterStage1(BaseException):
    pass


class TrackingProbe(P.BreakpointProbe):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.native_samples = []

    def attach_and_arm(self):
        result = super().attach_and_arm()
        probe_ref["probe"] = self
        return result

    def context(self, tid):
        thread, context, registers = super().context(tid)
        site = registers["eip"] - 1
        sample = {"site": hex(site), "registers": {
            key: hex(value) for key, value in registers.items()
        }}
        try:
            if site == PROPERTY_SETTER:
                stack = self.mem_read(registers["esp"], 16)
                return_address, name_ptr = struct.unpack_from("<II", stack, 0)
                value = struct.unpack_from("<d", stack, 8)[0]
                name = self.mem_read(name_ptr, 48).split(b"\0", 1)[0].decode("ascii", "replace")
                sample.update({
                    "kind": "property-set",
                    "stack_hex": stack.hex(),
                    "return_address": hex(return_address),
                    "name_pointer": hex(name_ptr),
                    "name": name,
                    "value_double": value,
                })
            elif site in (TAG7, BRANCH_UPDATE):
                node_ptr = registers["ebp"] if site == TAG7 else registers["eax"]
                raw = self.mem_read(node_ptr, 0x50)
                tag = struct.unpack_from("<I", raw, 0x3C)[0]
                sample.update({
                    "kind": "cscript-node",
                    "node_pointer": hex(node_ptr),
                    "node_tag": tag,
                    "node_prefix_hex": raw.hex(),
                    "link8": hex(struct.unpack_from("<I", raw, 8)[0]),
                    "link12": hex(struct.unpack_from("<I", raw, 12)[0]),
                    "operand1": hex(struct.unpack_from("<I", raw, 0x10)[0]),
                    "operand2": hex(struct.unpack_from("<I", raw, 0x14)[0]),
                })
                if site == BRANCH_UPDATE:
                    sample["branch_target_register"] = hex(registers["edx"])
                children = []
                for offset in (0x10, 0x14):
                    child_ptr = struct.unpack_from("<I", raw, offset)[0]
                    if child_ptr:
                        child = self.mem_read(child_ptr, 0x50)
                        child_tag = struct.unpack_from("<I", child, 0x3C)[0]
                        child_sample = {
                            "pointer": hex(child_ptr),
                            "tag": child_tag,
                            "prefix_hex": child.hex(),
                        }
                        if child_tag == 24:
                            child_sample["f64_at_0x40"] = struct.unpack_from("<d", child, 0x40)[0]
                        children.append(child_sample)
                sample["children"] = children
            self.native_samples.append(sample)
        except Exception as exc:
            sample["snapshot_error"] = f"{type(exc).__name__}: {exc}"
            self.native_samples.append(sample)
        return thread, context, registers

P.BreakpointProbe = TrackingProbe


def gated_move(hwnd, x, y, *args, **kwargs):
    global call_number
    call_number += 1
    if call_number == 4:
        raise StopAfterStage1()
    if call_number != 3:
        return original_move(hwnd, x, y, *args, **kwargs)

    debugger = probe_ref.get("probe")
    if debugger is None:
        raise RuntimeError("probe was not attached before the stage-0 reply")
    server_work = P.WORK / "game" / "Server.dll"
    auth_root = P.resolve_host_path("authoritative_zlato2", must_exist=True)
    server_authoritative = auth_root / "Server.dll"
    if not server_work.resolve().is_relative_to(P.WORK.resolve()):
        raise RuntimeError(f"Server.dll is outside disposable work: {server_work}")
    work_hash = P.sha256_bytes(server_work.read_bytes())
    auth_hash = P.sha256_bytes(server_authoritative.read_bytes())
    if work_hash != auth_hash:
        raise RuntimeError("disposable Server.dll differs from configured authoritative Server.dll")
    mapped = {}
    for address in (TAG7, BRANCH_UPDATE, PROPERTY_SETTER):
        offset, code = P.read_pe_va(server_work, address, 0x14000000)
        debugger.source_bytes[address] = code
        mapped[address] = {"file_offset": hex(offset), "bytes": code.hex()}
    P.PATCHES[TAG7] = ("server-cscript-tag7-equality", False)
    P.PATCHES[BRANCH_UPDATE] = ("server-cscript-branch-update", False)
    P.PATCHES[PROPERTY_SETTER] = ("server-property-setter", True)

    user32 = P.C.WinDLL("user32", use_last_error=True)
    user32.SendInput.argtypes = [P.W.UINT, P.C.c_void_p, P.C.c_int]
    user32.SendInput.restype = P.W.UINT
    user32.GetForegroundWindow.restype = P.W.HWND
    user32.ClientToScreen.argtypes = [P.W.HWND, P.C.POINTER(P.W.POINT)]
    user32.ClientToScreen.restype = P.W.BOOL
    user32.SetCursorPos.argtypes = [P.C.c_int, P.C.c_int]
    user32.SetCursorPos.restype = P.W.BOOL
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing reply input: target window is not foreground")
    origin = P.W.POINT(0, 0)
    if not user32.ClientToScreen(hwnd, P.C.byref(origin)):
        raise P.C.WinError(P.C.get_last_error())
    start = P.W.POINT(origin.x + 8, origin.y + 8)
    end = P.W.POINT(origin.x + (x or 0), origin.y + (y or 0))

    def move(dx, dy):
        item = N._INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(dx, dy, 0, 0x0001, 0, 0)
        return item

    def button(down):
        item = N._INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(0, 0, 0, 0x0002 if down else 0x0004, 0, 0)
        return item

    if not user32.SetCursorPos(start.x, start.y):
        raise P.C.WinError(P.C.get_last_error())
    time.sleep(0.2)
    moved = 0
    steps = 6
    for _ in range(steps):
        moved += user32.SendInput(1, P.C.pointer(move((end.x - start.x) // steps,
                                                      (end.y - start.y) // steps)),
                                  P.C.sizeof(N._INPUT))
        time.sleep(0.08)
    if not user32.SetCursorPos(end.x, end.y):
        raise P.C.WinError(P.C.get_last_error())
    time.sleep(0.25)
    pressed = user32.SendInput(1, P.C.pointer(button(True)), P.C.sizeof(N._INPUT))
    if pressed != 1:
        raise RuntimeError("SendInput did not deliver reply-button down")
    time.sleep(0.05)
    for address in (TAG7, BRANCH_UPDATE, PROPERTY_SETTER):
        debugger.arm_site(address)
    time.sleep(0.35)
    released = user32.SendInput(1, P.C.pointer(button(False)), P.C.sizeof(N._INPUT))
    if released != 1:
        raise RuntimeError("SendInput did not deliver reply-button up")
    debugger.server_probe_plan = {
        "module_path": str(server_work), "sha256": work_hash,
        "preferred_base": "0x14000000", "sites": mapped,
        "armed_after_button_down_before_button_up": True,
        "one_shot": False,
        "entry_stack_capture": "break-time stack+name+double at 0x140021CC",
        "node_capture": "break-time 0x50-byte node and child snapshots"
    }
    return {
        "key": "DRAG", "screen_point": [end.x, end.y],
        "client_point": [x or 0, y or 0], "move_events": moved,
        "down_events": pressed, "up_events": released, "hold_s": 0.35, "count": 1,
    }


P._move_and_click = gated_move


def finish_partial_observation() -> int:
    manifest_path = RUN / "manifest.json"
    if not manifest_path.is_file():
        raise RuntimeError("base probe did not preserve its final manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    cleanup = manifest.get("debugger_cleanup") or {}
    hits = cleanup.get("hits", [])
    manifest["experiment_plan"] = {
        "hypothesis": "after selecting the visible 0x3551 reply for phrase 0x40a2, the Server CScript branch path and LastPhrase property write precede the next type-12 record",
        "controls": ["gated startup route", "visible stage-0 screenshot and paired Type12 record", "break-time Server node, branch-pointer, and property-setter snapshots", "owned-process, HKCU, immutable-input, and instrumentation cleanup"],
        "stop_condition": "stop after the stage-1 0x31a7 type-12 record gate and before any further reply selection",
        "selection_condition": "select the stage-0 reply only after the exact live type-12 record is 0x40a2 -> 0x3551 and the screenshot gate passes",
    }
    manifest["script"] = {
        "path": P.project_relative(Path(__file__).resolve()),
        "sha256": P.sha256_bytes(Path(__file__).read_bytes()),
    }
    manifest["post_click_server_probe"] = getattr(probe_ref.get("probe"), "server_probe_plan", None)
    debugger = probe_ref.get("probe")
    manifest["native_memory_samples"] = getattr(debugger, "native_samples", [])
    manifest["target_hits"] = hits
    manifest["target_hit_counts"] = {
        hex(address): sum(hit.get("address") == hex(address) for hit in hits)
        for address in (P.TYPE12_WRAPPER, P.TYPE12, TAG7, BRANCH_UPDATE, PROPERTY_SETTER)
    }
    manifest["cscript_transition_hits"] = [
        hit for hit in hits if hit.get("address") in (hex(TAG7), hex(BRANCH_UPDATE))
    ]
    manifest["property_setter_hits"] = [
        hit for hit in hits if hit.get("address") == hex(PROPERTY_SETTER)
    ]
    manifest["bounded_stop"] = {
        "reason": "intentional stop after the first post-click stage-1 record; no later reply was selected",
        "stage0_click_count": call_number >= 3,
        "stopped_before_stage1_reply_click": call_number == 4,
    }
    cleanup_ok = (
        cleanup.get("detach") is True
        and not cleanup.get("errors")
        and not cleanup.get("debug_errors")
        and cleanup.get("pending_steps") == 0
        and not cleanup.get("patched_sites_after_cleanup")
        and manifest.get("goldenland_terminated") is True
        and manifest.get("dxwnd_terminated") is True
        and manifest.get("hkcu_restored") is True
        and manifest.get("disposable_reset_after") is True
        and manifest.get("no_disposable_orphans") is True
        and all(manifest.get("input_integrity_unchanged", {}).values())
    )
    record_ok = bool(manifest.get("stage1_record_gate"))
    if cleanup_ok and record_ok:
        manifest["status"] = "OBSERVED_PARTIAL"
        manifest.pop("error", None)
        manifest["partial_observation"] = True
    else:
        manifest["status"] = "FAILED_CLEANUP_OR_GATE"
        manifest["partial_observation"] = False
    P.save_json(manifest_path, manifest)
    result_path = RUN / "probe_result.json"
    result = {
        "status": manifest["status"],
        "partial_observation": manifest["partial_observation"],
        "stage0_records": manifest.get("stage0_records"),
        "stage1_record_gate": manifest.get("stage1_record_gate"),
        "cscript_transition_hits": manifest["cscript_transition_hits"],
        "property_setter_hits": manifest["property_setter_hits"],
        "debugger_cleanup": cleanup,
        "input_integrity_unchanged": manifest.get("input_integrity_unchanged"),
        "disposable_reset_after": manifest.get("disposable_reset_after"),
        "native_memory_samples": manifest.get("native_memory_samples"),
        "no_disposable_orphans": manifest.get("no_disposable_orphans"),
    }
    P.save_json(result_path, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if manifest["status"] == "OBSERVED_PARTIAL" else 1


if __name__ == "__main__":
    try:
        raise SystemExit(P.main())
    except StopAfterStage1:
        raise SystemExit(finish_partial_observation())
