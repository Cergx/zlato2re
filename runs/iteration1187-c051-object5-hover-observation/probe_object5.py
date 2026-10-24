from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
from automation.goldenctl import process_rows
from tools import _native_menu_input as menu

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
RUN = assert_writable_target(PROJECT / "runs" / "iteration1187-c051-object5-hover-observation-retry4").resolve()
if RUN != (PROJECT / "runs/iteration1187-c051-object5-hover-observation-retry4").resolve():
    raise RuntimeError(f"unexpected run destination: {RUN}")
PROTECTED_ROOTS = {key: resolve_host_path(key, must_exist=True).resolve() for key in
                   ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2")}
if any(RUN.is_relative_to(path) for path in PROTECTED_ROOTS.values()):
    raise RuntimeError("run output overlaps a protected input")
if RUN.exists():
    unexpected = [entry.name for entry in RUN.iterdir()
                  if entry.name not in ("probe_object5.py", "screenshots")]
    if unexpected:
        raise FileExistsError(f"refusing to overwrite existing Iteration1187 artifacts: {unexpected}")
RUN.mkdir(parents=True, exist_ok=True)
SHOTS = assert_writable_target(RUN / "screenshots")
if SHOTS.exists() and not SHOTS.is_dir():
    raise FileExistsError(f"screenshot output is not a directory: {SHOTS}")
SHOTS.mkdir(parents=True, exist_ok=True)
if any(SHOTS.iterdir()):
    raise FileExistsError(f"refusing to overwrite screenshots: {list(SHOTS.iterdir())}")

FAREWELL_REF = PROJECT / "runs/iteration1187-c051-object5-hover-observation-retry2/screenshots/farewell-ready.png"
REWARD_REF = PROJECT / "runs/iteration881-kotar-farewell-bracket/farewell-closed-after-reply.png"
REWARD_BLANK = PROJECT / "runs/iteration881-kotar-farewell-bracket/farewell-closed-after-wait.png"
JOURNAL_REF = PROJECT / "runs/iteration874-journal-ui/screenshots/step-016-journal-hover.png"
ANSWER_REF = PROJECT / "runs/20261024T123124.686053Z-input-50d1fd75/screenshots/step-014-DRAG.png"
REF_HASHES = {
    FAREWELL_REF: "3a1f64ed8d2462053ccf8454465d5af24a3c42318c46549f351b7da793602779",
    REWARD_REF: "0b9be3e3ab05bf4aa4978df3942236d6ec055419b5f510a43cc20ef52ca67b3a",
    REWARD_BLANK: "d58edbb987ccbe62307f3192b47649618aab6d2b8f29fb559ef47c7f481de32d",
    ANSWER_REF: "ffe35d8163064561aa58625228e70d77de0ed1b5be52457b42a8ca6e633f559f",
    JOURNAL_REF: None,
}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

for ref, expected in REF_HASHES.items():
    if not ref.is_file():
        raise FileNotFoundError(ref)
    actual = digest(ref)
    if expected is not None and actual != expected:
        raise RuntimeError(f"screenshot reference changed: {ref}: {actual}")
    REF_HASHES[ref] = actual

INPUTS = [
    (768, 147), (847, 724), (255, 573), (255, 695),
    (753, 700), (753, 700), (753, 700), (255, 695),
    (300, 685), (300, 635), (753, 700), (753, 700),
    (753, 700), (300, 685), (300, 653), (300, 653),
]
MENU_ARGS = [str(Path(menu.__file__).resolve()), "--steps",
             ",".join(f"DRAG@{x}:{y}" for x, y in INPUTS),
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]
HANDLER = 0x1204BF94
DISPATCHER = 0x1205625C
CONSUMER = 0x12059F88
KNOWN_CLIENT_SHA256 = "fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16"

BASE_PATH = PROJECT / "runs/20261009T042300Z-type12-wow64-breakpoint-a3b86b17/probe_type12.py"
spec = importlib.util.spec_from_file_location("retained_probe_base", BASE_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"cannot import retained debugger scaffold: {BASE_PATH}")
probe_base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe_base)
BASELINE_PATH = probe_base.WORK.parent / "baseline.json"
if not BASELINE_PATH.is_file():
    raise FileNotFoundError(f"project disposable baseline manifest missing: {BASELINE_PATH}")
