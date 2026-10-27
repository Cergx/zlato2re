import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
if os.fspath(ROOT) not in sys.path:
    sys.path.insert(0, os.fspath(ROOT))
from automation.host_paths import (
    immutable_input_roots, is_within, resolve_host_path,
)
assert ROOT == resolve_host_path('project_root')
ATTEMPT = Path(__file__).resolve().parent
CHECKPOINT = ATTEMPT / 'checkpoint.json'
RESULT = ATTEMPT / 'baseline.json'
assert is_within(ATTEMPT, ROOT)
assert all(not is_within(ATTEMPT, path)
           for path in immutable_input_roots().values())
assert not RESULT.exists()
assert not CHECKPOINT.exists()

command = [
    sys.executable, '-B', '-m', 'replay.kotar_terminal',
    '--checkpoint-path', os.fspath(CHECKPOINT),
]
environment = os.environ.copy()
environment['PYTHONIOENCODING'] = 'utf-8'
completed = subprocess.run(
    command, input='quit\n', cwd=ROOT, env=environment,
    capture_output=True, text=True, encoding='utf-8', timeout=180,
)
record = {
    'command': command,
    'cwd': os.fspath(ROOT),
    'stdin': 'quit\\n',
    'returncode': completed.returncode,
    'stdout': completed.stdout,
    'stderr': completed.stderr,
}
RESULT.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n',
                  encoding='utf-8')
print(json.dumps(record, ensure_ascii=False, separators=(',', ':')))
