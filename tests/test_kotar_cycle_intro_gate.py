"""Pinned Kotar cycle, intro join, Marvia gate and rouge theft.

Kotar smalltalk cycles pv1 -> pv2 -> pv3 -> pv1; the paper option rides
every pv at gw1. The intro joins both branches at 13699 (quest start).
The Marvia gate consumes the bracelet and flips two triggers. The rouge
steals the bracelet and despawns.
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

PP = {'INTELLIGENCE': 10}


def _graph(member):
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    raw = Pak(os.path.join(base, 'scripts.pak')).read(member)
    return read_cs(raw)['nodes']


class TestKotarCycleIntroGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d1 = _graph('scripts\\dialogs\\l1_1\\l1_3.p1_kotar.d1.age.cs')
        cls.gate = _graph('scripts\\dialogs\\zlato_czen_1\\marvia_enter.age.cs')
        cls.rouge = _graph('scripts\\dialogs\\rouge_action.age.cs')

    def _d1(self, phrase, answer, gw=0, pv=1, **extra):
        st = {'LastPhrase': phrase, 'LastAnswer': answer,
              'L1_Svetlograd_n1_GetWeapon': gw, 'Kotar_povtor': pv}
        st.update(extra)
        for _ in range(10):
            try:
                return evaluate_supported_dialogue(
                    self.d1, st, person_parameters=dict(PP))
            except Exception as exc:
                import re
                hit = re.search(r"'([A-Za-z0-9_]+)'", str(exc))
                if hit is None:
                    raise
                st[hit.group(1)] = 0
        raise AssertionError('seed loop did not converge')

    def test_cycle_pv1_to_pv2(self):
        r = self._d1(0, -1, 0, 1)
        self.assertEqual((r['phrase_key'], r['reply_keys']), (12803, (12826,)))
        r = self._d1(12803, 12826, 0, 1)
        self.assertTrue(r['close_requested'])
        self.assertIn(('Kotar_povtor', 2.0), r['state_writes'])

    def test_cycle_pv2_to_pv3_to_pv1(self):
        r = self._d1(0, -1, 0, 2)
        self.assertEqual((r['phrase_key'], r['reply_keys']), (12989, (13053,)))
        r = self._d1(12989, 13053, 0, 2)
        self.assertIn(('Kotar_povtor', 3.0), r['state_writes'])
        r = self._d1(0, -1, 0, 3)
        self.assertEqual(r['phrase_key'], 12983)
        r = self._d1(12983, 12985, 0, 3)
        self.assertTrue(r['close_requested'])
        self.assertIn(('Kotar_povtor', 1.0), r['state_writes'])

    def test_intro_branches_join_at_start(self):
        r = self._d1(12711, 15021, 0, 1)
        self.assertEqual(r['phrase_key'], 15151)
        r = self._d1(15151, 13699, 0, 1)
        self.assertTrue(r['close_requested'])
        self.assertIn(('L1_Svetlograd_s1_MainQuest', 1.0), r['state_writes'])
        self.assertEqual(r['item_commands'][0]['reference'], 'QST_1_0_51')
        r = self._d1(10869, 12745, 0, 1)
        self.assertEqual((r['phrase_key'], r['reply_keys']), (12746, (13699,)))

    def test_marvia_gate_consumes_bracelet(self):
        r = evaluate_supported_dialogue(
            self.gate, {'LastPhrase': 2139, 'LastAnswer': 2140},
            person_parameters=dict(PP), item_counts={'QST_1_0_51': 1})
        self.assertEqual(r['phrase_key'], 6592)
        self.assertEqual(r['item_commands'][0]['direction'], 'out')
        r = evaluate_supported_dialogue(
            self.gate, {'LastPhrase': 6592, 'LastAnswer': 4456,
                        'QST_1_0_51': 0},
            person_parameters=dict(PP), item_counts={'QST_1_0_51': 0})
        self.assertTrue(r['close_requested'])
        flags = {(x['reference'], x['flag']) for x in r['deferred_commands']}
        self.assertIn(('L21_1_T4_FILLING', 0), flags)
        self.assertIn(('L21_1_T0_into_cave', 1), flags)

    def test_rouge_steals_and_despawns(self):
        r = evaluate_supported_dialogue(
            self.rouge, {'LastPhrase': 300, 'LastAnswer': 4456},
            person_parameters=dict(PP), item_counts={'QST_1_0_51': 1})
        self.assertTrue(r['close_requested'])
        self.assertEqual(r['item_commands'][0]['reference'], 'QST_1_0_51')
        self.assertIn({'command_id': 0x04000006, 'effect': 'del-person',
                       'person': 'L2_1.P50_Burtun'},
                      r['policy_commands'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
