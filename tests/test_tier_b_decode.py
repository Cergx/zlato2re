"""Pinned Tier-B rolling-XOR .cs decode (0x59+pos from offset 4).

Six scripts.pak dialogue files are Tier-B; read_cs auto-decodes them
into parseable Tier-A. Node counts below are the proven decode.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'replay'))

from automation.host_paths import resolve_host_path
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.cs_reader import decode_tier_b, read_cs
from replay.pak_reader import Pak

MEMBERS = {
    'scripts\\dialogs\\l2_1\\l2.p588_kor_aferist.d588.age.cs': 1092,
    'scripts\\dialogs\\l6_1\\l29_1.p478_escort_leader.d478.age.cs': 351,
    'scripts\\dialogs\\l6_1\\l6_1.p461_sfinks.d461.age.cs': 780,
    'scripts\\dialogs\\l9_1\\l9.p610_5alivecitizen.d610.age.cs': 135,
    'scripts\\dialogs\\l9_1\\l9_3.p433_docks_ghost.d433.age.cs': 592,
    'scripts\\dialogs\\zlato_czen_1\\l50.p166_varuh.d166.age.cs': 824,
}


class TestTierBDecode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
        cls.pak = Pak(os.path.join(base, 'scripts.pak'))

    def test_decode_opens_with_tag_49(self):
        raw = self.pak.read(
            'scripts\\dialogs\\l6_1\\l6_1.p461_sfinks.d461.age.cs')
        dec = decode_tier_b(raw)
        self.assertEqual(len(dec), len(raw))
        self.assertEqual(dec[4:8], b'\x31\x00\x00\x00')

    def test_all_six_parse_with_proven_counts(self):
        for member, count in MEMBERS.items():
            with self.subTest(member=member):
                parsed = read_cs(self.pak.read(member))
                self.assertEqual(parsed['tier'], 'A')
                self.assertEqual(len(parsed['nodes']), count)

    def test_decoded_entry_evaluates(self):
        nodes = read_cs(self.pak.read(
            'scripts\\dialogs\\l6_1\\l6_1.p461_sfinks.d461.age.cs'))['nodes']
        pp = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100,
              'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5,
              'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20,
              'ENERGY': 10}
        r = evaluate_supported_dialogue(
            nodes, {'LastPhrase': 0, 'LastAnswer': -1,
                    'L06_P21_Sphynx_povtor': 0,
                    'L06_MarvCapital_n2_SpeakinSphynx': 0},
            person_parameters=dict(pp),
            item_counts={'QST_1_0_1': 1}, random_seed=1000,
            day_night=1.0, days_from_beginning=10.0,
            dialog_enabled={2: 1.0}, item_grants=set())
        self.assertEqual(r['phrase_key'], 9343)

    def test_gated_twins_open_on_quest_state(self):
        from replay.cs_dialogue import NoDialoguePage
        pp = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100,
              'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5,
              'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20,
              'ENERGY': 10}
        cases = [
            ('scripts\\dialogs\\l6_1\\l29_1.p478_escort_leader.d478.age.cs',
             'L06_MarvCapital_n5_Gates', 4398, (4399,)),
            ('scripts\\dialogs\\l9_1\\l9.p610_5alivecitizen.d610.age.cs',
             'L9_SeaCity_n5_HelpWitch', 3667, (3668, 3669)),
        ]
        for member, var, phrase, replies in cases:
            with self.subTest(member=member):
                nodes = read_cs(self.pak.read(member))['nodes']
                kw = dict(person_parameters=dict(pp),
                          item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1,
                                       'MON_1_0_1': 100},
                          random_seed=1000, day_night=1.0,
                          days_from_beginning=10.0,
                          dialog_enabled={2: 1.0}, item_grants=set())
                with self.assertRaises(NoDialoguePage):
                    evaluate_supported_dialogue(
                        nodes, {'LastPhrase': 0, 'LastAnswer': -1, var: 0.0},
                        **kw)
                r = evaluate_supported_dialogue(
                    nodes, {'LastPhrase': 0, 'LastAnswer': -1, var: 1.0}, **kw)
                self.assertEqual((r['phrase_key'], r['reply_keys']),
                                 (phrase, replies))


if __name__ == '__main__':
    unittest.main(verbosity=2)
