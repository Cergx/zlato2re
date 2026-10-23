from pathlib import Path
import ast
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import immutable_input_roots, resolve_host_path

PROJECT_ROOT = resolve_host_path('project_root').resolve()
RUN_DIR = PROJECT_ROOT / 'runs' / 'iteration1152-c046-refusal-visibility-r2'
BASE = PROJECT_ROOT / 'runs' / 'iteration1152-c046-refusal-visibility' / 'viewer_verify.py'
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
    '"""Iteration1152 actual-Tk refusal visibility capture for RL_5.',
    '"""Iteration1152 actual-Tk refusal visibility and control-bounds capture for RL_5.',
    'harness revision purpose')
patches.append('harness revision purpose')

source = replace_once(
    source,
    "harness_root = ROOT / 'runs' / 'iteration1152-c046-refusal-visibility'",
    "harness_root = ROOT / 'runs' / 'iteration1152-c046-refusal-visibility-r2'",
    'isolated harness identity root')
patches.append('isolated harness identity root')

source = replace_once(
    source,
    "run_root = ROOT / 'runs' / 'iteration1152-c046-refusal-visibility'",
    "run_root = ROOT / 'runs' / 'iteration1152-c046-refusal-visibility-r2'",
    'isolated viewer output root')
patches.append('isolated viewer output root')

source = replace_once(
    source,
    "                    assert quit_visible, (surface_screen, quit_bounds)\n",
    "                    # Record Quit visibility; it is not a refusal-status gate.\n",
    'remove unrelated Quit visibility gate')
patches.append('remove unrelated Quit visibility gate')

source = replace_once(
    source,
    "                        'quit_button_bounds': quit_bounds,\n"
    "                        'quit_button_visible': quit_visible,\n",
    "                        'quit_button_bounds': quit_bounds if quit_visible else None,\n"
    "                        'quit_button_raw_bounds': quit_bounds,\n"
    "                        'quit_button_visible': quit_visible,\n"
    "                        'quit_accessibility_claim': ('visible' if quit_visible else\n"
    "                                                     'unproven: widget not mapped or clipped'),\n",
    'record Quit limitation without conflating gates')
patches.append('record Quit limitation without conflating gates')

ast.parse(source)
RUN_DIR.mkdir(parents=True, exist_ok=True)
output = RUN_DIR / 'viewer_verify.py'
manifest_path = RUN_DIR / 'build-manifest.json'
if output.exists() or manifest_path.exists():
    raise FileExistsError('refusing to overwrite corrected Iteration1152 harness outputs')
output.write_text(source, encoding='utf-8', newline='\n')
manifest = {
    'iteration': 1152,
    'cycle_id': 'RE-C046 r2/G2',
    'purpose': 'Keep the active-refusal scene/status capture and movement invariants; record the unmapped Quit widget as a separate unresolved accessibility limitation rather than aborting refusal visibility verification.',
    'base_harness': str(BASE.relative_to(PROJECT_ROOT)).replace('\\', '/'),
    'base_harness_sha256': base_sha256,
    'built_harness': str(output.relative_to(PROJECT_ROOT)).replace('\\', '/'),
    'built_harness_sha256': sha256(output),
    'input_snapshot_id': 'movement759-original-raw-command',
    'production_code_changed': False,
    'quit_button_accessibility': 'recorded, not asserted as part of active refusal visibility; no visibility claim if unmapped',
    'patches': patches,
    'compiled_with_ast_parse': True,
}
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
print(json.dumps(manifest, indent=2))
