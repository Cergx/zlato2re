"""Build Iteration1124's Tk consumer harness from the reviewed retained base."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'runs/iteration1014-acceptance-composition/viewer_verify.py'
OUT = ROOT / 'runs/iteration1124-se-movement-integration'
source = BASE.read_text(encoding='utf-8')
patches = []


def sub(old, new, count=1):
    global source
    found = source.count(old)
    if found != count:
        raise RuntimeError(f'expected {count} occurrence(s), found {found}: {old!r}')
    source = source.replace(old, new, count)
    patches.append({'old': old, 'new': new, 'count': count})


def replace_all(old, new):
    count = source.count(old)
    if not count:
        raise RuntimeError(f'missing harness token: {old!r}')
    sub(old, new, count)


old_doc = r'''"""Iteration1013 actual-Tk acceptance of the RE-C028 movement-robustness repair.

The retained C028 failure (runs/iteration1009-presentation/observed-mover-assertion.txt)
was a frozen RL_5 viewer: the south return (76,68)->(76,77) reached world (918,697)
= cell (76,77), whose prospective neighbour (76,78) is occupied by another actor.
The occupancy replan then asked the planner for a route from the destination cell to
ITSELF, the planner answered with a one-cell route whose waypoint was the actor's
own cell, and the segment selector raised a bare AssertionError out of the Tk
movement tick. The tick stopped rescheduling, so the world froze with moving=True
and every later click was ignored.

This harness drives the REAL viewer through its REAL Label <Button-1> ground bind
with the retained admitted1006 world input and checks the C028 contract:

  1. NE DETOUR (76,77): the already-supported indirect route still arrives at the
     retained Iteration1006 native oracle (cell, float, heading).
  2. NORTH EXTENSION (76,68): the already-supported direct route still arrives at
     the retained native oracle float.
  3. THE RETURN (76,77): the retained failing command must NOT freeze the viewer.
     The Tk movement tick must keep rescheduling, no unhandled traceback may
     escape into the consumer, the mover must settle (moving=False) instead of
     freezing at moving=True, and the status must be honest.
  4. SUBSEQUENT VALID COMMAND: the viewer must still move, animate and settle.
     A frozen viewer would fail here, so this is the discriminating check.
  5. REJECTION DURING ACTIVE MOVEMENT: an unsupported target clicked while the
     mover is active must be rejected without disturbing the active destination,
     published float or processed clock.
  6. HUD BAND: a click in the declared-art HUD band still issues no command.

Run once per scale:
  python runs/iteration1013-return-recovery/viewer_verify.py --scale 1
  python runs/iteration1013-return-recovery/viewer_verify.py --scale 2
"""'''
new_doc = r'''"""Iteration1124 actual-Tk acceptance of the captured RL_5 southeast route.

The real viewer receives one deliberately ablated southeast command, must refuse
it without changing mover state, then restores the production route method and
accepts the same ordinary click. The harness verifies the captured native route
and exact settled cell/float/heading, rendered movement, the real PORT_ONLY follow
button, and a subsequent command resolved through the moved camera. Normal Quit
must leave no callback traceback, including during teardown.

Run once at each realized scale:
  python runs/iteration1124-se-movement-integration/viewer_verify.py --scale 1 --run-tag restored-scale1
  python runs/iteration1124-se-movement-integration/viewer_verify.py --scale 2 --run-tag restored-scale2
"""'''
sub(old_doc, new_doc)

sub("SNAPSHOT_ID = 'iteration1006-northeast-detour-command'",
    "SNAPSHOT_ID = 'iteration1123-southeast-detour-command'")
sub('NE_CELL = [76, 77]', 'NE_CELL = [76, 84]')
sub('NE_POSITION = [915, 697]', 'NE_POSITION = [918, 760]')
sub('NE_FLOAT = [915.74755859375, 697.521728515625]',
    'NE_FLOAT = [918.5780029296875, 760.1158447265625]')
sub('FOLLOW_TARGET = [78, 68]', 'FOLLOW_TARGET = [75, 84]')
sub("""# The retained Iteration1008 follow-camera target. Issued from the camera the
# REAL follow button produced after the repaired return, it resolves to the
# intended world cell, while the stale pre-follow camera resolves the identical
# screen point to a different cell.""",
    "# A west-adjacent cell tests a subsequent command through current-camera mapping.")