BASELINE_SHA256_BEFORE = digest(BASELINE_PATH)


STATE_OFFSETS = (0x248, 0x24C, 0x250, 0x254, 0x258, 0x284, 0x288)
control = {"debugger": None, "lookup_armed": False, "receiver": None,
           "dispatcher_armed": False, "dispatcher_events": []}
phase = ["setup"]
observation = {
    "iteration": 1187,
    "cycle_id": "RE-C051",
    "question": "Does the screenshot-confirmed Journal object5 hover emit native event payload 5 and reach the existing text-key consumer?",
    "run_dir": str(RUN),
    "route": [list(point) for point in INPUTS],
    "target": {"client_point": [902, 648], "packaged_object_id": 5,
               "packaged_rect": [869, 637, 66, 23], "input": "move-only"},
    "control_points": {"off_target": [800, 648], "adjacent": [936, 648]},
    "references": {str(path.relative_to(PROJECT)): value for path, value in REF_HASHES.items()},
    "phases": [],
    "screenshots": [],
    "status": "PREPARED",
    "input_integrity_before": {
        "protected_root_keys": sorted(PROTECTED_ROOTS),
        "baseline_manifest": BASELINE_PATH.relative_to(PROJECT).as_posix(),
        "baseline_manifest_sha256": BASELINE_SHA256_BEFORE},

}

def save_json(path: Path, value: dict) -> None:
    assert_writable_target(path).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")

def save_snapshot(hwnd: int, label: str):
    if not menu._window_alive(hwnd):
        raise RuntimeError(f"game window closed before {label}")
    image = menu._grab(hwnd).convert("RGB")
    path = assert_writable_target(SHOTS / f"{label}.png")
    image.save(path)
    row = {"label": label, "path": path.relative_to(PROJECT).as_posix(),
           "sha256": digest(path), "dimensions": list(image.size), "captured_utc": probe_base.utc()}
    observation["screenshots"].append(row)
    save_json(RUN / "observation.json", observation)
    return image, row

def region_error(image: Image.Image, reference: Path, region=(809, 566, 997, 631)) -> float:
    target = Image.open(reference).convert("RGB")
    if image.size != (1024, 768) or target.size != image.size:
        raise RuntimeError(f"screenshot/reference dimensions disagree: {image.size}/{target.size}")
    return float(ImageStat.Stat(ImageChops.difference(
        image.crop(region).convert("L"), target.crop(region).convert("L"))).mean[0])

def farewell_gate(image: Image.Image) -> dict:
    region = (230, 520, 830, 700)
    error = region_error(image, FAREWELL_REF, region)
    return {"expected": "current Kotar farewell text and visible '1. Прощайте.' reply",
            "region": list(region), "reference_error": error, "accepted": error < 2.0}
def reply_choice_gate(image: Image.Image) -> dict:
    region = (230, 520, 830, 700)
    error = region_error(image, ANSWER_REF, region)
    return {"expected": "same visible two-choice Kotar reply page; answer 2 is selected only after this gate",
            "region": list(region), "reference_error": error, "accepted": error < 2.0}

def reward_gate(image: Image.Image) -> dict:
    region = (200, 700, 500, 717)
    positive = region_error(image, REWARD_REF, region)
    blank = region_error(image, REWARD_BLANK, region)
    return {"expected": "Получен предмет: Браслет Алдана", "region": list(region),
            "positive_reference_error": positive, "blank_control_error": blank,
            "accepted": positive < 2.0 and blank > positive + 5.0}

