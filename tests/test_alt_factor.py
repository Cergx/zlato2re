import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]


from replay.alt_factor import (alt_branch_factor, alt_branch_range,
                               alt_crit_defense, alt_full_strike,
                               alt_ranged_draw, crit_mult, crit_pct,
                               def_pct, stat_getter, skill_value,
                               c280_pair, accuracy_pct, alt_range_c704,
                               AltRange, alt85_branch_factor,
                               alt_range_c88c, alt40_branch_factor,
                               range_scale_94c, weapon_skill_value,
                               stat_getter_d3d8, stat_getter_d4c0,
                               effect_scale_9ebc, load_slice_words,
                               SLICE_SKILLS, SLICE_D458, pool_bound_c304,
                               pool_bound_c3b0, pool_tier, cc84_clamp,
                               ap_value, capacity_value,
                               magic_resist_value, attn_resist_value,
                               encumbrance_term)
from replay.physical_damage import physical_damage_after_defense
from replay.combat_state import (CombatState, Fighter, apply_alt_direct_hit,
                                 apply_alt_distributed_hit, set_life)


class AltFactorTests(TestCase):
    def test_crit_mult_base_and_bonuses(self):
        ident = lambda value: value

        def skills(overrides=None):
            out = {i: 0 for i in range(25)}
            out.update(overrides or {})
            return out
        # (0 + 10>>1) * 0.1f rounds to 0.5 in f32, no bonuses.
        self.assertEqual(crit_mult(skills(), 10, 0, False, ident), 0.5)
        # skill6 >= 10 adds 1.0 before mod52.
        self.assertEqual(crit_mult(skills({6: 10}), 10, 0, False, ident),
                         1.5)
        # mod52 sits between the skill6 bonus and the skill24 bonus:
        # (16+5)*0.1f + 1 = 3.1f, doubled 6.2, then +10.
        self.assertEqual(
            crit_mult(skills({6: 10, 24: 16}), 10, 0, False,
                      lambda v: v * 2),
            16.200000286102295)
        # No weapon row: skill14 >= 5 adds 3.0.
        self.assertEqual(crit_mult(skills({14: 5}), 10, None, False, ident),
                         3.5)
        self.assertEqual(crit_mult(skills({14: 4}), 10, None, False, ident),
                         0.5)
        # Row flag 0x10: skill11 branch.
        self.assertEqual(crit_mult(skills({11: 5}), 10, 2, True, ident),
                         1.5)
        # Row kind switch: kind3 -> skill9, kind6 -> skill8, kind8 none.
        self.assertEqual(crit_mult(skills({9: 5}), 10, 3, False, ident),
                         1.5)
        self.assertEqual(crit_mult(skills({8: 5}), 10, 6, False, ident),
                         1.5)
        self.assertEqual(crit_mult(skills({9: 9}), 10, 8, False, ident),
                         0.5)

    def test_crit_pct_and_def_pct(self):
        ident = lambda value: value
        self.assertEqual(crit_pct(0, 10, ident), 0)
        # ((10*0.334f)+(10*0.667f))*0.5f rounds to 5.
        self.assertEqual(crit_pct(10, 10, ident), 5)
        # Add-on ×5 branch: 0 < 100*0.15f.
        self.assertEqual(crit_pct(10, 10, ident, addon=True, flags44=True,
                                  c280_pair=(0, 100)), 25)
        self.assertEqual(crit_pct(10, 10, ident, addon=True, flags44=True,
                                  c280_pair=(100, 100)), 5)
        self.assertEqual(crit_pct(10, 10, ident, addon=True,
                                  c280_pair=(0, 100)), 5)
        # (10+5)*0.334f rounds to 5; row adds ((100*0.005f)+0.5)*2 = 2.
        self.assertEqual(def_pct(10, 5, None, ident), 5)
        self.assertEqual(def_pct(10, 5, (100, 2), ident), 7)
        # Add-on multiplier 1.35 after mod29 when skill4 > 14.
        self.assertEqual(def_pct(10, 5, (100, 2), ident, addon=True,
                                 skill4=15), 9)
        self.assertEqual(def_pct(10, 5, (100, 2), ident, addon=True,
                                 skill4=14), 7)

    def test_stat_getter_clamps(self):
        ident = lambda value: value
        self.assertEqual(stat_getter(0, ident, 0, False, 99), 1)
        self.assertEqual(stat_getter(1, ident, 0, False, 99), 1)
        self.assertEqual(stat_getter(2, ident, 0, False, 99), 2)
        self.assertEqual(stat_getter(50, ident, 0, False, 99), 50)
        self.assertEqual(stat_getter(150, ident, 0, False, 99), 99)
        self.assertEqual(stat_getter(99, ident, 0, False, 99), 99)
        # Bonus field applies only under the +0xc flag.
        self.assertEqual(stat_getter(10, ident, 5, True, 99), 15)
        self.assertEqual(stat_getter(10, ident, 5, False, 99), 10)
        self.assertEqual(stat_getter(10, lambda v: v * 2, 0, False, 99), 20)

    def test_skill_value_bounds(self):
        base = [0] * 27
        bonus = [0] * 27
        base[6] = 10
        bonus[6] = 3
        self.assertEqual(skill_value(base, bonus, 6, False, 99), 10)
        self.assertEqual(skill_value(base, bonus, 6, True, 99), 13)
        self.assertEqual(skill_value(base, bonus, 27, True, 99), 0)
        self.assertEqual(skill_value(base, bonus, 26, True, 99), 0)
        base[6] = -5
        self.assertEqual(skill_value(base, bonus, 6, False, 99), 0)
        base[6] = 150
        self.assertEqual(skill_value(base, bonus, 6, True, 99), 99)

    def test_c280_pair_clamps(self):
        self.assertEqual(c280_pair(50, 999), (50, 999))
        self.assertEqual(c280_pair(0, 999), (0, 999))
        self.assertEqual(c280_pair(-3, 999), (0, 999))
        self.assertEqual(c280_pair(1000, 999), (999, 999))
        self.assertEqual(c280_pair(999, 999), (999, 999))

    def test_accuracy_pct(self):
        ident = lambda value: value

        def skills(overrides=None):
            out = {i: 0 for i in range(25)}
            out.update(overrides or {})
            return out

        # Base-only: ((0*1.5)+0+5)*0.334f+50 = 51.67; tail 5*-0.75.
        self.assertEqual(accuracy_pct(skills(), 10, 0, None, ident, ident),
                         48)
        # No row, skill14 > 9: +20 before the tail.
        self.assertEqual(
            accuracy_pct(skills({14: 10}), 10, 0, None, ident, ident), 68)
        # Ranged row: (20 + 51.67)*0.6 = 43.0; skill9 bonus +15;
        # tail -3.75 -> 54.25 rounds to 54. Melee mod must not run.
        boom = lambda value: (_ for _ in ()).throw(AssertionError)
        self.assertEqual(
            accuracy_pct(skills({9: 10}), 10, 0, (4, False, 20), ident, boom),
            54)
        # Clamp at 90.
        self.assertEqual(
            accuracy_pct(skills({24: 100}), 0, 100, (4, False, 1000),
                         ident, ident),
            90)

    def test_range_c704(self):
        self.assertEqual(alt_range_c704(-1), AltRange(True, 0, 0))
        self.assertEqual(alt_range_c704(5), AltRange(False, None, None))
        got = alt_range_c704(5, (10, 20), v2c=100, f94=2.0, g7c8=3.0,
                             mod_lo=13.0, mod_hi=23.0)
        # scale = ((100*0.005f)+0.5)*2 = 2.0; terms 10*2+3, 20*2+3.
        self.assertEqual((got.low, got.high), (13, 23))
        self.assertEqual((got.term_lo, got.term_hi), (23.0, 43.0))
        # r1 == 0 drops the g7c8 addend on both bounds.
        got = alt_range_c704(5, (0, 20), v2c=100, f94=2.0, g7c8=3.0,
                             mod_lo=0.0, mod_hi=40.0)
        self.assertEqual((got.term_lo, got.term_hi), (0.0, 40.0))

    def test_alt85_factor_matches_a4f8_math(self):
        got = alt85_branch_factor(0, 0, [(0, 100)], 16.649999618530273)
        self.assertEqual(got.argument, 16.649999618530273)
        self.assertEqual(got.percent, 17)
        got = alt85_branch_factor(10, 0, [], 10.0)
        self.assertEqual((got.argument, got.percent), (10.0, 10))

    def test_range_c88c(self):
        self.assertEqual(alt_range_c88c(5), AltRange(False, None, None))
        got = alt_range_c88c(-1, f94=2.0, g7c8=3.0, mod_lo=5.0, mod_hi=19.0)
        self.assertEqual((got.low, got.high), (5, 19))
        self.assertEqual((got.term_lo, got.term_hi), (5.0, 19.0))
        got = alt_range_c88c(5, (10, 20), v2c=100, f94=2.0, g7c8=3.0,
                             mod_lo=23.0, mod_hi=43.0)
        self.assertEqual((got.low, got.high), (23, 43))
        self.assertEqual((got.term_lo, got.term_hi), (23.0, 43.0))
        got = alt_range_c88c(5, (0, 20), v2c=100, f94=2.0, g7c8=3.0,
                             mod_lo=0.0, mod_hi=40.0)
        self.assertEqual((got.term_lo, got.term_hi), (0.0, 40.0))

    def test_alt40_factor_matches_a4f8_math(self):
        got = alt40_branch_factor(0, 0, [(0, 100)], 16.649999618530273)
        self.assertEqual(got.argument, 16.649999618530273)
        self.assertEqual(got.percent, 17)

    def test_range_scale_and_weapon_skill(self):
        self.assertEqual(range_scale_94c(100, 0, 0), 2.0)
        self.assertEqual(range_scale_94c(100, 14, 99), 2.0)
        # skill26 > 14: (min(99,10)*0.1+1) * 2.0 = 4.0.
        self.assertEqual(range_scale_94c(100, 15, 99), 4.0)
        self.assertEqual(range_scale_94c(100, 15, 5), 3.0)
        self.assertAlmostEqual(
            range_scale_94c(100, 0, 0, addon=True, slice_flags=4,
                            row_kind=0),
            2.1, places=6)
        self.assertEqual(
            range_scale_94c(100, 0, 0, addon=True, slice_flags=4,
                            row_kind=1),
            2.0)

        def skills(overrides=None):
            out = {i: 0 for i in range(25)}
            out.update(overrides or {})
            return out

        self.assertEqual(weapon_skill_value(skills({14: 7}), None, False),
                         14.0)
        self.assertEqual(weapon_skill_value(skills({9: 6}), 4, False), 6.0)
        self.assertEqual(
            weapon_skill_value(skills({11: 5}), 0, True), 5.0)
        self.assertEqual(weapon_skill_value(skills({12: 4}), 0, False), 4.0)
        self.assertEqual(weapon_skill_value(skills({7: 3}), 7, False), 3.0)
        self.assertEqual(weapon_skill_value(skills(), 9, False), 0.0)

    def test_stat_getter_d3d8(self):
        ident = lambda value: value
        self.assertEqual(stat_getter_d3d8(10, ident, 0, False, 0, 99), 10)
        self.assertEqual(stat_getter_d3d8(10, ident, 0, False, 5, 99), 11)
        self.assertEqual(stat_getter_d3d8(10, ident, 5, True, 5, 99), 16)
        self.assertEqual(stat_getter_d3d8(0, ident, 0, False, 5, 99), 1)

    def test_stat_getter_d4c0_and_scale(self):
        ident = lambda value: value
        self.assertEqual(stat_getter_d4c0(10, ident, 0, False, 0, 99), 10)
        self.assertEqual(stat_getter_d4c0(10, ident, 0, False, 10, 99), 12)
        self.assertEqual(stat_getter_d4c0(10, ident, 5, True, 10, 99), 17)
        self.assertEqual(stat_getter_d4c0(0, ident, 0, False, 0, 99), 1)
        self.assertEqual(effect_scale_9ebc(0, 0), 1.0)
        self.assertEqual(effect_scale_9ebc(100, 0), 1.9999999776482582)
        self.assertEqual(effect_scale_9ebc(0, 50), 1.9999999776482582)

    def test_load_slice_words(self):
        self.assertEqual(load_slice_words(None), [0] * 71)
        words = load_slice_words(range(71))
        self.assertEqual(len(words), 71)
        self.assertEqual(words[SLICE_D458], 6)
        self.assertEqual(words[SLICE_SKILLS], 11)
        self.assertEqual(load_slice_words([1, 2]), [1, 2] + [0] * 69)

    def test_cc84_clamp(self):
        self.assertEqual(cc84_clamp(-5), 0)
        self.assertEqual(cc84_clamp(0), 0)
        self.assertEqual(cc84_clamp(499999), 499999)
        self.assertEqual(cc84_clamp(500000), 500000)
        self.assertEqual(cc84_clamp(10 ** 9), 500000)

    def test_pool_tier(self):
        self.assertEqual(pool_tier(0), 1)
        self.assertEqual(pool_tier(99), 1)
        self.assertEqual(pool_tier(100), 2)
        self.assertEqual(pool_tier(299), 2)
        self.assertEqual(pool_tier(300), 3)
        self.assertEqual(pool_tier(599), 3)
        self.assertEqual(pool_tier(600), 4)
        self.assertEqual(pool_tier(10 ** 9), 99)

    def test_pool_bounds(self):
        ident = lambda value: value
        # ((10>>1)*3 + 10*3) * (0*0.02+1) = 45.
        self.assertEqual(pool_bound_c304(10, 10, 0, ident), 45)
        # ((10>>1)*3 + 10*3) * (50*0.01f+1) = 45*1.5 = 67.5 -> 68.
        self.assertEqual(pool_bound_c3b0(10, 10, 50, ident), 68)
        self.assertEqual(pool_bound_c304(0, 0, 0, ident), 1)
        self.assertEqual(pool_bound_c3b0(0, 0, 0, ident), 0)
        self.assertEqual(pool_bound_c304(1000, 1000, 0, ident), 999)
        self.assertEqual(pool_bound_c3b0(1000, 1000, 0, ident), 999)

    def test_ap_value(self):
        ident = lambda value: value
        # Vertas: 0 + (5 + 5>>1) + 5 = 12 (native sheet ap_max).
        self.assertEqual(ap_value(0, 5, 5, 0, 0, ident), 12)
        # Slot1 inputs: 1*2/3 + (22 + 14>>1) + 5 = 34.667; the worn
        # mod27 flat +3 row takes it to the native 38.
        self.assertEqual(ap_value(1, 22, 14, 1, 0, lambda v: v + 3), 38)
        self.assertEqual(ap_value(1, 22, 14, 1, 0, ident), 35)
        # skill6 > 14 adds a second +5; encumbrance subtracts.
        self.assertEqual(ap_value(0, 5, 5, 15, 0, ident), 17)
        self.assertEqual(ap_value(0, 5, 5, 0, 3, ident), 9)
        # Clamps: below 6 -> 5, above 59 -> 60.
        self.assertEqual(ap_value(0, 0, 0, 0, 99, ident), 5)
        self.assertEqual(ap_value(0, 100, 100, 0, 0, ident), 60)

    def test_capacity_value(self):
        ident = lambda value: value
        # Vertas: 5*20 + 5*20 + 1 = 201 (sheet shows 20.1).
        self.assertEqual(capacity_value(5, 5, 1, 0, False, ident), 201)
        # Slot1: 8*20 + 15*20 + 20 = 480; flag branch x1.1f -> 528.
        self.assertEqual(capacity_value(8, 15, 20, 1, True, ident), 528)
        self.assertEqual(capacity_value(8, 15, 20, 1, False, ident), 480)
        # skill6 > 4 multiplies by 1.5 (double constant).
        self.assertEqual(capacity_value(5, 5, 1, 5, False, ident), 302)
        self.assertEqual(capacity_value(0, 0, 0, 0, False, ident), 1)
        self.assertEqual(capacity_value(999, 999, 99, 0, False, ident),
                         9999)

    def test_encumbrance_term(self):
        self.assertEqual(encumbrance_term(482, 480), 0)
        self.assertEqual(encumbrance_term(489, 480), 0)
        self.assertEqual(encumbrance_term(490, 480), 1)
        self.assertEqual(encumbrance_term(530, 480), 5)
        self.assertEqual(encumbrance_term(100, 480), 0)

    def test_attn_resist_value(self):
        ident = lambda value: value
        # Vertas: attn 5, skills 0 -> 5 on every element.
        self.assertEqual(attn_resist_value(5, 0, 0, ident), 5)
        # Slot1 elemental (skill1): 14+1+1 + worn flat 2 = 18.
        self.assertEqual(attn_resist_value(14, 1, 1, lambda v: v + 2), 18)
        # Global gate branch: +20 when skill_i > 14.
        self.assertEqual(attn_resist_value(5, 15, 0, ident,
                                           global_on=True), 40)
        self.assertEqual(attn_resist_value(5, 15, 0, ident), 20)
        self.assertEqual(attn_resist_value(100, 0, 0, ident), 90)
        self.assertEqual(attn_resist_value(0, 0, 0, ident), 0)

    def test_magic_resist_value(self):
        ident = lambda value: value
        # Vertas/slot1/slot3 sheet bases: wis + skill5 + skill17.
        self.assertEqual(magic_resist_value(5, 0, 0, ident), 5)
        self.assertEqual(magic_resist_value(9, 1, 1, ident), 11)
        self.assertEqual(magic_resist_value(7, 0, 1, ident), 8)
        # The worn type-0x12 flat row slot1 carries takes the
        # combat-path value to 17 (not the sheet base).
        self.assertEqual(magic_resist_value(9, 1, 1, lambda v: v + 6), 17)
        self.assertEqual(magic_resist_value(0, 0, 0, ident), 0)
        self.assertEqual(magic_resist_value(100, 0, 0, ident), 90)

    def test_full_strike_branches(self):
        from replay.alt_factor import alt_range_c704
        # 0x40 branch: c88c range, a870 factor, shared damage.
        got = alt_full_strike(
            1, 2, 0,
            {'range_fn': alt_range_c88c, 'handle': -1, 'f94': 2.0,
             'g7c8': 3.0, 'mod_lo': 5.0, 'mod_hi': 19.0},
            draw_rng=0,
            crit_bundle={'crit_pct': 0, 'crit_draw': 5},
            hit_config=1,
            factor_bundle={'factor_fn': alt40_branch_factor,
                           'skill6': 10, 'stat610': 0, 'rows': [],
                           'modifier_result': 10.0},
            damage_bundle={'addend': 0},
            mask=0x40)
        self.assertEqual(got.status, 1)
        self.assertEqual(got.event, [1, 2, 0x441, 5, 0])
        self.assertEqual(got.percent, 10)
        # 0x80 branch: defense roll fires early, value preserved.
        got = alt_full_strike(
            1, 2, 0,
            {'range_fn': alt_range_c704, 'handle': 5,
             'row_fields': (10, 20), 'v2c': 100, 'f94': 2.0,
             'g7c8': 3.0, 'mod_lo': 23.0, 'mod_hi': 43.0},
            draw_rng=0,
            crit_bundle={'crit_pct': 0, 'crit_draw': 5},
            hit_config=0,
            defense_bundle={'def_pct': 50, 'def_draw': 0},
            mask=0x80)
        self.assertEqual(got.event, [1, 2, 0x90, 23, 0])
        self.assertEqual(got.status, 1)

    def test_empty_rows_returns_base(self):
        got = alt_branch_factor(10, 0, [], 10.0)
        self.assertEqual(got.argument, 10.0)
        self.assertEqual(got.percent, 10)

    def test_empty_rows_zero(self):
        got = alt_branch_factor(0, 0, [], 0.0)
        self.assertEqual(got.argument, 0.0)
        self.assertEqual(got.percent, 0)

    def test_single_filled_row(self):
        # weight 0.5, term 50.0, f32(50 * f32(0.333)) pinned.
        got = alt_branch_factor(0, 0, [(0, 100)], 16.649999618530273)
        self.assertEqual(got.argument, 16.649999618530273)
        self.assertEqual(got.percent, 17)

    def test_negative_row_reads_unsigned(self):
        got = alt_branch_factor(0, 0, [(0, -1)], 0.0)
        self.assertGreater(got.argument, 1e8)

    def test_modifier_drives_percent(self):
        got = alt_branch_factor(10, 0, [], 5.0)
        self.assertEqual(got.argument, 10.0)
        self.assertEqual(got.percent, 5)

    def test_percent_clamp(self):
        self.assertEqual(alt_branch_factor(0, 0, [], 200.0).percent, 90)
        self.assertEqual(alt_branch_factor(0, 0, [], -5.0).percent, 0)

    def test_factor_percent_feeds_shared_section(self):
        factor = alt_branch_factor(10, 0, [], 10.0)
        plain = physical_damage_after_defense(10, factor.percent)
        boosted = physical_damage_after_defense(10, factor.percent,
                                                hit_config_8c=1, dfe8_flags=0x20)
        self.assertEqual(factor.percent, 10)
        self.assertEqual(plain.rounded_base, 9)
        self.assertEqual(boosted.rounded_base, 10)

    def test_minus_one_handle_zeroes_range(self):
        got = alt_branch_range(-1)
        self.assertEqual((got.ok, got.low, got.high), (True, 0, 0))

    def test_valid_handle_without_row_fails(self):
        got = alt_branch_range(130)
        self.assertEqual((got.ok, got.low, got.high), (False, None, None))

    def test_filled_row_computes_terms(self):
        got = alt_branch_range(130, (10, 20), v2c=0, f94=2.0, g7c8=0.0,
                               mod_lo=10.0, mod_hi=20.0)
        self.assertEqual((got.term_lo, got.term_hi), (10.0, 20.0))
        self.assertEqual((got.ok, got.low, got.high), (True, 10, 20))

    def test_zero_first_field_overrides_offset(self):
        got = alt_branch_range(130, (0, 20), v2c=0, f94=2.0, g7c8=7.5,
                               mod_lo=0.0, mod_hi=20.0)
        self.assertEqual((got.term_lo, got.term_hi), (0.0, 20.0))

    def test_flat_range_skips_rng(self):
        self.assertEqual(alt_ranged_draw(20, 20), 20)
        self.assertEqual(alt_ranged_draw(25, 20), 25)

    def test_zero_rng_draws_low(self):
        self.assertEqual(alt_ranged_draw(10, 20, 0), 10)

    def test_max_rng_draws_high(self):
        self.assertEqual(alt_ranged_draw(0, 1, 32767), 1)

    def test_crit_doubles_base(self):
        got = alt_crit_defense(10, crit_pct=100, crit_draw=0, crit_mult=2.0,
                               hit_config=7)
        self.assertEqual((got.value, got.crit, got.early), (20, True, False))

    def test_no_crit_keeps_base(self):
        got = alt_crit_defense(10, crit_pct=0, crit_draw=None, hit_config=7)
        self.assertEqual((got.value, got.crit, got.early), (10, False, False))

    def test_crit_without_multiplier_fails(self):
        with self.assertRaises(ValueError):
            alt_crit_defense(10, crit_pct=100, crit_draw=0, hit_config=7)

    def test_zero_config_needs_defense_inputs(self):
        with self.assertRaises(ValueError):
            alt_crit_defense(10, crit_pct=0, crit_draw=None, hit_config=0)

    def test_defense_roll_early_keeps_value(self):
        got = alt_crit_defense(10, crit_pct=0, crit_draw=None, hit_config=0,
                               def_pct=100, def_draw=0)
        self.assertEqual((got.value, got.crit, got.early), (10, False, True))

    def test_defense_miss_continues(self):
        got = alt_crit_defense(10, crit_pct=0, crit_draw=None, hit_config=0,
                               def_pct=0, def_draw=None)
        self.assertEqual((got.value, got.crit, got.early), (10, False, False))

    def test_crit_then_early_preserves_boosted_value(self):
        got = alt_crit_defense(10, crit_pct=100, crit_draw=0, crit_mult=2.0,
                               hit_config=0, def_pct=100, def_draw=0)
        self.assertEqual((got.value, got.crit, got.early), (20, True, True))


