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


before = pins()
checkpoint = OUT / 'early-farewell.json'
env = os.environ.copy()
env['PYTHONIOENCODING'] = 'utf-8'
argv = [sys.executable, '-B', '-m', 'replay.kotar_terminal',
        '--checkpoint-path', str(checkpoint)]
run = subprocess.run(
    argv, input='1\n1\n1\nsave\nquit\n', capture_output=True,
    text=True, encoding='utf-8', errors='replace', cwd=ROOT, env=env,
    timeout=120)
after = pins()
checks = {
    'pins_unchanged': before == after,
    'process_succeeded': run.returncode == 0 and not run.stderr,
    'selected_3aad': 'Selected generated reply 0x3AAD' in run.stdout,
    'completed_farewell_3583': 'Selected generated reply 0x3583' in run.stdout,
    'saved_closed_session': checkpoint.is_file() and 'Saved ' in run.stdout,
    'expanded_name_and_no_foreign_alias': 'Вертас' in run.stdout and 'Cergx' not in run.stdout,
    'no_raw_token': '%%HeroName' not in run.stdout,
}
record = {'root': str(ROOT), 'output_root': str(OUT),
          'configured_pak_data_dir': pak_data_dir(),
          'pins_before': before, 'pins_after': after,
          'argv': argv, 'stdin': '1\n1\n1\nsave\nquit\n',
          'returncode': run.returncode, 'stdout': run.stdout,
          'stderr': run.stderr, 'checkpoint_exists': checkpoint.is_file(),
          'checkpoint_sha256': sha256(checkpoint) if checkpoint.is_file() else None,
          'checks': checks, 'status': 'passed' if all(checks.values()) else 'failed'}
artifact = OUT / 'early-acceptance.json'
artifact.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n',
                     encoding='utf-8')
print(json.dumps({'status': record['status'], 'checks': checks,
                  'artifact': str(artifact)}, ensure_ascii=False, indent=2))
if not all(checks.values()):
    raise SystemExit(1)
