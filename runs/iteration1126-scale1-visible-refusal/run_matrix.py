"""Run the bounded required-input refusal, exact restoration, and Tk retry matrix."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from automation.host_paths import immutable_input_roots, resolve_host_path

RUN = ROOT / 'runs' / 'iteration1126-scale1-visible-refusal'
ATTEMPT = RUN / 'attempt06'
SNAPSHOT_ID = 'iteration1123-southeast-detour-command'
SCENARIOS = ('slot1-rl5-terrain-routing.json',
             'slot1-rl5-terrain-detours.json')


def sha256_bytes(value):
    return hashlib.sha256(value).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def assert_local(path, project):
    resolved = Path(path).resolve()
    if not resolved.is_relative_to(project):
        raise RuntimeError('run destination escaped project_root: ' + str(resolved))
    for name, protected in immutable_input_roots().items():
        protected = protected.resolve()
        if resolved == protected or protected in resolved.parents:
            raise RuntimeError('run destination overlaps immutable root: ' + name)
    return resolved


def save_json(path, value):
    assert_local(path, project_root)
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def execute(label, command, log_dir):
    stdout_path = log_dir / (label + '.stdout.txt')
    stderr_path = log_dir / (label + '.stderr.txt')
    completed = subprocess.run(command, cwd=ROOT, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=900, check=False)
    assert_local(stdout_path, project_root)
    stdout_path.write_text(completed.stdout, encoding='utf-8')
    stderr_path.write_text(completed.stderr, encoding='utf-8')
    return {'returncode': completed.returncode,
            'stdout': str(stdout_path.relative_to(ROOT)),
            'stderr': str(stderr_path.relative_to(ROOT))}


def verify_viewer_result(path, scale, input_root, original_detours_sha256):
    result = json.loads(path.read_text(encoding='utf-8'))
    if (result.get('iteration') != 'Iteration1126'
            or result.get('cycle_id') != 'RE-C043'
            or result.get('scale') != scale
            or result.get('snapshot_id') != SNAPSHOT_ID
            or not result.get('clean_exit')
            or not result.get('source_identity_unchanged')
            or not result.get('harness_unchanged')
            or result.get('errors')
            or result.get('captured_callback_tracebacks')
            or Path(result.get('input_root', '')).resolve() != input_root.resolve()
            or result.get('restored_snapshot_sha256') != original_detours_sha256):
        raise AssertionError('viewer result failed independent identity/exit checks: %r' % result)
    events = {event.get('name'): event for event in result.get('events', [])
              if isinstance(event, dict) and event.get('name')}
    required = {'se-refusal-visible-surface-pair',
                'se-route-ablation-refusal', 'se-route-gate-restored',
                'se-route-same-click-retry-accepted', 'se-detour-native-oracle',
                'follow-camera-enabled', 'post-follow-command', 'final'}
    if required - events.keys():
        raise AssertionError('Tk acceptance omitted required transitions: %r' % sorted(required - events.keys()))
    arrival = events['se-detour-native-oracle']['movement']
    expected_route = [[75, 84], [76, 84], [76, 84]]
    if (arrival.get('current_cell') != [76, 84]
            or arrival.get('world') != [918, 760]
            or arrival.get('float') != [918.5780029296875, 760.1158447265625]
            or arrival.get('heading') != 6
            or arrival.get('route') != expected_route
            or arrival.get('moving') or arrival.get('turning')
            or arrival.get('error') is not None
            or arrival.get('snapshot_id') != SNAPSHOT_ID):
        raise AssertionError('native southeast arrival differed from acceptance oracle: %r' % arrival)
    post = events['post-follow-command']
    if (post.get('arrival_cell') != [75, 84]
            or post.get('destination') != [75, 84]
            or post.get('arrival_world') == arrival.get('world')
            or post.get('presentation', {}).get('anim') != 'tb_stay'):
        raise AssertionError('same viewer did not recover and complete post-follow command: %r' % post)
    surface = events['se-refusal-visible-surface-pair']
    desktop = surface.get('desktop_bounds')
    expected_scene_size = [1024 // scale, 768 // scale]
    def inside(rect, outer):
        return (isinstance(rect, list) and len(rect) == 4
                and rect[0] >= outer[0] and rect[1] >= outer[1]
                and rect[2] <= outer[2] and rect[3] <= outer[3])
    if (not isinstance(desktop, list) or len(desktop) != 4
            or desktop[:2] != [0, 0]
            or surface.get('scene_size') != expected_scene_size
            or surface.get('capture_scope') != 'primary-display-full-desktop'
            or surface.get('status_fully_visible') is not True
            or surface.get('top_control_fully_visible_initial') is not True
            or surface.get('mover_state_unchanged') is not True
            or surface.get('scene_size_unchanged') is not True
            or not inside(surface.get('scene_bounds_initial'), desktop)
            or not inside(surface.get('top_control_bounds_initial'), desktop)
            or not inside(surface.get('status_bounds'), desktop)
            or surface['status_bounds'][3] > desktop[3] - 80
            or surface.get('status_text') is None
            or 'southeast direction connection ablated' not in surface['status_text']
            or surface.get('scene_capture_dimensions') != [desktop[2], desktop[3]]
            or surface.get('status_capture_dimensions') != [desktop[2], desktop[3]]):
        raise AssertionError('visible refusal surface/desktop bounds were not verified: %r' % surface)
    if (surface.get('quit_fully_visible')
            and not inside(surface.get('quit_button_bounds'), desktop)):
        raise AssertionError('reported visible Quit control is outside the desktop: %r' % surface)
    if scale == 1 and surface.get('window_repositioned'):
        if (surface['control_root_bounds'][0] < 0
                or surface['control_root_bounds'][2] > desktop[2]
                or surface['control_root_bounds'][3] > desktop[3] - 80):
            raise AssertionError('repositioned scale1 controls overlap the desktop edge/taskbar')
    snapshot_events = {event.get('screenshot'): event
                       for event in result.get('events', [])
                       if isinstance(event, dict) and event.get('screenshot')}
    checked_images = []
    for key in ('scene_capture', 'status_capture'):
        relative = surface[key]
        event = snapshot_events.get(relative)
        image_path = ROOT / relative
        if event is None or not image_path.is_file():
            raise AssertionError('visible-surface screenshot is missing: %s' % relative)
        if not image_path.resolve().is_relative_to(ROOT.resolve()):
            raise AssertionError('visible-surface screenshot escaped project_root')
        with Image.open(image_path) as image:
            if list(image.size) != [desktop[2], desktop[3]]:
                raise AssertionError(('screenshot is not the full desktop', relative, image.size, desktop))
        digest = sha256_file(image_path)
        if digest != event.get('sha256'):
            raise AssertionError(('screenshot digest mismatch', relative, digest, event.get('sha256')))
        checked_images.append({'path': relative, 'sha256': digest,
                               'dimensions': [desktop[2], desktop[3]]})
    return {'scale': scale, 'viewer_result': str(path.relative_to(ROOT)),
            'required_events': sorted(required), 'arrival': arrival, 'post_follow': post,
            'visible_refusal_surface': surface,
            'checked_desktop_images': checked_images,
            'source_identity_count': len(result['source_identity_before']),
            'source_identity': result['source_identity_before'],
            'harness_sha256_before': result['harness_sha256_before']}


def main():
    global project_root
    project_root = resolve_host_path('project_root', must_exist=True).resolve()
    run_root = assert_local(RUN, project_root)
    attempt_root = assert_local(ATTEMPT, project_root)
    if attempt_root.exists():
        raise FileExistsError('refusing to overwrite bounded attempt: ' + str(attempt_root))
    if not (RUN / 'build_harness.py').is_file():
        raise FileNotFoundError('Iteration1126 harness builder missing')

    build = execute('build-harness', [sys.executable,
                      str(RUN / 'build_harness.py')], RUN)
    if build['returncode'] != 0:
        raise RuntimeError('harness build failed; see ' + build['stderr'])
    if not (RUN / 'viewer_verify.py').is_file() or not (RUN / 'harness-build.json').is_file():
        raise RuntimeError('harness build did not produce recorded outputs')

    attempt_root.mkdir(parents=True, exist_ok=False)
    inputs_root = attempt_root / 'inputs'
    inputs_root.mkdir()
    progress_path = attempt_root / 'matrix-progress.json'
    matrix = {
        'iteration': 'Iteration1126', 'cycle_id': 'RE-C043',
        'attempt': 'attempt06', 'snapshot_id': SNAPSHOT_ID,
        'started_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'run_matrix_sha256_before': sha256_file(Path(__file__)),
        'build': build, 'arms': [], 'status': 'running',
    }
    save_json(progress_path, matrix)

    source_paths = {name: ROOT / 'evidence' / 'scenarios' / name for name in SCENARIOS}
    source_bytes = {name: path.read_bytes() for name, path in source_paths.items()}
    canonical_hashes = {name: sha256_bytes(raw) for name, raw in source_bytes.items()}
    detours_raw = source_bytes['slot1-rl5-terrain-detours.json']
    detours_obj = json.loads(detours_raw.decode('utf-8'))
    selected_count = sum(row['id'] == SNAPSHOT_ID
                         for row in detours_obj['occupancy_snapshots'])
    if selected_count != 1:
        raise AssertionError('canonical snapshot id must occur exactly once')
    matrix['canonical_scenario_sha256'] = canonical_hashes
    save_json(progress_path, matrix)

    for scale in (1, 2):
        input_root = inputs_root / ('scale%d' % scale)
        assert_local(input_root, project_root)
        input_root.mkdir(parents=True, exist_ok=False)
        for name, raw in source_bytes.items():
            (input_root / name).write_bytes(raw)
        detours_path = input_root / 'slot1-rl5-terrain-detours.json'
        bad_obj = json.loads(detours_raw.decode('utf-8'))
        bad_obj['occupancy_snapshots'] = [
            row for row in bad_obj['occupancy_snapshots'] if row['id'] != SNAPSHOT_ID]
        if any(row['id'] == SNAPSHOT_ID for row in bad_obj['occupancy_snapshots']):
            raise AssertionError('failed to remove selected snapshot from disposable input')
        detours_path.write_text(json.dumps(bad_obj, indent=2, ensure_ascii=False) + '\n',
                                encoding='utf-8')
        missing_hash = sha256_file(detours_path)
        if missing_hash == canonical_hashes['slot1-rl5-terrain-detours.json']:
            raise AssertionError('missing-snapshot input did not differ from canonical bytes')

        refusal_output = attempt_root / ('refusal-scale%d' % scale)
        refusal = execute('refusal-scale%d' % scale,
                          [sys.executable, str(RUN / 'snapshot_refusal.py'),
                           '--scale', str(scale), '--input-root', str(input_root),
                           '--output', str(refusal_output)], attempt_root)
        if refusal['returncode'] != 0:
            matrix['arms'].append({'scale': scale, 'kind': 'refusal',
                                   'status': 'failed', 'process': refusal,
                                   'missing_copy_sha256': missing_hash})
            matrix['status'] = 'failed'
            save_json(progress_path, matrix)
            raise RuntimeError('required-input refusal arm failed at scale %d' % scale)
        refusal_result_path = refusal_output / 'refusal-result.json'
        refusal_result = json.loads(refusal_result_path.read_text(encoding='utf-8'))
        if (not refusal_result.get('refusal_verified')
                or refusal_result.get('missing_copy_sha256') != missing_hash
                or refusal_result.get('actual_failure') !=
                   'native viewer occupancy snapshot is not unique'
                or refusal_result.get('tk_root_count') != 0
                or not refusal_result.get('source_identity_unchanged')
                or not refusal_result.get('harnesses_unchanged')):
            matrix['arms'].append({'scale': scale, 'kind': 'refusal',
                                   'status': 'failed', 'result': refusal_result})
            matrix['status'] = 'failed'
            save_json(progress_path, matrix)
            raise AssertionError('refusal result did not independently verify: %r' % refusal_result)
        matrix['arms'].append({'scale': scale, 'kind': 'refusal',
                               'status': 'passed', 'process': refusal,
                               'result': str(refusal_result_path.relative_to(ROOT)),
                               'missing_copy_sha256': missing_hash,
                               'loader_input': refusal_result['loader_input']})
        save_json(progress_path, matrix)

        detours_path.write_bytes(detours_raw)
        restored_hash = sha256_file(detours_path)
        if (restored_hash != canonical_hashes['slot1-rl5-terrain-detours.json']
                or detours_path.read_bytes() != detours_raw):
            raise AssertionError('disposable scenario copy was not restored byte-for-byte')
        matrix['arms'].append({'scale': scale, 'kind': 'restore',
                               'status': 'passed',
                               'sha256': restored_hash,
                               'matches_canonical_bytes': True})
        save_json(progress_path, matrix)

        acceptance = execute('acceptance-scale%d' % scale,
                             [sys.executable, str(RUN / 'viewer_verify.py'),
                              '--scale', str(scale),
                              '--run-tag', 'accepted-scale%d' % scale,
                              '--input-root', str(input_root)], attempt_root)
        if acceptance['returncode'] != 0:
            matrix['arms'].append({'scale': scale, 'kind': 'actual-tk-retry',
                                   'status': 'failed', 'process': acceptance})
            matrix['status'] = 'failed'
            save_json(progress_path, matrix)
            raise RuntimeError('restored actual-Tk retry failed at scale %d' % scale)
        viewer_result_path = attempt_root / ('accepted-scale%d' % scale) / 'viewer-result.json'
        accepted = verify_viewer_result(viewer_result_path, scale, input_root,
                                        canonical_hashes['slot1-rl5-terrain-detours.json'])
        matrix['arms'].append({'scale': scale, 'kind': 'actual-tk-retry',
                               'status': 'passed', 'process': acceptance,
                               'acceptance': accepted})
        save_json(progress_path, matrix)

    matrix['run_matrix_sha256_after'] = sha256_file(Path(__file__))
    if matrix['run_matrix_sha256_after'] != matrix['run_matrix_sha256_before']:
        raise AssertionError('matrix runner bytes changed during its acceptance run')
    matrix['completed_utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    matrix['status'] = 'passed'
    matrix_result = attempt_root / 'matrix-result.json'
    save_json(matrix_result, matrix)
    print(json.dumps({'status': matrix['status'], 'scales': [1, 2],
                      'refusal_restore_retry_verified': True,
                      'result': str(matrix_result.relative_to(ROOT))}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
