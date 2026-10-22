"""Build an isolated real-Tk restore-only ablation and recovery harness."""
import ast
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from automation.host_paths import (assert_writable_target,
                                   immutable_input_roots,
                                   resolve_host_path)

PROJECT = resolve_host_path('project_root').resolve()
RUN = PROJECT / 'runs' / 'iteration1121-rl5-restore-ablation'
BASE = PROJECT / 'runs' / 'iteration1120-rl5-state-preservation' / 'viewer_verify.py'
SOURCE_CHECKPOINT = PROJECT / 'runs' / 'iteration1120-rl5-state-preservation' / 'checkpoint.json'
DEST = RUN / 'viewer_verify.py'
CHECKPOINT = RUN / 'checkpoint.json'
MANIFEST = RUN / 'build-manifest.json'
EXPECTED_BASE_SHA256 = '94d424382dbaf7d170339d07b6843718b37a27125be486a787bfd8a15694872a'
EXPECTED_CHECKPOINT_SHA256 = '10878c8e01b600038e772450e9417bc17e1a86fc12da44c9be97997ad87aeae6'

assert RUN.is_relative_to(PROJECT)
for protected_name, protected_path in immutable_input_roots().items():
    protected_path = protected_path.resolve()
    assert RUN != protected_path and protected_path not in RUN.parents, protected_name
for target in (DEST, CHECKPOINT, MANIFEST):
    assert_writable_target(target)
existing_run_files = {path.resolve() for path in RUN.iterdir()}
allowed_run_files = {Path(__file__).resolve(), CHECKPOINT.resolve()}
assert existing_run_files <= allowed_run_files, \
    'refusing to overwrite an existing run artifact'

base_bytes = BASE.read_bytes()
base_sha256 = hashlib.sha256(base_bytes).hexdigest()
assert base_sha256 == EXPECTED_BASE_SHA256, base_sha256
checkpoint_bytes = SOURCE_CHECKPOINT.read_bytes()
checkpoint_sha256 = hashlib.sha256(checkpoint_bytes).hexdigest()
assert checkpoint_sha256 == EXPECTED_CHECKPOINT_SHA256, checkpoint_sha256
assert len(checkpoint_bytes) == 1021
if CHECKPOINT.exists():
    assert CHECKPOINT.read_bytes() == checkpoint_bytes, \
        'existing checkpoint copy differs from pinned input'
else:
    CHECKPOINT.write_bytes(checkpoint_bytes)
assert CHECKPOINT.read_bytes() == checkpoint_bytes

source = BASE.read_text(encoding='utf-8')

def sub(old, new, count=1):
    global source
    actual = source.count(old)
    assert actual == count, (actual, old[:120])
    source = source.replace(old, new, count)

sub('iteration1120-rl5-state-preservation',
    'iteration1121-rl5-restore-ablation', count=2)
sub("'iteration': 1120,", "'iteration': 1121,")
sub("'base_harness_sha256': '166cde7b419cd1bcd2ee5c6442ae1a35f077e210b413c260697be02f00ba51df'",
    "'base_harness_sha256': '" + base_sha256 + "'")

anchor = "                counters['restored_state'] = restored\n"
restore_only_observation = (
    "                if arm == 'checkpoint-resume-ablated':\n"
    "                    expected = checkpoint_document_at_start\n"
    "                    expect(expected is not None,\n"
    "                           'ablation did not parse the checkpoint bytes')\n"
    "                    expect(counters.get('restore_application_removed') is True,\n"
    "                           'restore-only application was not removed')\n"
    "                    ablation_comparison = {}\n"
    "                    for saved, live in (\n"
    "                            ('world_position', 'world'),\n"
    "                            ('float_world', 'float_world'),\n"
    "                            ('cell', 'cell'), ('camera', 'camera'),\n"
    "                            ('heading', 'heading'),\n"
    "                            ('camera_follow_enabled',\n"
    "                             'camera_follow_enabled')):\n"
    "                        actual = restored[live]\n"
    "                        wanted = expected[saved]\n"
    "                        ablation_comparison[live] = {\n"
    "                            'saved': wanted, 'live': actual,\n"
    "                            'different': actual != wanted}\n"
    "                        expect(actual != wanted,\n"
    "                               'restore ablation still applied saved %s'\n"
    "                               % saved)\n"
    "                    counters['restore_ablation_comparison'] = (\n"
    "                        ablation_comparison)\n"
    "                    initial_frame = frame()\n"
    "                    expect(initial_frame is not None,\n"
    "                           'ablation initial canvas frame is unavailable')\n"
    "                    if initial_frame is not None:\n"
    "                        initial_frame.save(\n"
    "                            out / 'checkpoint-ablation-before-stage.png')\n")
sub(anchor, anchor + restore_only_observation)
ast.parse(source, filename=str(DEST))
DEST.write_text(source, encoding='utf-8')
assert ast.parse(DEST.read_text(encoding='utf-8')) is not None
built_sha256 = hashlib.sha256(DEST.read_bytes()).hexdigest()
builder_sha256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest = {
    'iteration': 1121,
    'cycle_id': 'RE-C042',
    'revision': 3,
    'base_harness': str(BASE.relative_to(PROJECT)).replace('\\', '/'),
    'base_harness_sha256': base_sha256,
    'builder_sha256': builder_sha256,
    'built_harness': str(DEST.relative_to(PROJECT)).replace('\\', '/'),
    'built_harness_sha256': built_sha256,
    'checkpoint_source': str(SOURCE_CHECKPOINT.relative_to(PROJECT)).replace('\\', '/'),
    'checkpoint_copy': str(CHECKPOINT.relative_to(PROJECT)).replace('\\', '/'),
    'checkpoint_bytes': len(checkpoint_bytes),
    'checkpoint_sha256': checkpoint_sha256,
    'ablation': 'Replace only GroundMovement.restore_position with a no-op in the disposable reader process; keep JSON parsing, --resume-checkpoint, session publication and Tk controls live.',
    'ablation_observation': 'Before any staging action, assert all six saved movement fields differ from live initial state and retain a canvas capture; then continue through the normal viewer flow.',
    'recovery': 'A separate fresh normal reader process loads the byte-identical project-local checkpoint with the unmodified production restore method.'
}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(manifest, ensure_ascii=False, indent=2))
