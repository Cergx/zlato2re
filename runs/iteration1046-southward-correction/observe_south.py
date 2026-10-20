"""Iteration1046: one bounded final-pre-down cursor correction with offline sender controls."""
from __future__ import annotations
import copy
import hashlib
import json
import struct
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target
run_dirs = [arg.split("=", 1)[1] for arg in sys.argv[1:] if arg.startswith("--run-dir=")]
if len(run_dirs) > 1:
    raise RuntimeError("only one run directory may be selected")
requested_out = Path(run_dirs[0]) if run_dirs else Path(__file__).resolve().parent
if not requested_out.is_absolute():
    requested_out = ROOT / requested_out
OUT = assert_writable_target(requested_out.resolve())
OUT.mkdir(parents=True, exist_ok=True)
ADAPTER = ROOT / "runs/iteration1043-southward-contract/observe_south.py"
REPLAY = ROOT / "runs/iteration1043-southward-native/selector-replay-inputs.json"

# The second final sample is not allowed to choose a third candidate. The existing
# exact-frame validator owns identity, frame, footprint and unchanged-start checks.
old_choice = """        if pre_down:
            q.adaptive_expectation = _validate_pre_down_choice(
                q.adaptive_expectation, row, chosen)
"""
new_choice = """        if positioning:
            q.adaptive_correction_count = 0
        if pre_down:
            previous = q.adaptive_expectation
            if (previous and chosen and chosen.get('target') is not None
                    and list(chosen['target']) != list(previous['target'])
                    and getattr(q, 'adaptive_correction_count', 0) == 0):
                if chosen.get('start_cell') != previous.get('start_cell'):
                    raise RuntimeError('actor start cell changed before bounded correction')
                if (not row.get('world_frame')
                        or chosen.get('source_world_frame') != row['world_frame']):
                    raise RuntimeError('correction selector did not use this exact world frame')
                q.adaptive_target[:] = chosen['target']
                q.adaptive_expectation = chosen
                q.adaptive_correction_count = 1
            else:
                q.adaptive_expectation = _validate_pre_down_choice(
                    previous, row, chosen)
"""

sender_match = " phase=label+'-down';pre=record(handle);button(True)"
sender_replacement = """ phase=label+'-down'
 positioned_target=list(target)
 positioned_expectation=globals().get('adaptive_expectation')
 pre=record(handle)
 final_target=list(target)
 if final_target!=positioned_target:
  if globals().get('adaptive_correction_count',0)!=1:raise RuntimeError('final target drift lacks the single authorized correction')
  if (not positioned_expectation or not globals().get('adaptive_expectation')
      or globals()['adaptive_expectation'].get('start_cell')!=positioned_expectation.get('start_cell')):raise RuntimeError('actor start changed before bounded correction')
  camera=pre['camera_fields_9590'][:2];view=pre['viewport_95bc'][:2]
  client=(final_target[0]*12+6-camera[0]+view[0],final_target[1]*9+4-camera[1]+view[1])
  if not(10<=client[0]<1000 and 20<=client[1]<620):raise RuntimeError('corrected target outside safe world viewport')
  end=W.POINT(*client)
  if not user.ClientToScreen(hwnd,C.byref(end)):raise OSError(C.get_last_error(),'ClientToScreen correction')
  current=W.POINT()
  if not user.GetCursorPos(C.byref(current)):raise OSError(C.get_last_error(),'GetCursorPos correction')
  for i in range(6):motion(round((end.x-current.x)/6),round((end.y-current.y)/6));time.sleep(.02)
  owned()
  if not user.SetCursorPos(end.x,end.y):raise OSError(C.get_last_error(),'SetCursorPos correction')
  motion(1,0);user.SetCursorPos(end.x,end.y);time.sleep(.06)
  pre=record(handle)
  if list(v//s for v,s in zip(pre['cursor_world'],(12,9)))!=final_target:raise RuntimeError('corrected cursor-world cell does not match selected target')
  expectation=globals().get('adaptive_expectation')
  if (not expectation or list(expectation.get('target') or [])!=final_target
      or expectation.get('start_cell')!=positioned_expectation.get('start_cell')
      or expectation.get('source_world_frame')!=pre.get('world_frame')):raise RuntimeError('corrected final sample failed target/identity/start/frame gate')
 else:
  if list(v//s for v,s in zip(pre['cursor_world'],(12,9)))!=final_target:raise RuntimeError('final cursor-world cell does not match selected target')
 button(True)"""