def tooltip_gate(image: Image.Image) -> dict:
    positive = region_error(image, JOURNAL_REF)
    negative = region_error(image, REWARD_REF)
    return {"expected": "Журнал [J]", "region": [809, 566, 997, 631],
            "positive_reference_error": positive, "no-tooltip_control_error": negative,
            "accepted": positive < 2.0 and negative > positive + 5.0}

def no_tooltip_gate(image: Image.Image) -> dict:
    error = region_error(image, JOURNAL_REF)
    return {"tooltip_reference_error": error, "accepted": error > 5.0}

def attach_probe(hwnd: int):
    rows = [row for row in process_rows()
            if (row.get("name") or "").casefold() == "goldenland.exe"
            and (row.get("executable_path") or "").casefold() ==
            str(probe_base.WORK / "game" / "GoldenLand.exe").casefold()]
    if len(rows) != 1:
        raise RuntimeError(f"expected exactly one disposable GoldenLand process, found {rows}")
    pid = int(rows[0]["pid"])
    client, validation = probe_base._validate_client(pid)
    if (client.get("base") != "0x12000000" or client.get("file_sha256") != KNOWN_CLIENT_SHA256
            or (client.get("path") or "").casefold() !=
            str(probe_base.WORK / "game" / "Client.dll").casefold()):
        raise RuntimeError(f"loaded Client.dll identity mismatch: {client}")
    source_client = resolve_host_path("authoritative_zlato2", must_exist=True) / "Client.dll"
    if digest(source_client) != KNOWN_CLIENT_SHA256:
        raise RuntimeError("authoritative Client.dll hash changed")
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    mapped = {}
    decoded = {}
    handle = probe_base.k.OpenProcess(probe_base.PROCESS_ALL_ACCESS, False, pid)
    if not handle:
        raise probe_base.C.WinError(probe_base.C.get_last_error())
    try:
        for address in (HANDLER, DISPATCHER, CONSUMER):
            offset, code = probe_base.read_pe_va(source_client, address, 0x12000000)
            ins = list(md.disasm(code, address))
            if not ins or ins[0].address != address:
                raise RuntimeError(f"Capstone did not decode exact entry {address:#x}")
            live = probe_base.C.create_string_buffer(len(code))
            got = probe_base.C.c_size_t()
            if not probe_base.k.ReadProcessMemory(handle, probe_base.C.c_void_p(address), live,
                                                  len(code), probe_base.C.byref(got)):
                raise probe_base.C.WinError(probe_base.C.get_last_error())
            if got.value != len(code) or bytes(live.raw) != code:
                raise RuntimeError(f"live/source Client.dll bytes differ at {address:#x}")
            mapped[address] = code
            decoded[hex(address)] = {"file_offset": hex(offset), "bytes": code.hex(),
                                     "instructions": [{"address": hex(item.address),
                                                       "mnemonic": item.mnemonic,
                                                       "op_str": item.op_str} for item in ins[:5]]}
    finally:
        probe_base.k.CloseHandle(handle)
    probe_base.TYPE12_WRAPPER = DISPATCHER
    probe_base.TYPE12 = HANDLER
    probe_base.WNDPROC_CONTROL = 0
    probe_base.PATCHES = {HANDLER: ("ui-event-handler", True)}
    debugger = probe_base.BreakpointProbe(pid, client, mapped)
    def sample_record(self, registers):
        site = registers["eip"] - 1
        esp = registers["esp"]
        return_address, argument = __import__("struct").unpack("<II", self.mem_read(esp, 8))
        this_ptr = registers["ecx"]
        record = {"site": hex(site), "phase": phase[0], "this": hex(this_ptr),
                  "return_address": hex(return_address)}
        if site == DISPATCHER:
            record["event_node_pointer"] = hex(argument)
            event = self.mem_read(argument, 8)
            payload, event_code = __import__("struct").unpack("<II", event)
            record["event_node"] = {"ptr": hex(argument), "dword0_payload": payload,
                                    "dword1_code": hex(event_code), "raw": event.hex()}
            control["dispatcher_events"].append(record["event_node"] | {"phase": phase[0]})
        elif site == HANDLER:
            record["event_payload"] = argument
            if phase[0] in ("target1", "reentry") and argument == 5:
                control["receiver"] = this_ptr
                record["payload5_receiver"] = hex(this_ptr)
                if not control["lookup_armed"]:
                    probe_base.PATCHES[CONSUMER] = ("text-key-consumer", False)
                    self.arm_site(CONSUMER)
                    control["lookup_armed"] = True
                    probe_base.TYPE12 = CONSUMER
                    record["consumer_armed_after_payload5"] = True
        elif site == CONSUMER:
            record["consumer_entry"] = True
            record["target_receiver_at_consumer"] = (hex(control["receiver"])
                                                       if control["receiver"] is not None else None)
            record["consumer_matches_target_receiver"] = this_ptr == control["receiver"]
            control["text_receiver"] = this_ptr
            probe_base.TYPE12 = HANDLER
        if site in (HANDLER, CONSUMER):
            try:
                raw = self.mem_read(this_ptr + 0x248, 0x44)
                record["receiver_fields"] = {
                    hex(offset): hex(__import__("struct").unpack_from("<I", raw, offset - 0x248)[0])
                    for offset in STATE_OFFSETS}
                record["receiver_fields_raw"] = raw.hex()
            except Exception as exc:
                record["receiver_fields_error"] = f"{type(exc).__name__}: {exc}"
        return record
    import types
    debugger.sample_record = types.MethodType(sample_record, debugger)
    control["debugger"] = debugger
    debugger.attach_and_arm()
    observation["debugger"] = {"pid": pid, "window": int(hwnd), "client": client,
                                "client_validation": validation,
                                "live_static_decode": decoded,
                                "initially_armed": [hex(HANDLER)],
                                "deferred_dispatcher": hex(DISPATCHER),
                                "deferred_consumer": hex(CONSUMER)}
    save_json(RUN / "observation.json", observation)

