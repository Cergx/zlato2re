"""Iteration1005 one-shot exact-frame non-southwest indirect RL_5 route.

Unlike Iteration1004 this does not stage to a fixed cell: it reads the exact
command-time occupancy/footprint frame, selects a non-southwest indirect target
the bounded planner can route (direct ray blocked), sends that single native
ground command, requires the native route buffer to equal the same-frame
calculated route, and requires a settled native arrival in the target cell.
Before mouse-down, it reruns selection on the final pre-down frame. It aborts if
the target or actor start cell changed, or if the selector's frame ID differs
from that exact sample; the route expectation is refreshed from the final frame.


Runner from Iteration1004/movement759 is reused verbatim except for the target
selector and the send/arrival block. Read-only native capture; no process writes
beyond the bounded MENU input the runner already performs.
"""
from pathlib import Path
import hashlib
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target  # noqa: E402

run_dirs = [arg.split("=", 1)[1] for arg in sys.argv[1:]
            if arg.startswith("--run-dir=")]
if len(run_dirs) > 1:
    raise RuntimeError("only one run directory may be selected")
requested_out = Path(run_dirs[0]) if run_dirs else Path(__file__).resolve().parent
if not requested_out.is_absolute():
    requested_out = ROOT / requested_out
OUT = assert_writable_target(requested_out.resolve())
OUT.mkdir(parents=True, exist_ok=True)
log_path = OUT / "runner-console.log"
_log = log_path.open("w", encoding="utf-8")


class _Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, value):
        for stream in self.streams:
            stream.write(value)
        return len(value)

    def flush(self):
        for stream in self.streams:
            stream.flush()

    def isatty(self):
        return any(getattr(s, "isatty", lambda: False)() for s in self.streams)


sys.stdout = _Tee(sys.stdout, _log)
sys.stderr = _Tee(sys.stderr, _log)