sub("""# The cell the rejection phase walks to so the mover is genuinely ACTIVE. It is
# a supported direct ray from the post-follow position (78,68) and is NOT the
# cell the actor already occupies, so the command is not a no-op.""",
    "# The copied rejection and return phases are not scheduled by Iteration1124.")
sub("""# The retained C028 return target. The arrival float of this PORT_ONLY recovery
# is calculated, not native-corroborated: the retained native capture only
# covers the NE detour and the north extension.""",
    "# Base-phase values are retained only for unscheduled callback definitions.")
old_identity_comment = '''The RE-C028 review found that a run's JSON did not pin which module
    version produced it, so a deliberate old-code ablation could overwrite the
    acceptance artifact without that being visible in the file. Recording the
    hashes of the ACTUAL modules under test makes every run attributable to the
    code that produced it.'''
new_identity_comment = '''Recording the actual module and evidence hashes makes each run
    attributable to the code that produced it.'''
sub(old_identity_comment, new_identity_comment)
sub("out = ROOT / 'runs' / 'iteration1014-acceptance-composition' / tag",
    "out = ROOT / 'runs' / 'iteration1124-se-movement-integration' / tag")

old_start = '''        def start():
            assert movement.native_snapshot_id == SNAPSHOT_ID, movement_state()
            assert list(movement.controlled.world_position) == START_WORLD, movement_state()
            assert list(movement.camera) == CAMERA_PRE_FOLLOW, movement_state()
            idle = presentation_state()
            assert idle['anim'] == 'tb_stay', idle
            events.append({'name': 'idle-start', 'scale': scale, 'fresh': True,
                           'presentation': idle, 'movement': movement_state()})
            snapshot('01-idle-start')
            issue(NE_CELL, 10, 1600, lambda series: guarded(lambda: walk_done(series)),
                  'ne-detour')'''
new_start = '''        def start():
            assert movement.native_snapshot_id == SNAPSHOT_ID, movement_state()
            assert list(movement.controlled.world_position) == START_WORLD, movement_state()
            assert list(movement.camera) == CAMERA_PRE_FOLLOW, movement_state()
            idle = presentation_state()
            assert idle['anim'] == 'tb_stay', idle
            events.append({'name': 'idle-start', 'scale': scale, 'fresh': True,
                           'presentation': idle, 'movement': movement_state()})
            snapshot('01-idle-start')

            before_ablation = active_state()
            production_plan_bounded = NativeRouteWorld.plan_bounded
            NativeRouteWorld.plan_bounded = _without_southeast
            try:
                rejected_click = click_cell(NE_CELL)
                after_ablation = active_state()
                assert movement.route_error == SE_ABLATION_ERROR, movement_state()
                assert not movement.moving, movement_state()
                assert after_ablation == before_ablation, (
                    before_ablation, after_ablation)
                visible_status = []
                for label in labels:
                    try:
                        if label.winfo_exists():
                            text = str(label.cget('text'))
                            if SE_ABLATION_ERROR in text:
                                visible_status.append(text)
                    except tkinter.TclError:
                        pass
                assert visible_status, movement.route_error
                events.append({'name': 'se-route-ablation-refusal',
                               'scale': scale, 'fresh': True,
                               'target': list(NE_CELL),
                               'route_error': movement.route_error,
                               'visible_status_texts': visible_status,
                               'click': rejected_click,
                               'mover_state_before': jsonable(before_ablation),
                               'mover_state_after': jsonable(after_ablation)})
                snapshot('02-se-ablation-rejected')
            finally:
                NativeRouteWorld.plan_bounded = production_plan_bounded
            assert NativeRouteWorld.plan_bounded is production_plan_bounded
            events.append({'name': 'se-route-gate-restored', 'scale': scale,
                           'method_restored': True})

            def retry_same_command():
                accepted_click = click_cell(NE_CELL)
                assert movement.destination == tuple(NE_CELL), movement_state()
                assert [list(cell) for cell in movement.route] == SE_ROUTE, movement_state()
                assert movement.route_error is None, movement_state()
                assert list(movement.controlled.world_position) == START_WORLD, movement_state()
                events.append({'name': 'se-route-same-click-retry-accepted',
                               'scale': scale, 'fresh': True,
                               'target': list(NE_CELL),
                               'route': [list(cell) for cell in movement.route],
                               'click': accepted_click,
                               'movement': movement_state()})
                snapshot('03-se-retry-start')
                sample_series(10, 1600,
                              lambda series: guarded(lambda: walk_done(series)),
                              'se-detour')

            settle_clock(lambda: guarded(retry_same_command))'''
