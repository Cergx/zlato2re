"""Pinned generic dialogues (l1_3): d244 random table + d14 loop.

d244: each leave re-rolls uni_guard_povtor=RANDOM[0,16]; entry maps the
draw to 1 of 17 greetings (escalating rudeness); the rudest escalates.
d14: pv0 entry offers the chain or an early leave (sets pv1); pv1 loops.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'replay'))

from automation.host_paths import resolve_host_path
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.cs_reader import read_cs
from replay.pak_reader import Pak

VARIANTS = {0: 9924, 1: 9926, 2: 9927, 3: 9928, 4: 927, 5: 3791, 6: 10396,
            7: 10397, 8: 10398, 9: 10399, 10: 10864, 11: 6140, 12: 10401,
            13: 10402, 14: 5209, 15: 10404, 16: 10405}


def _graph(member):
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    raw = Pak(os.path.join(base, 'scripts.pak')).read(member)
    return read_cs(raw)['nodes']


class TestGenericDialogues(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d244 = _graph('scripts\\dialogs\\l81.posilatel.d244.age.cs')
        cls.d14 = _graph('scripts\\dialogs\\zlato_czen_1\\l1_2.p134_svetlograd_guardian.d14.age.cs')

    def test_leave_rerolls_greeting(self):
        r = evaluate_supported_dialogue(
            self.d244, {'LastPhrase': 9924, 'LastAnswer': 568},
            random_seed=1000)
        writes = dict(r['state_writes'])
        self.assertTrue(r['close_requested'])
        self.assertIn('uni_guard_povtor', writes)
        self.assertNotEqual(writes['uni_guard_povtor'], 0.0)

    def test_all_seventeen_variants(self):
        for draw, phrase in VARIANTS.items():
            with self.subTest(draw=draw):
                r = evaluate_supported_dialogue(
                    self.d244, {'LastPhrase': 0, 'LastAnswer': -1,
                                'uni_guard_povtor': draw})
                self.assertEqual(r['phrase_key'], phrase)

    def test_rudest_variant_escalates(self):
        r = evaluate_supported_dialogue(
            self.d244, {'LastPhrase': 10405, 'LastAnswer': 2420,
                        'uni_guard_povtor': 16},
            random_seed=1000)
        self.assertEqual((r['phrase_key'], r['reply_keys']), (10406, (11337,)))

    def test_d14_chain_and_early_leave(self):
        r = evaluate_supported_dialogue(
            self.d14, {'LastPhrase': 0, 'LastAnswer': -1,
                       'L1_Temple_guard_povtor': 0,
                       'L23_IvlisHome_HelpIvlis': 0},
            random_seed=1000)
        self.assertEqual((r['phrase_key'], r['reply_keys']),
                         (12024, (12025, 568)))
        r = evaluate_supported_dialogue(
            self.d14, {'LastPhrase': 12024, 'LastAnswer': 568,
                       'L1_Temple_guard_povtor': 0,
                       'L23_IvlisHome_HelpIvlis': 0},
            random_seed=1000)
        self.assertTrue(r['close_requested'])
        self.assertIn(('L1_Temple_guard_povtor', 1.0), r['state_writes'])

    def test_d14_revisit_loops(self):
        r = evaluate_supported_dialogue(
            self.d14, {'LastPhrase': 0, 'LastAnswer': -1,
                       'L1_Temple_guard_povtor': 1,
                       'L23_IvlisHome_HelpIvlis': 0},
            random_seed=1000)
        self.assertEqual((r['phrase_key'], r['reply_keys']), (12023, (7287,)))
        r = evaluate_supported_dialogue(
            self.d14, {'LastPhrase': 12023, 'LastAnswer': 7287,
                       'L1_Temple_guard_povtor': 1,
                       'L23_IvlisHome_HelpIvlis': 0},
            random_seed=1000)
        self.assertTrue(r['close_requested'])
        self.assertEqual(r['state_writes'], ())


if __name__ == '__main__':
    unittest.main(verbosity=2)
