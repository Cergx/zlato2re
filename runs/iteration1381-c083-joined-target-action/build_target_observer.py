from __future__ import annotations

import ast
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
BASE = PROJECT / "runs" / "iteration1380-c083-target-admission" / "observe.py"
RUN = PROJECT / "runs" / "iteration1381-c083-joined-target-action"
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if not BASE.is_file():
    raise FileNotFoundError(BASE)
RUN = assert_writable_target(RUN).resolve()
if not RUN.is_relative_to(PROJECT) or any(RUN.is_relative_to(p) for p in PROTECTED):
    raise RuntimeError(f"unsafe target run path: {RUN}")
if RUN.resolve() != (PROJECT / "runs" / "iteration1381-c083-joined-target-action").resolve():
    raise RuntimeError(f"unexpected target run: {RUN}")
for name in ("observe.py", "execution-manifest.json", "route-observation.json",
             "baseline.png", "target-point-selection.ready.json", "target-point.json"):
    if (RUN / name).exists():
        raise FileExistsError(f"refusing to overwrite existing iteration artifact: {RUN / name}")

text = BASE.read_text(encoding="utf-8")
patches: list[dict[str, str | int]] = []

def sub(old: str, new: str, count: int = 1) -> None:
    global text
    actual = text.count(old)
    if actual != count:
        raise RuntimeError(f"patch anchor count {actual}, expected {count}: {old!r}")
    text = text.replace(old, new)
    patches.append({"old": old, "new": new, "count": count})

sub('''if RUN.resolve() != (PROJECT / "runs" / "iteration1380-c083-target-admission").resolve():''',
    '''if RUN.resolve() != (PROJECT / "runs" / "iteration1381-c083-joined-target-action").resolve():''')
sub('''raise FileExistsError("refusing to overwrite Iteration1380 target-admission evidence")''',
    '''raise FileExistsError("refusing to overwrite Iteration1381 joined target-action evidence")''')
sub('''"DRAG@770:235,DRAG@210:232,DRAG@618:693,HOVER@706:407",''',
    '''"DRAG@770:235,DRAG@210:232,DRAG@618:693,HOVER@1:1",''')
sub('''"iteration": 1380,''', '''"iteration": 1381,''', count=2)
sub('''"purpose": "load the existing slot1 RL_5 save; bind selected source+DAT_14088df8 row and raw row+0x68 string input; make one screenshot-grounded pointer-only hover over the rightmost visible actor candidate and capture native hit/selector/action fields; no button, attack, gameplay action, save, memory write, or debugger",''',
    '''"purpose": "load the existing slot1 RL_5 save; capture a settled baseline in the same game process, wait for exactly one client-relative point bound to that baseline SHA256, then make one foreground-verified pointer-only hover and capture the hit/source/target/action fields; no button, attack, gameplay action, save, memory write, or debugger",''')
sub('''"capture_timing": "same-session baseline after the gameplay visual gate and 5-second settle, then one 0.8-second pointer-only hover and immediate read-only snapshot",''',
    '''"capture_timing": "same-process settled gameplay baseline, hash-bound point selection from that exact screenshot, then one 0.8-second pointer-only hover and immediate read-only snapshot",''')
sub('''"input_scope": "three screenshot-content-gated menu drags to the existing slot1 save; one client-relative pointer hover at (706,407) on a fresh gameplay-gated screenshot; no button event, keyboard input, action, or save",''',
    '''"input_scope": "three screenshot-content-gated menu drags to the existing slot1 save; one point selected only after inspecting that process's fresh baseline and bound to its SHA256; one pointer-only hover, no button event, keyboard input, gameplay action, or save",''')
old_hover = '''HOVERS = iter([((706,407), "rightmost armored sprite candidate from 1024x768 screenshot; identity unknown")])

def gated_hover(hwnd,x,y,seconds=8.0):
    point,label = next(HOVERS)
    if (x,y) != point:
        raise RuntimeError(f"unexpected hover coordinate {(x,y)}, expected {point}")
    screen_gate(hwnd,"gameplay")
    action = original_hover(hwnd,x,y,seconds=seconds)
    time.sleep(0.3)
    snap = capture_frame_and_identity(hwnd,point)
    snap["visible_target_hypothesis"] = label
    snap["hover_input"] = action
    OBSERVATION["snapshots"][-1]["visible_target_hypothesis"] = label
    OBSERVATION["snapshots"][-1]["hover_input"] = action
    OBSERVATION["target_hover_performed"] = True
    OBSERVATION["target_action_attempted"] = False
    OBSERVATION["target_button_events_sent"] = 0
    save_observation()
    return action'''
new_hover = '''HOVERS = iter([((1,1), "one point selected against this run's fresh baseline; target identity and hostility remain unknown")])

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
    deadline = time.monotonic() + 120.0
    while not selection_path.is_file():
        if U.GetForegroundWindow() != hwnd:
            raise RuntimeError("owned game lost foreground while waiting for baseline-bound point")
        if time.monotonic() >= deadline:
            raise TimeoutError("no baseline-bound point selection arrived within 120 seconds")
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
    screen_gate(hwnd,"gameplay")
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
    return action'''
sub(old_hover, new_hover)
sub('''"stdout_log": "runs/iteration1380-c083-target-admission/harness-stdout.log"''',
    '''"stdout_log": "runs/iteration1381-c083-joined-target-action/harness-stdout.log"''')

output = assert_writable_target(RUN / "observe.py")
output.write_text(text, encoding="utf-8")
ast.parse(text, filename=str(output))
manifest = {
    "iteration": 1381,
    "base_script": str(BASE.relative_to(PROJECT)),
    "base_sha256": hashlib.sha256(BASE.read_bytes()).hexdigest(),
    "built_script": str(output.relative_to(PROJECT)),
    "built_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    "patches": patches,
    "compile_check": "ast.parse passed",
    "input_scope": "three screenshot-gated menu drags, one fresh-baseline SHA256/PID-bound point, one foreground-verified pointer-only hover; no mouse button or gameplay action",
}
assert_writable_target(RUN / "build-manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"built": str(output), "sha256": manifest["built_sha256"],
                  "patch_count": len(patches), "compile_check": manifest["compile_check"],
                  "target": str(RUN)}, indent=2))
