import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.magic_cost import (IDSPEC_DISPELL, IDSPEC_ENERGY_CURRENT,
                               IDSPEC_FIRE_DMG, IDSPEC_HEALTH_CURRENT,
                               IDSPEC_MAP_WALKER, IDSPEC_POISON_DMG,
                               IDSPEC_TRANSFER_ENERGY, IDSPEC_TRANSFER_HEALTH,
                               SCHOOL_NAMES, SCHOOL_SKILL,
                               SPECF_RESIST_GATE_BYPASS, SPECF_TIME_PERMANENT,
                               SPECF_VALUE_CHANGE_ABSOLUTE,
                               SPECF_VALUE_CHANGE_RELATIVE, health_current_damage,
                               amount_word_randomize, resolve_cast,
                               round_half_619c,
                               school_resist_getter, school_resist_roll,
                               special_value, spell_ap_cost,
                               spell_ep_cost, spell_scale)

# Hand-derived from the asm (see replay/magic_cost.py): truncation toward
# zero (CW chop + fistpl), sarl halving, thresholds EP>=10 / AP>=15.
# Cergx-like inputs: intel 11, skill17 1 -> scale 13*0.01f+1 = 1.1299999969.


class MagicCostTest(unittest.TestCase):
    def test_school_tables(self):
        self.assertEqual(SCHOOL_NAMES,
                         {0: 'GOD', 1: 'LIGHT', 2: 'NATURE', 3: 'ELEMENTALS',
                          4: 'SHADOW', 5: 'DARK'})
        self.assertEqual(SCHOOL_SKILL, {0: 0, 1: 2, 2: 5, 3: 1, 4: 4, 5: 3})

    def test_scale(self):
        self.assertAlmostEqual(spell_scale(11, 1), 1.13, places=6)
        self.assertAlmostEqual(spell_scale(10, 0), 1.1, places=6)
        self.assertEqual(spell_scale(0, 0), 1.0)

    def test_ep_dark_boiling_blood(self):
        # magic.scr dark_boiling_blood: base_EP 0, k_EP 12, school DARK(5);
        # Cergx skill3 (dark school skill) = 1.
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, False, 0), 13)

    def test_ep_truncates_not_rounds(self):
        # 10 * 1.0999999978 = 10.999999978 -> trunc 10 (round would be 11).
        self.assertEqual(spell_ep_cost(0, 10, 5, 0, 10, 0, False, 0), 10)

    def test_ep_school_discount_threshold(self):
        self.assertEqual(spell_ep_cost(0, 12, 5, 9, 11, 1, False, 0), 13)
        self.assertEqual(spell_ep_cost(0, 12, 5, 10, 11, 1, False, 0), 6)

    def test_ep_unknown_school_no_discount(self):
        self.assertEqual(spell_ep_cost(0, 12, 9, 99, 11, 1, False, 0), 13)

    def test_ep_global_flags(self):
        # flags & 0x44 doubles (before school discounts).
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, True, 0x44), 26)
        # flags & 0x80 with DARK: trunc(13 * 0.8f) = 10.
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, True, 0x80), 10)
        # flags & 8 applies only to LIGHT.
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, True, 0x08), 13)
        self.assertEqual(spell_ep_cost(0, 12, 1, 1, 11, 1, True, 0x08), 10)
        # No global mode: flags ignored.
        self.assertEqual(spell_ep_cost(0, 12, 5, 1, 11, 1, False, 0xFF), 13)

    def test_ep_minimum_one(self):
        self.assertEqual(spell_ep_cost(0, 0, 5, 0, 11, 1, False, 0), 1)

    def test_ap_global_off(self):
        # dark_boiling_blood base_AP 20, k_AP 0.
        self.assertEqual(spell_ap_cost(20, 0, 5, 1, 11, 1, False, 0), 20)
        # trunc(20 + 5*1.1299999969) = trunc(25.65) = 25.
        self.assertEqual(spell_ap_cost(20, 5, 5, 1, 11, 1, False, 0), 25)

    def test_ap_school_discount_threshold(self):
        self.assertEqual(spell_ap_cost(20, 5, 5, 14, 11, 1, False, 0), 25)
        self.assertEqual(spell_ap_cost(20, 5, 5, 15, 11, 1, False, 0), 12)

    def test_ap_global_on_formula_and_flags(self):
        # trunc(20 + (5*11)*0.1f) = trunc(25.50000008) = 25; no halving.
        self.assertEqual(spell_ap_cost(20, 5, 5, 99, 11, 1, True, 0), 25)
        # flags & 0x10: +7.
        self.assertEqual(spell_ap_cost(20, 5, 5, 0, 11, 1, True, 0x10), 32)
        # flags & 0x100, school != SHADOW(4): +6.
        self.assertEqual(spell_ap_cost(20, 5, 5, 0, 11, 1, True, 0x100), 31)
        self.assertEqual(spell_ap_cost(20, 5, 4, 0, 11, 1, True, 0x100), 25)

    def test_ap_minima(self):
        self.assertEqual(spell_ap_cost(0, 0, 5, 0, 11, 1, False, 0), 1)
        self.assertEqual(spell_ap_cost(0, 0, 5, 0, 11, 1, True, 0), 5)


    def test_special_value(self):
        # dark_boiling_blood IDSPEC_HEALTH_CURRENT: base -25, k 0.
        self.assertEqual(special_value(-25, 0, spell_scale(11, 1)), -25)
        # trunc toward zero, not floor: -25 + 10*1.1299999969 = -13.7 -> -13.
        self.assertEqual(special_value(-25, 10, spell_scale(11, 1)), -13)
        # 5 + 10*1.0999999978 = 15.999999978 -> trunc 15 (round would be 16).
        self.assertEqual(special_value(5, 10, spell_scale(10, 0)), 15)


    def test_health_current_relative_percent(self):
        # dark_boiling_blood: amount -25 (k 0), flags PERMANENT|RELATIVE.
        # Relative = percent mode: delta = LIFE - round(LIFE*(1-25*0.01f)).
        flags = SPECF_TIME_PERMANENT | SPECF_VALUE_CHANGE_RELATIVE
        amount = special_value(-25, 0, spell_scale(11, 1))
        self.assertEqual(health_current_damage(80, amount, flags), 20)
        self.assertEqual(health_current_damage(71, amount, flags), 18)

    def test_health_current_absolute_flat(self):
        # ABSOLUTE (0x40) is flat: delta = 25 regardless of current.
        flags = SPECF_TIME_PERMANENT | SPECF_VALUE_CHANGE_ABSOLUTE
        self.assertEqual(health_current_damage(80, -25, flags), 25)
        self.assertEqual(health_current_damage(71, -25, flags), 25)


