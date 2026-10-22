"""Derive a clean-exit restore-only ablation from the first isolated harness."""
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
BASE = RUN / 'viewer_verify.py'
CHECKPOINT = RUN / 'checkpoint.json'
DEST = RUN / 'viewer_verify_clean_exit.py'
MANIFEST = RUN / 'build-clean-ablation-manifest.json'
EXPECTED_BASE_SHA256 = 'c2ffb015763d363071d056a3d67d16b22e12e66899e7dc7be0c27f9ee0815f55'
EXPECTED_CHECKPOINT_SHA256 = '10878c8e01b600038e772450e9417bc17e1a86fc12da44c9be97997ad87aeae6'

assert RUN.is_relative_to(PROJECT)
for protected_name, protected_path in immutable_input_roots().items():
    protected_path = protected_path.resolve()
    assert RUN != protected_path and protected_path not in RUN.parents, protected_name
for target in (Path(__file__).resolve(), DEST, MANIFEST):
    assert_writable_target(target)
assert not DEST.exists() and not MANIFEST.exists(), 'refusing to overwrite variant artifacts'
assert not (RUN / 'restore-application-ablated-clean-scale1').exists()
assert not (RUN / 'restore-application-recovery-scale1').exists()

base_bytes = BASE.read_bytes()
base_sha256 = hashlib.sha256(base_bytes).hexdigest()
assert base_sha256 == EXPECTED_BASE_SHA256, base_sha256
checkpoint_bytes = CHECKPOINT.read_bytes()
checkpoint_sha256 = hashlib.sha256(checkpoint_bytes).hexdigest()
assert checkpoint_sha256 == EXPECTED_CHECKPOINT_SHA256, checkpoint_sha256
assert len(checkpoint_bytes) == 1021

source = BASE.read_text(encoding='utf-8')
old_base_pin = "'base_harness_sha256': '94d424382dbaf7d170339d07b6843718b37a27125be486a787bfd8a15694872a'"
new_base_pin = "'base_harness_sha256': '" + base_sha256 + "'"
assert source.count(old_base_pin) == 1
source = source.replace(old_base_pin, new_base_pin, 1)
anchor = ("                        initial_frame.save(\n"
          "                            out / 'checkpoint-ablation-before-stage.png')\n")
clean_quit = anchor + "                    step(quit_viewer, 250)\n                    return\n"
assert source.count(anchor) == 1
source = source.replace(anchor, clean_quit, 1)
ast.parse(source, filename=str(DEST))
DEST.write_text(source, encoding='utf-8')
assert ast.parse(DEST.read_text(encoding='utf-8')) is not None

manifest = {
    'iteration': 1121,
    'cycle_id': 'RE-C042',
    'revision': 3,
    'base_harness': str(BASE.relative_to(PROJECT)).replace('\\', '/'),
    'base_harness_sha256': base_sha256,
    'variant_builder': str(Path(__file__).relative_to(PROJECT)).replace('\\', '/'),
    'variant_builder_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'variant_harness': str(DEST.relative_to(PROJECT)).replace('\\', '/'),
    'variant_harness_sha256': hashlib.sha256(DEST.read_bytes()).hexdigest(),
    'checkpoint_bytes': len(checkpoint_bytes),
    'checkpoint_sha256': checkpoint_sha256,
    'change': 'After recording six distinct saved-versus-live movement fields and capturing the initial canvas, invoke the ordinary Quit viewer control and return before unrelated stage/dialogue/movement probes.',
    'reason': 'The initial ablation correctly removed restore application, but downstream movement assertions became inapplicable when the resumed dialogue remained open. The first failed run is preserved; this variant isolates the pre-stage causal observation and normal Quit path.'
}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(manifest, ensure_ascii=False, indent=2))
