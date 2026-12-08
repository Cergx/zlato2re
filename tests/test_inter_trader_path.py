"""Inter trader (P662) trade-panel path tests: 10783->10784+TRADE.

Backup live target at l1_2 (155,123): one reply opens the trade
panel (policy effect on the close). Stock oracle: inv019 (118 rows).
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

import os

from automation.host_paths import resolve_host_path
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.cs_reader import read_cs
from replay.pak_reader import Pak


def _run(nodes, last_phrase, last_answer):
    state = {'LastPhrase': last_phrase, 'LastAnswer': last_answer}
    counts = {}
    for _ in range(16):
        try:
            return evaluate_supported_dialogue(
                nodes, dict(state),
                person_parameters={'INTELLIGENCE': 10},
                item_counts=dict(counts))
        except Exception as exc:
            message = str(exc)
            if 'absent state variable' in message:
                state[message.split(chr(39))[1]] = 0
            elif 'no item count source' in message:
                counts[message.split(chr(39))[1]] = 0
            else:
                raise
    raise AssertionError('seed overflow')


class InterTraderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = (os.fspath(resolve_host_path('authoritative_zlato2'))
                + '\\Data')
        member = 'scripts\\dialogs\\l1_1\\l0_inter_traider2.age.cs'
        cls.nodes = read_cs(Pak(os.path.join(base, 'scripts.pak'))
                            .read(member))['nodes']

    def test_stock_identity(self):
        from replay.item_labels import load_item_labels
        from replay.merchant_stock import load_merchant_stock
        stock = load_merchant_stock('inv019_alchemist_trader')
        self.assertEqual(len(stock['rows']), 118)
        pots = [row for row in stock['rows']
                if row['tech'] == 'POT_1_00_1']
        self.assertEqual(len(pots), 1)
        band19 = [row for row in stock['rows']
                  if row['tech'] == 'POT_1_00_2']
        self.assertEqual(len(band19), 1)
        self.assertEqual(band19[0]['nums']['min_level'], 19)
        labels = load_item_labels()
        by_tech = {v['tech']: v['lit'] for v in labels.values()}
        self.assertEqual(by_tech['POT_1_00_1'], 'Настойка "В атаку!"')

    def test_entry(self):
        result = _run(self.nodes, 0, -1)
        self.assertEqual((result['phrase_key'], result['reply_keys']),
                         (10783, (10784,)))

    def test_reply_opens_trade(self):
        result = _run(self.nodes, 10783, 10784)
        self.assertTrue(result['close_requested'])
        effects = [command.get('effect')
                   for command in result['policy_commands']]
        self.assertIn('trade-panel', effects)


if __name__ == '__main__':
    unittest.main()
