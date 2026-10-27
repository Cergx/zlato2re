from __future__ import annotations

import atexit
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from automation.host_paths import (assert_writable_target,
                                   immutable_input_roots, is_within,
                                   resolve_host_path)
from replay.host_data import pak_data_dir

PROJECT_ROOT = resolve_host_path('project_root', must_exist=True)
OUT = Path(__file__).resolve().parent
assert ROOT == PROJECT_ROOT and is_within(OUT, PROJECT_ROOT)
assert not any(is_within(OUT, path) for path in immutable_input_roots().values())


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def nested_existing_paths(value):
    found = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if key == 'path' and isinstance(item, str):
                candidate = ROOT / Path(item.replace('\\', '/'))
                if is_within(candidate, ROOT) and candidate.is_file():
                    found.add(candidate)
            found.update(nested_existing_paths(item))
    elif isinstance(value, list):
        for item in value:
            found.update(nested_existing_paths(item))
    return found


def input_pins():
    source_path = ROOT / 'evidence' / 'scenarios' / 'kotar-stage2-selection.json'
    stage2 = json.loads(source_path.read_text(encoding='utf-8'))
    ledger_path = ROOT / 'evidence' / 'client-dialogue-cs-20261004.json'
    ledger = json.loads(ledger_path.read_text(encoding='utf-8'))
    stage3 = ledger['RUNTIME__KOTAR_TYPE12_STAGE3_VISIBLE_REPLY_31B7_20261009']
    capture_paths = {source_path, ledger_path}
    capture_paths.update(ROOT / item for item in stage2.get('derived_from', ())
                         if (ROOT / item).is_file())
    capture_paths.update(nested_existing_paths(stage2))
    capture_paths.update(nested_existing_paths(stage3))
    pak_root = Path(pak_data_dir())
    packs = sorted(path for path in pak_root.iterdir()
                   if path.is_file() and path.suffix.casefold() == '.pak')
    if not packs:
        raise RuntimeError('configured package directory has no PAK inputs')
    return {
        'configuration': {'local/host.json': sha256(ROOT / 'local' / 'host.json')},
        'product_observer_documentation': {
            path.relative_to(ROOT).as_posix(): sha256(path)
            for path in [
                ROOT / 'replay' / 'kotar_terminal.py',
                ROOT / 'replay' / 'dialogue_text.py',
                ROOT / 'replay' / 'input_play.py',
                ROOT / 'replay' / 'host_data.py',
                ROOT / 'replay' / 'dialogue_delivery.py',
                ROOT / 'replay' / 'game_clock.py',
                ROOT / 'replay' / 'kotar_checkpoint.py',
                ROOT / 'replay' / 'inventory.py',
                ROOT / 'replay' / 'kotar_session.py',
                ROOT / 'replay' / 'pak_reader.py',
                ROOT / 'replay' / 'quest_registration.py',
                ROOT / 'replay' / 'item_catalog.py',
                ROOT / 'tests' / 'test_kotar_terminal_checkpoint.py',
                ROOT / 'tests' / 'test_dialogue_text.py',
                ROOT / 'tests' / 'run_all.py',
                ROOT / 'replay' / 'README.md',
                Path(__file__).resolve(),
                OUT / 'formatter_recovery_child.py',
            ]},
        'capture_and_fixture_inputs': {
            path.relative_to(ROOT).as_posix(): sha256(path)
            for path in sorted(capture_paths)},
        'configured_paks': {path.name: sha256(path) for path in packs},
        'checkpoint_references': {
            'runs/iteration1288-c067-captured-name/attempt4/standard.json':
                sha256(ROOT / 'runs' / 'iteration1288-c067-captured-name' /
                       'attempt4' / 'standard.json'),
            'runs/iteration1288-c067-captured-name/attempt3/early-farewell.json':
                sha256(ROOT / 'runs' / 'iteration1288-c067-captured-name' /
                       'attempt3' / 'early-farewell.json'),
        },
    }


def run(argv, *, stdin='', label):
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    result = subprocess.run(
        argv, input=stdin, capture_output=True, text=True,
        encoding='utf-8', errors='replace', cwd=ROOT, env=env, timeout=180)
    return {'label': label, 'argv': argv, 'stdin': stdin,
            'returncode': result.returncode, 'stdout': result.stdout,
            'stderr': result.stderr}


scenario = ROOT / 'evidence' / 'scenarios' / 'kotar-stage2-selection.json'
scenario = assert_writable_target(scenario, label='temporary guarded Kotar capture input')
original_bytes = scenario.read_bytes()
original_sha = hashlib.sha256(original_bytes).hexdigest()
backup = OUT / 'captured-input-original.json'
backup.write_bytes(original_bytes)
restore_needed = False


def restore_capture():
    global restore_needed
    if restore_needed:
        scenario.write_bytes(original_bytes)
        restore_needed = False


atexit.register(restore_capture)
before = input_pins()
assert before['capture_and_fixture_inputs'][
    'evidence/scenarios/kotar-stage2-selection.json'] == original_sha

formatter_checkpoint = OUT / 'formatter-recovery.checkpoint.json'
formatter_argv = [sys.executable, '-B',
                  str(OUT / 'formatter_recovery_child.py'),
                  str(formatter_checkpoint)]
formatter_run = run(formatter_argv, label='formatter-call-disconnect-retry')
formatter_record_path = OUT / 'formatter-recovery.json'
formatter_record = json.loads(formatter_record_path.read_text(encoding='utf-8'))