class ResolveCastTest(unittest.TestCase):
    # dark_boiling_blood entry: EP 13 / AP 20 at Cergx-like inputs.
    ENTRY = dict(base_ep=0, k_ep=12, base_ap=20, k_ap=0, school=5,
                 school_skill=1, intel=11, skill17=1, global_mode=False,
                 flags_f8=0)

    def cast(self, **over):
        kw = dict(caster_ep=50, caster_ap=30, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  idspec=IDSPEC_HEALTH_CURRENT, amount=-25,
                  flags=SPECF_TIME_PERMANENT | SPECF_VALUE_CHANGE_RELATIVE,
                  amount_draw=0)
        kw.update(self.ENTRY)
        kw.update(over)
        return resolve_cast(**kw)

    def test_health_current_debit_and_damage(self):
        out = self.cast()
        self.assertEqual((out['ep_cost'], out['ap_cost']), (13, 20))
        self.assertEqual((out['caster_ep'], out['caster_ap']), (37, 10))
        self.assertEqual(out['delta'], 20)
        self.assertEqual(out['target_life'], 60)

    def test_unaffordable_refuses_without_writes(self):
        self.assertIsNone(self.cast(caster_ep=12))

    def test_locked_target_keeps_life_but_pays_cost(self):
        out = self.cast(target_locked=True)
        self.assertEqual(out['target_life'], 80)
        self.assertEqual((out['caster_ep'], out['caster_ap']), (37, 10))

    def test_transfer_health_flat_pin(self):
        out = self.cast(idspec=IDSPEC_TRANSFER_HEALTH, amount=5,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        caster_life=0, caster_life_max=50, target_life=20)
        self.assertEqual(out['delta'], 5)
        self.assertEqual(out['caster_life'], 5)
        self.assertEqual(out['target_life'], 20)

    def test_transfer_energy_flat_pin(self):
        out = self.cast(idspec=IDSPEC_TRANSFER_ENERGY, amount=5,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        caster_energy=0, caster_energy_max=100,
                        target_energy=30)
        self.assertEqual((out['caster_energy'], out['target_energy']), (5, 25))

    def test_energy_current_write_back(self):
        out = self.cast(idspec=IDSPEC_ENERGY_CURRENT, amount=5,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE, target_energy=20)
        self.assertEqual(out['target_energy'], 25)

    def test_unsupported_arm_refuses(self):
        with self.assertRaises(ValueError):
            self.cast(idspec=0x47)

    def test_dmg_passthrough_delta_and_pools_untouched(self):
        # Shared-tail trio (0x21..0x23): *out = row_damage passthrough;
        # resolver accumulates, generic pipeline applies — target
        # pools untouched here, debits still happen.
        # row_damage(50, 10, 0x40, 999) == 5 (test_effect_rows pin).
        out = self.cast(idspec=0x22, amount=10,
                        flags=(SPECF_VALUE_CHANGE_ABSOLUTE
                               | SPECF_RESIST_GATE_BYPASS),
                        factor_pct=50, base_damage=999)
        self.assertEqual(out['delta'], 5)
        self.assertEqual(out['target_life'], 80)
        self.assertEqual(out['target_energy'], 50)
        self.assertEqual((out['caster_ep'], out['caster_ap']), (37, 10))

    def test_shared_tail_fire_draw(self):
        # id 2 (FIRE_DMG): row_damage(50, 10, 0x40) == 5, then the
        # tail draw over [1, 5] with draw_rng=0 -> 1 (effect_rows pin).
        out = self.cast(idspec=IDSPEC_FIRE_DMG, amount=10,
                        flags=(SPECF_VALUE_CHANGE_ABSOLUTE
                               | SPECF_RESIST_GATE_BYPASS),
                        factor_pct=50, draw_rng=0)
        self.assertEqual(out['delta'], 1)
        self.assertEqual(out['target_life'], 80)

    def test_shared_tail_resisted_no_effect(self):
        # flags&0x400 clear: draw 20 < resist_pct 50 -> native
        # return 1, delta 0; debits still applied. (Id 0x24: ids
        # 0/1/2 never resist — gate percent is the 0.0f global,
        # corrected 2026-12-15; see gate test above.)
        out = self.cast(idspec=0x24, amount=10,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        factor_pct=0, resist_pct=50, resist_draw=20)
        self.assertEqual(out['delta'], 0)
        self.assertEqual((out['caster_ep'], out['caster_ap']), (37, 10))

    def test_shared_tail_missing_inputs_refuse(self):
        with self.assertRaises(ValueError):
            self.cast(idspec=IDSPEC_FIRE_DMG, amount=10,
                      flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                      factor_pct=50)
        with self.assertRaises(ValueError):
            self.cast(idspec=IDSPEC_FIRE_DMG, amount=10,
                      flags=(SPECF_VALUE_CHANGE_ABSOLUTE
                             | SPECF_RESIST_GATE_BYPASS))

    def test_dispell_resets_status_count(self):
        # FUN_1404f980 case 0x47: target+0x14f4 := 0, then context
        # reload via FUN_1400e020->FUN_14007e20 (explicit outcome).
        out = self.cast(idspec=IDSPEC_DISPELL, amount=1,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        target_status_count=5, target_reload_ok=True)
        self.assertEqual(out['delta'], 0)
        self.assertEqual(out['target_status_count'], 0)
        self.assertEqual(out['target_context'], 'reloaded')
        self.assertEqual(out['target_context_block'], 'copied-71')
        self.assertEqual((out['caster_ep'], out['caster_ap']), (37, 10))
        zeroed = self.cast(idspec=IDSPEC_DISPELL, amount=1,
                           flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                           target_status_count=0, target_reload_ok=False)
        self.assertEqual(zeroed['target_context'], 'zeroed')
        self.assertEqual(zeroed['target_context_block'], 'zeroed-71')
        with self.assertRaises(ValueError):
            self.cast(idspec=IDSPEC_DISPELL, amount=1,
                      flags=SPECF_VALUE_CHANGE_ABSOLUTE)

    def test_buff_arm_appends_row_with_duration(self):
        # IDSPEC_COLD_RES (4) has no FUN_1404f980 case: applier
        # returns 0 and the resolver appends the row (flags|0x400;
        # duration packed when flags&0x38: x=trunc(0*scale+8)=8 ->
        # (8%60)<<8 | 0 = 0x800).
        out = self.cast(idspec=4, amount=15, flags=0x50,
                        duration_base=8, duration_k=0)
        self.assertEqual(out['delta'], 0)
        self.assertEqual((out['caster_ep'], out['caster_ap']), (37, 10))
        self.assertEqual(out['effect_row'], (4, 15, 0x450, 0x800))

    def test_buff_arm_no_duration_without_time_bits(self):
        # PERMANENT|ABSOLUTE (0x41): flags&0x38 == 0 -> packed 0.
        out = self.cast(idspec=29, amount=29, flags=0x41,
                        duration_base=8, duration_k=3)
        self.assertEqual(out['effect_row'], (29, 29, 0x441, 0))

    def test_buff_arm_duration_truncates(self):
        # TIME_IMMEDIATE set: x = trunc(3*scale + 8); ENTRY scale is
        # spell_scale(intel=11, skill17=1) ~= 1.13 -> trunc(11.39)=11
        # -> packed (11%60)<<8 | 0 = 0xB00.
        out = self.cast(idspec=4, amount=15, flags=0x50,
                        duration_base=8, duration_k=3)
        self.assertEqual(out['effect_row'], (4, 15, 0x450, 0xB00))

    def test_round_half_619c(self):
        # FUN_1400619c: trunc(x +/- 0.5) with sign by x > 0.0f.
        self.assertEqual(round_half_619c(2.5), 3)
        self.assertEqual(round_half_619c(-2.5), -3)
        self.assertEqual(round_half_619c(0.49), 0)
        self.assertEqual(round_half_619c(-0.49), 0)
        self.assertEqual(round_half_619c(0.0), 0)

    def test_school_resist_getter(self):
        # FUN_1400ccb8 body: round(modified), +0x14 when settings
        # on and school stat > 0xe, clamp (<1 -> 0, >0x59 -> 0x5a).
        self.assertEqual(school_resist_getter(
            0, modified=20.4, school_skill_stat=15, settings_on=True), 40)
        self.assertEqual(school_resist_getter(
            0, modified=20.4, school_skill_stat=15, settings_on=False), 20)
        self.assertEqual(school_resist_getter(
            0, modified=20.4, school_skill_stat=14, settings_on=True), 20)
        self.assertEqual(school_resist_getter(
            5, modified=95.0, school_skill_stat=0, settings_on=False), 0x5A)
        self.assertEqual(school_resist_getter(
            5, modified=0.4, school_skill_stat=0, settings_on=False), 0)
        with self.assertRaises(ValueError):
            school_resist_getter(
                9, modified=1.0, school_skill_stat=0, settings_on=False)

    def test_school_resist_roll(self):
        # FUN_14006288(pct*0.01f): pct 0 -> 0 and pct > 100 -> 1
        # without a draw; else draw/32767 < p (x87 exact).
        self.assertEqual(school_resist_roll(0, None), 0)
        self.assertEqual(school_resist_roll(150, None), 1)
        self.assertEqual(school_resist_roll(50, 16383), 1)
        self.assertEqual(school_resist_roll(50, 16384), 0)
        with self.assertRaises(ValueError):
            school_resist_roll(50, None)

    def test_pre_roll_resisted(self):
        # FUN_140549a0 pre-roll: roll 1 -> delta 0, flags 0x800,
        # msg 0xfc, debits stand, no effect row.
        out = self.cast(idspec=4, amount=15, flags=0x50,
                        pre_roll=True, school_resist=90, school_draw=0)
        self.assertEqual(out['delta'], 0)
        self.assertTrue(out['resisted'])
        self.assertEqual(out['result_flags'], 0x800)
        self.assertEqual(out['resist_msg'], 0xFC)
        self.assertEqual((out['caster_ep'], out['caster_ap']), (37, 10))
        self.assertNotIn('effect_row', out)

    def test_pre_roll_pass_and_zeroed(self):
        # Roll 0 passes to the arm; bit1 of spell flags zeroes
        # the percent (no draw needed, school_resist may be None).
        out = self.cast(idspec=4, amount=15, flags=0x50,
                        pre_roll=True, school_resist=50,
                        school_draw=32767, duration_base=8)
        self.assertNotIn('resisted', out)
        self.assertEqual(out['effect_row'], (4, 15, 0x450, 0x800))
        zeroed = self.cast(idspec=4, amount=15, flags=0x50,
                           pre_roll=True, spell_flags_110=2,
                           duration_base=8)
        self.assertEqual(zeroed['effect_row'], (4, 15, 0x450, 0x800))

    def test_pre_roll_weapon_immune(self):
        # Target weapon word +0x244 == 1 forces the resist even
        # at pct 0; spell bit0 widens flags to 0x1800.
        out = self.cast(idspec=4, amount=15, flags=0x50,
                        pre_roll=True, school_resist=0,
                        weapon_immune=True, spell_flags_110=1)
        self.assertTrue(out['resisted'])
        self.assertEqual(out['result_flags'], 0x1800)

    def test_side_row_appended(self):
        # First-append side row: same amount/flags/time, side id
        # by param_1+0x4cac key; only when packed time != 0.
        out = self.cast(idspec=4, amount=15, flags=0x50,
                        duration_base=8, side_row_key=0x27)
        self.assertEqual(out['side_row'], (0x3E, 15, 0x450, 0x800))
        self.assertEqual(out['side_msg'], 0xEA)
        out2 = self.cast(idspec=4, amount=15, flags=0x50,
                         duration_base=8, side_row_key=2)
        self.assertEqual(out2['side_row'], (0x44, 15, 0x450, 0x800))
        self.assertIsNone(out2['side_msg'])
        out3 = self.cast(idspec=4, amount=15, flags=0x41,
                         duration_base=8, side_row_key=0x27)
        self.assertNotIn('side_row', out3)

    def test_time_gate_day_mismatch_appends(self):
        # f980 head: flags&2 (SPECF_TIME_DAY) with night phase
        # (0.0) returns 0 before the switch -> resolver appends
        # the row instead of applying the FIRE_DMG arm.
        out = self.cast(idspec=IDSPEC_FIRE_DMG, amount=10,
                        flags=0x442, clock_phase=0.0)
        self.assertTrue(out['time_gated'])
        self.assertEqual(out['delta'], 0)
        self.assertEqual(out['effect_row'], (2, 10, 0x442, 0))
        self.assertEqual(out['target_life'], 80)

    def test_time_gate_pass_and_none(self):
        # Day phase passes the DAY gate (normal DMG draw arm);
        # clock_phase=None disables gating entirely.
        out = self.cast(idspec=IDSPEC_FIRE_DMG, amount=10,
                        flags=0x442, factor_pct=50, draw_rng=0,
                        clock_phase=1.0)
        self.assertNotIn('time_gated', out)
        self.assertEqual(out['delta'], 1)
        out2 = self.cast(idspec=IDSPEC_FIRE_DMG, amount=10,
                         flags=0x442, factor_pct=50, draw_rng=0)
        self.assertEqual(out2['delta'], 1)

    def test_time_gate_night_mismatch_appends(self):
        # flags&4 (SPECF_TIME_NIGHT) with day phase (1.0) gates.
        out = self.cast(idspec=4, amount=15, flags=0x54,
                        clock_phase=1.0, duration_base=8)
        self.assertTrue(out['time_gated'])
        self.assertEqual(out['effect_row'], (4, 15, 0x454, 0x800))

    def test_completion_flags(self):
        # FUN_140549a0 completion bits under the pre-roll gate:
        # append with bit0 -> 0x800|0x1000; positive out with
        # bit0 -> 0x1000 only; DISPELL-like zero out -> 0x800.
        app = self.cast(idspec=4, amount=15, flags=0x50,
                        pre_roll=True, school_resist=0,
                        spell_flags_110=1, duration_base=8)
        self.assertEqual(app['result_flags'], 0x1800)
        pos = self.cast(idspec=IDSPEC_FIRE_DMG, amount=10,
                        flags=(SPECF_VALUE_CHANGE_ABSOLUTE
                               | SPECF_RESIST_GATE_BYPASS),
                        factor_pct=50, draw_rng=0,
                        pre_roll=True, school_resist=0,
                        spell_flags_110=1)
        self.assertEqual(pos['result_flags'], 0x1000)
        zero = self.cast(idspec=IDSPEC_DISPELL, amount=1,
                         flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                         target_status_count=5, target_reload_ok=True,
                         pre_roll=True, school_resist=0)
        self.assertEqual(zero['result_flags'], 0x800)

    def test_amount_word_randomize(self):
        # f980 head (asm 0x1404f9b5): plain amount untouched;
        # encoded lo|hi<<16 draws via FUN_140061e4; negative lo
        # always draws (compare vs 0xffff0000 unreachable).
        self.assertEqual(amount_word_randomize(10, None), 10)
        word = 5 | (15 << 16)
        self.assertEqual(amount_word_randomize(word, 0), 5)
        self.assertEqual(amount_word_randomize(word, 32767), 15)
        self.assertEqual(amount_word_randomize(-5, 0), -5)
        self.assertEqual(amount_word_randomize(-5, 32767), -1)
        self.assertEqual(amount_word_randomize(100 << 16, 16384), 50)
        with self.assertRaises(ValueError):
            amount_word_randomize(word, None)

    def test_amount_word_append_keeps_raw(self):
        # The resolver append row carries the ORIGINAL amount
        # word; only the applied arm sees the drawn value.
        word = 5 | (15 << 16)
        out = self.cast(idspec=4, amount=word, flags=0x41,
                        amount_draw=32767)
        self.assertEqual(out['effect_row'], (4, word, 0x441, 0))

    def test_map_walker_sets_global_flag(self):
        # Case 0x48: *(DAT_1407fb70+0x8c) := 1; no pool effects.
        out = self.cast(idspec=IDSPEC_MAP_WALKER, amount=40,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE)
        self.assertEqual(out['delta'], 0)
        self.assertTrue(out['map_walker'])
        self.assertEqual(out['target_life'], 80)

    def test_summon_arm_duration_split(self):
        # Case 0x4a-0x4d: duration=amount minutes split /1440,/60,%60
        # (C trunc); tech string per id; spawn cell/draw explicit.
        out = self.cast(idspec=0x4d, amount=1500,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        summon_pos=(10, 20), summon_draw=3)
        self.assertEqual(out['delta'], 0)
        self.assertEqual(out['summon']['tech'], 'SUMMONED_L0.M10_Violia')
        self.assertEqual(out['summon']['pos'], (10, 20))
        self.assertEqual(out['summon']['draw'], 3)
        self.assertEqual(out['summon']['duration'],
                         {'days': 1, 'hours': 1, 'minutes': 0})
        neg = self.cast(idspec=0x4a, amount=-90,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        summon_pos=(0, 0), summon_draw=0)
        self.assertEqual(neg['summon']['duration'],
                         {'days': 0, 'hours': -1, 'minutes': -30})
        with self.assertRaises(ValueError):
            self.cast(idspec=0x4b, amount=10,
                      flags=SPECF_VALUE_CHANGE_ABSOLUTE)

    def test_summon_pos_derived_first_ring_order(self):
        # FUN_1400fccc order: (-1,0),(0,-1),(1,0),(0,1),(1,1),
        # (1,-1),(-1,1),(-1,-1); only (1,1) accepted -> picked.
        out = self.cast(idspec=0x4b, amount=60,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        summon_center=(10, 20), summon_draw=5,
                        summon_accept=lambda x, y: (x, y) == (11, 21))
        self.assertEqual(out['summon']['pos'], (11, 21))
        # First-ring immediate accept wins in native order.
        out = self.cast(idspec=0x4b, amount=60,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        summon_center=(10, 20), summon_draw=5,
                        summon_accept=lambda x, y: (x, y) == (9, 20))
        self.assertEqual(out['summon']['pos'], (9, 20))
        # No accept -> center fallback (expansion unmodeled).
        out = self.cast(idspec=0x4b, amount=60,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        summon_center=(10, 20), summon_draw=5,
                        summon_accept=lambda x, y: False)
        self.assertEqual(out['summon']['pos'], (10, 20))

    def test_gate_ids012_never_resisted_and_024_resists(self):
        # Ids 0/1/2: gate percent is the _DAT_140922dc global
        # (file 0.0f) — never fires, no resist inputs required.
        # Id 0 native: *out untouched (0); record amount is the
        # draw [1, damage] (rng 0 -> 1), flags 0x50, field3 8.
        out = self.cast(idspec=IDSPEC_POISON_DMG, amount=10,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        factor_pct=0, draw_rng=0)
        self.assertEqual(out['delta'], 0)
        self.assertEqual(out['records'], [(0, 1, 0x50, 8, -1)])
        self.assertEqual(out['dispatcher_return'], 1)
        # Id 0x24 with getter inputs: draw 20 < pct 50 -> delta 0.
        out24 = self.cast(idspec=0x24, amount=10,
                          flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                          factor_pct=0, resist_pct=50, resist_draw=20)
        self.assertEqual(out24['delta'], 0)

    def test_id01_record_appends(self):
        # Id 0 addon + flags&0x10: native logs and returns 0 with
        # no append and *out unset (None here).
        out = self.cast(idspec=IDSPEC_POISON_DMG, amount=10,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE | 0x10,
                        factor_pct=0, addon=True, draw_rng=0)
        self.assertEqual(out['records'], [])
        self.assertIsNone(out['delta'])
        self.assertEqual(out['dispatcher_return'], 0)
        # Id 0 addon, flags&1 clear: record flags 0x50, amount is
        # the computed damage (addon row_damage draws [lo,hi]
        # internally: row_damage(0,10,0x40,addon=True,rng=0)=8).
        out = self.cast(idspec=IDSPEC_POISON_DMG, amount=10,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        factor_pct=0, addon=True, draw_rng=0)
        self.assertEqual(out['records'], [(0, 8, 0x50, 8, -1)])

        self.assertEqual(out['delta'], 0)
        # Id 1 addon: dur = time_scale*5 = 300 -> packed
        # hours 0 | minutes 5<<8 = 1280; two records 0x1b/0x40;
        # out = damage (addon row_damage draw rng0 -> 8).
        out = self.cast(idspec=1, amount=10,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        factor_pct=0, addon=True, draw_rng=0,
                        time_scale=60)
        self.assertEqual(out['records'],
                         [(0x1B, -1, 0x50, 1280, -1),
                          (0x40, -1, 0x50, 1280, -1)])
        self.assertEqual(out['delta'], 8)
        # Id 1 no-addon: dur = 60 * draw[1,10]@0=1 -> 60s ->

        # packed minutes 1<<8 = 256; out untouched.
        out = self.cast(idspec=1, amount=10,
                        flags=SPECF_VALUE_CHANGE_ABSOLUTE,
                        factor_pct=0, draw_rng=0, time_scale=60)
        self.assertEqual(out['records'],
                         [(0x1B, -1, 0x50, 256, -1),
                          (0x40, -1, 0x50, 256, -1)])
        self.assertEqual(out['delta'], 0)

    def test_dmg_arm_requires_factor_pct(self):
        with self.assertRaises(ValueError):
            self.cast(idspec=0x21, amount=10,
                      flags=SPECF_VALUE_CHANGE_ABSOLUTE)


if __name__ == '__main__':
    unittest.main()
