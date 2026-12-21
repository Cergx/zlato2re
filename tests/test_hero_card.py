"""Hero-card port tests: both live sheets end to end."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from save_reader import load_world
from replay.hero_card import (_ac_value, _crit_value, derived_stats,
                              effective_stats, effect_totals, worn_bonuses,
                              hero_card)


def card_of(slot):
    buf = open(str(resolve_host_path('authoritative_zlato2') / 'Saves' / slot), 'rb').read()
    return hero_card(load_world(buf)[1])


class CardTests(unittest.TestCase):
    def test_derived_stats_encumbrance(self):
        # Overload term subtracts from the native AP bound.
        base = derived_stats((8, 15, 22, 14, 11, 9, 11), {27: 3}, 20,
                             skills=tuple([0] * 6 + [1] + [0] * 19
                                          + [1]))
        over = derived_stats((8, 15, 22, 14, 11, 9, 11), {27: 3}, 20,
                             skills=tuple([0] * 6 + [1] + [0] * 19
                                          + [1]), encumbrance=3)
        # the term is in the current pool, not in the sheet maximum
        # (four native points; evidence/rl5-c624-ap-max-reproduction)
        self.assertEqual(base['action_points_max'], 38)
        self.assertEqual(base['action_points'], 38)
        self.assertEqual(over['action_points_max'], 38)
        self.assertEqual(over['action_points'], 35)
    def test_life_max_native_sweeps(self):
        # Native disposable sweeps (RE_TASKS board item): derived
        # life_max must reproduce every measured maximum exactly.
        # slot1_constitution_threshold + slot1_worn_life sheets carry
        # full stat tuples at level 20; con_sweep points are str-8
        # level-20 sweeps over effective constitution.
        import json
        for name in ('slot1_constitution_threshold.json',
                     'slot1_worn_life.json'):
            fixture = json.loads((ROOT / 'tests' / 'fixtures'
                                  / name).read_text(encoding='utf-8'))
            for sheet in fixture['sheets']:
                derived = derived_stats(
                    tuple(sheet['stats']), {},
                    sheet.get('level', fixture.get('level')))
                self.assertEqual(derived['life_max'], sheet['maximum'],
                                 '%s str/con=%s' % (name, sheet['stats'][:2]))
        sweep = json.loads((ROOT / 'tests' / 'fixtures'
                            / 'con_sweep_life.json').read_text(
                                encoding='utf-8'))
        for point in sweep['points']:
            derived = derived_stats(
                (8, point['effective_con'], 0, 0, 0, 0, 0), {}, 20)
            self.assertEqual(derived['life_max'], point['life_max'],
                             'con=%s' % point['effective_con'])

    # Vertas derived values are formula outputs.
    # LIFE/ENERGY/AP/capacity use the native bounds and match the
    # fixture (21/21/12/20.1).
    def test_vertas_card(self):
        self.assertEqual(card_of('slot0.sav'), {
            'name': 'Вертас', 'level': 1, 'xp': 0, 'xppts': 300,
            'stats': (5, 5, 5, 5, 5, 5, 5), 'effective_stats': (5, 5, 5, 5, 5, 5, 5),
            'derived_stats': {'life_max': 21, 'energy_max': 21,
                              'action_points_max': 12, 'action_points': 12,
                              'capacity_max': 20.1,
                              'armor_class': 2,
                              # Native (2,2,2) per naked_resist.json;
                              # formula: skills6=0 + attr5*0.334 -> 2.
                              'resist': {'crushing': 2, 'piercing': 2, 'chopping': 2},
                              'magic_resist_base': 5,
                              'immunities': {'shadow': 5, 'elemental': 5,
                                             'nature': 5, 'light': 5,
                                             'gods': 5, 'darkness': 5}},
            'skills': (0,) * 32,
            'weapon_damage': {'reference': None, 'active': False,
                              'crushing': (1, 8), 'piercing': (0, 0),
                              'chopping': (0, 0), 'accuracy': 53},
            'crit_chance': 0,
            'effect_totals': {},
            'worn_bonuses': {},
            'grid': (279, 71),
            'date': (1124, 5, 11), 'time': (6, 52), 'combat': False,
            'worn': ()})

    def test_cergx_card(self):
        self.assertEqual(card_of('slot1.sav'), {
            'name': 'Cergx', 'level': 20, 'xp': 19389, 'xppts': 91,
            'stats': (8, 11, 20, 13, 9, 7, 11),
            'effective_stats': (8, 15, 22, 14, 11, 9, 11),
            'derived_stats': {'life_max': 80, 'energy_max': 50,
                              'action_points_max': 38, 'action_points': 38,
                              'capacity_max': 48.0,
                              'armor_class': 13,
                              'resist': {'crushing': 29, 'piercing': 25, 'chopping': 25},
                              'magic_resist_base': 11,
                              'immunities': {'shadow': 16, 'elemental': 18,
                                             'nature': 41, 'light': 41,
                                             'gods': 41, 'darkness': 24}},
            'skills': (1, 1, 1, 1, 1, 1, 1, 0, 0, 15, 0, 0, 0, 0, 0, 2, 5, 1, 1,
                       2, 5, 1, 1, 1, 5, 1, 1, 0, 0, 0, 0, 8195),
            'weapon_damage': {'reference': 702, 'active': True,
                              'crushing': (23, 30), 'piercing': (24, 36),
                              'chopping': (19, 27), 'accuracy': 90},
            'crit_chance': 4,
            'effect_totals': {7: 4, 52: 18, 51: 3, 29: 5, 42: 25, 47: 25,
                              44: 25, 28: -3, 8: 1, 43: 2, 18: 6, 45: 8,
                              1: 4, 9: 2, 10: 2, 24: 40, 27: 3,
                              11: 2, 26: -30},
            'worn_bonuses': {
                'damage_cold': 4, 'resist_nature_magic': 6,
                'immunity_gods': 25, 'immunity_elemental': 2,
                'immunity_light': 25, 'immunity_darkness': 8,
                'immunity_nature': 25, 'armor_class': 5,
                'crit_chance': 3, 'action_points': 3, 'fame': -3},
            'grid': (56, 86),
            'date': (1125, 9, 11), 'time': (21, 5), 'combat': True,
            'worn': ((11, 265, 1, 100, 1073758724),
                     (17, 233, 1, 100, 2147614828), (15, 6, 1, 100, 524812),
                     (16, 155, 1, 100, 33292), (4, 702, 1, 34, 4629),
                     (9, 922, 50, 100, 3225420056),
                     (12, 297, 1, 97, 1074791172),
                     (14, 381, 1, 96, 3223323140),
                     (17, 236, 1, 100, 2147549228),
                     (15, 76, 1, 100, 262188))})


    # Slot3 (Cergx lv8): formula outputs pinned; crit is the native
    # FUN_1201e384 value 4 (heroes_deviations.json +3 deviation of the
    # old empirical fit, now explained by skill24). LIFE now
    # uses the native c304 bound and matches the native 42 (was 38
    # under the empirical fit). Damage, accuracy 79 and AC-adjacent
    # fields match native sheet reads. Resist is the native getter
    # formula value (10,14,10) (base_resist_probes.json); the old
    # empirical fit pinned (6,5,4).
    def test_slot3_card(self):
        self.assertEqual(card_of('slot3.sav'), {
            'name': 'Cergx', 'level': 8, 'xp': 2889, 'xppts': 18,
            'stats': (8, 8, 18, 13, 9, 7, 11),
            'effective_stats': (8, 8, 18, 13, 9, 7, 11),
            'derived_stats': {'life_max': 42, 'energy_max': 36,
                              'action_points_max': 30, 'action_points': 30,
                              'capacity_max': 32.8,
                              'armor_class': 6,
                              'resist': {'crushing': 10, 'piercing': 14,
                                         'chopping': 10},
                              'magic_resist_base': 8,
                              'immunities': {'shadow': 8, 'elemental': 8,
                                             'nature': 8, 'light': 8,
                                             'gods': 8, 'darkness': 8}},
            'skills': (0, 0, 0, 0, 0, 0, 1, 0, 0, 8, 0, 0, 0, 0, 0, 2, 1, 1,
                       1, 2, 2, 1, 1, 1, 5, 1, 1, 0, 0, 0, 0, 3),
            'weapon_damage': {'reference': 742, 'active': True,
                              'crushing': (17, 20), 'piercing': (14, 29),
                              'chopping': (14, 17), 'accuracy': 79},
            'crit_chance': 4,
            'effect_totals': {54: 3},
            'worn_bonuses': {},
            'grid': (85, 74),
            'date': (1124, 8, 6), 'time': (14, 54), 'combat': False,
            'worn': ((11, 249, 1, 100, 16900), (14, 371, 1, 100, 3223322756),
                 (5, 742, 1, 92, 1073746181),
                 (8, 918, 20, 100, 3225420040))})


    def test_status_row_modes_aggregate_natively(self):
        # One native aggregation: a status row's mode bits decide the
        # result, so two partial sums are NOT an equivalent split.
        from replay.effect_rows import modifier_value
        worn = (19, 10, 0x40, 0, 0)  # a worn value enters as absolute
        # replace discards the additive worn sum
        self.assertEqual(
            modifier_value(0.0, [worn, (19, 25, 0x100, 0, 0)], 19), 25.0)
        worn_only = modifier_value(0.0, [worn], 19)
        status_only = modifier_value(0.0, [(19, 25, 0x100, 0, 0)], 19)
        self.assertEqual(worn_only + status_only, 35.0)  # the split
        # relative scales the base by amount * 0.01 - a modifier_value
        # property with base 10; the combined call always uses base 0
        self.assertEqual(modifier_value(10.0, [(19, 50, 0x80, 0, 0)], 19),
                         15.0)
        # the same modes through the combined entry point itself
        self.assertEqual(effect_totals(
            [], status_records=[(19, 25, 0x100, 0, 0)]), {19: 25})
        self.assertEqual(effect_totals(
            [], status_records=[(19, -5, 0x100, 0, 0),
                                (19, 9, 0x100, 0, 0)]), {19: 9})
        self.assertEqual(effect_totals(
            [], status_records=[(19, 7, 0, 0, 0)]), {19: 0})
        # no mode bits contributes nothing
        self.assertEqual(modifier_value(10.0, [(19, 7, 0, 0, 0)], 19), 10.0)
        # later replace rows keep the max-absolute amount
        self.assertEqual(
            modifier_value(0.0, [(19, -5, 0x100, 0, 0),
                                 (19, 9, 0x100, 0, 0)], 19), 9.0)

    def test_load_time_con_gate_drops_clothing(self):
        # A clothing record is worn at load only when the displayed
        # constitution reaches its requirement; the same shared helper the
        # saved view uses for the gated worn set.
        from replay.hero_card import _effective_rows, _gated_worn_mods
        from replay.hero_card import _template_rows
        from replay.hero_core import parse_hero_core
        from replay.save_reader import load_hero_worn_mods
        buf = (resolve_host_path('authoritative_zlato2')
               / 'Saves' / 'slot1.sav').read_bytes()
        world = load_world(buf)[1]
        worn = load_hero_worn_mods(world)
        stats = parse_hero_core(world)['stats']
        kept, dropped = _gated_worn_mods(worn, stats, 20)
        self.assertEqual(dropped, set())
        self.assertEqual(kept, worn)
        low = (stats[0], -1000) + tuple(stats[2:])
        kept_low, dropped_low = _gated_worn_mods(worn, low, 20)
        self.assertTrue(dropped_low)
        self.assertFalse(dropped_low & {mod[1] for mod in kept_low})
        self.assertEqual(
            len(kept_low),
            len([mod for mod in worn if mod[1] not in dropped_low]))
        # the consequence: the gated aggregation differs from the raw one
        # and equals the aggregation over the kept set alone
        gated = effect_totals(kept_low)
        self.assertNotEqual(gated, effect_totals(worn))
        self.assertEqual(
            gated, effect_totals(tuple(mod for mod in worn
                                       if mod[1] not in dropped_low)))
        dropped_rows = [row for mod in worn if mod[1] in dropped_low
                        for row in _effective_rows([mod], _template_rows)]
        self.assertTrue(dropped_rows)

    def test_load_time_class15_min_level_gate(self):
        # RE-C643 r2 (Iteration2952): native F5 readouts - a class-15 record
        # is relocated by the load-time group gate when the hero level is
        # below the template's minimum-level word (76: 19, 6: 7). Direct
        # calls, so _relocate_wear_gate's fail-open wrapper cannot mask a
        # rule error.
        from hero_card import _group_gated_worn_mods, _group_requirement
        worn = ((15, 6, ()), (15, 76, ()))
        stats = (8, 8, 20, 14, 9, 7, 11)
        stats_attn = (8, 8, 20, 20, 9, 7, 11)  # V6: attention 20 at level 7
        self.assertEqual(_group_gated_worn_mods(worn, stats, 7), {76})
        self.assertEqual(_group_gated_worn_mods(worn, stats_attn, 7), {76})
        self.assertEqual(_group_gated_worn_mods(worn, stats, 18), {76})
        self.assertEqual(_group_gated_worn_mods(worn, stats, 19), set())
        self.assertEqual(_group_gated_worn_mods(((15, 6, ()),), stats, 6), {6})
        self.assertEqual(_group_gated_worn_mods(((15, 6, ()),), stats, 7), set())
        # the L20 hero keeps both accessories worn (retained slot1 point)
        self.assertEqual(_group_gated_worn_mods(worn, stats, 20), set())
        # the class-15 word is never a sheet-stat requirement
        self.assertIsNone(_group_requirement(76))
        # default (no level) keeps the pre-fix behaviour for other callers
        self.assertEqual(_group_gated_worn_mods(worn, stats), set())

    def test_crit_native_formula(self):
        # FUN_1201e384: gate skill24==0 -> 0; slot1/slot2/slot3 inputs
        # (luck 11, skill24 5) -> 4 (slot1 with e51 percent +3 also 4);
        # luck sweep points from crit_word13.json (skill24 5, e51 +3).
        self.assertEqual(_crit_value(11, 0, 0), 0)
        self.assertEqual(_crit_value(11, 5, 0), 4)
        self.assertEqual(_crit_value(11, 5, 3), 4)
        self.assertEqual(_crit_value(3, 5, 3), 2)
        self.assertEqual(_crit_value(27, 5, 3), 6)
        self.assertEqual(card_of('slot2.sav')['crit_chance'], 4)

    def test_ac_global_branch(self):
        # FUN_1201f7a0: global setting + skill4>14 scales the mod-29
        # result by 1.35f BEFORE rounding; default inputs unchanged.
        self.assertEqual(_ac_value(20, 0, 0), 7)
        self.assertEqual(_ac_value(20, 0, 0, global_mode=True,
                                   skill4=15), 9)
        self.assertEqual(_ac_value(20, 0, 0, global_mode=True,
                                   skill4=14), 7)
        self.assertEqual(_ac_value(20, 0, 0, global_mode=False,
                                   skill4=15), 7)

    def test_crit_global_low_life_branch(self):
        # FUN_1201e384 tail: global + flags&0x44 + LIFE<15% max
        # multiplies the CLAMPED value by 5 (no re-clamp).
        self.assertEqual(_crit_value(27, 5, 3, global_mode=True,
                                     flags_f8=0x44, life_current=10,
                                     life_max=150), 30)
        self.assertEqual(_crit_value(27, 5, 3, global_mode=True,
                                     flags_f8=0, life_current=10,
                                     life_max=150), 6)
        self.assertEqual(_crit_value(27, 5, 3, global_mode=True,
                                     flags_f8=0x44, life_current=100,
                                     life_max=150), 6)
        self.assertEqual(_crit_value(27, 5, 3), 6)


class EffectiveStatsTests(unittest.TestCase):
    def test_template_rows_replace_saved_for_accessories(self):
        worn = ((17, 236, ((27, 0),)), (17, 215, ((7, 2),)),
                (12, 297, ((9, 2),)), (15, 76, ((11, 0),)))
        templates = {236: ((27, 3),), 76: ((11, 2),)}
        stats = effective_stats((8, 11, 20, 13, 9, 7, 11), worn,
                                template_rows_of=lambda ref: templates.get(ref))
        # Effect 9 -> intelligence (corrected 2026-12-13 from direct
        # sheet frames, tests/fixtures/ac_con_remeasure.json; the old
        # dexterity reading was masked by both items being worn).
        self.assertEqual(stats, (8, 13, 20, 13, 11, 9, 11))

    def test_clothing_con_gate_and_effect9_intelligence(self):
        # Native load-time gate (ac_con_remeasure.json frames): at
        # level 20, 297 needs displayed con>=12 and 381 >=13. Sheet
        # con8 + two (7,2) accessories = displayed 12: 297 stays
        # (its (9,2) row is intelligence), 381 drops entirely.
        from replay.hero_card import _effective_rows, _gated_worn_mods
        from replay.hero_card import _template_rows
        worn = ((11, 265, ((7, 2),)), (11, 215, ((7, 2),)),
                (12, 297, ((9, 2),)), (14, 381, ((10, 2), (28, 7))))
        gated, dropped = _gated_worn_mods(
            worn, (8, 8, 20, 13, 9, 7, 11), 20)
        self.assertEqual(dropped, {381})
        self.assertEqual(
            effective_stats((8, 8, 20, 13, 9, 7, 11), gated,
                            template_rows_of=lambda ref: None),
            (8, 12, 20, 13, 11, 7, 11))
        kept, dropped_open = _gated_worn_mods(
            worn, (8, 10, 20, 13, 9, 7, 11), 20)
        self.assertEqual(dropped_open, set())
        self.assertEqual(kept, worn)

    def test_strength_and_luck_effects(self):
        worn = ((12, 297, ((6, 2), (12, 3), (13, 9))),)
        self.assertEqual(effective_stats((1, 2, 3, 4, 5, 6, 7), worn,
                                         template_rows_of=lambda ref: None),
                         (3, 2, 3, 4, 5, 6, 10))

    def test_worn_bonuses_names_only_proven_fields(self):
        self.assertEqual(worn_bonuses({1: 4, 22: 5, 30: 5, 52: 18, 7: 4}),
                         {'damage_cold': 4, 'life_max': 5,
                          'capacity_max_raw': 5})

    def test_status_records_application(self):
        # FUN_14050dd0 filter + FUN_14007fb0 aggregation over
        # combined worn+status rows (evidence/modifier-sum-20261215).
        worn = ((12, 297, ((6, 2),)),)
        stats = (10, 2, 3, 4, 5, 6, 7)
        # No status: worn sum path unchanged.
        self.assertEqual(
            effective_stats(stats, worn, template_rows_of=lambda ref: None),
            (12, 2, 3, 4, 5, 6, 7))
        # Absolute status row adds over base+worn.
        status = ((6, 3, 0x40, 0, 0),)
        self.assertEqual(
            effective_stats(stats, worn, template_rows_of=lambda ref: None,
                            status_records=status),
            (15, 2, 3, 4, 5, 6, 7))
        self.assertEqual(
            effect_totals(worn, template_rows_of=lambda ref: None,
                          status_records=status)[6], 5)
        # REPLACE status row dominates (value = replace amount).
        status = ((6, 99, 0x100, 0, 0),)
        self.assertEqual(
            effective_stats(stats, worn, template_rows_of=lambda ref: None,
                            status_records=status)[0], 99)
        # Day-gated row excluded at night phase 0.0.
        status = ((6, 3, 0x42, 0, 0),)
        self.assertEqual(
            effective_stats(stats, worn, template_rows_of=lambda ref: None,
                            status_records=status, phase=0.0)[0], 12)
        self.assertEqual(
            effective_stats(stats, worn, template_rows_of=lambda ref: None,
                            status_records=status, phase=1.0)[0], 15)
        # ctx filter: flags&0x20 with nonzero low halfword skipped.
        status = ((6, 3, 0x60, 5, 0),)
        self.assertEqual(
            effective_stats(stats, worn, template_rows_of=lambda ref: None,
                            status_records=status)[0], 12)

    def test_saved_status_records_ignored_on_load(self):
        # Native FUN_1401d84c load reads stale actor count x 0x14
        # bytes (0 fresh) and discards the file count dword, so a
        # saved status record never reaches the loaded actor
        # (live proof: evidence/buff-record-sheet-load-drop-
        # 20261215.json — sheet resist 25% and resave empty both
        # variants). hero_card(save) must mirror that: inserting
        # a brick_wall record (19,16,0x450,0x200,-1) into slot1
        # changes neither totals nor derived resists.
        import struct
        from replay.save_editor import NativeSave
        from replay import save_reader as sav
        buf = open(str(resolve_host_path('authoritative_zlato2')
                       / 'Saves' / 'slot1.sav'), 'rb').read()
        ns = NativeSave(buf)
        world = ns._world
        body_start = ns._life_offset - sav.HERO_ROOT_LIFE_OFFSET
        (clen,) = struct.unpack_from('<I', world, body_start - 4)
        body = bytes(world[body_start:body_start + clen])
        _recs, off = sav._walk_owner_groups(body)
        count_pos = body_start + off + 8 + 128
        self.assertEqual(struct.unpack_from('<i', world, count_pos)[0], 0)
        struct.pack_into('<i', world, count_pos, 1)
        world[count_pos + 4:count_pos + 4] = struct.pack(
            '<5i', 19, 16, 0x450, 0x200, -1)
        struct.pack_into('<I', world, body_start - 4, clen + 20)
        crafted = hero_card(load_world(ns.rebuild())[1])
        plain = card_of('slot1.sav')
        self.assertEqual(crafted['effect_totals'],
                         plain['effect_totals'])
        self.assertEqual(crafted['derived_stats']['resist'],
                         plain['derived_stats']['resist'])
        self.assertEqual(crafted['derived_stats']['resist']['chopping'],
                         25)

    def test_unmapped_effects_ignored(self):
        worn = ((16, 155, ((18, 6), (45, 8), (28, 7))),)
        self.assertEqual(effective_stats((1, 2, 3, 4, 5, 6, 7), worn,
                                         template_rows_of=lambda ref: None),
                         (1, 2, 3, 4, 5, 6, 7))


if __name__ == '__main__':
    unittest.main(verbosity=2)
