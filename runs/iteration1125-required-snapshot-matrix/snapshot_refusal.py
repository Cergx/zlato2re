"""Exercise ordinary RL_5 viewer startup with a missing selected snapshot."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

from automation.host_paths import immutable_input_roots, resolve_host_path  # noqa: E402
import tkinter  # noqa: E402
from replay import input_play  # noqa: E402
from ground_routes import NativeRouteWorld  # noqa: E402
import ground_movement  # noqa: E402

SNAPSHOT_ID = 'iteration1123-southeast-detour-command'


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def source_identity(input_root):
    modules = ('replay/ground_movement.py', 'replay/ground_routes.py',
               'replay/input_play.py', 'replay/entity_presentation.py',
               'replay/scene_render.py', 'replay/host_data.py',
               'replay/pak_reader.py', 'replay/ui_panel.py')
    identity = {name: sha256_file(ROOT / name) for name in modules}
    identity['configured-scenario/slot1-rl5-movement.json'] = sha256_file(
        ROOT / 'evidence/scenarios/slot1-rl5-movement.json')
    for name in ('slot1-rl5-terrain-routing.json',
                 'slot1-rl5-terrain-detours.json'):
        identity['scenario-copy/' + name] = sha256_file(input_root / name)
    resources = resolve_host_path('pak_data_dir', must_exist=True).resolve()
    for name in ('levels.pak', 'scripts.pak', 'persons.pak',
                 'sdb.pak', 'engineres.pak'):
        identity['configured-pak/' + name] = sha256_file(resources / name)
    return identity


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scale', type=int, required=True)
    parser.add_argument('--input-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.scale not in (1, 2):
        raise ValueError('acceptance scale must be 1 or 2')

    project = resolve_host_path('project_root', must_exist=True).resolve()
    input_root = args.input_root.resolve()
    output = args.output.resolve()
    if not input_root.is_relative_to(project) or not output.is_relative_to(project):
        raise RuntimeError('refusal probe paths must remain inside project_root')
    for name, protected in immutable_input_roots().items():
        protected = protected.resolve()
        if (input_root == protected or protected in input_root.parents
                or output == protected or protected in output.parents):
            raise RuntimeError('refusal probe overlaps immutable input root: ' + name)
    if not input_root.is_dir() or output.exists():
        raise RuntimeError('input copy missing or refusal output already exists')
    output.mkdir(parents=True, exist_ok=False)

    detours_path = input_root / 'slot1-rl5-terrain-detours.json'
    detours = json.loads(detours_path.read_text(encoding='utf-8'))
    if any(row['id'] == SNAPSHOT_ID for row in detours['occupancy_snapshots']):
        raise AssertionError('refusal input still contains the selected snapshot')
    NativeRouteWorld._scenario_path = staticmethod(lambda name: input_root / name)
    actual_loader_input = NativeRouteWorld._scenario_path(
        'slot1-rl5-terrain-detours.json').resolve()
    if actual_loader_input != detours_path.resolve():
        raise AssertionError('production loader is not pointed at the disposable input copy')

    counters = {'tk_roots': 0, 'movement_constructor_entered': False,
                'movement_constructor_completed': False,
                'route_world_published_on_failure': None}
    original_tk = tkinter.Tk
    original_movement_init = ground_movement.GroundMovement.__init__

    def tracked_tk(*positional, **keywords):
        counters['tk_roots'] += 1
        return original_tk(*positional, **keywords)

    def observed_movement_init(self, *positional, **keywords):
        counters['movement_constructor_entered'] = True
        try:
            original_movement_init(self, *positional, **keywords)
        except Exception:
            counters['route_world_published_on_failure'] = hasattr(self, 'route_world')
            raise
        else:
            counters['movement_constructor_completed'] = True

    tkinter.Tk = tracked_tk
    ground_movement.GroundMovement.__init__ = observed_movement_init
    harnesses = ('runs/iteration1125-required-snapshot-matrix/build_harness.py',
                 'runs/iteration1125-required-snapshot-matrix/run_matrix.py',
                 'runs/iteration1125-required-snapshot-matrix/snapshot_refusal.py',
                 'runs/iteration1125-required-snapshot-matrix/viewer_verify.py')
    harness_before = {name: sha256_file(ROOT / name) for name in harnesses}
    sources_before = source_identity(input_root)
    expected_error = None
    expected_traceback = None
    try:
        input_play.main(['--play', 'rl_5', '--scale', str(args.scale),
                         '--native-snapshot', SNAPSHOT_ID,
                         '--output', str(output / 'viewer-output')])
    except ValueError as exc:
        expected_error = str(exc)
        expected_traceback = traceback.format_exc()
    finally:
        tkinter.Tk = original_tk
        ground_movement.GroundMovement.__init__ = original_movement_init

    sources_after = source_identity(input_root)
    harness_after = {name: sha256_file(ROOT / name) for name in harnesses}
    result = {
        'iteration': 'Iteration1125', 'cycle_id': 'RE-C043', 'scale': args.scale,
        'snapshot_id': SNAPSHOT_ID,
        'invocation': ['--play', 'rl_5', '--scale', str(args.scale),
                       '--native-snapshot', SNAPSHOT_ID],
        'loader_input': str(actual_loader_input),
        'expected_failure': 'native viewer occupancy snapshot is not unique',
        'actual_failure': expected_error,
        'failure_traceback': expected_traceback,
        'missing_snapshot_confirmed_before_call': True,
        'native_game_launched': False,
        'tk_root_count': counters['tk_roots'],
        'movement_constructor': counters,
        'source_identity_before': sources_before,
        'source_identity_after': sources_after,
        'source_identity_unchanged': sources_before == sources_after,
        'harness_sha256_before': harness_before,
        'harness_sha256_after': harness_after,
        'harnesses_unchanged': harness_before == harness_after,
        'missing_copy_sha256': sha256_file(detours_path),
        'viewer_output_created': (output / 'viewer-output').exists(),
        'refusal_verified': (
            expected_error == 'native viewer occupancy snapshot is not unique'
            and counters['tk_roots'] == 0
            and counters['movement_constructor_entered']
            and not counters['movement_constructor_completed']
            and counters['route_world_published_on_failure'] is False
            and sources_before == sources_after
            and harness_before == harness_after),
    }
    if not result['refusal_verified']:
        raise AssertionError('ordinary viewer did not fail closed as required: %r' % result)
    (output / 'refusal-result.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'refusal_verified': True, 'scale': args.scale,
                      'failure': expected_error, 'tk_root_count': counters['tk_roots']},
                     indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
