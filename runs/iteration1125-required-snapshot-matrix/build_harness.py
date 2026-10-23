"""Build Iteration1125 consumer acceptance from the retained Iteration1124 harness."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'runs' / 'iteration1124-se-movement-integration' / 'viewer_verify.py'
OUTPUT = HERE / 'viewer_verify.py'
BUILD_RECORD = HERE / 'harness-build.json'

project = ROOT.resolve()
for destination in (OUTPUT.resolve(), BUILD_RECORD.resolve()):
    if not destination.is_relative_to(project):
        raise RuntimeError('generated harness escaped project_root')
if OUTPUT.exists() or BUILD_RECORD.exists():
    raise FileExistsError('refusing to overwrite Iteration1125 harness artifacts')

source = BASE.read_text(encoding='utf-8')
base_sha256 = hashlib.sha256(BASE.read_bytes()).hexdigest()
patches = []


def sub(old: str, new: str, count: int = 1) -> None:
    global source
    actual = source.count(old)
    if actual != count:
        raise AssertionError('expected %d occurrences, found %d: %r' % (count, actual, old[:120]))
    source = source.replace(old, new, count)
    patches.append({'old': old, 'new': new, 'count': count})


sub('"""Iteration1124 actual-Tk acceptance of the captured RL_5 southeast route.\n\nThe real viewer receives one deliberately ablated southeast command, must refuse\nit without changing mover state, then restores the production route method and\naccepts the same ordinary click. The harness verifies the captured native route\nand exact settled cell/float/heading, rendered movement, the real PORT_ONLY follow\nbutton, and a subsequent command resolved through the moved camera. Normal Quit\nmust leave no callback traceback, including during teardown.\n\nRun once at each realized scale:\n  python runs/iteration1124-se-movement-integration/viewer_verify.py --scale 1 --run-tag restored-scale1\n  python runs/iteration1124-se-movement-integration/viewer_verify.py --scale 2 --run-tag restored-scale2\n"""', '"""Iteration1125 actual-Tk acceptance and required-input recovery for RL_5.\n\nFor each scale, the separate launcher probe removes the selected occupancy\nsnapshot from a disposable scenario copy and invokes the ordinary viewer CLI.\nIt must fail closed before Tk or a movement object is published. The exact copy\nis then restored byte-for-byte and this harness launches the ordinary viewer,\nproves the southeast-only ablation is refused without state change, retries the\nsame click through the restored route, checks native arrival and camera-follow\nbehavior, and exits with no callback traceback.\n\nEvery arm records code, harness, scenario-copy, configured movement-scenario,\nand actual configured PAK hashes before and after execution.\n"""')

old_identity = """def source_identity():
    \"\"\"SHA-256 of every production module and evidence file this run depends on.

    Recording the actual module and evidence hashes makes each run
    attributable to the code that produced it.
    \"\"\"
    paths = ['replay/ground_movement.py', 'replay/ground_routes.py',
             'replay/input_play.py', 'replay/entity_presentation.py',
             'evidence/scenarios/slot1-rl5-terrain-detours.json',
             'evidence/scenarios/slot1-rl5-movement.json']
    identity = {}
    for relative in paths:
        target = ROOT / relative
        if target.exists():
            identity[relative] = hashlib.sha256(
                target.read_bytes()).hexdigest()
    return identity
"""
new_identity = """def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def source_identity(input_root):
    \"\"\"Hash executable modules and every input used by the RL_5 viewer.\"\"\"
    modules = ('replay/ground_movement.py', 'replay/ground_routes.py',
               'replay/input_play.py', 'replay/entity_presentation.py',
               'replay/scene_render.py', 'replay/host_data.py',
               'replay/pak_reader.py', 'replay/ui_panel.py')
    identity = {relative: sha256_file(ROOT / relative) for relative in modules}
    identity['configured-scenario/slot1-rl5-movement.json'] = sha256_file(
        ROOT / 'evidence/scenarios/slot1-rl5-movement.json')
    for name in ('slot1-rl5-terrain-routing.json',
                 'slot1-rl5-terrain-detours.json'):
        identity['scenario-copy/' + name] = sha256_file(input_root / name)
    resources = resolve_host_path('pak_data_dir', must_exist=True).resolve()
    for name in ('levels.pak', 'scripts.pak', 'persons.pak',
                 'sdb.pak', 'engineres.pak'):
        identity['configured-pak/' + name] = sha256_file(resources / name)
    harness_root = ROOT / 'runs' / 'iteration1125-required-snapshot-matrix'
    for name in ('build_harness.py', 'run_matrix.py',
                 'snapshot_refusal.py', 'viewer_verify.py'):
        identity['harness/' + name] = sha256_file(harness_root / name)
    return identity
