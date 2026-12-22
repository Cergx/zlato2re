import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.magic_entries import (FLAGS10C_BITS, IDSPEC_IDS,
                                  MAGIC_ENTRY_OFFSETS, PORTED_IDSPEC_IDS,
                                  SPECF_BITS,
                                  TYPE_FLAG_BITS, cast_costs, flags_packed,
                                  load_magic_entries,
                                  player_first_heal_cast, resolve_entry_cast,
                                  to_runtime_float, type_flags_value)


class MagicEntriesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = load_magic_entries()

    def test_entry_census(self):
        # evidence/native-magic-table-contracts.json: 97 entries,
        # 78 with school, 13 per school.
        self.assertEqual(len(self.entries), 97)
        schooled = [e for e in self.entries.values()
                    if e['school_id'] is not None]
        self.assertEqual(len(schooled), 78)
        for school in ('GOD', 'LIGHT', 'NATURE', 'ELEMENTALS', 'SHADOW',
                       'DARK'):
            self.assertEqual(
                sum(1 for e in schooled if e['school'] == school), 13)

    def test_dark_boiling_blood_entry(self):
        # Pinned fixture (tests/test_magic_cost.py): base_EP 0/k_EP 12,
        # base_AP 20/k_AP 0, DARK; special HEALTH_CURRENT -25/0 flags 0x81.
        e = self.entries['dark_boiling_blood']
        self.assertEqual((e['school'], e['school_id']), ('DARK', 5))
        self.assertEqual((e['base_ep'], e['k_ep']), (0, 12))
        self.assertEqual((e['base_ap'], e['k_ap']), (20, 0))
        self.assertEqual(len(e['specials']), 1)
        sp = e['specials'][0]
        self.assertEqual(sp['idspec'], 'IDSPEC_HEALTH_CURRENT')
        self.assertEqual(sp['idspec_id'], 0x30)
        self.assertEqual((sp['base_value'], sp['k_value']), (-25, 0))
        self.assertEqual(sp['flags'], 0x81)
        self.assertEqual(sp['unknown_flags'], [])

    def test_cast_costs_boiling_blood(self):
        # Cergx-like inputs: EP 13 / AP 20 (test_magic_cost pins).
        e = self.entries['dark_boiling_blood']
        self.assertEqual(cast_costs(e, 11, 1, 1), (13, 20))

    def test_weapon_entry_has_no_cast_costs(self):
        e = self.entries['wpn_arrow']
        self.assertIsNone(e['school_id'])
        self.assertIsNone(cast_costs(e, 11, 1, 1))

    def test_unknown_spec_flags_preserved(self):
        # Every scr SPECF name is registered (FUN_0042016c, 10 bits):
        # no parsed special keeps unknown flags anymore.
        for e in self.entries.values():
            for sp in e['specials']:
                self.assertEqual(sp['unknown_flags'], [], e['name'])
                self.assertIsNotNone(sp['flags'], e['name'])

    def test_idspec_census_complete(self):
        # FUN_0041fd20: 78 ids contiguous 0..77; every distinct
        # special name used in magic.scr resolves numerically.
        self.assertEqual(len(IDSPEC_IDS), 78)
        self.assertEqual(sorted(IDSPEC_IDS.values()), list(range(78)))
        used = {s['idspec'] for e in self.entries.values()
                for s in e['specials']}
        self.assertTrue(used)
        for name in used:
            self.assertIn(name, IDSPEC_IDS)
        # SPECF_TIME_IMMEDIATE is bit 0x10 (FUN_0042016c).
        self.assertEqual(SPECF_BITS['SPECF_TIME_IMMEDIATE'], 0x10)
        imm = [s for e in self.entries.values() for s in e['specials']
               if 'SPECF_TIME_IMMEDIATE' in s['flag_names']]
        self.assertTrue(imm)
        for sp in imm:
            self.assertTrue(sp['flags'] & 0x10)

    def test_resolve_entry_cast_boiling_blood(self):
        # End-to-end: boiling_blood at Cergx-like inputs debits
        # EP 13/AP 20 and deals 20 (pinned fixture values).
        e = self.entries['dark_boiling_blood']
        out = resolve_entry_cast(
            e, caster_ep=33, caster_ap=27, caster_life=80,
            caster_life_max=80, target_life=80, target_energy=50,
            intel=11, skill17=1, school_skill=1, amount_draw=0)
        self.assertTrue(out['cast'])
        self.assertEqual(out['idspec'], 'IDSPEC_HEALTH_CURRENT')
        self.assertEqual((out['ep_cost'], out['ap_cost']), (13, 20))
        self.assertEqual((out['caster_ep'], out['caster_ap']), (20, 7))
        self.assertEqual(out['delta'], 20)
        self.assertEqual(out['target_life'], 60)

    def test_resolve_entry_cast_dark_death_mirror_chain(self):
        # RE-C647 r2 (Iteration2959): retained native captures
        # runs/formula-100/live-formula71/72 - cast EP 50->45 exact, the
        # second cast AP 13->3 at the priced 10, and the appended record
        # [0, roll, 0x50, 8, -1] on the target with the roll in [1, 11].
        # Each stage is asserted separately so one can fail alone.
        e = self.entries['dark_death_mirror']
        kw = dict(caster_ep=50, caster_ap=38, caster_life=80,
                  caster_life_max=80, target_life=44, target_energy=86,
                  intel=11, skill17=1, school_skill=1, amount_draw=0,
                  effect_records=[], factor_pct=100, draw_rng=0.5)
        # The simulate_battle hero_spell path passes no factor/draw inputs,
        # so the entry is refused there today (named limit, not cast).
        refused = resolve_entry_cast(
            e, **{k: v for k, v in kw.items()
                  if k not in ('factor_pct', 'draw_rng')})
        self.assertFalse(refused['cast'])
        self.assertEqual(refused['reason'], 'missing-factor-pct')
        # cost stage (priced before any write)
        self.assertEqual((refused['ep_cost'], refused['ap_cost']), (5, 10))
        out = resolve_entry_cast(e, **kw)
        self.assertTrue(out['cast'])
        # debit stage
        self.assertEqual((out['caster_ep'], out['caster_ap']), (45, 28))
        # append stage: the IDSPEC_POISON_DMG row as a random amount in the
        # ranged magnitude, absolute, 8 s, permanent
        record = tuple(out['records'][0])
        self.assertEqual(record[0], 0)
        self.assertTrue(1 <= record[1] <= 11, record)
        self.assertEqual(record[2:], (80, 8, -1))
        # pool/effect stage: an effect, so the target's LIFE is unchanged
        self.assertEqual(out['target_life'], 44)


    def test_resolve_entry_cast_brick_wall_buff_row(self):
        # elem_brick_wall specials are *_RES ids (no FUN_1404f980
        # case): the cast debits and the resolver appends the first
        # special's row (HACKING_RES 19, amount 16 at scale
        # spell_scale(11,1); duration trunc(2*scale+0)=2 packed
        # (2%60)<<8 | 0 = 0x200; flags 0x50 | 0x400).
        e = self.entries['elem_brick_wall']
        out = resolve_entry_cast(
            e, caster_ep=33, caster_ap=27, caster_life=80,
            caster_life_max=80, target_life=80, target_energy=50,
            intel=11, skill17=1, school_skill=1)
        self.assertTrue(out['cast'])
        self.assertEqual(out['idspec'], 'IDSPEC_HACKING_RES')
        self.assertEqual((out['ep_cost'], out['ap_cost']), (5, 10))
        self.assertEqual(out['delta'], 0)
        self.assertEqual(out['effect_row'], (19, 16, 0x450, 0x200))

    def test_resolve_entry_cast_gods_ice_blood_buff_row(self):
        # First special POISON_RES (id 3): amount 16; duration
        # trunc(0*scale+8)=8 packed 0x800.
        e = self.entries['gods_ice_blood']
        out = resolve_entry_cast(
            e, caster_ep=33, caster_ap=27, caster_life=80,
            caster_life_max=80, target_life=80, target_energy=50,
            intel=11, skill17=1, school_skill=0)
        self.assertTrue(out['cast'])
        self.assertEqual(out['idspec'], 'IDSPEC_POISON_RES')
        self.assertEqual(out['effect_row'], (3, 16, 0x450, 0x800))

    def test_resolve_entry_cast_pre_roll_resisted(self):
        # FUN_140549a0 pre-roll pass-through: pct 90 with draw 0
        # resists the whole cast (delta 0, flags 0x800, msg 0xfc,
        # no effect row; debits stand).
        e = self.entries['gods_ice_blood']
        out = resolve_entry_cast(
            e, caster_ep=33, caster_ap=27, caster_life=80,
            caster_life_max=80, target_life=80, target_energy=50,
            intel=11, skill17=1, school_skill=0,
            pre_roll=True, school_resist=90, school_draw=0)
        self.assertTrue(out['cast'])
        self.assertTrue(out['resisted'])
        self.assertEqual(out['result_flags'], 0x800)
        self.assertEqual(out['delta'], 0)
        self.assertNotIn('effect_row', out)

    def test_resolve_entry_cast_effect_records_join(self):
        # Resolver append join: effect_row/side_row become
        # 5-dword status records via status_append (FUN_1401792c);
        # capacity 0 and resisted casts append nothing; the
        # appended record then ticks via tick_timed_durations.
        from replay.effect_rows import tick_timed_durations
        e = self.entries['gods_ice_blood']
        kw = dict(caster_ep=33, caster_ap=27, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=11, skill17=1, school_skill=0)
        out = resolve_entry_cast(e, effect_records=[], side_row_key=0x27,
                                 **kw)
        self.assertEqual(out['effect_records'],
                         [(3, 16, 0x450, 0x800, -1),
                          (0x3E, 16, 0x450, 0x800, -1)])
        capped = resolve_entry_cast(e, effect_records=[],
                                    effect_capacity=0, **kw)
        self.assertEqual(capped['effect_records'], [])
        resisted = resolve_entry_cast(
            e, effect_records=[(9, 1, 0x41, 0, -1)], pre_roll=True,
            school_resist=90, school_draw=0, **kw)
        self.assertEqual(resisted['effect_records'], [(9, 1, 0x41, 0, -1)])
        ticked = tick_timed_durations(out['effect_records'][:1], 3)
        self.assertEqual(ticked, [(3, 16, 0x450, 0x500, -1)])

    def test_resolve_entry_cast_refusals(self):
        e = self.entries['dark_boiling_blood']
        kw = dict(caster_ep=33, caster_ap=27, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=11, skill17=1, school_skill=1, amount_draw=0)
        poor = resolve_entry_cast(e, **{**kw, 'caster_ep': 12})
        self.assertEqual(poor['reason'], 'unaffordable')
        self.assertEqual(poor['ep_cost'], 13)
        fake = dict(e)
        fake['specials'] = [dict(e['specials'][0], flags=None,
                                 unknown_flags=['SPECF_TIME_IMMEDIATE'])]
        unk = resolve_entry_cast(fake, **kw)
        self.assertEqual(unk['reason'], 'unknown-spec-flags')
        self.assertEqual(unk['unknown_flags'], ['SPECF_TIME_IMMEDIATE'])
        wpn = resolve_entry_cast(self.entries['wpn_arrow'], **kw)
        self.assertEqual(wpn['reason'], 'no-cost-fields')

    def test_targeting_fields_census_matches_evidence(self):
        # Cross-check every parsed targeting field against the
        # independent Dec13 census (native-magic-targeting-flags).
        import json
        census = json.loads((ROOT / 'evidence'
                             / 'native-magic-targeting-flags.json')
                            .read_text(encoding='utf-8'))
        by_name = {e['name']: e for e in census['entries']}
        self.assertEqual(set(by_name), set(self.entries))
        for name, ref in by_name.items():
            got = self.entries[name]
            self.assertEqual(sorted(got['type_flags']),
                             sorted(ref['flags']), name)
            for field in ('time_apply', 'enclosed_space', 'aimed_cast',
                          'rt_mode', 'speed_correcting', 'play_mode',
                          'radius_damage', 'source_y', 'destination_y',
                          'need_trace', 'ai_one_apply'):
                self.assertEqual(got[field], ref[field],
                                 '%s.%s' % (name, field))
            self.assertEqual([s['idspec'] for s in got['specials']],
                             ref['special'], name)

    def test_targeting_gate(self):
        e = self.entries['dark_boiling_blood']  # ENEMY, aimed_cast=1
        kw = dict(caster_ep=33, caster_ap=27, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=11, skill17=1, school_skill=1, amount_draw=0)
        ally = resolve_entry_cast(e, target_kind='ally', **kw)
        self.assertEqual(ally['reason'], 'target-kind-mismatch')
        self.assertFalse(ally['cast'])
        none = resolve_entry_cast(e, target_present=False, **kw)
        self.assertEqual(none['reason'], 'needs-target')
        foe = resolve_entry_cast(e, target_kind='enemy', **kw)
        self.assertTrue(foe['cast'])

    def test_runtime_struct_offsets(self):
        # Loader offsets per EXE FUN_00428cb8 (evidence
        # magic-cost-20261213.json): scr field -> template record.
        self.assertEqual(MAGIC_ENTRY_OFFSETS['radius_damage'], 0x114)
        self.assertEqual(MAGIC_ENTRY_OFFSETS['flags_packed'], 0x10C)
        self.assertEqual(MAGIC_ENTRY_OFFSETS['type_flags'], 0x110)
        self.assertEqual(MAGIC_ENTRY_OFFSETS['school'], 0x118)
        self.assertEqual(MAGIC_ENTRY_OFFSETS['base_ep'], 0x4CB8)
        self.assertEqual(MAGIC_ENTRY_OFFSETS['k_ep'], 0x4CBC)
        self.assertEqual(MAGIC_ENTRY_OFFSETS['base_ap'], 0x4CB0)
        self.assertEqual(MAGIC_ENTRY_OFFSETS['specials'], 0x4CC4)
        self.assertEqual(MAGIC_ENTRY_OFFSETS['specials_count'], 0x4CC8)

    def test_runtime_float_conversion(self):
        # FUN_00428cb8: FILD -> FMUL [0x484cc4]=0.01f -> FSTP.
        self.assertEqual(to_runtime_float(100), 1.0)
        self.assertEqual(to_runtime_float(0), 0.0)
        self.assertAlmostEqual(to_runtime_float(65), 0.65, places=6)
        wpn = self.entries['wpn_arrow']
        self.assertEqual(to_runtime_float(wpn['speed_correcting']), 1.0)

    def test_flags_packed_bits(self):
        # FUN_00428cb8 dispatch: enclosed bit0, need_trace bit1,
        # SIMPLE bit2 / else bit3, rt_mode bit4, aimed_cast bit5.
        self.assertEqual(FLAGS10C_BITS['play_random'], 0x08)
        synthetic = {'enclosed_space': 0, 'need_trace': 1,
                     'play_mode': 'RANDOM', 'rt_mode': 1,
                     'aimed_cast': 0}
        self.assertEqual(flags_packed(synthetic), 0x02 | 0x08 | 0x10)
        b = self.entries['dark_boiling_blood']
        # enclosed 1, need_trace absent, SIMPLE, rt 0, aimed 1.
        self.assertEqual(flags_packed(b), 0x01 | 0x04 | 0x20)

    def test_type_flags_value(self):
        # FUN_004280c0: ENEMY=1 ALLY=2 HEALING=4 WEAPON=8 EFFECT=0x10.
        self.assertEqual(TYPE_FLAG_BITS['FMT_HEALING'], 4)
        b = self.entries['dark_boiling_blood']
        self.assertEqual(type_flags_value(b), 1)

    def test_player_first_heal_cast(self):
        healing = [e for e in self.entries.values()
                   if 'FMT_HEALING' in e['type_flags']]
        self.assertEqual(len(healing), 6)
        ordered = [self.entries['dark_boiling_blood']] + healing
        hit = player_first_heal_cast(
            ordered, pool_ep=999, pool_ap=999, intel=11, skill17=1)
        self.assertTrue(hit['cast'])
        self.assertEqual(hit['index'], 1)
        self.assertEqual(hit['entry'], healing[0]['name'])
        self.assertEqual(hit['mask'], 0x200)
        self.assertEqual(hit['record_words'], 0x42)
        self.assertGreater(hit['ep_cost'], 0)
        poor = player_first_heal_cast(
            ordered, pool_ep=0, pool_ap=999, intel=11, skill17=1)
        self.assertEqual(poor['reason'], 'no-affordable-healing-spell')

    def test_resolve_entry_cast_dmg_passthrough(self):
        # Real entry gods_paliza_peruna: CRUSHING_DMG base0/k12,
        # flags PERMANENT|ABSOLUTE. amount=trunc(12*1.13)=13;
        # row_damage(0, 13, 0x41) == 13 passthrough.
        e = self.entries['gods_paliza_peruna']
        kw = dict(caster_ep=999, caster_ap=999, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=11, skill17=1, school_skill=0)
        out = resolve_entry_cast(e, factor_pct=0, resist_pct=0,
                                 resist_draw=99, **kw)
        self.assertTrue(out['cast'])
        self.assertEqual(out['idspec'], 'IDSPEC_CRUSHING_DMG')
        self.assertEqual(out['delta'], 13)
        self.assertEqual(out['target_life'], 80)
        refused = resolve_entry_cast(e, **kw)
        self.assertEqual(refused['reason'], 'missing-factor-pct')
        # Getter-fed path: mod_result 13.0 -> factor 13 ->
        # row_damage(13, 13, 0x41): (13*-0.01+1)*13 = 11.31 -> 11.
        fed = resolve_entry_cast(e, dmg_mod_result=13.0, resist_pct=0,
                                 resist_draw=99, **kw)
        self.assertTrue(fed['cast'])
        self.assertEqual(fed['delta'], 11)
        # Getter-fed trio resist: ca4c pct 40 x explicit scale 1.0.
        gfed = resolve_entry_cast(e, factor_pct=0, resist_mod_result=40.0,
                                  resist_scale=1.0, resist_draw=50, **kw)
        self.assertTrue(gfed['cast'])
        self.assertEqual(gfed['delta'], 13)
        gres = resolve_entry_cast(e, factor_pct=0, resist_mod_result=40.0,
                                  resist_scale=1.0, resist_draw=20, **kw)
        self.assertTrue(gres['cast'])
        self.assertEqual(gres['delta'], 0)
        noscale = resolve_entry_cast(e, factor_pct=0,
                                     resist_mod_result=40.0,
                                     resist_draw=50, **kw)
        self.assertEqual(noscale['reason'], 'missing-resist-scale')

    def test_resolve_entry_cast_shared_tail_poison(self):
        # First ported special IDSPEC_POISON_DMG (id 0): factor 0 ->
        # row_damage == amount; native *out untouched (0) and the
        # FUN_1401792c record carries draw[1, amount] (rng 0 -> 1),
        # flags 0x50, field3 8 (corrected 2026-12-15 vs the earlier
        # tail-draw assumption; evidence/dispell-context-20261215
        # sibling census + decomp-srv-4f980.txt id0 arm).
        from replay.effect_rows import dmg_record_appends, row_damage
        from replay.magic_cost import special_value, spell_scale
        e = next(x for x in self.entries.values()
                 if x['specials']
                 and x['specials'][0]['idspec'] == 'IDSPEC_POISON_DMG')
        s = e['specials'][0]
        kw = dict(caster_ep=999, caster_ap=999, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=11, skill17=1, school_skill=0)
        amount = special_value(s['base_value'], s['k_value'],
                               spell_scale(11, 1))
        damage = row_damage(0, amount, s['flags'], 0, draw_rng=0)
        exp_records, exp_delta, _ret = dmg_record_appends(
            0, damage, s['flags'], draw_rng=0)
        out = resolve_entry_cast(e, factor_pct=0, resist_pct=0,
                                 resist_draw=99, draw_rng=0, **kw)
        self.assertTrue(out['cast'])
        self.assertEqual(out['idspec'], 'IDSPEC_POISON_DMG')
        self.assertEqual(out['delta'], exp_delta)
        self.assertEqual(out['records'], exp_records)
        # Id 0 gate percent is the _DAT_140922dc global (file 0.0f):
        # no resist inputs required and supplied inputs cannot fire
        # the gate (corrected 2026-12-15 vs the earlier assumption
        # of a per-id getter; f980 switch has no case 0/1/2).
        plain = resolve_entry_cast(e, factor_pct=0, draw_rng=0, **kw)
        self.assertTrue(plain['cast'])
        self.assertEqual(plain['delta'], exp_delta)
        forced = resolve_entry_cast(e, factor_pct=0, resist_pct=50,
                                    resist_draw=20, draw_rng=0, **kw)
        self.assertTrue(forced['cast'])
        self.assertEqual(forced['delta'], exp_delta)
        # Getter-fed elem factor: mod_result 50 -> pct 50 with zero
        # skills (no +10 bonuses, no addon); skills required.
        # Id 0 out stays untouched (0) regardless of factor.
        _r, eff, _ret = dmg_record_appends(
            0, row_damage(50, amount, s['flags'], 0, draw_rng=0),
            s['flags'], draw_rng=0)
        gfed = resolve_entry_cast(e, elem_factor_mod_result=50.0,
                                  target_skills=[0] * 32, draw_rng=0, **kw)
        self.assertTrue(gfed['cast'])
        self.assertEqual(gfed['delta'], eff)
        noskills = resolve_entry_cast(e, elem_factor_mod_result=50.0,
                                      draw_rng=0, **kw)
        self.assertEqual(noskills['reason'], 'missing-target-skills')

    def test_resolve_entry_cast_dispell_and_map_walker(self):
        # natr_rasseyamagic: sole special IDSPEC_DISPELL (0x47).
        e = self.entries['natr_rasseyamagic']
        kw = dict(caster_ep=999, caster_ap=999, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=11, skill17=1, school_skill=0)
        out = resolve_entry_cast(e, target_status_count=3,
                                 target_reload_ok=True, **kw)
        self.assertTrue(out['cast'])
        self.assertEqual(out['idspec'], 'IDSPEC_DISPELL')
        self.assertEqual(out['delta'], 0)
        self.assertEqual(out['target_status_count'], 0)
        self.assertEqual(out['target_context'], 'reloaded')
        refused = resolve_entry_cast(e, **kw)
        self.assertEqual(refused['reason'], 'missing-target-status-count')
        # MAP_WALKER entry: first ported special in file order.
        mw = next((x for x in self.entries.values()
                   if x['specials'] and any(
                       s['idspec'] == 'IDSPEC_MAP_WALKER'
                       and s['idspec_id'] in PORTED_IDSPEC_IDS
                       for s in x['specials'][:1])), None)
        if mw is not None:
            mout = resolve_entry_cast(mw, **kw)
            self.assertTrue(mout['cast'])
            self.assertEqual(mout['idspec'], 'IDSPEC_MAP_WALKER')
            self.assertTrue(mout['map_walker'])

    def test_resolve_entry_cast_summon(self):
        # First-special SUMMON entry (fixed scr data): resolved cell
        # + draw explicit; duration from scaled amount minutes.
        e = next(x for x in self.entries.values()
                 if x['specials']
                 and x['specials'][0]['idspec'].startswith('IDSPEC_SUMMON'))
        kw = dict(caster_ep=999, caster_ap=999, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=11, skill17=1, school_skill=0)
        out = resolve_entry_cast(e, summon_pos=(5, 6), summon_draw=2, **kw)
        self.assertTrue(out['cast'])
        self.assertTrue(out['idspec'].startswith('IDSPEC_SUMMON'))
        self.assertEqual(out['summon']['pos'], (5, 6))
        self.assertEqual(out['summon']['draw'], 2)
        self.assertEqual(out['delta'], 0)
        refused = resolve_entry_cast(e, **kw)
        self.assertEqual(refused['reason'], 'missing-summon-inputs')

    def test_resolve_entry_cast_immunity_getter_fed(self):
        # First-special id 0x24 (GODS_MAGIC_DMG) entry: factor via
        # imm_factor_mod_result (d0a8 family), resist via
        # imm_resist_mod_result (ccb8 family) + target_skills.
        from replay.effect_rows import row_damage, tail_out_value
        from replay.magic_cost import special_value, spell_scale
        e = next(x for x in self.entries.values()
                 if x['specials']
                 and x['specials'][0]['idspec_id'] == 0x24)
        s = e['specials'][0]
        kw = dict(caster_ep=999, caster_ap=999, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=11, skill17=1, school_skill=0)
        skills = [0] * 32
        skills[0] = 5
        amount = special_value(s['base_value'], s['k_value'],
                               spell_scale(11, 1))
        expected = tail_out_value(
            0x24, row_damage(30, amount, s['flags'], 0, draw_rng=0),
            draw_rng=0)
        out = resolve_entry_cast(
            e, imm_factor_mod_result=30.0, imm_resist_mod_result=40.0,
            target_skills=skills, resist_draw=50, draw_rng=0, **kw)
        self.assertTrue(out['cast'])
        self.assertEqual(out['delta'], expected)
        resisted = resolve_entry_cast(
            e, imm_factor_mod_result=30.0, imm_resist_mod_result=40.0,
            target_skills=skills, resist_draw=20, draw_rng=0, **kw)
        self.assertTrue(resisted['cast'])
        self.assertEqual(resisted['delta'], 0)
        noskills = resolve_entry_cast(
            e, imm_factor_mod_result=30.0, imm_resist_mod_result=40.0,
            resist_draw=50, **kw)
        self.assertEqual(noskills['reason'], 'missing-target-skills')

    def test_resolve_entry_cast_cold_append_float_time_scale(self):
        # IDSPEC_COLD_DMG shared-tail appends pack an integer
        # duration from the native dword time_scale; a float
        # caller value coerces (int) instead of crashing the pack.
        e = self.entries['elem_icetouch']
        kw = dict(caster_ep=999, caster_ap=999, caster_life=80,
                  caster_life_max=80, target_life=80, target_energy=50,
                  intel=10, skill17=5, school_skill=5,
                  caster_energy=50, caster_energy_max=50,
                  factor_pct=50, draw_rng=100, amount_draw=100,
                  effect_records=[], effect_capacity=10)
        as_float = resolve_entry_cast(e, time_scale=2.0, **kw)
        as_int = resolve_entry_cast(e, time_scale=2, **kw)
        self.assertTrue(as_float['cast'])
        self.assertEqual(as_float, as_int)

    def test_header_example_excluded(self):
        # The FORMAT example in the file header is commented out and
        # must not become a parsed entry.
        self.assertNotIn('lala', self.entries)


if __name__ == '__main__':
    unittest.main()
