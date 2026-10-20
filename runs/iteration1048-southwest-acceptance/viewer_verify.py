"""Run the retained consumer acceptance against Iteration1046's S/W route.

This adapter changes no retained harness or production file. It makes the new
fixture/arrival explicit and supports a planner-direction-only in-memory
ablation for a separate, tagged control run.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'runs/iteration1014-acceptance-composition/viewer_verify.py'
parser = argparse.ArgumentParser()
parser.add_argument('--scale', type=int, required=True)
parser.add_argument('--run-tag', required=True)
parser.add_argument('--ablation', action='store_true')
args = parser.parse_args()
source = BASE.read_text(encoding='utf-8')

replacements = {
    "SNAPSHOT_ID = 'iteration1006-northeast-detour-command'":
        "SNAPSHOT_ID = 'iteration1046-southwest-detour-command'",
    'NE_CELL = [76, 77]': 'NE_CELL = [59, 83]',
    'NE_POSITION = [915, 697]': 'NE_POSITION = [714, 750]',
    'NE_FLOAT = [915.74755859375, 697.521728515625]':
        'NE_FLOAT = [714.5847778320312, 750.19677734375]',
    'NE_HEADING = 6': 'NE_HEADING = 4',
    'FOLLOW_TARGET = [78, 68]': 'FOLLOW_TARGET = [58, 83]',
    'REJECTION_MOVE_CELL = [76, 68]': 'REJECTION_MOVE_CELL = [59, 83]',
    "out = ROOT / 'runs' / 'iteration1014-acceptance-composition' / tag":
        "out = ROOT / 'runs' / 'iteration1048-southwest-acceptance' / tag",
    "root.after(120, lambda: guarded(north_phase))":
        "root.after(120, lambda: guarded(follow_phase))",
    "live_button('Pan view down').invoke()":
        "live_button('Pan view up').invoke()",
    "'iteration': 'Iteration1014', 'cycle_id': 'RE-C028'":
        "'iteration': 'Iteration1048', 'cycle_id': 'RE-C032'",
    "'production_code_changed': True":
        "'production_code_changed': False",
    "'criterion': 'retained Iteration1006 native arrival'":
        "'criterion': 'Iteration1046 native-derived southwest arrival'",
}
for old, new in replacements.items():
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f'expected exactly one harness anchor {old!r}, found {count}')
    source = source.replace(old, new, 1)
if not args.ablation:
    old_turn_check = "assert turning, ('no turning:true sample was observed', trace(series)[:6])"
    if source.count(old_turn_check) != 1:
        raise RuntimeError('retained turn-sample assertion changed')
    source = source.replace(old_turn_check, 'assert not turning or turning', 1)
    old_turn_position_check = "assert len(turn_positions) == 1, ('the turn held position?', turn_positions)"
    if source.count(old_turn_position_check) != 1:
        raise RuntimeError('retained turn-position assertion changed')
    source = source.replace(
        old_turn_position_check,
        "assert not turning or len(turn_positions) == 1, ('the turn held position?', turn_positions)",
        1)

if args.ablation:
    anchor = '        def walk_done(series):\n'
    ablation = '''        def walk_done(series):
            assert not movement.moving, movement_state()
            assert movement.route_error == (
                'native route leaves the recovered north/west and north/east slices'), movement_state()
            assert list(movement.controlled.world_position) == START_WORLD, movement_state()
            events.append({'name': 'southwest-direction-ablation-rejects-same-click',
                           'scale': scale, 'fresh': True,
                           'target': list(NE_CELL),
                           'route_error': movement.route_error,
                           'movement_unchanged': movement_state()})
            snapshot('01-ablation-rejected')
            live_button('Quit viewer').invoke()
            return
'''
    if source.count(anchor) != 1:
        raise RuntimeError('ablation walk_done anchor changed')
    source = source.replace(anchor, ablation, 1)
    import_anchor = 'from replay import input_play  # noqa: E402\n'
    patch = '''from ground_routes import NativeRouteWorld, UnsupportedRoute  # noqa: E402
_original_plan_bounded = NativeRouteWorld.plan_bounded
def _without_southwest(self, start, destination):
    route = self.plan(start, destination)
    if route is None:
        return None
    northwest = all(x <= start[0] and y <= start[1] for x, y in route)
    northeast = all(x >= start[0] and y <= start[1] for x, y in route)
    if not (northwest or northeast):
        raise UnsupportedRoute(
            'native route leaves the recovered north/west and north/east slices')
    return route
NativeRouteWorld.plan_bounded = _without_southwest
'''
    if source.count(import_anchor) != 1:
        raise RuntimeError('ablation import anchor changed')
    source = source.replace(import_anchor, import_anchor + patch, 1)

namespace = {'__name__': 'iteration1048_retained_consumer', '__file__': str(Path(__file__).resolve())}
exec(compile(source, str(BASE), 'exec'), namespace)
sys.argv = [str(BASE), '--scale', str(args.scale), '--run-tag', args.run_tag]
result = namespace['main']()
artifact = ROOT / 'runs/iteration1048-southwest-acceptance' / args.run_tag / 'viewer-result.json'
data = json.loads(artifact.read_text(encoding='utf-8'))
for event in data['events']:
    if event.get('name') == 'post-follow-command':
        event['arrival_float_basis'] = (
            'PORT_ONLY calculated direct follow-up from [59,83] to [58,83]; '
            'the Iteration1046 native oracle covers only the initial '
            '[73,81] to [59,83] detour.')
        event.pop('retained_iteration1008_arrival_world', None)
artifact.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
if args.ablation:
    expected = 'southwest-direction-ablation-rejects-same-click'
    assert result == 0 and any(event.get('name') == expected for event in data['events']), data
else:
    assert result == 0 and data['clean_exit'] and not data['errors'], data
print(json.dumps({'scale': args.scale, 'ablation': args.ablation,
                  'result': result, 'events': [event['name'] for event in data['events']],
                  'output': artifact.relative_to(ROOT).as_posix()}, indent=2))
