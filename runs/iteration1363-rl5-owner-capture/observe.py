from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
RUN = Path(__file__).resolve().parent.resolve()
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
EXPECTED_RUN = (PROJECT / "runs" / "iteration1363-rl5-owner-capture").resolve()
if RUN != EXPECTED_RUN or not RUN.is_relative_to(PROJECT):
    raise RuntimeError(f"unexpected run target: {RUN}")
if any(RUN.is_relative_to(root) for root in PROTECTED):
    raise RuntimeError("run target overlaps a protected input")
for name in ("execution-manifest.json", "route-observation.json", "loaded-owners.json",
             "inventory-open.json", "inventory-no-action-control.json", "inventory-control.json"):
    if (RUN / name).exists():
        raise FileExistsError(f"refusing to overwrite {name}")
(RUN / "screenshots").mkdir(exist_ok=True)

TEMPLATE = PROJECT / "runs" / "iteration896-rl5-event-capture" / "prepared-observer.py"
CAPTURE = PROJECT / "runs" / "iteration937-equipment" / "capture.py"
if not TEMPLATE.is_file() or not CAPTURE.is_file():
    raise FileNotFoundError((TEMPLATE, CAPTURE))
source = TEMPLATE.read_text(encoding="utf-8")
template_sha256 = hashlib.sha256(TEMPLATE.read_bytes()).hexdigest()
capture_sha256 = hashlib.sha256(CAPTURE.read_bytes()).hexdigest()
patches = []

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one source anchor, found {count}")
    source = source.replace(old, new, 1)
    patches.append(label)

path_count = source.count("iteration896-rl5-event-capture")
if path_count < 2:
    raise RuntimeError(f"expected retained run-path anchors, found {path_count}")
source = source.replace("iteration896-rl5-event-capture", "iteration1363-rl5-owner-capture")
patches.append(f"run_path:{path_count}")
old_steps = "DRAG@770:235,DRAG@210:232,DRAG@618:693,HOVER@756:451,HOVER@706:412,HOVER@644:500"
step_count = source.count(old_steps)
if step_count != 1:
    raise RuntimeError(f"expected one slot1 step anchor, found {step_count}")
source = source.replace(old_steps, "DRAG@770:235,DRAG@210:232,DRAG@618:693")
patches.append("menu_sequence:no_gameplay_hovers")
iteration_count = source.count('"iteration": 896,')
if iteration_count != 2:
    raise RuntimeError(f"expected execution/observation iteration anchors, found {iteration_count}")
source = source.replace('"iteration": 896,', '"iteration": 1363,')
patches.append("iteration_id:1363")
old_contract = "screenshot-gated slot1 RL_5: visible Client hit-target pointer → Client ID3 → Server actor key3, then one identity-gated click and read-only event/LIFE sampling"
new_contract = "screenshot-gated slot1 RL_5: selected-party Client ID → same-session Server actor → live owner containers; ordinary inventory-panel open only; no item activation or save"
if source.count(old_contract) != 1:
    raise RuntimeError("expected one named-contract anchor")
source = source.replace(old_contract, new_contract)
patches.append("named_contract:owner_capture")
replace_once('"purpose": "load the existing slot1 RL_5 save; content-gate visible person hovers; at most one click and only after the same-session Client ID3/Server key3 pointer join; sample five raw event dwords and current LIFE",',
             '"purpose": "load configured slot1 RL_5; join selected party ID1 to its same-session Server actor and raw owner/item records; open inventory HUD only; no item activation or save",',
             "purpose:owner_inventory")
replace_once('"input_scope": "three screenshot-content-gated proven slot1 menu drags; three candidate cursor-only hovers; at most one left hold, only after same-session Client ID3/Server key3 pointer identity is proven; no save",',
             '"input_scope": "three screenshot-content-gated slot1 menu drags and one HUD inventory-open drag after foreground HWND/PID/TID/title/class checks; no world target, item activation, or save",',
             "input_scope:foreground_gated_no_item_action")
replace_once('"interpretation_limit": "Pointer identity and Client-ID-to-Server-key equality only. Action/resource fields remain raw; no destination, dialogue, attackability, or movement semantics inferred."}',
             '"interpretation_limit": "Same-session selected-party ID to Server actor key and raw owner/item records only. Owner-container roles, item eligibility, and transfer semantics remain unproven; no item activation or save."}',
             "interpretation_limit:raw_owner_only")

integration_anchor = '    OBSERVATION["snapshots"].append(snap)\n    save_observation()\n    return snap'
integration = '''    OBSERVATION["snapshots"].append(snap)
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
            "semantic_limit": "Raw container membership only; no carried/equipped role or equip eligibility inferred."
        }
        OBSERVATION["native_owner_capture_complete"] = True
        save_observation()
    return snap'''
replace_once(integration_anchor, integration, "same_session_owner_capture_after_gameplay_gate")

hover_start = source.index("def gated_hover(")
hover_end = source.index("\nmenu._move_and_click = gated_drag", hover_start)
source = source[:hover_start] + '''def gated_hover(hwnd,x,y,seconds=8.0):
    raise RuntimeError("Iteration1363 forbids gameplay-target hovers and item actions")
''' + source[hover_end:]
patches.append("gameplay_hover_hook:fail_closed")

owner_setup = '''original_hover = menu._hover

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

def checked_hover(hwnd, x, y, seconds=8.0):
    foreground_identity(hwnd, "before_inventory_hud_hover")
    return original_hover(hwnd, x, y, seconds=seconds)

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

original_hover = menu._hover'''
replace_once("original_hover = menu._hover", owner_setup, "read_only_capture_and_foreground_gate")
replace_once("    result = original_drag(hwnd,x,y,**kwargs)",
             "    result = checked_move_and_click(hwnd,x,y,**kwargs)",
             "foreground_gated_menu_drags")

manifest = {
    "iteration": 1363,
    "purpose": "Join configured RL_5 slot1 selected party, same-session Server actor, and live raw owner/item records; open only the inventory HUD; perform no item activation or save.",
    "template": TEMPLATE.relative_to(PROJECT).as_posix(),
    "template_sha256": template_sha256,
    "capture_helper": CAPTURE.relative_to(PROJECT).as_posix(),
    "capture_helper_sha256": capture_sha256,
    "patched_observer_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
    "patches": patches,
    "run_target": str(RUN),
    "runtime_work": str(resolve_host_path("runtime_work", must_exist=True).resolve()),
    "protected_roots": [str(p) for p in PROTECTED],
    "instrumentation": "ReadProcessMemory only; no debugger, process write, item activation, or save",
    "input_contract": "Three screenshot-gated slot1 menu drags plus ordinary HUD inventory-open drag; foreground HWND/PID/TID/title/GX-Class rechecked before every pointer event and immediately before button down.",
}
prepared_path = RUN / "prepared-observer.py"
compiled = compile(source, str(prepared_path), "exec")
if "--prepare-only" in sys.argv[1:]:
    print(json.dumps({"status": "PREPARED", "patches": patches,
                      "sha256": hashlib.sha256(source.encode("utf-8")).hexdigest()}))
    raise SystemExit(0)
assert_writable_target(RUN / "probe-manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
prepared = assert_writable_target(prepared_path)
prepared.write_text(source, encoding="utf-8")
exec(compiled, {"__file__": str(prepared), "__name__": "__main__"})