def state_snapshot(label: str) -> dict:
    debugger = control["debugger"]
    result = {"label": label, "sampled_utc": probe_base.utc(), "receiver": None, "fields": None}
    pointer = control["receiver"]
    if pointer is None:
        result["reason"] = "no handler receiver captured"
        return result
    result["receiver"] = hex(pointer)
    try:
        raw = debugger.mem_read(pointer + 0x248, 0x44)
        result["fields"] = {hex(offset): hex(__import__("struct").unpack_from("<I", raw, offset - 0x248)[0])
                            for offset in STATE_OFFSETS}
        result["raw"] = raw.hex()
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result

def run_hover_phase(hwnd: int, label: str, point: tuple[int, int], seconds: float, gate_name: str):
    debugger = control["debugger"]
    phase[0] = label
    if label == "off-target" and not control["dispatcher_armed"]:
        probe_base.PATCHES[DISPATCHER] = ("ui-event-dispatcher-probe", True)
        debugger.arm_site(DISPATCHER)
        control["dispatcher_armed"] = True
    before_count = len(debugger.snapshot()["hits"])
    started = probe_base.utc()
    result = menu._hover(hwnd, point[0], point[1], seconds)
    time.sleep(0.2)
    image, shot = save_snapshot(hwnd, label)
    snapshot = debugger.snapshot()
    hits = snapshot["hits"][before_count:]
    gate = tooltip_gate(image) if gate_name == "tooltip" else no_tooltip_gate(image)
    dispatcher_hits = [hit for hit in hits if hit.get("address") == hex(DISPATCHER)]
    row = {"name": label, "started_utc": started, "finished_utc": probe_base.utc(),
           "input": result, "screenshot": shot, "gate": gate,
           "dispatcher_hits": dispatcher_hits,
           "handler_hits": [hit for hit in hits if hit.get("address") == hex(HANDLER)],
           "consumer_hits": [hit for hit in hits if hit.get("address") == hex(CONSUMER)],
           "state": state_snapshot(label)}
    observation["phases"].append(row)
    save_json(RUN / "observation.json", observation)
    if not gate["accepted"]:
        raise RuntimeError(f"screenshot gate failed for {label}: {gate}")
    if snapshot["errors"]:
        raise RuntimeError(f"debugger instrumentation error during {label}: {snapshot['errors']}")
    return row