# Patch only fresh in-memory source. The run-specific 1043 adapter, 1005 observer,
# and their prior outputs remain immutable.
adapter_text = ADAPTER.read_text(encoding="utf-8")
if adapter_text.count(old_choice) != 2:
    raise RuntimeError(f"expected two adaptive hook copies, found {adapter_text.count(old_choice)}")
first = adapter_text.find(old_choice)
second = adapter_text.find(old_choice, first + len(old_choice))
adapter_text = adapter_text[:second] + new_choice + adapter_text[second + len(old_choice):]

sender_rewrite_code = (
    f"if source.count({sender_match!r}) != 1:\n"
    "    raise RuntimeError('bounded correction sender anchor changed')\n"
    f"source = source.replace({sender_match!r}, {sender_replacement!r}, 1)\n"
)
insert_anchor = """if runner.count(source_exec) != 1:
    raise RuntimeError("native sender code-generation anchor changed")
"""
replace_anchor = """runner = runner.replace(
    source_exec, list_rewrite + skip_rewrite + motion_rewrite + source_exec, 1)"""
replace_new = """runner = runner.replace(
    source_exec, list_rewrite + skip_rewrite + motion_rewrite + sender_rewrite_code + source_exec, 1)"""
adapter_hook_anchor = "source = source.replace(old_adaptive, new_adaptive, 1)\n"
inner_patch = f"""sender_rewrite_code = {sender_rewrite_code!r}
guard_anchor = {insert_anchor!r}
if source.count(guard_anchor) != 1:
    raise RuntimeError("observer source-generation guard anchor changed")
source = source.replace(
    guard_anchor,
    guard_anchor + "sender_rewrite_code = " + repr(sender_rewrite_code) + "\\n",
    1)
replace_anchor = {replace_anchor!r}
if source.count(replace_anchor) != 1:
    raise RuntimeError("observer source-generation insertion anchor changed")
source = source.replace(replace_anchor, {replace_new!r}, 1)
"""
if adapter_text.count(adapter_hook_anchor) != 1:
    raise RuntimeError("adaptive hook application anchor changed")
adapter_text = adapter_text.replace(
    adapter_hook_anchor, adapter_hook_anchor + inner_patch, 1)

argv_before = sys.argv[:]
native_mode = "--native" in argv_before[1:]
runtime_args = [str(ADAPTER), f"--run-dir={OUT}"]
if not native_mode:
    runtime_args.insert(1, "--validate-only")
sys.argv = runtime_args
ns = {"__name__": "__main__", "__file__": str(ADAPTER)}
try:
    exec(compile(adapter_text, str(ADAPTER) + ":iteration1046-correction", "exec"), ns)
finally:
    sys.argv = argv_before
if native_mode:
    raise SystemExit(0)

namespace = ns["namespace"]
q = namespace["q"]
replay = json.loads(REPLAY.read_text(encoding="utf-8"))
q.world_frames = replay["world_frames"]
select = namespace["_iteration1005_select"]
pos = replay["position_sample"]
first_final = replay["final_down_sample"]
position_choice = select(pos, q)
first_final_choice = select(first_final, q)
if position_choice["target"] != [76, 85] or first_final_choice["target"] != [77, 85]:
    raise AssertionError("retained Iteration1043 frames no longer reproduce the two candidates")
