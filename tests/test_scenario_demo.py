"""Scenario demo tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools'),
              str(ROOT / 'tests')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.scenario_demo import play_demo


class ScenarioDemoTest(unittest.TestCase):
    def test_seed1_victory(self):
        demo = play_demo(seed=1)
        self.assertEqual(demo['gw'], 4.0)
        self.assertTrue(demo['bow'])
        self.assertTrue(demo['arrows'])
        self.assertTrue(demo['victory'])
        self.assertEqual(demo['arrows_before'], 50)
        self.assertGreater(demo['arrows_spent'], 0)
        self.assertGreaterEqual(demo['arrows_remaining'], 0)
        self.assertEqual(demo['arrows_before'],
                         demo['arrows_spent'] + demo['arrows_remaining'])
        self.assertEqual(demo['spell_cast'], {
            'cast': True, 'reason': None,
            'idspec': 'IDSPEC_HEALTH_CURRENT', 'ep_cost': 13,
            'ap_cost': 20, 'delta': 20, 'caster_ep': 37,
            'caster_ap': 18, 'target_life': 60,
            'effect_row': None, 'side_row': None, 'result_flags': None})
        self.assertEqual(demo['xp'], 40.0)
        self.assertEqual(demo['level'], 1)
        self.assertEqual(demo['xp_next'], 60)
        events = demo['battle_events']
        self.assertTrue(events)
        self.assertTrue(all('sfx' in e for e in events))
        hero_attacks = [e for e in events
                        if e['actor'] == 'hero' and e['action'] == 'ss_attack']
        self.assertTrue(hero_attacks)
        self.assertTrue(all(e['sfx'] for e in hero_attacks))
        self.assertTrue(any(e['action'] == 'die' for e in events))

    def test_spell_cast_projection_direct(self):
        # Viewer-button logic core: same contained join, direct call.
        from replay.scenario_demo import spell_cast_projection
        skills = [0] * 32
        skills[3] = 1
        skills[17] = 1
        self.assertEqual(
            spell_cast_projection((80, 50, 38), 11, 1, skills),
            {'cast': True, 'reason': None,
             'idspec': 'IDSPEC_HEALTH_CURRENT', 'ep_cost': 13,
             'ap_cost': 20, 'delta': 20, 'caster_ep': 37,
             'caster_ap': 18, 'target_life': 60,
             'effect_row': None, 'side_row': None, 'result_flags': None})
        refused = spell_cast_projection((80, 10, 38), 11, 1, skills)
        self.assertFalse(refused['cast'])
        self.assertEqual(refused['reason'], 'unaffordable')

    def test_spell_cast_projection_per_entry(self):
        # Viewer per-spell scenario core: entry_key selects the
        # spellbook entry; school skill resolves via
        # SCHOOL_RESIST_GETTERS stat idx (ELEMENTALS 3 -> skills[1],
        # DARK 5 -> skills[3]). elem_brick_wall pinned values from
        # tests/test_magic_entries.py (EP 5/AP 10 at intel 11,
        # skill17 1, school_skill 1).
        from replay.scenario_demo import spell_cast_projection
        skills = [0] * 32
        skills[1] = 1
        skills[3] = 1
        skills[17] = 1
        wall = spell_cast_projection(
            (80, 50, 38), 11, 1, skills, 'elem_brick_wall')
        self.assertEqual(
            wall,
            {'cast': True, 'reason': None,
             'idspec': 'IDSPEC_HACKING_RES', 'ep_cost': 5,
             'ap_cost': 10, 'delta': 0, 'caster_ep': 45,
             'caster_ap': 28, 'target_life': 80,
             'effect_row': (19, 16, 0x450, 0x200),
             'side_row': None, 'result_flags': None})
        refused = spell_cast_projection(
            (80, 1, 38), 11, 1, skills, 'elem_brick_wall')
        self.assertFalse(refused['cast'])
        self.assertEqual(refused['reason'], 'unaffordable')
        self.assertEqual((refused['ep_cost'], refused['ap_cost']),
                         (5, 10))

    def test_seed11_defeat_keeps_chain(self):
        demo = play_demo(seed=11)
        self.assertEqual(demo['gw'], 4.0)
        self.assertTrue(demo['bow'])
        self.assertFalse(demo['victory'])
        self.assertEqual(demo['arrows_before'], 50)
        self.assertGreaterEqual(demo['arrows_remaining'], 0)
        self.assertEqual(demo['arrows_before'],
                         demo['arrows_spent'] + demo['arrows_remaining'])

    def test_trip_plan(self):
        demo = play_demo(seed=1)
        self.assertEqual(demo['trip']['exit'],
                         ('tg_exit_L1_2.scr', (-1, 2933)))
        self.assertEqual(demo['trip']['arrival'],
                         ('L1_2_e_L1_3', (309, 51)))
        self.assertEqual(demo['trip']['gryn'], (238, 266))
        self.assertEqual(demo['trip_px'],
                         {'arrival_px': (3708, 459),
                          'gryn_px': (2856, 2394)})
        self.assertEqual(demo['trip_lane'],
                         [(3053, 1564), (3000, 1800),
                          (2950, 2100), (2856, 2394)])
        self.assertEqual(demo['trip_temple'],
                         [(3408, 612), (3265, 680), (3100, 780),
                          (2900, 850), (2400, 1200), (1900, 1400),
                          (1450, 1750), (1200, 2300), (950, 2650),
                          (700, 2900)])
        self.assertEqual(demo['knife_base_price'], 5)
        self.assertNotIn('knife_price', demo)

    def test_rest_and_craft(self):
        demo = play_demo(seed=1)
        self.assertEqual(demo['rested'], (22, 5, False))
        self.assertEqual(demo['days'], 488)
        self.assertEqual(demo['craftable'], 0)

    def test_projects_selected_rest_without_changing_crafting(self):
        demo = play_demo(seed=1, rest_hours=24)
        self.assertEqual(demo['rested'], (21, 5, True))
        self.assertEqual(demo['craftable'], 0)

    def test_journal(self):
        demo = play_demo(seed=1)
        self.assertEqual(demo['journal_groups'], 42)
        self.assertEqual(demo['journal_records'], 141)

    def test_spellbook(self):
        demo = play_demo(seed=1)
        self.assertEqual(demo['spells'], [
            'dark_death_mirror', 'dark_fire_blood', 'dark_pilnoeoblako',
            'dark_plotnostup', 'elem_brick_wall', 'elem_fireball',
            'elem_kipyashayalava', 'elem_stepfootrock', 'elem_stoneheadshot',
            'gods_svarog_help', 'gods_tucha_moshki', 'lght_blindess',
            'lght_sanctity', 'lght_solarray', 'lght_supernova',
            'lght_voskreshenie', 'natr_acid_cloud', 'natr_iceandrain',
            'natr_magic_absorb', 'natr_rainworms', 'natr_speedup',
            'natr_zachita', 'shad_airshit', 'shad_fireguard',
            'shad_shadowwarrior'])

if __name__ == '__main__':
    unittest.main()