original_drag = menu._move_and_click
route_index = 0

def controlled_drag(hwnd: int, x: int, y: int, **kwargs):
    global route_index
    if route_index >= len(INPUTS) or (x, y) != INPUTS[route_index]:
        raise RuntimeError(f"unexpected route drag {route_index}: {(x, y)}")
    current_index = route_index
    terminal = current_index == len(INPUTS) - 1
    answer_choice = current_index == len(INPUTS) - 2
    route_index += 1
    if answer_choice:
        image, shot = save_snapshot(hwnd, "reply-two-choice-gate")
        gate = reply_choice_gate(image)
        observation["reply_choice_gate"] = {**gate, "screenshot": shot}
        save_json(RUN / "observation.json", observation)
        if not gate["accepted"]:
            raise RuntimeError(f"refusing dialogue reply because visible-choice gate failed: {gate}")
        return original_drag(hwnd, x, y, **kwargs)
    if not terminal:
        return original_drag(hwnd, x, y, **kwargs)
    debugger = None
    try:
        image, shot = save_snapshot(hwnd, "farewell-ready")
        gate = farewell_gate(image)
        observation["farewell_gate"] = {**gate, "screenshot": shot}
        save_json(RUN / "observation.json", observation)
        if not gate["accepted"]:
            raise RuntimeError(f"refusing terminal reply because farewell screenshot gate failed: {gate}")
        reply = original_drag(hwnd, x, y, **kwargs)
        time.sleep(1.0)
        reward, reward_shot = save_snapshot(hwnd, "gameplay-after-goodbye")
        gate = reward_gate(reward)
        observation["gameplay_gate"] = {**gate, "screenshot": reward_shot}
        save_json(RUN / "observation.json", observation)
        if not gate["accepted"]:
            raise RuntimeError(f"refusing hover probe because gameplay/reward gate failed: {gate}")
        attach_probe(hwnd)
        debugger = control["debugger"]
        phase[0] = "pre-hover"
        run_hover_phase(hwnd, "off-target", (800, 648), 0.8, "no-tooltip")
        run_hover_phase(hwnd, "target1", (902, 648), 1.5, "tooltip")
        run_hover_phase(hwnd, "leave", (800, 648), 0.8, "no-tooltip")
        run_hover_phase(hwnd, "adjacent", (936, 648), 0.8, "no-tooltip")
        run_hover_phase(hwnd, "reentry", (902, 648), 1.5, "tooltip")
        target_rows = [row for row in observation["phases"] if row["name"] in ("target1", "reentry")]
        adjacent_rows = [row for row in observation["phases"] if row["name"] == "adjacent"]
        off_target_rows = [row for row in observation["phases"] if row["name"] == "off-target"]
        site_keys = ("dispatcher_hits", "handler_hits", "consumer_hits")
        target_hits = sum(len(row[key]) for row in target_rows for key in site_keys)
        adjacent_hits = sum(len(row[key]) for row in adjacent_rows for key in site_keys)
        off_target_hits = sum(len(row[key]) for row in off_target_rows for key in site_keys)
        observation["instrumentation_validation"] = {
            "target_or_reentry_breakpoint_hits": target_hits,
            "adjacent_breakpoint_hits": adjacent_hits,
            "off_target_breakpoint_hits": off_target_hits,
            "target_event_path_supported": target_hits > 0,
            "zero_target_hits_are_inconclusive": True}
        save_json(RUN / "observation.json", observation)
        return reply
    finally:
        debugger = control["debugger"]
        if debugger is not None:
            cleanup = debugger.cleanup()
            snapshot = debugger.snapshot()
            observation["debugger_cleanup"] = {**cleanup, "hits": snapshot["hits"],
                                                "debug_errors": snapshot["errors"],
                                                "pending_steps": snapshot["pending_steps"],
                                                "patched_sites_after_cleanup": snapshot["patched_sites"]}
            save_json(RUN / "observation.json", observation)
            restore_values = list(cleanup.get("restore_readback", {}).values())
            thread_restore_values = list(cleanup.get("thread_restore_readback", {}).values())
            if (cleanup.get("errors") or snapshot["errors"] or not cleanup.get("detach")
                    or not restore_values or not all(value is True for value in restore_values)
                    or not thread_restore_values or not all(value is True for value in thread_restore_values)
                    or snapshot["pending_steps"] or snapshot["patched_sites"]):
                raise RuntimeError(f"debugger cleanup failed: {observation['debugger_cleanup']}")

