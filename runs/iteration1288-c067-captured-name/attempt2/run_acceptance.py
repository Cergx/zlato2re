from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from automation.host_paths import immutable_input_roots, is_within, resolve_host_path
from replay.host_data import pak_data_dir

PROJECT_ROOT = resolve_host_path('project_root', must_exist=True)
OUT = Path(__file__).resolve().parent
assert ROOT == PROJECT_ROOT
assert is_within(OUT, PROJECT_ROOT)
assert not any(is_within(OUT, path) for path in immutable_input_roots().values())


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def input_pins() -> dict[str, str]:
    pak_root = Path(pak_data_dir())
    packs = sorted(path for path in pak_root.iterdir()
                   if path.is_file() and path.suffix.casefold() == '.pak')
    if not packs:
        raise RuntimeError('configured package directory has no PAK inputs')
    paths = [ROOT / 'replay' / 'kotar_terminal.py',
             ROOT / 'replay' / 'dialogue_text.py',
             ROOT / 'evidence' / 'scenarios' / 'kotar-stage2-selection.json']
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


before = input_pins()
standard_path = OUT / 'standard.json'
early_path = OUT / 'early-farewell.json'
records = [
    run('standard-route-save', standard_path,
        'unknown\n0\n1\n1\n1\nsave\nquit\n'),
    run('fresh-process-resume-retained-repeat', standard_path,
        'inspect\nrepeat\n1\nsave\nquit\n', resume=True),
    run('separate-generated-3aad-farewell', early_path,
        '1\n2\n1\nsave\nquit\n'),
]
after = input_pins()
checks = {
    'pins_unchanged': before == after,
    'standard_saved': records[0]['returncode'] == 0 and records[0]['checkpoint_exists'],
    'standard_uses_captured_name': 'Доброе утро, Вертас .' in records[0]['stdout'],
    'standard_not_raw_or_foreign_name': '%%HeroName' not in records[0]['stdout'] and 'Cergx' not in records[0]['stdout'],
    'resume_and_repeat_succeeded': records[1]['returncode'] == 0 and records[1]['checkpoint_exists'],
    'resume_not_raw_or_foreign_name': '%%HeroName' not in records[1]['stdout'] and 'Cergx' not in records[1]['stdout'],
    'early_branch_succeeded': records[2]['returncode'] == 0 and records[2]['checkpoint_exists'],
    'early_branch_selected_3aad': 'Selected generated reply 0x3AAD' in records[2]['stdout'],
    'early_branch_not_raw_or_foreign_name': '%%HeroName' not in records[2]['stdout'] and 'Cergx' not in records[2]['stdout'],
    'all_processes_stderr_empty': all(not row['stderr'] for row in records),
}
result = {'cwd_independent_root': str(ROOT), 'output_root': str(OUT),
          'configured_pak_data_dir': pak_data_dir(),
          'pins_before': before, 'pins_after': after,
          'checks': checks, 'records': records,
          'status': 'passed' if all(checks.values()) else 'failed'}
output = OUT / 'acceptance.json'
output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                  encoding='utf-8')
print(json.dumps({'status': result['status'], 'checks': checks,
                  'artifact': str(output)}, ensure_ascii=False, indent=2))
if not all(checks.values()):
    raise SystemExit(1)