"""
sub(old_identity, new_identity)

sub("SE_ABLATION_ERROR = 'Iteration1124 southeast direction connection ablated'",
    "SE_ABLATION_ERROR = 'Iteration1125 southeast direction connection ablated'")
sub("""    args = parser.parse_args()
    scale = args.scale
    assert scale >= 1

    tag = args.run_tag or ('viewer-scale%d' % scale)
    out = ROOT / 'runs' / 'iteration1124-se-movement-integration' / tag
    project = resolve_host_path('project_root').resolve()
    assert out.resolve().is_relative_to(project)
    for name, protected in immutable_input_roots().items():
        protected = protected.resolve()
        assert out.resolve() != protected and protected not in out.resolve().parents, name
    out.mkdir(parents=True, exist_ok=True)
""", """    parser.add_argument('--input-root', type=Path, required=True)
    args = parser.parse_args()
    scale = args.scale
    assert scale >= 1

    tag = args.run_tag or ('viewer-scale%d' % scale)
    run_root = ROOT / 'runs' / 'iteration1125-required-snapshot-matrix' / 'attempt01'
    out = run_root / tag
    input_root = args.input_root.resolve()
    project = resolve_host_path('project_root').resolve()
    assert out.resolve().is_relative_to(project)
    assert input_root.is_relative_to(project)
    for name, protected in immutable_input_roots().items():
        protected = protected.resolve()
        assert out.resolve() != protected and protected not in out.resolve().parents, name
        assert input_root != protected and protected not in input_root.parents, name
    if out.exists():
        raise FileExistsError('refusing to overwrite viewer run: %s' % out)
    NativeRouteWorld._scenario_path = staticmethod(lambda name: input_root / name)
    source_identity_before = source_identity(input_root)
    harness_sha256_before = sha256_file(Path(__file__))
    out.mkdir(parents=True, exist_ok=False)
""")
sub("""    result = {'iteration': 'Iteration1124', 'cycle_id': 'RE-C043', 'scale': scale,
              'snapshot_id': SNAPSHOT_ID,
              'input': 'Tk Label.event_generate through the actual RL_5 ground bind',
              'native_game_launched': False,
              'production_code_changed': True,
              'native_route_observation': 'evidence/scenarios/slot1-rl5-terrain-detours.json#iteration1123-southeast-indirect-detour',
              'source_identity': source_identity(),
              'harness_sha256': hashlib.sha256(
                  Path(__file__).read_bytes()).hexdigest(),
              'events': events, 'errors': errors,
              'clean_exit': not errors and not counters['tracebacks'],
              'captured_callback_tracebacks': counters['tracebacks'],
              'callback_error_capture': 'root.report_callback_exception',
              'callback_hook_self_check': counters['hook_self_check']}
""", """    source_identity_after = source_identity(input_root)
    harness_sha256_after = sha256_file(Path(__file__))
    if source_identity_after != source_identity_before:
        errors.append('configured code or input hashes changed during viewer run')
    if harness_sha256_after != harness_sha256_before:
        errors.append('viewer harness bytes changed during viewer run')
    restored_snapshot_sha256 = sha256_file(input_root / 'slot1-rl5-terrain-detours.json')
    result = {'iteration': 'Iteration1125', 'cycle_id': 'RE-C043', 'scale': scale,
              'snapshot_id': SNAPSHOT_ID,
              'input': 'Tk Label.event_generate through the actual RL_5 ground bind',
              'native_game_launched': False,
              'production_code_changed': False,
              'native_route_observation': 'evidence/scenarios/slot1-rl5-terrain-detours.json#iteration1123-southeast-indirect-detour',
              'input_root': str(input_root),
              'source_identity_before': source_identity_before,
              'source_identity_after': source_identity_after,
              'source_identity_unchanged': source_identity_after == source_identity_before,
              'harness_sha256_before': harness_sha256_before,
              'harness_sha256_after': harness_sha256_after,
              'harness_unchanged': harness_sha256_before == harness_sha256_after,
              'restored_snapshot_sha256': restored_snapshot_sha256,
              'events': events, 'errors': errors,
              'clean_exit': not errors and not counters['tracebacks'],
              'captured_callback_tracebacks': counters['tracebacks'],
              'callback_error_capture': 'root.report_callback_exception',
              'callback_hook_self_check': counters['hook_self_check']}
""")

OUTPUT.write_text(source, encoding='utf-8')
BUILD_RECORD.write_text(json.dumps({
    'base': str(BASE.relative_to(ROOT)),
    'base_sha256': base_sha256,
    'generated': str(OUTPUT.relative_to(ROOT)),
    'generated_sha256': hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
    'patches': patches,
}, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'generated': str(OUTPUT.relative_to(ROOT)),
                  'sha256': hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
                  'patch_count': len(patches)}, indent=2))
