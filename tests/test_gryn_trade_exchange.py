"""Captured Gryn quote and ordinary session-only purchase acceptance."""
from dataclasses import replace
import io
import pathlib
import sys
import unittest
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.trade_snapshot import TradeSnapshot, TradeSnapshotError  # noqa: E402
from placed_terminal import PlacedTerminalSession  # noqa: E402

FIXTURE = ROOT / 'tests' / 'fixtures' / 'gryn_purchase_snapshot.json'
PREVIEW = {
    'person_id': 'L1_2.P388_Kojemyaka',
    'position': [238, 266],
    'inventory_reference': 'inv008_weapon_trader',
    'rows': [{'item_reference': 491, 'id': 'AXE_2_1_1'}],
}


def _snapshot():
    return TradeSnapshot.from_path(FIXTURE)


class GrynTradeExchangeTest(unittest.TestCase):
    def test_captured_instance_quotes_at_retained_280_control(self):
        snapshot = _snapshot()
        quote = snapshot.quote(PREVIEW, 325)
        self.assertEqual((quote.instance_id, quote.reference, quote.quantity),
                         (325, 491, 1))
        self.assertEqual((quote.unit_price, quote.total, quote.buyer_money),
                         (280, 280, 1000))

    def test_only_exact_current_instance_and_merchant_preview_are_priceable(self):
        snapshot = _snapshot()
        baseline = snapshot.state()
        modified = snapshot.quote(PREVIEW, 324)
        self.assertEqual((modified.unit_price, modified.total,
                          modified.buyer_money), (855, 855, 1000))
        wrong_person = dict(PREVIEW, person_id='L1_2.P999')
        with self.assertRaises(TradeSnapshotError):
            snapshot.quote(wrong_person, 325)
        wrong_row = dict(PREVIEW, rows=[{'item_reference': 1019}])
        with self.assertRaises(TradeSnapshotError):
            snapshot.quote(wrong_row, 325)
        self.assertEqual(snapshot.state(), baseline)

    def test_purchase_moves_exact_instance_and_both_wallets_atomically(self):
        snapshot = _snapshot()
        original = snapshot.state()
        updated, receipt = snapshot.buy(PREVIEW, 325)
        self.assertEqual(receipt, {
            'revision': 1, 'instance_id': 325, 'reference': 491,
            'quantity': 1, 'unit_price': 280, 'total': 280,
            'buyer_before': 1000, 'buyer_after': 720,
            'seller_before': 822, 'seller_after': 1102,
        })
        self.assertIn(325, updated.buyer.inventory_ids)
        self.assertNotIn(325, updated.seller.inventory_ids)
        self.assertIn(324, updated.seller.inventory_ids)
        self.assertEqual(updated.buyer.reference_counts(),
                         {812: 720, 1019: 1, 491: 1})
        self.assertEqual(updated.seller.reference_counts(),
                         {812: 1102, 491: 1})
        self.assertEqual(snapshot.state(), original)
        with self.assertRaises(TradeSnapshotError):
            updated.buy(PREVIEW, 325)
        poor = replace(snapshot, buyer=replace(snapshot.buyer, money=279))
        with self.assertRaises(TradeSnapshotError):
            poor.buy(PREVIEW, 325)
        full = replace(snapshot, buyer=replace(snapshot.buyer, capacity=2))
        with self.assertRaises(TradeSnapshotError):
            full.buy(PREVIEW, 325)
        self.assertEqual(snapshot.state(), original)

    def test_sell_back_at_counter_price_moves_instance_and_wallets(self):
        snapshot = _snapshot()
        # Not buyer-owned yet.
        with self.assertRaises(TradeSnapshotError):
            snapshot.sell(PREVIEW, 325)
        bought, _receipt = snapshot.buy(PREVIEW, 325)
        quote = bought.sell_quote(PREVIEW, 325)
        # Live counter-price: plain axe base 112 sold back for 44.
        self.assertEqual((quote.unit_price, quote.total), (44, 44))
        updated, receipt = bought.sell(PREVIEW, 325)
        self.assertEqual(receipt, {
            'direction': 'sell',
            'revision': 2, 'instance_id': 325, 'reference': 491,
            'quantity': 1, 'unit_price': 44, 'total': 44,
            'buyer_before': 720, 'buyer_after': 764,
            'seller_before': 1102, 'seller_after': 1058,
        })
        self.assertIn(325, updated.seller.inventory_ids)
        self.assertNotIn(325, updated.buyer.inventory_ids)
        self.assertEqual(updated.buyer.reference_counts(), {812: 764, 1019: 1})
        self.assertEqual(updated.seller.reference_counts(), {812: 1058, 491: 2})
        # Selling again refuses; a seller too poor for the quote refuses.
        with self.assertRaises(TradeSnapshotError):
            updated.sell(PREVIEW, 325)
        poor_seller = replace(bought, seller=replace(bought.seller, money=43))
        with self.assertRaises(TradeSnapshotError):
            poor_seller.sell(PREVIEW, 325)
        self.assertEqual(bought.buyer.money, 720)
        # The sell receipt survives the checkpoint market codec validation.
        from replay.placed_checkpoint import _trade_market_block
        _shaped, clean = _trade_market_block(updated, receipt)
        self.assertEqual(clean['direction'], 'sell')
        self.assertEqual((clean['buyer_after'], clean['seller_after']),
                         (764, 1058))

    def test_terminal_command_transfers_and_refuses_checkpoint_persistence(self):
        session = PlacedTerminalSession(
            level='l1_2', target=(238, 266), area_key='RL_5')
        session.attach_trade_snapshot(_snapshot())
        checkpoint = ROOT / 'runs' / ('gryn-trade-no-write-' + uuid.uuid4().hex + '.sav')
        self.assertFalse(checkpoint.exists())
        out = io.StringIO()
        code = session.run(stdin=io.StringIO(
            'choose 2\nchoose 1\ntrade-quote 325\ntrade-quote 324\n'
            'save %s\n'
            'trade-buy 325\ntrade-state\ninventory\ntrade-buy 325\n'
            'trade-sell 325\ntrade-state\ninventory\n'
            'load %s\nquit\n'
            % (checkpoint.relative_to(ROOT), checkpoint.relative_to(ROOT))),
            stdout=out)
        text = out.getvalue()
        self.assertEqual(code, 0, text)
        self.assertIn('unit_price=280 total=280 Hero_wallet=1000', text)
        self.assertIn('instance=325 ref=491 x1 for 280', text)
        self.assertIn('Hero 1000->720; Gryn 822->1102', text)
        self.assertIn('instance=325 ref=491 x1 price=280', text)
        self.assertIn('Hero owner=171 wallet=720 inventory=3/10', text)
        self.assertIn('Gryn owner=138 wallet=1102 inventory=69/70', text)
        self.assertIn('unit_price=855 total=855 Hero_wallet=1000', text)
        self.assertIn('Refused: trade purchase failed', text)
        self.assertIn('session-only and cannot be checkpointed', text)
        self.assertIn('session-only and cannot be checkpoint-loaded', text)
        self.assertFalse(checkpoint.exists())
        self.assertIn('instance=325 ref=491 x1 for 44', text)
        self.assertIn('Hero 720->764; Gryn 1102->1058', text)
        self.assertIn('Hero owner=171 wallet=764 inventory=2/10', text)
        self.assertEqual(session._trade_owner_reference_counts(session.hero_owner),
                         {812: 764, 1019: 1})
        self.assertNotIn(325, session.trade_market.buyer.inventory_ids)
        self.assertIn(325, session.trade_market.seller.inventory_ids)
        self.assertIn(324, session.trade_market.seller.inventory_ids)
        self.assertEqual((session.trade_market.buyer.money,
                          session.trade_market.seller.money), (764, 1058))
        self.assertEqual(session.trade_market.revision, 2)
        self.assertIsNotNone(session.trade_receipt)
        session.restart(open_page=False)
        self.assertEqual(session.trade_market.revision, 0)
        self.assertEqual((session.trade_market.buyer.money,
                          session.trade_market.seller.money), (1000, 822))
        self.assertIsNone(session.trade_receipt)
        self.assertIsNone(session.trade_preview)
        self.assertIsNone(session.hero_owner)
        self.assertIn(325, session.trade_market.seller.inventory_ids)
        self.assertNotIn(325, session.trade_market.buyer.inventory_ids)
        self.assertFalse(checkpoint.exists())


if __name__ == '__main__':
    unittest.main()
