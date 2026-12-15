"""Persons template parser pins (FUN_1401d99c reconstruction)."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak
from replay.persons_template import (load_person_template,
                                    parse_persons_template,
                                    weapon_for_level)

SCRIPTS = Pak(os.path.join(str(resolve_host_path('authoritative_zlato2')),
                           'Data', 'scripts.pak'))


class PersonsTemplateTest(unittest.TestCase):
    def test_evil_ghost(self):
        t = load_person_template(SCRIPTS,
                                 'scripts\\persons\\l0.p357_evil_ghost.scr')
        self.assertEqual(t['res_name'], 'L0.M14_Ghost_Guard')
        self.assertEqual(t['radius_see'], 50)
        self.assertEqual(t['radius_hear'], 40)
        self.assertEqual(t['weapon'],
                         (('NPC_ONE_HANDED_AXE_AC_HPMax_CDRES_PDRES_11',
                           1, 100),))
        self.assertEqual(t['magic'], ())
        self.assertEqual(weapon_for_level(t['weapon'], 5), t['weapon'])
        self.assertEqual(weapon_for_level(t['weapon'], 200), ())

    def test_zemfira_level_window(self):
        t = load_person_template(SCRIPTS,
                                 'scripts\\persons\\l2_1.p143_zemfira.scr')
        self.assertEqual(t['res_name'], 'L0.P1044_Zemfira')
        self.assertEqual(t['level'], 10)
        self.assertEqual(t['strength'], 7)
        self.assertEqual(t['experience_value'], 10)
        # level_offset -7 shifts every following window.
        self.assertEqual(t['weapon'][0],
                         ('NPC_HANDS_HPSteal_EPMax_MIMUN_7', 5, 193))
        self.assertEqual(t['weapon'][1],
                         ('NPC_HANDS_HPSteal_EPMax_MIMUN_5', -1, 9))
        at10 = weapon_for_level(t['weapon'], 10)
        self.assertEqual([e[0] for e in at10],
                         ['NPC_HANDS_HPSteal_EPMax_MIMUN_7'])
        self.assertIn(('SKILL_NATRMAG', 15), t['skills'])
        self.assertEqual(len(t['skills']), 19)
        self.assertIn(('natr_magic_absorb', 1, 50), t['magic'])
        self.assertEqual(t['regeneration'], ())

    def test_synthetic_parse(self):
        t = parse_persons_template(
            'res_name: "X.Y"\nlevel: 3 // comment\n'
            'weapon:\n{\nlevel_offset 2\nWPN_A 1 5\nWPN_B -1 2\n}\n'
            'skills:\n{\nSKILL_X 4\n}\n')
        self.assertEqual(t['res_name'], 'X.Y')
        self.assertEqual(t['level'], 3)
        self.assertEqual(t['weapon'], (('WPN_A', 3, 7), ('WPN_B', 1, 4)))
        self.assertEqual(t['skills'], (('SKILL_X', 4),))
        self.assertIsNone(t['strength'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