mutated_payload = json.loads(original_bytes.decode('utf-8'))
mutated_payload['captured_player_name'] = ''
mutated_bytes = (json.dumps(mutated_payload, ensure_ascii=False, indent=2)
                 + '\n').encode('utf-8')
refusal_checkpoint = OUT / 'missing-capture-refusal.json'
refusal_argv = [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                '--checkpoint-path', str(refusal_checkpoint)]
try:
    restore_needed = True
    scenario.write_bytes(mutated_bytes)
    mutated_sha = sha256(scenario)
    refusal_run = run(refusal_argv, stdin='1\nquit\n', label='missing-captured-name-startup-refusal')
finally:
    restore_capture()
restored_bytes = scenario.read_bytes()
restored_sha = hashlib.sha256(restored_bytes).hexdigest()

standard_checkpoint = OUT / 'restored-standard.json'
standard_argv = [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                 '--checkpoint-path', str(standard_checkpoint)]
standard_input = '1\n2\n1\n1\n1\n1\nsave\nquit\n'
retry_run = run(standard_argv, stdin=standard_input,
                label='fresh-standard-process-after-exact-restore')
retry_session = (json.loads(standard_checkpoint.read_text(encoding='utf-8'))
                 ['session'] if standard_checkpoint.is_file() else None)
retry_keys = []
if retry_run['stdout']:
    import re
    retry_keys = re.findall(
        r'Selected generated reply (0x[0-9A-F]+)', retry_run['stdout'])
after = input_pins()
expected_standard = ['0x3551', '0x31AD', '0x31B4', '0x31B7', '0x31C9', '0x3583']
item_counts = {}
diaries = []
if retry_session:
    item_counts = {row['item_reference']: row['amount']
                   for row in retry_session['owner']['current_owner']['items']}
    diaries = retry_session['diary']['roots']
checks = {
    'pre_post_product_observer_config_source_pins_equal': before == after,
    'pre_pin_matches_backed_up_capture': before['capture_and_fixture_inputs'][
        'evidence/scenarios/kotar-stage2-selection.json'] == original_sha,
    'formatter_child_succeeded': formatter_run['returncode'] == 0 and formatter_record['status'] == 'passed',
    'formatter_failure_left_state_unchanged_and_restored_callable': formatter_record['checks']['refusal_and_supported_state_unchanged'] and formatter_record['checks']['exact_callable_restored_before_retry'],
    'formatter_same_choice_retry_preserved_earned_owner_journal': formatter_record['checks']['same_choice_retry_and_close'] and formatter_record['checks']['earned_owner_and_journal_preserved'],
    'missing_required_capture_refused_before_publication': refusal_run['returncode'] == 2 and refusal_run['stdout'] == '' and 'Kotar captured-name substitution lacks runtime provenance' in refusal_run['stderr'] and not refusal_checkpoint.exists(),
    'capture_restored_byte_exact_at_same_path': restored_bytes == original_bytes and restored_sha == original_sha and sha256(backup) == original_sha,
    'fresh_ordinary_retry_after_restore_succeeded': retry_run['returncode'] == 0 and not retry_run['stderr'] and retry_keys == expected_standard and retry_session is not None,
    'restored_retry_kept_owner_and_journal': retry_session is not None and retry_session['admission_phase'] == 'closed_initial' and retry_session['owner']['person_name'] == 'Hero' and item_counts.get(1019) == 1 and len(diaries) == 1 and diaries[0]['key'] == 482,
    'restored_retry_expanded_name_without_raw_or_foreign_alias': 'Доброе утро, Вертас .' in retry_run['stdout'] and '%%HeroName' not in retry_run['stdout'] and 'Cergx' not in retry_run['stdout'],
    'protected_inputs_and_checkpoint_references_unchanged': before['configured_paks'] == after['configured_paks'] and before['checkpoint_references'] == after['checkpoint_references'],
}
record = {
    'root': str(ROOT), 'working_directory_when_launched': os.getcwd(),
    'output_root': str(OUT), 'configured_pak_data_dir': pak_data_dir(),
    'pins_before': before, 'pins_after': after,
    'formatter_child_process': formatter_run,
    'formatter_recovery': formatter_record,
    'required_input_intervention': {
        'path': str(scenario), 'backup': str(backup),
        'original_sha256': original_sha, 'mutated_sha256': mutated_sha,
        'startup_refusal': refusal_run, 'refusal_checkpoint_exists': refusal_checkpoint.exists(),
        'restored_at_same_path': restored_sha == original_sha,
        'restored_sha256': restored_sha, 'backup_sha256': sha256(backup)},
    'fresh_retry_process': retry_run, 'fresh_retry_keys': retry_keys,
    'fresh_retry_session': retry_session,
    'checks': checks, 'status': 'passed' if all(checks.values()) else 'failed',
    'protection': {
        'authoritative_or_legacy_input_mutated': False,
        'project_local_capture_temporarily_mutated': True,
        'project_local_capture_restored_exactly': restored_bytes == original_bytes,
        'native_game_or_dxwnd_started': False, 'tkinter_imported': False,
        'full_resolver_replaced': False, 'private_cache_reset': False,
    },
}
artifact = OUT / 'recovery-acceptance.json'
artifact.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n',
                     encoding='utf-8')
print(json.dumps({'status': record['status'], 'checks': checks,
                  'artifact': str(artifact)}, ensure_ascii=False, indent=2))
if not all(checks.values()):
    raise SystemExit(1)