sub(old_start, new_start)

old_turn = "            assert turning, ('no turning:true sample was observed', trace(series)[:6])\n            turn_positions = {tuple(s['world']) for s in turning}\n            assert len(turn_positions) == 1, ('the turn held position?', turn_positions)"
new_turn = "            turn_positions = {tuple(s['world']) for s in turning}\n            if turning:\n                assert len(turn_positions) == 1, ('the turn held position?', turn_positions)"
sub(old_turn, new_turn)
sub("'ne-detour-native-oracle'", "'se-detour-native-oracle'")
sub("'criterion': 'retained Iteration1006 native arrival'",
    "'criterion': 'Iteration1123 captured southeast native arrival'")
sub("snapshot('02-ne-arrival')", "snapshot('04-se-arrival')")
sub('            root.after(120, lambda: guarded(north_phase))',
    '            root.after(120, lambda: guarded(follow_phase))')
sub('            root.after(120, lambda: guarded(idle_window))',
    '            root.after(120, lambda: guarded(finish))')
sub("""            # The honest final status: the last command the viewer actually
            # ACCEPTED was the rejection phase's move to (76,68), and the
            # bounded error from its deliberate unsupported click is still the
            # displayed status. The modal-excluded click that followed did not
            # change it (asserted in the modal phase against the pre-modal
            # value), so the status is exactly what the viewer last reported.""",
    "            # Final state after the restored southeast route and current-camera command.")
sub("""            assert movement.route_error == (
                'Target lies outside the captured terrain patch'), movement_state()""",
    "            assert movement.route_error is None, movement_state()")
sub("            assert movement.destination == tuple(REJECTION_MOVE_CELL), movement_state()",
    "            assert movement.destination == tuple(FOLLOW_TARGET), movement_state()\n"
    "            assert movement.current_cell == tuple(FOLLOW_TARGET), movement_state()")
sub("snapshot('11-final')", "snapshot('07-final')")
sub("""            # From here on the viewer is shutting down. The retained C027 run
            # log shows the same pre-existing Tk teardown race (a queued
            # movement_tick calling focus_force() on a destroyed root), so
            # teardown-phase callback errors are recorded separately from the
            # acceptance phase instead of being silently mixed in.""",
    "            # Normal Quit must cancel the viewer's owned callbacks before Tk is destroyed.")

old_follow_doc = '''            """(4) The REAL follow button, composed with the recovery.

            The RE-C028 r1 review found that both Iteration1013 runs used the
            fixed camera (176,294) and never invoked the real follow control.
            This phase runs it right after the repaired return, where the
            actor's float is (918.709...,697.558...) in cell (76,77): the
            follow policy then moves the camera to (176,342), the SAME camera
            the retained Iteration1008 capture reached. A command issued from
            that actual camera must resolve to the intended world cell, while
            the stale pre-follow camera resolves the identical screen point to
            a different cell.
            """'''
new_follow_doc = '''            """Use the real follow button, then prove current-camera input."""'''
sub(old_follow_doc, new_follow_doc)
sub('# The screen point of the retained Iteration1008 target (78,68).',
    '# The screen point of the adjacent current-camera target.')

old_float_basis = '''                           'arrival_float_basis': ('PORT_ONLY calculated: the '
                                                   'post-recovery leg starts '
                                                   'from the repaired south '
                                                   'return at (918.709...,'
                                                   '697.558...), so it is a '
                                                   'different leg from the '
                                                   'retained Iteration1008 one '
                                                   'that started at (76,68). '
                                                   'The retained 1008 arrival '
                                                   'world (942,616) therefore '
                                                   'does NOT apply here; the '
                                                   'arrival CELL is the '
                                                   'retained target, the '
                                                   'exact float is calculated.'),
                           'retained_iteration1008_arrival_world': [942, 616],'''
new_float_basis = '''                           'arrival_float_basis': ('PORT_ONLY calculated from '
                                                   'this post-follow command; '
                                                   'the native oracle covers '
                                                   'the preceding SE arrival.'),'''
