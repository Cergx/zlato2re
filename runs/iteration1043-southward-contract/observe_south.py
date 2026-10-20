"""Iteration1043 fresh adapter: southward selector, pre-down gate, offline controls."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
run_dirs = [arg.split("=", 1)[1] for arg in sys.argv[1:]
            if arg.startswith("--run-dir=")]
if len(run_dirs) > 1:
    raise RuntimeError("only one run directory may be selected")
requested_out = Path(run_dirs[0]) if run_dirs else Path("runs/iteration1043-southward-contract")
if not requested_out.is_absolute():
    requested_out = ROOT / requested_out
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target
OUT = assert_writable_target(requested_out.resolve())
OUT.mkdir(parents=True, exist_ok=True)
source_path = ROOT / "runs/iteration1005-nonsouthwest-arrival/observe.py"
source = source_path.read_text(encoding="utf-8")

filter_old = "if not (target[0] > start[0] or target[1] > start[1]):"
filter_new = "if target[1] <= start[1]:"
if source.count(filter_old) != 1:
    raise RuntimeError("exact-frame target selector anchor changed")
source = source.replace(filter_old, filter_new, 1)

state = (ROOT / "AUTONOMOUS_RE_STATE.md").read_text(encoding="utf-8")
mode_lines = [line.strip() for line in state.splitlines()
              if line.strip().startswith("- Mode:")]
expected_prefix = ("- Mode: `USER_AWAY_RUNTIME_ALLOWED`; standing authorization: "
                   "`CONTINUOUS_PROJECT_WORK_ALLOWED`.")
if len(mode_lines) != 1 or not mode_lines[0].startswith(expected_prefix):
    raise RuntimeError("current factual runtime mode is not authorized unattended")
old_guard = ('        raise RuntimeError("authoritative live runtime mode or standing '
              'authorization changed")')
new_guard = old_guard + '''
    if (ROOT / "runs/opencode-control/STOP").exists():
        raise RuntimeError("operator STOP marker is present")
    owner = json.loads((ROOT / "runs/opencode-control/owner.json").read_text(encoding="utf-8"))
    if owner.get("status") != "idle":
        raise RuntimeError("OpenCode primary owner is not idle")
    from automation.goldenctl import process_rows
    active = [row for row in process_rows()
              if str(row.get("name", "")).casefold() in {"goldenland.exe", "dxwnd.exe"}]
    if active:
        raise RuntimeError("pre-existing game/DXWnd process prevents safe launch")'''
if source.count(old_guard) != 1:
    raise RuntimeError("current live-mode guard body changed")
source = source.replace(old_guard, new_guard, 1)

for old, new in (
    ("iteration1005-nonsouthwest", "iteration1043-southward"),
    ("nonsouthwest-arrival", "southward-contract-arrival"),
    ("native-nonsouthwest-indirect-detour", "native-southward-indirect-detour"),
):
    source = source.replace(old, new)

old_adaptive = '''_raw_record = q.record
def _adaptive_record(handle, label=None):
    row = _raw_record(handle, label)
    phase_name = str(getattr(q, 'phase', ''))
    positioning = (phase_name.endswith('-positioning')
                   and q.adaptive_expectation is None)
    pre_down = phase_name.endswith('-down')
    if (getattr(q, 'adaptive_enabled', False)
            and (positioning or pre_down)
            and threading.current_thread() is threading.main_thread()):
        chosen = _iteration1005_select(row, q)
        if pre_down:
            q.adaptive_expectation = _validate_pre_down_choice(
                q.adaptive_expectation, row, chosen)
        elif chosen['target'] is None:
            q.adaptive_target[:] = [-1, -1]
            q.adaptive_expectation = None
        else:
            q.adaptive_target[:] = chosen['target']
            q.adaptive_expectation = chosen
        q.adaptive_history.append(chosen)
        (OUT / 'adaptive-selections.json').write_text(
            json.dumps(q.adaptive_history, ensure_ascii=False, indent=2), encoding='utf-8')
    return row
q.record = _adaptive_record
'''
new_adaptive = '''def _iteration1043_adapt_row(row, phase_name):
    positioning = (phase_name.endswith('-positioning')
                   and q.adaptive_expectation is None)
    pre_down = phase_name.endswith('-down')
    if (getattr(q, 'adaptive_enabled', False)
            and (positioning or pre_down)
            and threading.current_thread() is threading.main_thread()):
        chosen = _iteration1005_select(row, q)
        if pre_down:
            q.adaptive_expectation = _validate_pre_down_choice(
                q.adaptive_expectation, row, chosen)
        elif chosen['target'] is None:
            q.adaptive_target[:] = [-1, -1]
            q.adaptive_expectation = None
        else:
            q.adaptive_target[:] = chosen['target']
            q.adaptive_expectation = chosen
        q.adaptive_history.append(chosen)
        (OUT / 'adaptive-selections.json').write_text(
            json.dumps(q.adaptive_history, ensure_ascii=False, indent=2), encoding='utf-8')
    return row

_raw_record = q.record
def _adaptive_record(handle, label=None):
    row = _raw_record(handle, label)
    return _iteration1043_adapt_row(row, str(getattr(q, 'phase', '')))
q.record = _adaptive_record
'''
if source.count(old_adaptive) != 1:
    raise RuntimeError("current adaptive record hook changed")
source = source.replace(old_adaptive, new_adaptive, 1)

args = [arg for arg in sys.argv[1:]
        if arg != "--validate-only" and not arg.startswith("--run-dir=")]
validate_only = "--validate-only" in sys.argv[1:]
if validate_only:
    args.append("--validate-only")
sys.argv = [str(source_path), f"--run-dir={OUT}", *args]
source_namespace = {"__name__": "__main__", "__file__": str(source_path)}
exec(compile(source, str(source_path) + ":iteration1043-southward", "exec"), source_namespace)
if validate_only:
    namespace = source_namespace["namespace"]
if validate_only:
    q = namespace["q"]
    q.base.check_live_mode()
    gate = namespace["_validate_pre_down_choice"]
    frame_data = json.loads((ROOT / "runs/iteration1039-southward-indirect/world-frames.json").read_text(encoding="utf-8"))
    command_data = json.loads((ROOT / "runs/iteration1039-southward-indirect/commands.json").read_text(encoding="utf-8"))
    if len(command_data) != 1:
        raise AssertionError("retained native command sample count changed")
    q.world_frames = frame_data["frames"]
    q.adaptive_enabled = True
    q.adaptive_target[:] = [-1, -1]
    q.adaptive_expectation = None
    q.adaptive_history.clear()
    before = command_data[0]["before"]
    pre_down = command_data[0]["pre_down"]
    selected = namespace["_iteration1043_adapt_row"](before, before["phase"])
    positioned = q.adaptive_expectation
    if (selected is not before or not positioned
            or positioned["target"] != command_data[0]["target"]
            or positioned["start_cell"] != [73, 81]
            or positioned["source_world_frame"] != before["world_frame"]):
        raise AssertionError("actual southward positioning selector did not reproduce the retained candidate")
    final_row = namespace["_iteration1043_adapt_row"](pre_down, pre_down["phase"])
    final = q.adaptive_expectation
    if (final_row is not pre_down or gate(positioned, pre_down, final) is not final
            or final["target"] != positioned["target"]
            or final["start_cell"] != positioned["start_cell"]
            or final["source_world_frame"] != pre_down["world_frame"]
            or final["calculated_route"] != positioned["calculated_route"]):
        raise AssertionError("actual southward final-down selector did not pass the shared gate")
    rejected = dict(pre_down)
    rejected["selected_entity_id"] = 99
    try:
        namespace["_iteration1043_adapt_row"](rejected, pre_down["phase"])
    except RuntimeError:
        pass
    else:
        raise AssertionError("invalid actor identity passed final-down selection")
    if len(q.adaptive_history) != 2:
        raise AssertionError("failed final-down control unexpectedly appended a selection")
    print("actual southward positioning/final-down selector controls passed", flush=True)
    print("retained frame candidate:", final["start_cell"], "->", final["target"],
          "route", final["calculated_route"], "frame", final["source_world_frame"], flush=True)
    print("invalid final-down actor rejected before input; no game process launched", flush=True)
