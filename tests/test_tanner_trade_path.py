"""Tanner (d388) trade-panel path tests: 2195->5945->5946->4456+TRADE.

Zero-var walk; the close at (5946,4456) carries the trade-panel
policy request (effect 'trade-panel'). Live target: Kuznets Gryn at
l1_2 (238,266); needs the l1_3->l1_2 trip (exit map open).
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


class TannerTradeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = (os.fspath(resolve_host_path('authoritative_zlato2'))
                + '\\Data')
        member = ('scripts\\dialogs\\l1_1\\l1_2.p388_kojemyaka.d388.age.cs')
        cls.nodes = read_cs(Pak(os.path.join(base, 'scripts.pak'))
                            .read(member))['nodes']

    def test_entry(self):
        result = _run(self.nodes, 0, -1)
        self.assertEqual((result['phrase_key'], result['reply_keys']),
                         (2195, (2196, 16308, 5945)))

    def test_trade_branch(self):
        result = _run(self.nodes, 2195, 5945)
        self.assertEqual((result['phrase_key'], result['reply_keys']),
                         (5946, (4456,)))

    def test_close_carries_trade_panel(self):
        result = _run(self.nodes, 5946, 4456)
        self.assertTrue(result['close_requested'])
        effects = [command.get('effect')
                   for command in result['policy_commands']]
        self.assertIn('trade-panel', effects)


if __name__ == '__main__':
    unittest.main()
