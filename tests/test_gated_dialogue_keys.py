"""Quest-gated dialogue entries open on their proven key states.

25 graphs are NoDialoguePage at zero state; each opens on a small
quest-state key found by value/pair sweep (2026-12-07). Continuation-only
graphs (d2, d154 and the 41 residual members) open via their own
(LastPhrase, LastAnswer) ladder pairs (pair-seeding); PAIR_CASES pins ten
of those, including gated pairs that need quest state, new arms, the
.sef person feed, and a wide value. Only the two d372 pairs stay shut
(level L52_1 has no .sef at all). This pins the keys so evaluator
changes cannot silently re-gate them.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
for _p in (_ROOT, os.path.join(_ROOT, 'replay')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from automation.host_paths import resolve_host_path
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.cs_reader import read_cs
from replay.pak_reader import Pak

PP = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100,
      'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5,
      'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20,
      'ENERGY': 10}
CASES = [
    ('scripts\\dialogs\\l10_1\\l10.p554_genious_healer.d554.age.cs',
     {'L11_Turbern_Capital_n4_FindLekar': 3.0}, 8220, (8212,)),
    ('scripts\\dialogs\\l10_1\\l10.p557_tormentor.d557.age.cs',
     {'L11_Turbern_Capital_n4_FindLekar': 4.0}, 16942, (808,)),
    ('scripts\\dialogs\\l11_2.p242_serugen_marksman_leader.d242.age.cs',
     {'L06_MarvCapital_s1_GetAmulet': 0.0, 'L11_MarketKeeper_povtor': 1.0}, 14677, (14113,)),
    ('scripts\\dialogs\\l12_1\\l82.p537_son.d537.age.cs',
     {'L12_Turbern_Second_n2_FindBoy': 1.0, 'L12_boy_povtor': 0.0}, 7621, (568, 8893)),
    ('scripts\\dialogs\\l13_2.p240_krokodil.d240.age.cs',
     {'L13_crocodile_povtor': 0.0, 'L14_Vega_VolhvHelp': 2.0}, 14476, (13169, 15004)),
    ('scripts\\dialogs\\l19\\l19.p373_jena_raba.d373.age.cs',
     {'Jena_Raba_povtor': 0.0, 'L19_Boromiriza_n1_Slave': 1.0}, 92, (264,)),
    ('scripts\\dialogs\\l1_1\\l89_3.p15_zazabornaya_bandit1.d15.age.cs',
     {'L1_Svetlograd_s2_HelpMyasen': 0.0, 'L89_Starosta_vs_Scotnik': 5.0}, 11559, (11560,)),
    ('scripts\\dialogs\\l29_1.p478_escort_leader.d478.age.cs',
     {'L06_MarvCapital_n5_Gates': 1.0}, 4398, (4399,)),
    ('scripts\\dialogs\\l2_1\\l2_1.p50_burtun.d50.age.cs',
     {'L2_Korchma_GetBraslet': 2.0}, 1478, (11712, 568)),
    ('scripts\\dialogs\\l2_1\\l56.p360_monstr_wizard.d360.age.cs',
     {'L02_2_Korchma_n2_Scroll': 2.0}, 10569, (6805,)),
    ('scripts\\dialogs\\l3_1\\l3.p617_silkmanufacturer.d617.age.cs',
     {'L03_Ra_n1_BugsTraider': 6.0}, 5129, (10688, 5131)),
    ('scripts\\dialogs\\l3_1\\l3_1.p336_shantagists_smena.d336.age.cs',
     {'L03_Ra_n4_BlackMail': 5.0}, 10719, (1285,)),
    ('scripts\\dialogs\\l3_1\\l3_2.p337_rest_guard1.d337.age.cs',
     {'L03_Ra_n4_BlackMail': 3.0}, 1965, (1276, 1277)),
    ('scripts\\dialogs\\l3_1\\l3_3.p327_marvian1.d327.age.cs',
     {'L03_Ra_n2_SaveRichman': 1.0}, 990, (991, 996, 995)),
    ('scripts\\dialogs\\l3_1\\l3_3.p329_rich_peasant.d329.age.cs',
     {'L03_Ra_n2_SaveRichman': 1.0, 'richman_povtor': 0.0}, 16299, (989,)),
    ('scripts\\dialogs\\l3_3.p327_marvian1.d327.age.cs',
     {'L03_Ra_n2_SaveRichman': 1.0}, 990, (991, 996, 995)),
    ('scripts\\dialogs\\l3_3.p329_rich_peasant.d329.age.cs',
     {'L03_Ra_n2_SaveRichman': 1.0, 'richman_povtor': 0.0}, 16299, (989,)),
    ('scripts\\dialogs\\l4_1\\l4_1.p308_provider.d308.age.cs',
     {'L04_Forpost_n4_DostavitMed': 0.0, 'forpost_provider_povtor': 1.0}, 5525, (5527, 4585)),
    ('scripts\\dialogs\\l4_1\\l94.p306_healers_friend.d306.age.cs',
     {'L04_Forpost_n3_Alergia': 2.0, 'healerfriend_povtor': 0.0}, 5557, (5558, 3002)),
    ('scripts\\dialogs\\l5_1\\l5_2.p369_deviche_pole_voevoda.d369.age.cs',
     {'L05_Devpole_n2_StuffVsNavi': 0.0, 'voevoda_povtor': 1.0}, 5340, (5335, 5336)),
    ('scripts\\dialogs\\l6_1\\l29_1.p478_escort_leader.d478.age.cs',
     {'L06_MarvCapital_n5_Gates': 1.0}, 4398, (4399,)),
    ('scripts\\dialogs\\l7_1\\l9_3.p415_sotniks_friend.d415.age.cs',
     {'L07_Karavan_n1_HelpSotnik': 7, 'L07_sotnicfriend_povtor': 0}, 3849, (3850, 3851)),
    ('scripts\\dialogs\\l82.p537_son.d537.age.cs',
     {'L12_Turbern_Second_n2_FindBoy': 1.0, 'L12_boy_povtor': 0.0}, 7621, (568, 8893)),
    ('scripts\\dialogs\\l9.p610_5alivecitizen.d610.age.cs',
     {'L9_SeaCity_n5_HelpWitch': 1.0}, 3667, (3668, 3669)),
    ('scripts\\dialogs\\l9_1\\l9.p609_3alivetraider.d609.age.cs',
     {'L9_SeaCity_n3_TeachMage': 6.0}, 3535, (3536, 1506)),
    ('scripts\\dialogs\\l9_1\\l9.p610_5alivecitizen.d610.age.cs',
     {'L9_SeaCity_n5_HelpWitch': 1.0}, 3667, (3668, 3669)),
    ('scripts\\dialogs\\l9_1\\l9_2.p445_clerics_leader.d445.age.cs',
     {'L9_SeaCity_n3_TeachMage': 1.0, 'mage_life': 1.0}, 3463, (3464, 2962)),
    ('scripts\\dialogs\\l9_1\\l9_3.p456_port_slut.d456.age.cs',
     {'L9_SeaCity_n6_HelpSlut': 4.0, 'prostitutka_povtor': 0.0}, 3, (9536, 1295)),
    ('scripts\\dialogs\\l9_3.p415_sotniks_friend.d415.age.cs',
     {'L07_Karavan_n1_HelpSotnik': 7, 'L07_sotnicfriend_povtor': 0}, 3849, (3850, 3851)),
    ('scripts\\dialogs\\scen1\\l11_2.p242_serugen_marksman_leader.d242.age.cs',
     {'L06_MarvCapital_s1_GetAmulet': 0.0, 'L11_MarketKeeper_povtor': 1.0}, 14677, (14113,)),
    ('scripts\\dialogs\\scen1\\l13_1.p239_fishermans_leader.d239.age.cs',
     {'L13_Tarvik_HelpCriminal': 2.0, 'L14_Vega_VolhvHelp': 0.0}, 13837, (15001, 13838)),
    ('scripts\\dialogs\\unique\\circus_leader.age.cs',
     {'circus_unique': 2.0}, 5130, (5134, 5136)),
    ('scripts\\dialogs\\zlato_czen_1\\l2_1.p50_burtun.d50.age.cs',
     {'L2_Korchma_GetBraslet': 2.0}, 1478, (11712, 568)),
    ('scripts\\dialogs\\zlato_czen_1\\l53_2.p167_smith_hermit.d167.age.cs',
     {'L2_Korchma_MakeGoldenAxe': 5.0}, 15091, (13192,)),
    ('scripts\\dialogs\\zlato_scen2\\l24.p157_grand_bear_leader.d157.age.cs',
     {'L24_GreatBear_povtor': 0.0, 'L56_Wizard_curse': 1.0}, 14155, (14157, 14156)),
]

PAIR_CASES = [
    # (member, LastPhrase, LastAnswer, quest gate, phrase, replies)
    ('scripts\\dialogs\\l1_3.p2_kotar_ghost.d2.age.cs',
     13616, 12984, {}, 12988, (12987,)),
    ('scripts\\dialogs\\zlato_scen2\\l27.p154_alive_big_tree.d154.age.cs',
     14183, 15163, {}, 14185, (15030, 15033)),
    ('scripts\\dialogs\\l5_1\\l5_2.p369_deviche_pole_voevoda.d369.age.cs',
     2561, 6811, {'L05_n4_KoldunSvadba': 1}, 6812, (6814, 6830)),
    ('scripts\\dialogs\\l9_3.p415_sotniks_friend.d415.age.cs',
     9288, 3848, {}, None, ()),
    ('scripts\\dialogs\\l11_2.p242_serugen_marksman_leader.d242.age.cs',
     14684, 13192, {}, None, ()),
    ('scripts\\dialogs\\scen1\\l13_1.p239_fishermans_leader.d239.age.cs',
     13822, 14462, {}, 15132, (14463,)),
    ('scripts\\dialogs\\unique\\circus_leader.age.cs',
     5126, 4456, {'circus_unique': 2.0}, None, ()),
    ('scripts\\dialogs\\l5_1\\l5_2.p309_starosta_deviche_pole.d309.age.cs',
     5281, 5272, {'L05_Devpole_n3_SpopRenegats': 10}, 5275, (2727,)),
    ('scripts\\dialogs\\l7_1\\l7.p578_karav_1generalguard.d578.age.cs',
     6129, 6131, {}, 3821, (3822,)),
    ('scripts\\dialogs\\l89\\l89_3.p15_zazabornaya_bandit1.d15.age.cs',
     10831, 11163, {}, 10649, (7295,)),
]


class TestGatedDialogueKeys(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = os.fspath(resolve_host_path('authoritative_zlato2')) + chr(92) + 'Data'
        cls.pak = Pak(os.path.join(base, 'scripts.pak'))
        from replay.sef_text import level_inhabitants
        levels = Pak(os.path.join(base, 'levels.pak'))
        cls.placement = {}
        for member in levels.by_name:
            if not member.endswith('.sef'):
                continue
            level = member.split(chr(92))[-1][:-4]
            try:
                rows = level_inhabitants(levels, level)
            except Exception:
                continue
            persons = set()
            for row in rows:
                for cell in (row if isinstance(row, (list, tuple)) else ()):
                    if isinstance(cell, bytes):
                        try:
                            persons.add(cell.decode('ascii').upper())
                        except Exception:
                            pass
                    elif isinstance(cell, str):
                        persons.add(cell.upper())
            if persons:
                cls.placement.setdefault(level.upper(), set()).update(persons)

    def test_all_keys_open(self):
        for member, gate, phrase, replies in CASES:
            with self.subTest(member=member.split(chr(92))[-1]):
                nodes = read_cs(self.pak.read(member))['nodes']
                st = dict({'LastPhrase': 0, 'LastAnswer': -1}, **gate)
                r = evaluate_supported_dialogue(
                    nodes, st, person_parameters=dict(PP),
                    item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1,
                                 'MON_1_0_1': 100},
                    random_seed=1000, day_night=1.0,
                    days_from_beginning=10.0,
                    dialog_enabled={2: 1.0}, item_grants=set())
                self.assertEqual((r['phrase_key'], r['reply_keys']),
                                 (phrase, replies))

    def test_all_pair_keys_open(self):
        for member, lp, la, gate, phrase, replies in PAIR_CASES:
            with self.subTest(member=member.split(chr(92))[-1]):
                nodes = read_cs(self.pak.read(member))['nodes']
                st = dict({'LastPhrase': lp, 'LastAnswer': la}, **gate)
                r = evaluate_supported_dialogue(
                    nodes, st, person_parameters=dict(PP),
                    item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1,
                                 'MON_1_0_1': 100},
                    random_seed=1000, day_night=1.0,
                    days_from_beginning=10.0,
                    dialog_enabled={2: 1.0}, item_grants=set(),
                    level_persons=self.placement)
                self.assertEqual((r['phrase_key'], tuple(r['reply_keys'])),
                                 (phrase, replies))

    def test_l52_1_pairs_fail_closed(self):
        # The only two shut pairs corpus-wide: d372 asks whether the
        # Navya Queen (placed on L52_2) is on L52_1, which ships no .sef
        # at all — a runtime world truth, unresolvable from packaged
        # placement. Pins the fail-closed refusal (not a page, not 0.0).
        from replay.cs_dialogue import UnsupportedDialogueScript
        member = 'scripts\\dialogs\\l5_1.p372_podstrekatel_leader.d372.age.cs'
        nodes = read_cs(self.pak.read(member))['nodes']
        for lp, la in ((5327, 6746), (8605, 2708)):
            with self.subTest(pair=(lp, la)):
                with self.assertRaises(UnsupportedDialogueScript) as caught:
                    evaluate_supported_dialogue(
                        nodes, {'LastPhrase': lp, 'LastAnswer': la},
                        person_parameters=dict(PP),
                        item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1,
                                     'MON_1_0_1': 100},
                        random_seed=1000, day_night=1.0,
                        days_from_beginning=10.0,
                        dialog_enabled={2: 1.0}, item_grants=set(),
                        level_persons=self.placement)
                self.assertIn('not packaged', str(caught.exception))


if __name__ == '__main__':
    unittest.main(verbosity=2)
