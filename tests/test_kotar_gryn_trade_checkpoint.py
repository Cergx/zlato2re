"""Post-purchase Gryn checkpoint across a real process boundary."""
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FIXTURE = 'tests/fixtures/gryn_purchase_snapshot.json'
WRITER_SCRIPT = [
    'choose 1',
    'choose 1',
    'choose 1',
    'travel l1_2 tg_exit_L1_2.scr',
    'speaker 238 266',
    'choose 2',
    'choose 1',
    'trade-bind %s' % FIXTURE,
    'trade-quote 325',
    'trade-buy 325',
    'trade-state',
    'save %s',
    'quit',
]
READER_SCRIPT = [
    'save %s',
    'trade-state',
    'inventory',
    'quest-requests',
    'choose 2',
    'choose 1',
    'trade-quote 325',
    'trade-buy 325',
    'trade-state',
    'inventory',
    'quest-requests',
    'save %s',
    'quit',
]


def _run_child(argv, script_lines, timeout=180):
    return subprocess.run(
        [sys.executable, '-B', '-m', 'replay.placed_terminal', *argv],
        input=('\n'.join(script_lines) + '\n').encode('ascii'),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=str(ROOT), timeout=timeout)


class KotarGrynTradeCheckpointTest(unittest.TestCase):
    def test_purchase_checkpoint_survives_fresh_process(self):
        tmpdir = tempfile.mkdtemp(prefix='kotar-gryn-trade-',
                                  dir=str(ROOT / 'runs'))
        self.addCleanup(shutil.rmtree, tmpdir, True)
        first = (Path(tmpdir).relative_to(ROOT) / 'post-axe.sav.json').as_posix()
        resave = (Path(tmpdir).relative_to(ROOT) / 'resumed-resave.sav.json').as_posix()
        refused = (Path(tmpdir).relative_to(ROOT) / 'open-page-refused.sav.json').as_posix()
        writer = _run_child(['--level', 'l1_3', '--x', '284', '--y', '68'],
                            [line % first if '%s' in line else line
                             for line in WRITER_SCRIPT])
        self.assertEqual(writer.returncode, 0, writer.stderr[:2000])
        out = writer.stdout
        self.assertNotIn(b'Traceback', out + writer.stderr)
        self.assertIn(b'instance=325 ref=491 x1 for 280', out)
        self.assertIn(b'post-axe.sav.json', out)
        first_path = ROOT / first
        self.assertTrue(first_path.is_file())
        first_bytes = first_path.read_bytes()
        self.assertGreater(len(first_bytes), 0)
        first_sha = hashlib.sha256(first_bytes).hexdigest()

        reader = _run_child(['--resume-checkpoint', first],
                            [line % (refused if index == 0 else resave)
                             if '%s' in line else line
                             for index, line in enumerate(READER_SCRIPT)])
        self.assertEqual(reader.returncode, 0, reader.stderr[:2000])
        out = reader.stdout
        self.assertNotIn(b'Traceback', out + reader.stderr)
        ordered = [b'L1_2.P388_Kojemyaka',
                   b'Refused: cannot save while a page is open',
                   b'Page 5946', b'Trade request from',
                   b'Refused: trade quote failed: '
                   b'captured instance is no longer seller-owned',
                   b'Refused: trade purchase failed: '
                   b'captured instance is no longer seller-owned',
                   b'Session closed.']
        positions = [out.index(needle) for needle in ordered]
        self.assertEqual(positions, sorted(positions))
        self.assertFalse((ROOT / refused).exists())
        self.assertEqual(
            out.count(b'Hero owner=171 wallet=720 inventory=3/10'), 2)
        self.assertEqual(
            out.count(b'Gryn owner=138 wallet=1102 inventory=69/70'), 2)
        self.assertEqual(out.count(b'ids=432,433,325'), 2)
        self.assertEqual(
            out.count(b'last transfer: instance=325 ref=491 x1 price=280'), 2)
        self.assertEqual(out.count(b'  kind=25 reference=1019 amount=1'), 2)
        self.assertEqual(out.count(b'  kind=18 reference=812 amount=720'), 2)
        self.assertGreaterEqual(out.count(b'reference=491 amount=1'), 2)
        self.assertEqual(out.count(b'RS_StorylineEnable'), 2)
        self.assertEqual(out.count(b'RS_StageEnable'), 2)
        self.assertEqual(out.count(b'L1_Svetlograd_s1_MainQuest=1'), 1)
        self.assertIn(b'resumed-resave.sav.json', out)
        resave_path = ROOT / resave
        self.assertTrue(resave_path.is_file())
        self.assertEqual(hashlib.sha256(resave_path.read_bytes()).hexdigest(),
                         first_sha)

        truncated_rel = (Path(tmpdir).relative_to(ROOT)
                         / 'tamper-truncated.sav.json').as_posix()
        (ROOT / truncated_rel).write_bytes(first_bytes[:-1])
        tampered = _run_child(['--resume-checkpoint', truncated_rel], ['quit\n'])
        self.assertEqual(tampered.returncode, 2)
        self.assertIn(b'refused resume', tampered.stderr)
        self.assertNotIn(b'Page ', tampered.stdout)
        self.assertNotIn(b'Admission', tampered.stdout)

        marker = b'"evaluation_sha256": "'
        digest_at = first_bytes.index(marker) + len(marker)
        flipped = bytearray(first_bytes)
        flipped[digest_at] = ord('0') if flipped[digest_at] != ord('0') else ord('1')
        digested = Path(tmpdir) / 'tamper-digest.sav.json'
        digested.write_bytes(bytes(flipped))
        tampered = _run_child(
            ['--resume-checkpoint', digested.relative_to(ROOT).as_posix()],
            ['quit\n'])
        self.assertEqual(tampered.returncode, 2)
        self.assertIn(b'refused resume', tampered.stderr)
        self.assertNotIn(b'Page ', tampered.stdout)


if __name__ == '__main__':
    unittest.main()
