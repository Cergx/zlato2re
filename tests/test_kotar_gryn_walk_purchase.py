"""Verified Gryn purchase inside one --walk session, end to end."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

SNAPSHOT = 'tests/fixtures/gryn_purchase_snapshot.json'


class KotarGrynWalkPurchaseTest(unittest.TestCase):
    def test_walk_route_binds_buys_walks_on_and_rest_rewinds(self):
        tmpdir = tempfile.mkdtemp(prefix='walk-trade-', dir=str(ROOT / 'runs'))
        save_rel = (Path(tmpdir).relative_to(ROOT)
                    / 'walk-post-axe.sav.json').as_posix()
        script = '\n'.join([
            # Pre-input bind in walk mode stays refused (identity first).
            'trade-bind ' + SNAPSHOT,
            'open', 'choose 1', 'choose 1', 'choose 1',
            'exit-select tg_exit_L1_2.scr 28 2935',
            'go L1_2.P388_Kojemyaka',
            'open', 'choose 2', 'choose 1',
            'trade-bind ' + SNAPSHOT,
            'trade-quote 325',
            'trade-buy 325',
            'trade-state',
            'inventory',
            'go L0.P741_priest1',
            'inventory',
            'save ' + save_rel,
            'restart',
            'trade-state',
            'inventory',
            'quit', '',
        ]).encode('utf-8')
        try:
            child = subprocess.run(
                [sys.executable, '-B', '-m', 'replay.placed_terminal',
                 '--walk', '--level', 'l1_3', '--x', '284', '--y', '68'],
                input=script, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, cwd=str(ROOT), timeout=600)
            out = child.stdout
            self.assertEqual(child.returncode, 0, child.stderr[-2000:])
            self.assertNotIn(b'Traceback', child.stderr)

            # Early bind refused; the closed-boundary bind succeeds.
            self.assertEqual(out.count(b'Refused: trade bind failed'), 1)
            self.assertIn(b'trade bind failed: trade snapshot is not the '
                          b'bounded L1_2 Gryn purchase capture', out)
            self.assertIn(b'Exit handoff: L1_2 entry=L1_2_e_L1_3 x=309 y=51 '
                          b'direction=3', out)
            self.assertIn(b'Arrived: speaker=L1_2.P388_Kojemyaka', out)
            self.assertIn(b'Page 5946 (L1_2.P388_Kojemyaka)', out)
            self.assertEqual(out.count(
                b'Bound captured Gryn ledger: revision=0 '
                b'merchant=L1_2.P388_Kojemyaka buyer_wallet=1000 '
                b'seller_wallet=822.'), 1)

            # Purchase through the existing quote/buy checks.
            self.assertIn(b'unit_price=280 total=280 Hero_wallet=1000', out)
            self.assertIn(b'instance=325 ref=491 x1 for 280', out)
            self.assertIn(b'Wallets: Hero 1000->720; Gryn 822->1102.', out)
            self.assertIn(b'Hero owner=171 wallet=720', out)
            self.assertIn(b'Gryn owner=138 wallet=1102', out)

            # Hero preserved through the purchase and continued walking:
            # money 720 and bracelet in both inventories, axe row twice.
            self.assertEqual(
                out.count(b'  kind=18 reference=812 amount=720'), 2)
            self.assertEqual(
                out.count(b'  kind=25 reference=1019 amount=1'), 2)
            self.assertEqual(
                out.count(b'reference=491 amount=1 raw_flags='), 2)
            purchase_at = out.index(b'instance=325 ref=491 x1 for 280')
            priest_at = out.index(b'Arrived: speaker=L0.P741_priest1')
            self.assertGreater(priest_at, purchase_at)

            # Trade checkpoint save refuses in walk mode; no file written.
            save_refusal = (b'Refused: trade-purchase checkpoint cannot be '
                            b'saved from a walking session')
            self.assertEqual(out.count(save_refusal), 1)
            self.assertFalse((ROOT / save_rel).exists())
            refusal_at = out.index(save_refusal)
            self.assertGreater(refusal_at, priest_at)

            # Restart rewinds the ledger to revision 0 / baseline wallets
            # and discards live progress: no earned Hero owner remains
            # until one is earned again, while the market shows the
            # baseline wallets and both captured instances with Gryn.
            after_refusal = out.index(b'Hero owner=171 wallet=1000',
                                      refusal_at)
            self.assertGreater(after_refusal, refusal_at)
            tail = out[refusal_at:]
            self.assertIn(b'revision=0 merchant=L1_2.P388_Kojemyaka', tail)
            self.assertIn(b'wallet=822 inventory=70/70 '
                          b'known=316@812 x822,324@491 x1,325@491 x1', tail)
            self.assertIn(b'Inventory unavailable: no earned or restored '
                          b'Hero owner exists', tail)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
