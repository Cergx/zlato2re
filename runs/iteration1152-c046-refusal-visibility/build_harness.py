from pathlib import Path
import ast
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import immutable_input_roots, resolve_host_path

PROJECT_ROOT = resolve_host_path('project_root').resolve()
RUN_DIR = PROJECT_ROOT / 'runs' / 'iteration1152-c046-refusal-visibility'
BASE = PROJECT_ROOT / 'runs' / 'iteration1150-c046-active-refusal-retry' / 'viewer_verify.py'
assert ROOT.resolve() == PROJECT_ROOT, (ROOT, PROJECT_ROOT)
assert RUN_DIR.resolve().is_relative_to(PROJECT_ROOT)
for name, protected in immutable_input_roots().items():
    protected = protected.resolve()
    assert RUN_DIR.resolve() != protected and protected not in RUN_DIR.resolve().parents, name
assert BASE.is_file(), BASE


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise AssertionError('%s anchor count %d, expected 1' % (label, count))
    return source.replace(old, new, 1)


source = BASE.read_text(encoding='utf-8')
base_sha256 = sha256(BASE)
patches = []

source = replace_once(
    source,
    '"""Iteration1150 actual-Tk active refusal continuity and valid retry for RL_5.',
    '"""Iteration1152 actual-Tk refusal visibility capture for RL_5.',
    'iteration purpose')
patches.append('iteration purpose')

source = replace_once(
    source,
    "harness_root = ROOT / 'runs' / 'iteration1150-c046-active-refusal-retry'",
    "harness_root = ROOT / 'runs' / 'iteration1152-c046-refusal-visibility'",
    'isolated harness identity root')
patches.append('isolated harness identity root')

source = replace_once(
    source,
    "run_root = ROOT / 'runs' / 'iteration1150-c046-active-refusal-retry'",
    "run_root = ROOT / 'runs' / 'iteration1152-c046-refusal-visibility'",
    'isolated viewer output root')
patches.append('isolated viewer output root')

old_status_finder = """        def current_status_widget():
            for label in labels:
                try:
                    if label.winfo_exists() and SE_ABLATION_ERROR in str(label.cget('text')):
                        return label
                except tkinter.TclError:
                    pass
            return None
"""
new_status_finder = """        def current_status_widget():
            for label in labels:
                try:
                    if label.winfo_exists():
                        text = str(label.cget('text'))
                        if (SE_ABLATION_ERROR in text
                                or 'Unsupported target: no command sent.' in text):
                            return label
                except tkinter.TclError:
                    pass
            return None
"""
source = replace_once(source, old_status_finder, new_status_finder,
                      'active refusal status discovery')
patches.append('active refusal status discovery')

