"""Guard checks for the local retry-delay plugin (.opencode/plugins/retry-backoff.js).

The plugin silently re-times unattended retries of the main executor, so a wrong
answer is invisible in a green RE run: a broken gate re-times other models or
non-transient errors, a broken never-shorten rule overrides a provider Retry-After.
The real checks live in the plugin's own JS guard self-test (pure policy over
synthetic retry events + source invariants; no provider request, session, server,
accounting or RE state); this file registers them in the shared suite so an edit
cannot pass with a green `python tests/run_all.py`.

Node is needed only for this plugin, not for the rest of the suite, so a missing node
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

PLUGIN = ROOT / '.opencode' / 'plugins' / 'retry-backoff.js'
SELFTEST = ROOT / 'tools' / 'retry_backoff_selftest.mjs'


class TestRetryBackoffPlugin(unittest.TestCase):
    def setUp(self):
        for path in (PLUGIN, SELFTEST):
            if not path.exists():
                self.fail('missing retry-backoff file: ' + str(path))
        if shutil.which('node') is None:
            self.skipTest('node is not installed; the retry plugin is JS only')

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
        # both halves here so the plugin cannot lose its coverage in silence.
        import run_all
        name = Path(__file__).name
        self.assertIn(name, run_all.FILES)
        self.assertIn(name, run_all.FLOORS)


if __name__ == '__main__':
    unittest.main()