if position_choice["start_cell"] != first_final_choice["start_cell"]:
    raise AssertionError("retained candidate drift changed actor start")

def at_cell(row, cell):
    result = copy.deepcopy(row)
    result["cursor_world"] = [cell[0] * 12 + 6, cell[1] * 9 + 4]
    return result

class Fn:
    def __init__(self, fn):
        self.fn = fn
        self.argtypes = None
        self.restype = None
    def __call__(self, *args):
        return self.fn(*args)

class FakeUser:
    def __init__(self):
        self.cursor = [0, 0]
        self.events = []
        self.GetForegroundWindow = Fn(lambda: 0x1234)
        self.GetCursorPos = Fn(self.get_cursor)
        self.ClientToScreen = Fn(self.client_to_screen)
        self.SetCursorPos = Fn(self.set_cursor)
        self.SendInput = Fn(self.send_input)
    def get_cursor(self, ptr):
        point = q.C.cast(ptr, q.C.POINTER(q.W.POINT)).contents
        point.x, point.y = self.cursor
        return 1
    def client_to_screen(self, hwnd, ptr):
        return 1
    def set_cursor(self, x, y):
        self.cursor = [int(x), int(y)]
        return 1
    def send_input(self, count, ptr, size):
        item = q.C.cast(ptr, q.C.POINTER(q.base.menu._INPUT)).contents
        flags = int(item.mi.dwFlags)
        self.events.append({"flags": flags, "cursor": self.cursor[:]})
        return count

def post_row(base_row, expectation):
    row = copy.deepcopy(base_row)
    target = list(expectation["target"])
    route = [list(cell) for cell in expectation["calculated_route"]]
    movement = row["server"]["movement"]
    movement["destination"] = target
    movement["path_count"] = 1
    movement["path_cells"] = [target]
    native = row["server"]["route"]
    native["initialized"] = 1
    native["cells"] = route
    return row

def run_case(name, pre_rows, success, correction_expected=False):
    user = FakeUser()
    q.command.user = user
    q.adaptive_target[:] = [-1, -1]
    q.adaptive_enabled = True
    q.adaptive_correction_count = 0
    q.adaptive_expectation = None
    q.adaptive_history.clear()
    q.events.clear()
    q.samples.clear()
    queue = [copy.deepcopy(r) for r in pre_rows]
    def raw_record(handle, label=None):
        if str(getattr(q, "phase", "")).endswith("-after"):
            if not q.adaptive_expectation:
                raise AssertionError("post-up row requested without final expectation")
            return post_row(pre_rows[-1], q.adaptive_expectation)
        if not queue:
            raise AssertionError(f"{name}: sender requested an unexpected sample")
        return queue.pop(0)
    q.record.__globals__["_raw_record"] = raw_record
    q.time = SimpleNamespace(sleep=lambda seconds: None)
    error = None
    try:
        event = q.send_world(0x7788, 0x1234, q.adaptive_target, name)
    except RuntimeError as exc:
        event = None
        error = str(exc).splitlines()[0]
    downs = [e for e in user.events if e["flags"] == 2]
    ups = [e for e in user.events if e["flags"] == 4]
    if success:
        if event is None or len(downs) != 1 or len(ups) != 1:
            raise AssertionError(f"{name}: expected exactly one down/up, got {error!r} {user.events!r}")
        expected = q.adaptive_expectation
        target = list(expected["target"])
        camera = pre_rows[-1]["camera_fields_9590"][:2]
        view = pre_rows[-1]["viewport_95bc"][:2]
        expected_point = [target[0] * 12 + 6 - camera[0] + view[0],
                          target[1] * 9 + 4 - camera[1] + view[1]]
        if downs[0]["cursor"] != expected_point or event["target"] != target:
            raise AssertionError(f"{name}: down was not at the validated candidate: {downs[0]!r}")
        if correction_expected != (q.adaptive_correction_count == 1):
            raise AssertionError(f"{name}: correction count mismatch {q.adaptive_correction_count}")
    else:
        if event is not None or downs or ups:
            raise AssertionError(f"{name}: rejection must issue zero down/up: {user.events!r}")
        if not error:
            raise AssertionError(f"{name}: rejection did not report a reason")
    return {"case": name, "passed": True, "success": success,
            "correction_count": q.adaptive_correction_count,
            "downs": len(downs), "ups": len(ups), "rejection": error}