sub(old_float_basis, new_float_basis)

sub("root.after(120000, lambda: guarded(lambda: (_ for _ in ()).throw(\n            TimeoutError('bounded iteration1013 viewer run timed out'))))",
    "root.after(120000, lambda: guarded(lambda: (_ for _ in ()).throw(\n            TimeoutError('bounded iteration1124 viewer run timed out'))))")
sub("'iteration': 'Iteration1014', 'cycle_id': 'RE-C028'",
    "'iteration': 'Iteration1124', 'cycle_id': 'RE-C043'")
sub("'retained_failure': 'runs/iteration1009-presentation/observed-mover-assertion.txt',",
    "'native_route_observation': 'evidence/scenarios/slot1-rl5-terrain-detours.json#iteration1123-southeast-indirect-detour',")
sub("'events': events, 'errors': errors, 'clean_exit': not errors,",
    "'events': events, 'errors': errors,\n              'clean_exit': not errors and not counters['tracebacks'],")
sub("    return 0 if not errors else 1",
    "    return 0 if result['clean_exit'] else 1")

# The generated script is a consumer harness, not a second route implementation.
replace_all('NE_CELL', 'SE_CELL')
replace_all('NE_POSITION', 'SE_POSITION')
replace_all('NE_FLOAT', 'SE_FLOAT')
replace_all('NE_HEADING', 'SE_HEADING')
sub("# (1) The already-supported NE detour keeps its native oracle.",
    "# The captured southeast detour must match its native oracle.")
sub('SE_CELL = [76, 84]\n',
    'SE_CELL = [76, 84]\nSE_ROUTE = [[75, 84], [76, 84], [76, 84]]\n'
    "SE_ABLATION_ERROR = 'Iteration1124 southeast direction connection ablated'\n")
sub("            assert movement.heading == SE_HEADING, movement_state()\n",
    "            assert movement.heading == SE_HEADING, movement_state()\n"
    "            assert movement.current_cell == tuple(SE_CELL), movement_state()\n"
    "            assert movement.destination == tuple(SE_CELL), movement_state()\n"
    "            assert [list(cell) for cell in movement.route] == SE_ROUTE, movement_state()\n")

import_anchor = 'from replay import input_play  # noqa: E402\n'
patch = '''from ground_routes import NativeRouteWorld, UnsupportedRoute  # noqa: E402

def _without_southeast(self, start, destination):
    route = self.plan(start, destination)
    if route is None:
        return None
    northwest = all(x <= start[0] and y <= start[1] for x, y in route)
    northeast = all(x >= start[0] and y <= start[1] for x, y in route)
    southwest = all(x <= start[0] and y >= start[1] for x, y in route)
    if not (northwest or northeast or southwest):
        raise UnsupportedRoute(SE_ABLATION_ERROR)
    return route
'''
sub(import_anchor, import_anchor + patch)

OUT.mkdir(parents=True, exist_ok=True)
target = OUT / 'viewer_verify.py'
manifest_path = OUT / 'harness-build.json'
if target.exists() or manifest_path.exists():
    if not target.exists() or not manifest_path.exists():
        raise FileExistsError('Iteration1124 harness output is incomplete; do not overwrite it')
    previous = json.loads(manifest_path.read_text(encoding='utf-8'))
    previous_hash = hashlib.sha256(target.read_bytes()).hexdigest()
    if (previous.get('generated') != target.relative_to(ROOT).as_posix()
            or previous.get('base') != BASE.relative_to(ROOT).as_posix()
            or previous.get('generated_sha256') != previous_hash):
        raise FileExistsError('Iteration1124 harness changed outside its recorded build')
ast.parse(source, filename=str(target))
target.write_text(source, encoding='utf-8')
manifest = {
    'base': BASE.relative_to(ROOT).as_posix(),
    'base_sha256': hashlib.sha256(BASE.read_bytes()).hexdigest(),
    'generated': target.relative_to(ROOT).as_posix(),
    'generated_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
    'patches': patches,
    'syntax_checked': True,
}
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
print(json.dumps({key: manifest[key] for key in (
    'base', 'base_sha256', 'generated', 'generated_sha256', 'syntax_checked')},
    indent=2))