menu._move_and_click = controlled_drag
saved_argv = list(sys.argv)
stdout = io.StringIO()
result_code = 1
try:
    sys.argv = MENU_ARGS
    with contextlib.redirect_stdout(stdout):
        result_code = menu.main()
    output = stdout.getvalue()
    observation["route_drags_intercepted"] = route_index
    observation["harness_return_code"] = result_code
    final_start = output.rfind("{\n")
    if final_start < 0:
        raise RuntimeError("native-input harness did not emit its final result JSON")
    observation["harness_result"] = json.loads(output[final_start:])
    harness_manifest_path = Path(observation["harness_result"]["run"]) / "manifest.json"
    if not harness_manifest_path.is_file():
        raise RuntimeError(f"existing harness manifest missing: {harness_manifest_path}")
    harness_manifest = json.loads(harness_manifest_path.read_text(encoding="utf-8"))
    observation["harness_cleanup"] = {
        "manifest": str(harness_manifest_path.relative_to(PROJECT)),
        "status": harness_manifest.get("status"),
        "cleanup_errors": harness_manifest.get("cleanup_errors"),
        "hkcu_restored": harness_manifest.get("hkcu_restored"),
        "disposable_reset_after": harness_manifest.get("disposable_reset_after"),
    }
    if (harness_manifest.get("status") != "COMPLETED" or harness_manifest.get("cleanup_errors")
            or harness_manifest.get("hkcu_restored") is not True
            or harness_manifest.get("disposable_reset_after") is not True):
        raise RuntimeError(f"existing runtime harness cleanup failed: {observation['harness_cleanup']}")
    baseline_sha_after = digest(BASELINE_PATH)
    observation["post_input_integrity"] = {
        "baseline_manifest_sha256": baseline_sha_after}
    observation["input_integrity_unchanged"] = {
        "baseline_manifest_unchanged": baseline_sha_after == BASELINE_SHA256_BEFORE,
        "run_output_outside_protected_roots": not any(
            RUN.is_relative_to(path) for path in PROTECTED_ROOTS.values())}
    if not all(observation["input_integrity_unchanged"].values()):
        raise RuntimeError(f"input/output integrity gate failed: {observation['input_integrity_unchanged']}")
    observation["remaining_disposable_processes"] = probe_base.runtime_processes()
    if observation["remaining_disposable_processes"]:
        raise RuntimeError(f"disposable process orphans remain: {observation['remaining_disposable_processes']}")
    observation["status"] = "COMPLETED" if result_code == 0 and route_index == len(INPUTS) else "FAILED"
    save_json(RUN / "observation.json", observation)
except Exception as exc:
    observation["status"] = "FAILED"
    observation["error"] = f"{type(exc).__name__}: {exc}"
    save_json(RUN / "observation.json", observation)
    raise
finally:
    sys.argv = saved_argv
    menu._move_and_click = original_drag

print(json.dumps({"run": str(RUN), "status": observation["status"],
                  "route_drags_intercepted": route_index,
                  "debugger_cleanup_ok": bool(observation.get("debugger_cleanup", {}).get("detach"))}, indent=2))
if observation["status"] != "COMPLETED":
    raise SystemExit(1)
