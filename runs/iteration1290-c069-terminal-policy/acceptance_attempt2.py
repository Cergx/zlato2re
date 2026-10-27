import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.host_paths import assert_writable_target

harness_path = ROOT / 'runs' / 'iteration1290-c069-terminal-policy' / 'acceptance.py'
spec = importlib.util.spec_from_file_location('c069_acceptance', harness_path)
harness = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = harness
spec.loader.exec_module(harness)

run_dir = Path(__file__).resolve().parent / 'attempt2'
assert_writable_target(run_dir, label='C069 final-pin acceptance run directory')
run_dir.mkdir()
harness.RUN_DIR = run_dir
harness.OBSERVER_FILES = (
    'tests/test_zemfira_terminal.py',
    'runs/iteration1290-c069-terminal-policy/acceptance.py',
    'runs/iteration1290-c069-terminal-policy/acceptance_attempt2.py',
)
raise SystemExit(harness.main())
