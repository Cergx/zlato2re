"""Two captured Gryn instances: prices, the 324 purchase, funds refusal."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

SNAPSHOT = 'tests/fixtures/gryn_purchase_snapshot.json'
PREFIX = [
    'choose 1', 'choose 1', 'choose 1',          # Kotar farewell close
    'travel l1_2 tg_exit_L1_2.scr',
    'speaker 238 266',                            # Gryn entry 1321/5945
    'choose 2',                                   # -> 5946
    'choose 1',                                   # close + panel: auto-bind
    'trade-quote 325',
    'trade-quote 324',
]


def _run(extra_lines):
    script = ('\n'.join(PREFIX + extra_lines + ['quit', '']) + '\n')
    return subprocess.run(
        [sys.executable, '-B', '-m', 'replay.placed_terminal',
         '--level', 'l1_3', '--x', '284', '--y', '68',
         '--trade-snapshot', SNAPSHOT],
        input=script.encode('ascii'), stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, cwd=str(ROOT), timeout=300)


def _trade_state_blocks(out):
    return [segment.split(b'\nsession>')[0].split(b'\nreply>')[0]
            for segment in out.split(b'Trade ledger (')[1:]]


class GrynTwoInstanceTradeTest(unittest.TestCase):
    def test_panel_prices_both_instances(self):
        proc = _run(['trade-state', 'quit'][:-1])
        out = proc.stdout
        self.assertEqual(proc.returncode, 0, proc.stderr[-2000:])
        self.assertIn(b'Bound captured Gryn ledger: revision=0', out)
        self.assertIn(b'unit_price=280 total=280 Hero_wallet=1000', out)
        self.assertIn(b'unit_price=855 total=855 Hero_wallet=1000', out)

    def test_buying_modified_324_moves_it_and_both_wallets(self):
        proc = _run(['trade-buy 324', 'trade-state', 'inventory'])
        out = proc.stdout
        self.assertEqual(proc.returncode, 0, proc.stderr[-2000:])
        self.assertIn(b'unit_price=855 total=855 Hero_wallet=1000', out)
        self.assertIn(b'instance=324 ref=491 x1 for 855', out)
        self.assertIn(b'Wallets: Hero 1000->145; Gryn 822->1677.', out)
        self.assertIn(b'Hero owner=171 wallet=145 inventory=3/10 '
                      b'ids=432,433,324', out)
        self.assertIn(b'Gryn owner=138 wallet=1677 inventory=69/70 '
                      b'known=316@812 x1677,325@491 x1', out)
        self.assertEqual(
            out.count(b'  kind=18 reference=812 amount=145'), 1)
        self.assertEqual(
            out.count(b'reference=491 amount=1 raw_flags='), 1)

    def test_buying_325_first_refuses_324_for_funds_unchanged(self):
        proc = _run(['trade-buy 325', 'trade-state',
                     'trade-buy 324', 'trade-state', 'inventory'])
        out = proc.stdout
        self.assertEqual(proc.returncode, 0, proc.stderr[-2000:])
        self.assertIn(b'instance=325 ref=491 x1 for 280', out)
        self.assertIn(b'Wallets: Hero 1000->720; Gryn 822->1102.', out)
        self.assertIn(b'unit_price=855 total=855 Hero_wallet=1000', out)
        self.assertEqual(out.count(
            b'Refused: trade purchase failed: buyer wallet is '
            b'insufficient'), 1)
        blocks = _trade_state_blocks(out)
        self.assertEqual(len(blocks), 2)
        self.assertEqual(blocks[0], blocks[1])
        self.assertIn(b'Hero owner=171 wallet=720 inventory=3/10 '
                      b'ids=432,433,325', blocks[0])
        self.assertIn(b'known=316@812 x1102,324@491 x1', blocks[0])
        self.assertEqual(
            out.count(b'  kind=18 reference=812 amount=720'), 1)

    def test_selling_325_back_returns_it_at_counter_price(self):
        proc = _run(['trade-buy 325', 'trade-sell 325', 'trade-state',
                     'inventory'])
        out = proc.stdout
        self.assertEqual(proc.returncode, 0, proc.stderr[-2000:])
        self.assertIn(b'instance=325 ref=491 x1 for 280', out)
        self.assertIn(b'PORT_ONLY captured Gryn sale: instance=325 '
                      b'ref=491 x1 for 44.', out)
        self.assertIn(b'Wallets: Hero 720->764; Gryn 1102->1058.', out)
        self.assertIn(b'revision=2', out)
        self.assertIn(b'Hero owner=171 wallet=764 inventory=2/10 '
                      b'ids=432,433', out)
        self.assertIn(b'Gryn owner=138 wallet=1058 inventory=70/70 '
                      b'known=316@812 x1058,324@491 x1,325@491 x1', out)


if __name__ == '__main__':
    unittest.main()