start_cell = position_choice["target"]
new_cell = first_final_choice["target"]
pos_row = at_cell(pos, start_cell)
final_old_cursor = at_cell(first_final, start_cell)
final_new_cursor = at_cell(first_final, new_cell)

# Verify that a changed start can still select the same final cell, so its
# rejection is attributable to the start invariant rather than target drift.
start_control = None
for candidate_start in ([73, 80], [74, 81], [72, 81], [73, 82]):
    changed = copy.deepcopy(final_new_cursor)
    changed["server"]["route"]["current_cell"] = list(candidate_start)
    changed["server"]["movement"]["current_cell"] = list(candidate_start)
    choice = select(changed, q)
    if choice["target"] == new_cell:
        start_control = changed
        break
if start_control is None:
    raise AssertionError("could not construct a changed-start row retaining the same selected cell")

# A hash-valid all-occupied frame gives the real selector no candidate.
raw_blocked = struct.pack("<676i", *([2] * 676))
blocked_hash = hashlib.sha256(raw_blocked).hexdigest()
blocked_frame = copy.deepcopy(replay["world_frames"][first_final["world_frame"]])
blocked_frame["occupancy_le_i32_hex"] = raw_blocked.hex()
q.world_frames[blocked_hash] = blocked_frame
missing = copy.deepcopy(final_old_cursor)
missing["world_frame"] = blocked_hash
missing_choice = select(missing, q)
if missing_choice["target"] is not None:
    raise AssertionError("all-occupied checksum-valid frame retained a candidate")

results = [
    run_case("stable_target", [pos_row, pos_row, pos_row, pos_row], True),
    run_case("one_correction_success", [pos_row, pos_row, pos_row, final_old_cursor, final_new_cursor], True, True),
    run_case("second_target_drift", [pos_row, pos_row, pos_row, final_old_cursor, pos_row], False),
    run_case("missing_candidate", [pos_row, pos_row, pos_row, missing], False),
    run_case("wrong_cursor_cell", [pos_row, pos_row, pos_row, final_old_cursor, final_old_cursor], False, True),
    run_case("changed_actor_start", [pos_row, pos_row, pos_row, final_old_cursor, start_control], False, True),
]

# Identity and exact-frame failures use the same actual sender and fail before any
# down; their selector rejects before a candidate can be accepted.
invalid_identity = copy.deepcopy(final_new_cursor)
invalid_identity["selected_entity_id"] = 99
invalid_frame = copy.deepcopy(final_new_cursor)
invalid_frame["world_frame"] = "f" * 64
for name, row in (("invalid_identity", invalid_identity), ("invalid_frame", invalid_frame)):
    results.append(run_case(name, [pos_row, pos_row, pos_row, final_old_cursor, row], False, True))

summary = {
    "schema": "iteration1046.sender-correction-offline.v1",
    "classification": "SYNTHETIC_ACTUAL_SENDER_CONTROLS; NOT_NATIVE_INPUT_OR_ARRIVAL",
    "retained_candidates": {"position": position_choice, "final": first_final_choice},
    "missing_candidate_choice": missing_choice,
    "cases": results,
    "sender_down_count_success_cases": sum(r["downs"] for r in results),
    "sender_down_count_rejected_cases": sum(r["downs"] for r in results if not r["success"]),
}
(OUT / "offline-sender-controls.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print("Iteration1046 offline sender controls passed:", json.dumps(results, ensure_ascii=False), flush=True)
print("No native runtime or input; synthetic sender tests only.", flush=True)
