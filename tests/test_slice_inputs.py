import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from replay.combat_state import Fighter
from replay.modifier_eval import modifier_apply
from replay.slice_inputs import (hero_slice_inputs, fighter_fields,
                                 applicable_for, crit_kwargs,
                                 element_resists)


def inputs_of(slot):
    base = resolve_host_path('authoritative_zlato2')
    return hero_slice_inputs((base / 'Saves' / slot).read_bytes())


class SliceInputsTests(TestCase):
    def test_slot1_matches_live_dump(self):
        got = inputs_of('slot1.sav')
        # Live dump (slice_dump_slot1.json): stats, a=51, xp, c=13,
        # xppts and all 32 skills exact.
        self.assertEqual(got['words'][:7], [8, 11, 20, 13, 9, 7, 11])
        self.assertEqual(got['words'][7], 51)
        self.assertEqual(got['words'][8], 19389)
        self.assertEqual(got['words'][9], 13)
        self.assertEqual(got['words'][10], 91)
        self.assertEqual(got['skills'][9], 15)
        self.assertEqual(got['skills'][31], 8195)
        self.assertEqual(len(got['words']), 71)
        self.assertFalse(got['has_bonus'])
        self.assertEqual(got['stat_bonuses'], [0] * 7)
        # Slice buffer rows observed live, exact 23-row sequence.
        self.assertEqual(got['modifier_rows'], [
            (7, 2, 65, 0), (52, 18, 129, 0), (51, 3, 129, 0),
            (29, 5, 65, 0), (42, 25, 65, 0), (47, 25, 65, 0),
            (44, 25, 65, 0), (28, -10, 65, 0), (7, 2, 65, 0),
            (8, 1, 65, 0), (43, 2, 65, 0), (18, 6, 65, 0),
            (45, 8, 65, 0), (1, 4, 65, 0), (9, 2, 65, 0),
            (10, 2, 65, 0), (28, 7, 65, 0), (24, 40, 65, 0),
            (27, 3, 65, 0), (15, 50, 68, 0), (44, 25, 68, 0),
            (11, 2, 65, 0), (26, -30, 129, 0)])
        self.assertEqual(got['level'], 20)

    def test_fighter_fields_and_modifier(self):
        inputs = inputs_of('slot1.sav')
        fighter = Fighter(1, 'Cergx', 80, **fighter_fields(inputs))
        self.assertEqual(fighter.skills[9], 15)
        self.assertEqual(len(fighter.modifier_rows), 23)
        # Con modifier 7 over base 11: flat rows (7,2,65)x2 apply.
        self.assertEqual(
            modifier_apply(11.0, 7, fighter.modifier_rows,
                           applicable_for(inputs)),
            15.0)
        # Crit modifier 51: flat (51,3,129) -> subtype bit 0x80 set
        # in flags 129: percent branch in modifier_apply sees
        # 0x80 set (129 = 0x81): flat? 129&0x40==0, percent yes:
        # 3*0.01*10=0.3 -> 10.3 in f32 steps.
        got = modifier_apply(10.0, 51, fighter.modifier_rows,
                             applicable_for(inputs))
        self.assertEqual(got, 10.300000190734863)

    def test_crit_kwargs_slot1(self):
        inputs = inputs_of('slot1.sav')
        got = crit_kwargs(inputs, 4, False, cap=999, crit_draw=0,
                          def_draw=0)
        # Sheet crit for slot1 is 4 (bb04 with mod51 percent row).
        self.assertEqual(got['crit_pct'], 4)
        # def: d540 = dex20+2 flat (mod9), +skill6=1, *0.334,
        # mod29 flat +5 -> 13.
        self.assertEqual(got['def_pct'], 13)

    def test_end_to_end_strike(self):
        from replay.alt_factor import alt_full_strike, alt_range_c88c
        from replay.combat_state import CombatState, apply_alt_direct_hit

        inputs = inputs_of('slot1.sav')
        attacker = Fighter(1, 'Cergx', 80, **fighter_fields(inputs))
        target = Fighter(3, 'Ilon', 99)
        kwargs = crit_kwargs(inputs, 4, False, cap=999, crit_draw=9999,
                             def_draw=0)
        out = alt_full_strike(
            1, 3, 0,
            {'range_fn': alt_range_c88c, 'handle': -1, 'f94': 2.0,
             'g7c8': 3.0, 'mod_lo': 5.0, 'mod_hi': 19.0},
            draw_rng=0,
            crit_bundle={'crit_pct': kwargs['crit_pct'],
                         'crit_draw': kwargs['crit_draw'],
                         'crit_mult': kwargs['crit_mult']},
            hit_config=1,
            factor_bundle={'skill6': 10, 'stat5a8': 13, 'rows': [],
                           'modifier_result': 10.0},
            damage_bundle={'addend': 0},
            mask=0x40)
        self.assertEqual(out.event[2], 0x441)
        state = CombatState({1: attacker, 3: target})
        apply_alt_direct_hit(state, out.event)
        self.assertLess(target.life, 99)
        # max_life comes from the native c304 bound over the slice
        # rows, matching the live-observed sheet maximum for slot1.
        self.assertEqual(attacker.max_life, 80)
        # AP likewise from FUN_1400c458 over the slice rows.
        self.assertEqual(attacker.ap, 38)
        # Slot2 carried weight 350 < capacity 414: overload term 0,
        # AP matches the live sheet read (32).
        inputs2 = inputs_of('slot2.sav')
        self.assertEqual(inputs2['carried_weight'], 350)
        fighter2 = Fighter(2, 'Cergx', 61, **fighter_fields(inputs2))
        self.assertEqual(fighter2.ap, 32)
        self.assertEqual(fighter2.max_life, 61)

    def test_element_resists_slot2(self):
        # Live sheet immunities for slot2 (set): 15/17/15/23/15/15
        # with skill1->elemental 17 and skill3->darkness 23.
        got = element_resists(inputs_of('slot2.sav'))
        self.assertEqual(got[1], 17)
        self.assertEqual(got[3], 23)
        self.assertEqual(sorted(got.values()), [15, 15, 15, 15, 17, 23])
        vertas = element_resists(inputs_of('slot0.sav'))
        self.assertEqual(sorted(set(vertas.values())), [5])

    def test_vertas_empty(self):
        got = inputs_of('slot0.sav')
        self.assertEqual(got['words'][:7], [5, 5, 5, 5, 5, 5, 5])
        self.assertEqual(got['modifier_rows'], [])
        self.assertEqual(got['level'], 1)


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