def _select_current_input(row, observer):
    """Pick the smallest non-southwest indirect target from the exact frame."""
    sys.path.insert(0, str(ROOT / "replay"))
    from ground_routes import NativeRouteWorld, UnsupportedRoute
    server = row["server"]
    if (server.get("entity_id") != 1
            or server.get("vtable", "").lower() != "0x1408e4a8"
            or row.get("selected_entity_id") != 1):
        raise RuntimeError("adaptive selector lost selected native actor identity")
    start = tuple(server["route"]["current_cell"])
    frame_key = row.get("world_frame")
    frame = observer.world_frames.get(frame_key)
    if (not frame or frame.get("bounds") != [54, 64, 80, 90]
            or frame.get("width") != 100 or frame.get("height") != 118):
        raise RuntimeError("exact command-time occupancy frame is absent or out of domain")
    raw = bytes.fromhex(frame["occupancy_le_i32_hex"])
    if len(raw) != 26 * 26 * 4 or hashlib.sha256(raw).hexdigest() != frame_key:
        raise RuntimeError("raw command-time occupancy bytes do not match frame identity")
    occupancy = struct.unpack("<676i", raw)
    if any(entity not in (-1, 1, 2, 3) for entity in occupancy):
        raise RuntimeError("unexpected registered id in captured native occupancy grid")
    footprint = {tuple(p) for p in server["route"]["footprint"]}
    if len(footprint) != 9 or footprint != {
            (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}:
        raise RuntimeError("command-time registered footprint differs from admitted native contract")
    terrain_world = NativeRouteWorld.load()
    world = terrain_world
    world.footprint = tuple(sorted(footprint))
    world.native_occupancy_enabled = True
    world.ignored_entity_id = server["entity_id"]
    world.control_cell = start
    world.occupancy = {
        (54 + i % 26, 64 + i // 26): entity
        for i, entity in enumerate(occupancy) if entity not in (-1, 1)
    }
    camera = row["camera_fields_9590"][:2]
    view = row["viewport_95bc"][:2]
    best = None
    best_key = None
    candidate_count = 0
    for target in sorted(world.target_cells):
        if not (target[0] > start[0] or target[1] > start[1]):
            continue
        if world.obstacle(target) != -1:
            continue
        if world.direct_route(start, target) is not None:
            continue
        client = (target[0] * 12 + 6 - camera[0] + view[0],
                  target[1] * 9 + 4 - camera[1] + view[1])
        if not (10 <= client[0] < 1000 and 20 <= client[1] < 620):
            continue
        try:
            route = world.plan(start, target)
        except UnsupportedRoute:
            continue
        if not route or len(route) < 3:
            continue
        vertices = [start] + route[:-1]
        if not any(next_cell[0] > previous[0]
                   or next_cell[1] > previous[1]
                   for previous, next_cell in zip(vertices, route[:-1])):
            continue
        candidate_count += 1
        distance = abs(target[0] - start[0]) + abs(target[1] - start[1])
        # Prefer a genuinely multi-bend detour (>=4 route cells) so the captured
        # arrival exercises a staircase, not a one-bend axis nudge; then the
        # shortest walk, then the lowest stable ordering.
        key = (0 if len(route) >= 4 else 1, distance, len(route), target)
        if best_key is None or key < best_key:
            best_key = key
            best = (distance, len(route), target, route, client)
    if best is None:
        return {
            "source_world_frame": frame_key,
            "start_cell": list(start),
            "target": None,
            "calculated_route": None,
            "candidate_count": 0,
            "occupancy_le_i32_hex": frame["occupancy_le_i32_hex"],
            "label": "PORT_CALCULATED_NO_CANDIDATE",
        }
    _, _, target, route, client = best
    start_distance = abs(target[0] - start[0]) + abs(target[1] - start[1])
    return {
        "source_world_frame": frame_key,
        "start_cell": list(start),
        "target": list(target),
        "calculated_route": route,
        "manhattan_distance": start_distance,
        "client_cell_center": list(client),
        "candidate_count": candidate_count,
        "occupancy_le_i32_hex": frame["occupancy_le_i32_hex"],
        "footprint": sorted(footprint),
        "camera_fields": list(camera),
        "viewport": list(view),
        "label": "PORT_CALCULATED_EXPECTATION_NOT_NATIVE_OBSERVATION",
    }


runner_path = ROOT / "runs/movement759-terrain-detour-distinct/observe.py"
runner = runner_path.read_text(encoding="utf-8")

mode_anchor = "q.base.OUT = OUT"
mode_patch = """q.base.OUT=OUT
def _iteration1005_check_live_mode():
    text = (ROOT / "AUTONOMOUS_RE_STATE.md").read_text(encoding="utf-8")
    required = "- Mode: `USER_AWAY_RUNTIME_ALLOWED`; standing authorization: `CONTINUOUS_PROJECT_WORK_ALLOWED`"
    matches = [line.strip() for line in text.splitlines()
               if line.strip().startswith("- Mode:")]
    if len(matches) != 1 or not matches[0].startswith(required):
        raise RuntimeError("authoritative live runtime mode or standing authorization changed")
    if (ROOT / "runs/opencode-control/STOP").exists():
        raise RuntimeError("operator STOP marker is present")
q.base.check_live_mode = _iteration1005_check_live_mode
"""
if runner.count(mode_anchor) != 1:
    raise RuntimeError("proven runner live-mode anchor changed")
runner = runner.replace(mode_anchor, mode_patch, 1)

replacements = {
    " if target != (55,70):raise RuntimeError('input target differs from predeclared cell')":
        " if not isinstance(target,(list,tuple)) or len(target)!=2:raise RuntimeError('input target must be a coordinate pair')",
    "        event = q.send_world(handle, hwnd, (55, 70), 'terrain-detour-distinct')\n"
    "        route = event['post_up']['server']['route']['cells']\n"
    "        if not route or route[-1] != [55, 70]:\n"
    "            raise RuntimeError(f'native route does not terminate at requested cell: {route}')":
        "        q.adaptive_target[:] = [-1, -1]\n"
        "        q.adaptive_expectation = None\n"
        "        q.adaptive_enabled = True\n"
        "        event = q.send_world(handle, hwnd, q.adaptive_target, 'iteration1005-nonsouthwest')\n"
        "        q.adaptive_enabled = False\n"
        "        expected = q.adaptive_expectation\n"
        "        actual = event['post_up']['server']['route']['cells']\n"
        "        event['port_calculated_expectation'] = expected\n"
        "        event['native_route_match'] = bool(\n"
        "            expected and actual == [list(cell) for cell in expected['calculated_route']])\n"
        "        (OUT / 'commands.json').write_text(\n"
        "            json.dumps(events, ensure_ascii=False, indent=2), encoding='utf-8')\n"
        "        if not event['native_route_match']:\n"
        "            raise RuntimeError('native route differs from exact-frame calculated expectation: expected=%s actual=%s' % ((expected or {}).get('calculated_route'), actual))\n"
        "        route = actual\n"
        "        if not route or route[-1] != event['target']:\n"
        "            raise RuntimeError('native route does not terminate at requested cell: %s' % route)",
    "        arrival = q.settled(handle, 'detour-distinct-arrival', timeout=30)\n"
    "        q.base.capture_frame(hwnd, OUT / 'screenshots/detour-arrival.png')":
        "        arrival = q.settled(handle, 'nonsouthwest-arrival', timeout=40)\n"
        "        if arrival['server']['movement']['current_cell'] != event['target']:\n"
        "            raise RuntimeError('settled arrival %s differs from requested target %s' % (arrival['server']['movement']['current_cell'], event['target']))\n"
        "        q.base.capture_frame(hwnd, OUT / 'screenshots/detour-arrival.png')",
    "        (OUT / 'arrivals.json').write_text(\n"
    "            json.dumps({'arrival': arrival}, ensure_ascii=False, indent=2), encoding='utf-8')":
        "        (OUT / 'arrivals.json').write_text(\n"
        "            json.dumps({'target': event['target'], 'route': route,\n"
        "                        'expectation': expected, 'arrival': arrival,\n"
        "                        'arrival_cell': arrival['server']['movement']['current_cell'],\n"
        "                        'footprint': event['post_up']['server']['route']['footprint'],\n"
        "                        'camera': event['post_up']['camera_fields_9590'][:2],\n"
        "                        'view': event['post_up']['viewport_95bc'][:2]},\n"
        "                       ensure_ascii=False, indent=2), encoding='utf-8')",
    "        return {'kind': 'native-terrain-detour', 'target': [55, 70],\n"
    "                'route': route, 'native_read_only_observation': True}":
        "        return {'kind': 'native-nonsouthwest-indirect-detour',\n"
        "                'target': event['target'], 'route': route,\n"
        "                'arrival_cell': arrival['server']['movement']['current_cell'],\n"
        "                'native_read_only_observation': True}",
}
for old, new in replacements.items():
    if runner.count(old) != 1:
        raise RuntimeError(f"expected one proven runner edit anchor {old!r}; got {runner.count(old)}")
    runner = runner.replace(old, new, 1)

position_anchor = "phase = 'terrain-detour-baseline'"
adaptive_hook = """q.world_frames = observer.world_frames
q.adaptive_target = [0, 0]
q.adaptive_enabled = False
q.adaptive_history = []
q.adaptive_expectation = None
def _validate_pre_down_choice(previous, row, chosen):
    if not previous:
        raise RuntimeError('no positioning candidate exists at final pre-down gate')
    if (not chosen or chosen.get('target') is None
            or list(chosen['target']) != list(previous['target'])):
        raise RuntimeError('final pre-down selector changed the intended target; aborting before mouse-down')
    if chosen.get('start_cell') != previous.get('start_cell'):
        raise RuntimeError('actor start cell changed before final pre-down gate')
    if (not row.get('world_frame')
            or chosen.get('source_world_frame') != row['world_frame']):
        raise RuntimeError('final pre-down selector did not use this exact world frame')
    return chosen

_raw_record = q.record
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
_native_send_world = q.send_world
def _adaptive_send_world(handle, hwnd, target, label, require_moving=False):
    event = _native_send_world(handle, hwnd, target, label, require_moving)
    expected = q.adaptive_expectation
    actual = event['post_up']['server']['route']['cells']
    event['port_calculated_expectation'] = expected
    event['native_route_match'] = bool(
        expected and actual == [list(cell) for cell in expected['calculated_route']])
    (OUT / 'commands.json').write_text(
        json.dumps(q.events, ensure_ascii=False, indent=2), encoding='utf-8')
    if not event['native_route_match']:
        raise RuntimeError(f"native route differs from exact-frame calculated expectation: expected={expected} actual={actual}")
    return event
q.send_world = _adaptive_send_world
"""
if runner.count(position_anchor) != 1:
    raise RuntimeError("runner baseline-phase hook changed")
runner = runner.replace(position_anchor, adaptive_hook + position_anchor, 1)

source_exec = "exec(compile(source, str(OUT / 'observe.py') + ':route-capture', 'exec'), q.__dict__)"
list_match = "tuple(v//s for v,s in zip(pre['cursor_world'],(12,9)))==target"
list_replacement = "list(v//s for v,s in zip(pre['cursor_world'],(12,9)))==target"
list_rewrite = (
    "if source.count(" + repr(list_match) + ") != 1:\n"
    "    raise RuntimeError('cursor-world assertion source changed')\n"
    "source = source.replace(" + repr(list_match) + ", " + repr(list_replacement) + ")\n"
)
skip_match = " row=record(handle);camera=row['camera_fields_9590'][:2];view=row['viewport_95bc'][:2]"
skip_replacement = (
    " row=record(handle)\n"
    "  if target == [-1, -1]:time.sleep(.06);continue\n"
    "  camera=row['camera_fields_9590'][:2];view=row['viewport_95bc'][:2]"
)
skip_rewrite = (
    "if source.count(" + repr(skip_match) + ") != 1:\n"
    "    raise RuntimeError('positioning retry anchor changed')\n"
    "source = source.replace(" + repr(skip_match) + ", " + repr(skip_replacement) + ")\n"
)
motion_match = "  for i in range(6):motion(round((end.x-current.x)/6),round((end.y-current.y)/6));time.sleep(.02)\n"
motion_rewrite = (
    "if source.count(" + repr(motion_match) + ") != 1:\n"
    "    raise RuntimeError('cursor motion rewrite anchor changed')\n"
    "source = source.replace(" + repr(motion_match) + ", '', 1)\n"
)
if runner.count(source_exec) != 1:
    raise RuntimeError("native sender code-generation anchor changed")
runner = runner.replace(
    source_exec, list_rewrite + skip_rewrite + motion_rewrite + source_exec, 1)

if "if __name__ == '__main__':" not in runner:
    raise RuntimeError("runner main gate changed")

if __name__ == "__main__":
    validate_only = "--validate-only" in sys.argv[1:]
    namespace = {
        "__name__": "iteration1005_validate" if validate_only else "__main__",
        "__file__": str(OUT / "observe.py"),
        "_iteration1005_select": _select_current_input,
    }
    exec(compile(runner, str(runner_path) + ":adaptive-one-shot", "exec"), namespace)
    if validate_only:
        namespace["q"].base.check_live_mode()
        gate = namespace["_validate_pre_down_choice"]
        frame = "a" * 64
        previous = {"target": [65, 82], "start_cell": [73, 81],
                    "source_world_frame": "b" * 64}
        row = {"world_frame": frame}
        choice = {"target": [65, 82], "start_cell": [73, 81],
                  "source_world_frame": frame,
                  "calculated_route": [[70, 83], [66, 83], [65, 82], [65, 82]]}
        if gate(previous, row, choice) is not choice:
            raise AssertionError("unchanged final candidate was not accepted")
        invalid = (
            ({"target": [65, 81], "start_cell": [73, 81]}, row, choice),
            (previous, {"world_frame": "c" * 64}, choice),
            (previous, row, {**choice, "start_cell": [72, 81]}),
            (previous, row, None),
        )
        for expected, final_row, final_choice in invalid:
            try:
                gate(expected, final_row, final_choice)
            except RuntimeError:
                continue
            raise AssertionError("stale final pre-down candidate/frame was accepted")
        print("pre-down candidate/frame controls passed", flush=True)
        print("transform-only validation passed; no game process launched", flush=True)
