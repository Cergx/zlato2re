from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from automation.host_paths import immutable_input_roots, is_within, resolve_host_path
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


def pins() -> dict[str, str]:
    pak_root = Path(pak_data_dir())
    packs = sorted(path for path in pak_root.iterdir()
                   if path.is_file() and path.suffix.casefold() == '.pak')
    paths = [ROOT / 'replay' / 'kotar_terminal.py',
             ROOT / 'replay' / 'dialogue_text.py',
             ROOT / 'evidence' / 'scenarios' / 'kotar-stage2-selection.json']
    if not packs:
        raise RuntimeError('configured package directory has no PAK inputs')
    return ({'pak:' + path.name: sha256(path) for path in packs}
            | {'project:' + path.relative_to(ROOT).as_posix(): sha256(path)
               for path in paths})


def run(label: str, checkpoint: Path, commands: str,
        resume: bool = False) -> dict:
    argv = [sys.executable, '-B', '-m', 'replay.kotar_terminal']
    argv += ['--resume-checkpoint', str(checkpoint)] if resume else [
        '--checkpoint-path', str(checkpoint)]
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    result = subprocess.run(
        argv, input=commands, capture_output=True, text=True,
        encoding='utf-8', errors='replace', cwd=ROOT, env=env, timeout=120)
    return {'label': label, 'argv': argv, 'stdin': commands,
            'returncode': result.returncode, 'stdout': result.stdout,
            'stderr': result.stderr,
            'checkpoint_exists': checkpoint.is_file(),
            'checkpoint_sha256': sha256(checkpoint) if checkpoint.is_file() else None}


def session(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))['session']


def state_view(value: dict) -> dict:
    items = {row['item_reference']: row['amount']
             for row in value['owner']['current_owner']['items']}
    return {'phase': value['admission_phase'],
            'person_name': value['owner']['person_name'],
            'items': items, 'diary_roots': value['diary']['roots'],
            'quest_pending': value['quests']['pending'],
            'script_state': value['script_state']}


before = pins()
checkpoint = OUT / 'standard.json'
standard = run('standard-route', checkpoint,
               '1\n2\n1\n1\n1\n1\nsave\nquit\n')
first_state = session(checkpoint) if checkpoint.is_file() else None
repeat = run('fresh-resume-retained-repeat', checkpoint,
             'inspect\nrepeat\n1\nsave\nquit\n', resume=True)
final_state = session(checkpoint) if checkpoint.is_file() else None
after = pins()
expected_keys = ['0x3551', '0x31AD', '0x31B4', '0x31B7', '0x31C9', '0x3583']
standard_keys = re.findall(r'Selected generated reply (0x[0-9A-F]+)',
                           standard['stdout'])
repeat_keys = re.findall(r'Selected generated reply (0x[0-9A-F]+)',
                         repeat['stdout'])
expected_first = {'phase': 'closed_initial', 'person_name': 'Hero',
                  'items': {812: 1000, 1019: 1},
                  'diary_roots': [{'key': 482, 'selector': 255,
                                   'value_word': 0, 'flag_word': 1,
                                   'date_words': [1124, 5, 11],
                                   'end_date_words': None,
                                   'children': [483],
                                   'completed_children': []}],
                  'quest_pending': [],
                  'script_state': {'Kotar_povtor': 1.0,
                                   'L1_Svetlograd_n1_GetWeapon': 0.0,
                                   'L1_Svetlograd_s1_MainQuest': 1.0,
                                   'L23_IvlisHome_HelpIvlis': 0.0}}
expected_repeat = {
    **expected_first, 'phase': 'closed_repeat',
    'script_state': {'Kotar_povtor': 2.0,
                     'L1_Svetlograd_n1_GetWeapon': 0.0,
                     'L1_Svetlograd_s1_MainQuest': 1.0,
                     'L23_IvlisHome_HelpIvlis': 0.0}}
checks = {
    'pins_unchanged': before == after,
    'standard_exit_and_save': standard['returncode'] == 0 and standard['checkpoint_exists'] and not standard['stderr'],
    'standard_reply_sequence': standard_keys == expected_keys,
    'strict_name_and_raw_token_absent': 'Доброе утро, Вертас .' in standard['stdout'] and '%%HeroName' not in standard['stdout'] and 'Cergx' not in standard['stdout'],
    'first_close_state_preserved': state_view(first_state) == expected_first if first_state else False,
    'resume_repeat_exit_and_save': repeat['returncode'] == 0 and repeat['checkpoint_exists'] and not repeat['stderr'],
    'resume_phase_and_repeat_reply': 'Restored settled phase: closed_initial.' in repeat['stdout'] and repeat_keys == ['0x321A'],
    'repeat_not_raw_or_foreign_name': '%%HeroName' not in repeat['stdout'] and 'Cergx' not in repeat['stdout'],
    'repeat_checkpoint_state': state_view(final_state) == expected_repeat if final_state else False,
}
record = {'root': str(ROOT), 'output_root': str(OUT),
          'configured_pak_data_dir': pak_data_dir(),
          'pins_before': before, 'pins_after': after,
          'standard': standard, 'first_close_state': state_view(first_state) if first_state else None,
          'resume_repeat': repeat, 'final_state': state_view(final_state) if final_state else None,
          'expected_standard_keys': expected_keys, 'observed_standard_keys': standard_keys,
          'observed_repeat_keys': repeat_keys, 'checks': checks,
          'status': 'passed' if all(checks.values()) else 'failed'}
artifact = OUT / 'standard-acceptance.json'
artifact.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n',
                     encoding='utf-8')
print(json.dumps({'status': record['status'], 'checks': checks,
                  'observed_standard_keys': standard_keys,
                  'observed_repeat_keys': repeat_keys,
                  'artifact': str(artifact)}, ensure_ascii=False, indent=2))
if not all(checks.values()):
    raise SystemExit(1)
