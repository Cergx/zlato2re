"""Guard checks for the visible TUI loop plugin (.opencode/plugins/re-loop.js).

The loop decides unattended whether to spend one more RE iteration, and its wrong
answers are silent: a broken halt condition keeps sending, a broken registration
removes the commands from the TUI. The real checks live in the plugin's own JS guard
self-test (pure helpers + source invariants, no session, server, accounting or RE
state); this file registers them in the shared suite so an edit cannot pass with a
green `python tests/run_all.py`.

Node is needed only for the loop, not for the rest of the suite, so a missing node
skips instead of failing the whole run.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

PLUGIN = ROOT / '.opencode' / 'plugins' / 're-loop.js'
PROMPT = ROOT / '.opencode' / 're-loop-prompt.md'
SELFTEST = ROOT / 'tools' / 're_loop_selftest.mjs'


class TestReLoopPlugin(unittest.TestCase):
    def setUp(self):
        for path in (PLUGIN, PROMPT, SELFTEST):
            if not path.exists():
                self.fail('missing loop file: ' + str(path))
        if shutil.which('node') is None:
            self.skipTest('node is not installed; the loop plugin is JS only')

    def test_guard_selftest_reports_no_failures(self):
        proc = subprocess.run(['node', str(SELFTEST)], cwd=ROOT,
                              capture_output=True, text=True, timeout=300)
        out = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, 0, out)
        # A check that silently stops running would still exit 0 with "0/0", so the
        # summary must report the same non-zero count on both sides of the slash.
        self.assertRegex(out, r'([1-9]\d*)/\1 checks passed')

    def test_registered_in_the_shared_suite(self):
        # run_all.py globs test_*.py and fails on a file with no FLOORS entry; assert
        # both halves here so the loop cannot lose its coverage in silence.
        import run_all
        name = Path(__file__).name
        self.assertIn(name, run_all.FILES)
        self.assertIn(name, run_all.FLOORS)


if __name__ == '__main__':
    unittest.main()
