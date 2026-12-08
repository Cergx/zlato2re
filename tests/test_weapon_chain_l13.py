"""Pinned weapon-quest chain (l1_3): Dragosh -> Kotar -> Dragosh -> warehouse.

Every page below was evaluated against the packaged graphs and matches
the live slot0 scene (Kotar povtor=1/GetWeapon=0 gives 12803+12826 exactly).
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


class TestWeaponChain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d382 = _graph('scripts\\dialogs\\l1_1\\l1_2.p382_weaponary_leader.d382.age.cs')
        cls.d1 = _graph('scripts\\dialogs\\l1_1\\l1_3.p1_kotar.d1.age.cs')
        cls.d618 = _graph('scripts\\dialogs\\l1_1\\l1.p618_svet_1zav.d618.age.cs')

    def test_dragosh_entry(self):
        r = evaluate_supported_dialogue(
            self.d382, {'LastPhrase': 0, 'LastAnswer': -1,
                        'L1_Svetlograd_n1_GetWeapon': 0,
                        'Weaponary_Leader_povtor': 0},
            person_parameters=dict(PP))
        self.assertEqual((r['phrase_key'], r['reply_keys']), (2033, (2034, 2036)))

    def test_paper_request_sets_gw1(self):
        r = evaluate_supported_dialogue(
            self.d382, {'LastPhrase': 274, 'LastAnswer': 2043,
                        'L1_Svetlograd_n1_GetWeapon': 0,
                        'Weaponary_Leader_povtor': 0, 'intel': 10},
            person_parameters=dict(PP))
        self.assertTrue(r['close_requested'])
        self.assertIn(('L1_Svetlograd_n1_GetWeapon', 1.0), r['state_writes'])

    def test_first_revisit_asks_for_paper(self):
        r = evaluate_supported_dialogue(
            self.d382, {'LastPhrase': 0, 'LastAnswer': -1,
                        'L1_Svetlograd_n1_GetWeapon': 1,
                        'Weaponary_Leader_povtor': 0},
            person_parameters=dict(PP), item_counts={'QST_1_0_1': 0})
        self.assertEqual((r['phrase_key'], r['reply_keys']), (2055, (924,)))

    def test_kotar_grants_paper(self):
        r = evaluate_supported_dialogue(
            self.d1, {'LastPhrase': 12803, 'LastAnswer': 12829,
                      'L1_Svetlograd_n1_GetWeapon': 1, 'Kotar_povtor': 1,
                      'L23_IvlisHome_HelpIvlis': 0},
            person_parameters=dict(PP))
        self.assertEqual((r['phrase_key'], r['reply_keys']), (12991, (12932,)))
        self.assertIn(('L1_Svetlograd_n1_GetWeapon', 2.0), r['state_writes'])
        self.assertEqual(len(r['item_commands']), 1)

    def test_handover_sets_gw3(self):
        r = evaluate_supported_dialogue(
            self.d382, {'LastPhrase': 163, 'LastAnswer': 254,
                        'L1_Svetlograd_n1_GetWeapon': 2,
                        'Weaponary_Leader_povtor': 1},
            person_parameters=dict(PP), item_counts={'QST_1_0_1': 1})
        self.assertEqual(r['phrase_key'], 2059)
        self.assertIn(('L1_Svetlograd_n1_GetWeapon', 3.0), r['state_writes'])

    def test_warehouse_grants_bow_and_xp(self):
        r = evaluate_supported_dialogue(
            self.d618, {'LastPhrase': 2117, 'LastAnswer': 2075,
                        'L1_Svetlograd_n1_GetWeapon': 3, 'item': 1, 'intel': 10},
            person_parameters=dict(PP), item_counts={'QST_1_0_1': 1})
        self.assertTrue(r['close_requested'])
        self.assertIn(('L1_Svetlograd_n1_GetWeapon', 4.0), r['state_writes'])
        cmds = {(x['command_id'], x.get('reference', x.get('amount')))
                for x in r['deferred_commands']}
        self.assertIn((0x07000001, 'armor'), cmds)      # stage armor_4
        self.assertIn((0x07000000, 'armor'), cmds)      # complete armor
        self.assertIn((0x04000005, 40), cmds)           # +40 XP

    def test_post_quest_farewell_and_loop(self):
        r = evaluate_supported_dialogue(
            self.d382, {'LastPhrase': 0, 'LastAnswer': -1,
                        'L1_Svetlograd_n1_GetWeapon': 4,
                        'Weaponary_Leader_povtor': 1},
            person_parameters=dict(PP), item_counts={'QST_1_0_1': 1})
        self.assertEqual((r['phrase_key'], r['reply_keys']), (2060, (1590,)))
        r = evaluate_supported_dialogue(
            self.d382, {'LastPhrase': 0, 'LastAnswer': -1,
                        'L1_Svetlograd_n1_GetWeapon': 4,
                        'Weaponary_Leader_povtor': 2},
            person_parameters=dict(PP), item_counts={'QST_1_0_1': 1})
        self.assertEqual((r['phrase_key'], r['reply_keys']), (170, (184,)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
