"""Kotar farewell -> l1_2 handoff -> Gryn purchase in one ordinary session."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FIXTURE = 'tests/fixtures/gryn_purchase_snapshot.json'
SCRIPT = [
    'trade-quote 325',           # refused: nothing is bound before the trade boundary
    'choose 1',                  # 16546 -> 12711
    'choose 1',                  # 12711 -> 15151 (reply 15021)
    'choose 1',                  # farewell close: MainQuest + bracelet + quests
    'trade-quote 325',           # refused: closed Kotar edge, no Gryn preview yet
    'quest-requests',
    'inventory',
    'travel l1_2 tg_exit_L1_2.scr',
    'quest-requests',
    'inventory',
    'speaker 238 266',           # Gryn entry 1321/5945
    'choose 2',                  # -> 5946
    'choose 1',                  # close + trade panel: armed ledger auto-binds
    'trade-quote 325',
    'trade-buy 325',
    'trade-state',
    'inventory',
    'quest-requests',
    'quit',
]


class KotarGrynRoutePurchaseTest(unittest.TestCase):
    def test_route_preserves_bundle_and_ends_in_purchase(self):
        proc = subprocess.run(
            [sys.executable, '-B', '-m', 'replay.placed_terminal',
             '--level', 'l1_3', '--x', '284', '--y', '68',
             '--trade-snapshot', FIXTURE],
            input=('\n'.join(SCRIPT) + '\n').encode('ascii'),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=str(ROOT), timeout=180)
        self.assertEqual(proc.returncode, 0, proc.stderr[:2000])
        out = proc.stdout
        self.assertNotIn(b'Traceback', out + proc.stderr)
        ordered = [b'Page 16546', b'Page 12711', b'Page 15151',
                   b'committed L1_Svetlograd_s1_MainQuest=1',
                   b'Travelled to l1_2', b'Page 5946', b'Trade request from',
                   b'Bound captured Gryn ledger',
                   b'unit_price=280 total=280 Hero_wallet=1000',
                   b'instance=325 ref=491 x1 for 280',
                   b'Hero 1000->720; Gryn 822->1102',
                   b'Session closed.']
        positions = [out.index(needle) for needle in ordered]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(out.count(b'no captured trade snapshot is loaded'), 2)
        bound_at = out.index(b'Bound captured Gryn ledger')
        cursor = -1
        for _ in range(2):
            cursor = out.index(b'no captured trade snapshot is loaded',
                               cursor + 1)
            self.assertLess(cursor, bound_at)
        self.assertIn(b'Bound captured Gryn ledger: revision=0 '
                      b'merchant=L1_2.P388_Kojemyaka buyer_wallet=1000 '
                      b'seller_wallet=822.', out)
        self.assertEqual(out.count(b'RS_StorylineEnable'), 3)
        self.assertEqual(out.count(b'RS_StageEnable'), 3)
        self.assertEqual(out.count(b'  kind=25 reference=1019 amount=1'), 3)
        self.assertEqual(out.count(b'  kind=18 reference=812 amount=1000'), 2)
        self.assertEqual(out.count(b'  kind=18 reference=812 amount=720'), 1)
        self.assertIn(b'reference=491 amount=1', out)
        self.assertGreater(out.index(b'reference=491 amount=1'),
                           out.index(b'instance=325 ref=491 x1 for 280'))
        self.assertEqual(
            out.count(b'Hero owner=171 wallet=720 inventory=3/10'), 1)
        self.assertEqual(
            out.count(b'Gryn owner=138 wallet=1102 inventory=69/70'), 1)
        self.assertEqual(out.count(b'ids=432,433,325'), 1)


if __name__ == '__main__':
    unittest.main()