RANGE_10_20 = {'handle': 130, 'row_fields': (10, 20), 'v2c': 0, 'f94': 2.0,
               'g7c8': 0.0, 'mod_lo': 10.0, 'mod_hi': 20.0}


class AltChainTests(TestCase):
    def test_absent_row_misses_without_late_stages(self):
        got = alt_full_strike(3, 1, 0, {'handle': 130}, hit_config=0)
        self.assertEqual((got.status, got.event, got.crit, got.percent),
                         (0, None, False, None))

    def test_defense_early_sets_flag_bit(self):
        got = alt_full_strike(3, 1, 0, RANGE_10_20, draw_rng=0,
                              crit_bundle={'crit_pct': 0, 'crit_draw': None},
                              hit_config=0,
                              defense_bundle={'def_pct': 100, 'def_draw': 0})
        self.assertEqual((got.status, got.event, got.crit, got.percent),
                         (1, [3, 1, 0x110, 10, 0], False, None))

    def test_ordinary_hit_computes_event(self):
        got = alt_full_strike(
            3, 1, 0, RANGE_10_20, draw_rng=0,
            crit_bundle={'crit_pct': 0, 'crit_draw': None}, hit_config=7,
            factor_bundle={'skill6': 10, 'stat5a8': 0, 'rows': [],
                           'modifier_result': 10.0},
            damage_bundle={'addend': 0})
        self.assertEqual((got.status, got.event, got.crit, got.percent),
                         (1, [3, 1, 0x501, 9, 0], False, 10))

    def test_crit_hit_sets_crit_bit(self):
        got = alt_full_strike(
            3, 1, 0, RANGE_10_20, draw_rng=0,
            crit_bundle={'crit_pct': 100, 'crit_draw': 0, 'crit_mult': 2.0},
            hit_config=7,
            factor_bundle={'skill6': 0, 'stat5a8': 0, 'rows': [],
                           'modifier_result': 0.0},
            damage_bundle={'addend': 0})
        self.assertEqual((got.status, got.event, got.crit, got.percent),
                         (1, [3, 1, 0x503, 20, 0], True, 0))

    def test_direct_hit_deducts_total(self):
        state = CombatState({1: Fighter(1, 'Cergx', 54),
                             3: Fighter(3, 'Ilon', 48)})
        self.assertEqual(apply_alt_direct_hit(state, [3, 1, 0x501, 9, 0]), 9)
        self.assertEqual((state.fighter(1).life, state.fighter(3).life),
                         (45, 48))

    def test_defense_early_leaves_life(self):
        state = CombatState({1: Fighter(1, 'Cergx', 54),
                             3: Fighter(3, 'Ilon', 48)})
        self.assertIsNone(apply_alt_direct_hit(state, [3, 1, 0x110, 10, 0]))
        self.assertEqual((state.fighter(1).life, state.fighter(3).life),
                         (54, 48))

    def test_setter_writes_plain_value(self):
        self.assertEqual(set_life(54, 0, 45), 45)

    def test_setter_protects_lowering(self):
        self.assertEqual(set_life(54, 1, 45), 54)
        self.assertEqual(set_life(54, 1, 60), 60)

    def test_setter_writes_below_zero(self):
        self.assertEqual(set_life(5, 0, -3), -3)

    def test_direct_hit_respects_protection(self):
        state = CombatState({1: Fighter(1, 'Cergx', 54)})
        self.assertEqual(apply_alt_direct_hit(state, [3, 1, 0x501, 9, 0], 1),
                         0)
        self.assertEqual(state.fighter(1).life, 54)

    def test_distribution_halves_and_spends_pool(self):
        state = CombatState({1: Fighter(1, 'Cergx', 54)})
        got = apply_alt_distributed_hit(state, 1, 9, pool_avail=100,
                                        life_base=54)
        self.assertEqual((got['share'], got['pool_after'], got['life']),
                         (4, 96, 49))

    def test_distribution_caps_by_pool(self):
        state = CombatState({1: Fighter(1, 'Cergx', 54)})
        got = apply_alt_distributed_hit(state, 1, 9, pool_avail=2,
                                        life_base=54)
        self.assertEqual((got['share'], got['pool_after'], got['life']),
                         (2, 0, 47))


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
