"""Walk checkpoint carrying the purchased Gryn ledger across processes."""
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

SNAPSHOT = 'tests/fixtures/gryn_purchase_snapshot.json'


def _run_child(argv, script_lines, timeout=600):
    script = ('\n'.join(script_lines) + '\n').encode('utf-8')
    return subprocess.run(
        [sys.executable, '-B', '-m', 'replay.placed_terminal'] + argv,
        input=script, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=str(ROOT), timeout=timeout)


def _trade_state_blocks(out):
    blocks = []
    for segment in out.split(b'Trade ledger (')[1:]:
        blocks.append(segment.split(b'\nsession>')[0]
                      .split(b'\nreply>')[0])
    return blocks


class KotarGrynWalkTradeCheckpointTest(unittest.TestCase):
    def test_purchased_ledger_and_position_survive_fresh_process(self):
        tmpdir = tempfile.mkdtemp(prefix='walk-trade-ckpt-',
                                  dir=str(ROOT / 'runs'))
        save_rel = (Path(tmpdir).relative_to(ROOT)
                    / 'walk-post-axe.sav.json').as_posix()
        save2_rel = (Path(tmpdir).relative_to(ROOT)
                     / 'walk-post-sale.sav.json').as_posix()
        try:
            # Writer: --walk from Kotar, buy at Gryn, walk to the priest, save.
            writer = _run_child(
                ['--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--trade-snapshot', SNAPSHOT],
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-select tg_exit_L1_2.scr 28 2935',
                 'go L1_2.P388_Kojemyaka',
                 'open', 'trade-quote 325', 'choose 2', 'choose 1',
                 'trade-quote 325',
                 'trade-buy 325',
                 'go L0.P741_priest1',
                 'save ' + save_rel,
                 'quit'])
            wout = writer.stdout
            self.assertEqual(writer.returncode, 0, writer.stderr[-2000:])
            self.assertEqual(wout.count(b'no captured trade snapshot is loaded'), 1)
            self.assertIn(b'Bound captured Gryn ledger: revision=0 '
                          b'merchant=L1_2.P388_Kojemyaka buyer_wallet=1000 '
                          b'seller_wallet=822.', wout)
            self.assertIn(b'unit_price=280 total=280 Hero_wallet=1000', wout)
            self.assertIn(b'Wallets: Hero 1000->720; Gryn 822->1102.', wout)
            endpoint = re.search(
                rb'Arrived: speaker=L0\.P741_priest1 source=\d+,\d+ '
                rb'endpoint=(\d+),(\d+) steps=\d+', wout)
            self.assertIsNotNone(endpoint, wout[-2000:])
            ex, ey = endpoint.group(1), endpoint.group(2)
            save_path = ROOT / save_rel
            self.assertTrue(save_path.exists())
            first_bytes = save_path.read_bytes()
            first_sha = hashlib.sha256(first_bytes).hexdigest()

            # Reader: fresh process, checkpoint-only --walk launch.
            reader = _run_child(
                ['--walk', '--resume-checkpoint', save_rel],
                ['map', 'inspect', 'inventory', 'quest-requests',
                 'trade-state',
                 'go L1_2.P388_Kojemyaka',
                 'open', 'choose 2', 'choose 1',
                 'trade-state', 'trade-quote 325', 'trade-buy 325',
                 'trade-state',
                 'go L0.P741_priest1',
                 'inventory',
                 'open', 'choose 1',
                 'go L1_2.P388_Kojemyaka',
                 'open', 'choose 2', 'choose 1',
                 'trade-sell 325',
                 'save ' + save2_rel,
                 'restart',
                 'map',
                 'quit'])
            rout = reader.stdout
            self.assertEqual(reader.returncode, 0, reader.stderr[-2000:])
            self.assertNotIn(b'Traceback', reader.stderr)

            # Map and exact position restored at the priest.
            self.assertIn(b'Walker: x=' + ex + b' y=' + ey, rout)
            self.assertIn(b'nearest=L0.P741_priest1@289,59', rout)
            self.assertIn(b'Map: level=l1_2 center=' + ex + b',' + ey, rout)

            # Quest, bracelet, axe and wallets restored.
            self.assertIn(b'L1_Svetlograd_s1_MainQuest', rout)
            self.assertIn(b'RS_StageEnable', rout)
            self.assertEqual(
                rout.count(b'  kind=18 reference=812 amount=720'), 2)
            self.assertEqual(
                rout.count(b'  kind=25 reference=1019 amount=1'), 2)
            self.assertEqual(
                rout.count(b'reference=491 amount=1 raw_flags='), 2)
            self.assertEqual(rout.count(b'no longer seller-owned'), 2)
            # Exactly one seller-row mention: the post-sale transfer line
            # (the bought axe is seller-owned again after trade-sell).
            self.assertEqual(rout.count(b'325@491'), 1)

            # First action at the priest after load: packaged page 5224,
            # its single authored reply 568 (*уйти*) closes the delivery.
            self.assertIn(b'Page 5224 (L0.P741_priest1)', rout)
            self.assertIn('Удачного пути тебе, послушник.'.encode('utf-8'),
                          rout)
            self.assertIn(b'Replies: 568', rout)
            self.assertIn(b'Choice 1 -> reply 568.', rout)
            self.assertIn(
                b'Closed without a page (closed_without_page); '
                b'the shared delivery is retired.', rout)

            # Walking continued in the reader: to Gryn, trade close, refuse,
            # then back to the priest.
            self.assertIn(b'Arrived: speaker=L1_2.P388_Kojemyaka', rout)
            self.assertIn(b'Page 5946 (L1_2.P388_Kojemyaka)', rout)
            self.assertIn(b'Arrived: speaker=L0.P741_priest1', rout)

            # Ledger identical before and after the refused repeat purchase.
            blocks = _trade_state_blocks(rout)
            self.assertEqual(len(blocks), 3)
            self.assertEqual(blocks[0], blocks[1])
            self.assertEqual(blocks[1], blocks[2])
            self.assertIn(b'revision=1 merchant=L1_2.P388_Kojemyaka',
                          blocks[0])
            self.assertIn(b'Hero owner=171 wallet=720', blocks[0])
            self.assertIn(b'Gryn owner=138 wallet=1102', blocks[0])
            self.assertIn(b'known=316@812 x1102,324@491 x1', blocks[0])

            # Restart after resume returns to the destination entry start
            # in the reader's own l1_2 scene, never the writer's l1_3 origin.
            self.assertIn(b'Walker: x=3714 y=463 cell=309,51', rout)
            self.assertIn(b'Map: level=l1_2 center=3714,463', rout)

            # Sell-back at the counter-price, then checkpointed at Gryn.
            self.assertIn(b'instance=325 ref=491 x1 for 44', rout)
            self.assertIn(b'Hero 720->764; Gryn 1102->1058', rout)
            self.assertTrue((ROOT / save2_rel).exists())

            # Fresh process resumes the post-sale ledger at Gryn.
            seller = _run_child(
                ['--walk', '--resume-checkpoint', save2_rel],
                ['trade-state', 'map', 'quit'])
            self.assertEqual(seller.returncode, 0, seller.stderr[-2000:])
            sout = seller.stdout
            self.assertIn(b'revision=2', sout)
            self.assertIn(b'Hero owner=171 wallet=764', sout)
            self.assertIn(b'Gryn owner=138 wallet=1058', sout)
            self.assertIn(b'325@491 x1', sout)
            self.assertIn(b'nearest=L1_2.P388_Kojemyaka@238,266', sout)

            # The reader did not rewrite the checkpoint.
            self.assertEqual(hashlib.sha256(save_path.read_bytes())
                             .hexdigest(), first_sha)

            # Tamper control: truncated document refuses before publication.
            truncated_rel = (Path(tmpdir).relative_to(ROOT)
                             / 'tamper-truncated.sav.json').as_posix()
            (ROOT / truncated_rel).write_bytes(first_bytes[:-1])
            tampered = _run_child(
                ['--walk', '--resume-checkpoint', truncated_rel], ['quit\n'])
            self.assertEqual(tampered.returncode, 2)
            self.assertIn(b'refused resume', tampered.stderr)
            self.assertNotIn(b'Walker:', tampered.stdout)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
