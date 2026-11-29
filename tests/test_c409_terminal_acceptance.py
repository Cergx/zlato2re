"""C409: real no-area RL_5 terminal lifecycle and one-read identity."""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGV = [sys.executable, '-m', 'replay.placed_terminal']
LIFECYCLE = ('dismiss\nspeaker L93_4.P284_Chernobog\nchoose 1\nchoose 1\n'
             'inspect\nspeaker L93_4.P284_Chernobog\ninspect\nquit\n')


class TestC409TerminalAcceptance(unittest.TestCase):
    def test_exact_refusal_retry_lifecycle_and_single_read(self):
        out_dir = os.path.join(ROOT, 'runs', 'iteration2448-c409')
        os.makedirs(out_dir, exist_ok=True)
        log = os.path.join(out_dir, 'source-reads.txt')
        if os.path.exists(log):
            os.remove(log)
        env = dict(os.environ, ZLATO2RE_TEST_SOURCE_FAULT='missing',
                   ZLATO2RE_SOURCE_READ_LOG=log)
        refused = subprocess.run(
            ARGV, cwd=ROOT, env=env, text=True, input='quit\n',
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertNotEqual(refused.returncode, 0)
        self.assertNotIn('Page ', refused.stdout)
        self.assertFalse(os.path.exists(log))

        clean = dict(os.environ, ZLATO2RE_SOURCE_READ_LOG=log)
        clean.pop('ZLATO2RE_TEST_SOURCE_FAULT', None)
        accepted = subprocess.run(
            ARGV, cwd=ROOT, env=clean, text=True, input=LIFECYCLE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(accepted.returncode, 0, accepted.stderr)
        self.assertIn('Page 12841 (L93_4.P284_Chernobog)', accepted.stdout)
        self.assertIn('Page 12843 (L93_4.P284_Chernobog)', accepted.stdout)
        self.assertIn('"last_reply": 13192', accepted.stdout)
        self.assertIn('"L93_Navy_Final": 1.0', accepted.stdout)
        self.assertGreaterEqual(
            accepted.stdout.count('Page 12841 (L93_4.P284_Chernobog)'), 2)
        with open(log, encoding='utf-8') as stream:
            lines = stream.read().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(len(lines[0]), 64)
        with open(os.path.join(out_dir, 'stdout.txt'), 'w',
                  encoding='utf-8') as stream:
            stream.write(accepted.stdout)
        with open(os.path.join(out_dir, 'stderr.txt'), 'w',
                  encoding='utf-8') as stream:
            stream.write(accepted.stderr)


if __name__ == '__main__':
    unittest.main()
