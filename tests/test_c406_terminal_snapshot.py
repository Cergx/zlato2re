"""C406: configured source snapshot through the placed terminal consumer."""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestC406TerminalSnapshot(unittest.TestCase):
    def test_terminal_open_reply_reopen(self):
        commands = ('choose 2\nchoose 1\nspeaker 173 152\n'
                    'choose 1\ninspect\nquit\n')
        proc = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l3_3', '--x', '173', '--y', '152',
             '--area-key', 'L3_1', '--configured-source-snapshot'],
            cwd=ROOT, input=commands, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn('Refused:', proc.stdout)
        self.assertIn('Page 1283 (L3_1.P333_Shantagist1)', proc.stdout)
        self.assertIn('Page 544 (L3_1.P333_Shantagist1)', proc.stdout)
        self.assertIn('Page 4648 (L3_1.P333_Shantagist1)', proc.stdout)
        self.assertIn('"shantazhist_povtor": 3.0', proc.stdout)
        self.assertIn('"last_reply": 4649', proc.stdout)


    def test_terminal_default_snapshot_without_flag(self):
        commands = ('choose 2\nchoose 1\nspeaker 173 152\n'
                    'choose 1\ninspect\nquit\n')
        proc = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l3_3', '--x', '173', '--y', '152',
             '--area-key', 'L3_1'],
            cwd=ROOT, input=commands, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn('Refused:', proc.stdout)
        self.assertIn('Page 1283 (L3_1.P333_Shantagist1)', proc.stdout)
        self.assertIn('Page 544 (L3_1.P333_Shantagist1)', proc.stdout)
        self.assertIn('Page 4648 (L3_1.P333_Shantagist1)', proc.stdout)
        self.assertIn('"last_reply": 4649', proc.stdout)


if __name__ == '__main__':
    unittest.main()