old_capture = """                    snapshot('02-c046-refusal-command')
                    wait_until(
"""
new_capture = """                    refusal_scene_capture = snapshot('02-c046-refusal-command')
                    status_marker = 'Unsupported target: no command sent.'
                    refusal_status_widget = current_status_widget()
                    assert refusal_status_widget is not None, [
                        str(label.cget('text')) for label in labels
                        if label.winfo_exists()]
                    assert status_marker in str(refusal_status_widget.cget('text'))
                    assert refusal_status_widget.winfo_ismapped()
                    surface_state_before = active_state()
                    assert surface_state_before == refusal_after_state, (
                        'mover changed before the refusal surface capture',
                        jsonable(refusal_after_state), jsonable(surface_state_before))
                    surface_ticks_before = counters['tick_calls']
                    surface_screen = desktop_bounds()
                    original_root_bounds = widget_bounds(root)
                    original_scene_bounds = widget_bounds(image_label)
                    root.geometry('+12-120')
                    root.update_idletasks()
                    status_capture = snapshot('02b-c046-refusal-status-controls')
                    status_text = status_capture['status_text']
                    status_bounds = status_capture['status_bounds']
                    root_bounds_during_capture = status_capture['root_bounds']
                    assert status_capture['status_mapped'], status_capture
                    assert status_text is not None and status_marker in status_text, status_capture
                    assert status_bounds is not None, status_capture
                    assert (status_bounds[0] >= surface_screen[0]
                            and status_bounds[1] >= surface_screen[1]
                            and status_bounds[2] <= surface_screen[2]
                            and status_bounds[3] <= surface_screen[3] - 80), (
                        surface_screen, status_bounds)
                    quit_widget = live_button('Quit viewer')
                    quit_bounds = widget_bounds(quit_widget)
                    quit_visible = (quit_widget.winfo_ismapped()
                                    and quit_widget.winfo_width() > 1
                                    and quit_widget.winfo_height() > 1
                                    and quit_bounds[0] >= surface_screen[0]
                                    and quit_bounds[1] >= surface_screen[1]
                                    and quit_bounds[2] <= surface_screen[2]
                                    and quit_bounds[3] <= surface_screen[3] - 80)
                    assert quit_visible, (surface_screen, quit_bounds)
                    capture_state = active_state()
                    assert capture_state == surface_state_before, (
                        'window reposition/capture changed the active mover',
                        jsonable(surface_state_before), jsonable(capture_state))
                    assert counters['tick_calls'] == surface_ticks_before, counters['tick_calls']
                    assert (root_bounds_during_capture[0] >= surface_screen[0]
                            and root_bounds_during_capture[2] <= surface_screen[2]
                            and root_bounds_during_capture[3] <= surface_screen[3] - 80), (
                        surface_screen, root_bounds_during_capture)
                    top_control_visible = (
                        refusal_scene_capture['top_control_mapped']
                        and refusal_scene_capture['top_control_size'][0] > 1
                        and refusal_scene_capture['top_control_size'][1] > 1
                        and refusal_scene_capture['top_control_bounds'][0] >= surface_screen[0]
                        and refusal_scene_capture['top_control_bounds'][1] >= surface_screen[1]
                        and refusal_scene_capture['top_control_bounds'][2] <= surface_screen[2]
                        and refusal_scene_capture['top_control_bounds'][3] <= surface_screen[3])
                    assert top_control_visible, refusal_scene_capture
                    status_capture.update({
                        'capture_purpose': 'active-unsupported-target-visible-refusal',
                        'scene_capture': refusal_scene_capture['screenshot'],
                        'scene_size_before_reposition': refusal_scene_capture['scene_size'],
                        'top_control_visible_in_scene_capture': top_control_visible,
                        'quit_button_bounds': quit_bounds,
                        'quit_button_visible': quit_visible,
                        'mover_state_unchanged_during_capture': True,
                        'active_route_destination': list(movement.destination),
                        'active_route_still_moving': movement.moving,
                        'root_bounds_before_reposition': original_root_bounds,
                        'root_bounds_during_capture': root_bounds_during_capture,
                        'desktop_bounds': surface_screen,
                    })
                    assert movement.moving and movement.destination == tuple(old_target), movement_state()
                    root.geometry('+12+12')
                    root.update_idletasks()
                    restored_root_bounds = widget_bounds(root)
                    restored_scene_bounds = widget_bounds(image_label)
                    assert restored_root_bounds == original_root_bounds, (
                        original_root_bounds, restored_root_bounds)
                    assert restored_scene_bounds == original_scene_bounds, (
                        original_scene_bounds, restored_scene_bounds)
                    assert active_state() == surface_state_before, movement_state()
                    assert counters['tick_calls'] == surface_ticks_before, counters['tick_calls']
                    status_capture['root_bounds_after_restore'] = restored_root_bounds
                    status_capture['window_restored_before_continuation'] = True
                    wait_until(
"""
source = replace_once(source, old_capture, new_capture,
                      'active refusal visible-status capture')
patches.append('active refusal visible-status capture')

source = replace_once(
    source,
    "result = {'iteration': 'Iteration1150', 'cycle_id': 'RE-C046',\n"
    "              'run_kind': 'active-refusal-continuity-and-valid-retry',",
    "result = {'iteration': 'Iteration1152', 'cycle_id': 'RE-C046',\n"
    "              'run_kind': 'active-refusal-visible-status-and-controls',",
    'iteration and run-kind attribution')
patches.append('iteration and run-kind attribution')

source = replace_once(
    source,
    "TimeoutError('bounded iteration1150 viewer run timed out')",
    "TimeoutError('bounded iteration1152 viewer run timed out')",
    'bounded run timeout attribution')
patches.append('bounded run timeout attribution')

ast.parse(source)
RUN_DIR.mkdir(parents=True, exist_ok=True)
output = RUN_DIR / 'viewer_verify.py'
manifest_path = RUN_DIR / 'build-manifest.json'
if output.exists() or manifest_path.exists():
    raise FileExistsError('refusing to overwrite Iteration1152 harness outputs')
output.write_text(source, encoding='utf-8', newline='\n')
manifest = {
    'iteration': 1152,
    'cycle_id': 'RE-C046 r2/G2',
    'purpose': 'Expose the actual active-target refusal status and Quit control on a full desktop capture, then restore the original window position before continuity/retry.',
    'base_harness': str(BASE.relative_to(PROJECT_ROOT)).replace('\\', '/'),
    'base_harness_sha256': base_sha256,
    'built_harness': str(output.relative_to(PROJECT_ROOT)).replace('\\', '/'),
    'built_harness_sha256': sha256(output),
    'input_snapshot_id': 'movement759-original-raw-command',
    'status_selector': 'viewport label containing Unsupported target: no command sent.',
    'capture_contract': 'Initial refusal scene snapshot plus full-desktop refusal/status/controls snapshot; mover fields and movement tick count must remain unchanged during reposition and capture, then the normal window position is restored before old-route continuation.',
    'production_code_changed': False,
    'patches': patches,
    'compiled_with_ast_parse': True,
}
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
print(json.dumps(manifest, indent=2))
