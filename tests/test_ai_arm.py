"""AI arming model + end-to-end battle scenario (corrected resolver).

Unit: RNG pick bounds, d598 override-or-keep table (both keep
branches), cast mask. Scenario: simulate_battle Ilon turns carry arm
provenance, both live-observed masks appear across seeds, chain
fires only on ranged picks, presentation events cover every strike.
"""
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.ai_arm import (ILON_WEAPON_MASKS, MASK_CAST, MASK_FLEE,
                           MASK_MELEE, MASK_RANGED, MASK_SPECIAL,
                           arm_enemy_attack, cast_gate, chance_roll,
                           d598_resolve, flee_action, interval_attribution,
                           is_silenced,
                           octile_range_distance, pick_cast_spell,
                           resolver_range_distance,
                           resolve_enemy_cast, rng_weapon_pick,
                           pick_hate_destination, spell_dangerous,
                           resolver_cast_exhausted, weapon_flags_word,
                           weapon_masks_from_flags,
                           resolver_weapon_branch,
                           resolver_weapon_tail, weapon_ap_cost,
                           resolver_move_cost, resolver_path_forecast,
                           reach_limit_for, PATH_MAP_MISSING,
                           PATH_COST_MISSING, PATH_NO_ROUTE,
                           PATH_REACH_LIMIT,
                           tick_override,
                           tick_override_with_path, acquire_blocker,
                           matrix_gate)
from replay.combat_sim import presentation_events, simulate_battle


class AiArmTest(unittest.TestCase):
    def test_pick_stays_in_list(self):
        rng = random.Random(7)
        for _ in range(200):
            index, mask = rng_weapon_pick(ILON_WEAPON_MASKS, rng)
            self.assertIn(mask, ILON_WEAPON_MASKS)
            self.assertEqual(ILON_WEAPON_MASKS[index], mask)

    def test_pick_empty_refuses(self):
        with self.assertRaises(ValueError):
            rng_weapon_pick((), random.Random(1))

    def test_d598_override_table(self):
        cases = [
            # (b228_ok, selector, final, overridden)
            (False, 0, MASK_CAST, False),      # keep gate: any mask kept
            (False, 1, MASK_CAST, False),
            (True, 0, MASK_RANGED, True),
            (True, 1, MASK_MELEE, True),
            (True, 2, MASK_SPECIAL, True),
            (True, 3, MASK_CAST, False),       # selector>2 keeps pick
            (True, 99, MASK_CAST, False),
        ]
        for b228_ok, selector, final, overridden in cases:
            got, flag = d598_resolve(MASK_CAST, b228_ok, selector)
            self.assertEqual((got, flag), (final, overridden),
                             (b228_ok, selector))

    def test_arm_keep_branch_final_equals_pick(self):
        rng = random.Random(3)
        for _ in range(50):
            arm = arm_enemy_attack(ILON_WEAPON_MASKS, rng,
                                   b228_ok=False, selector=0)
            self.assertEqual(arm['final_mask'], arm['pick_mask'])
            self.assertFalse(arm['overridden'])

    def test_arm_weapon_code_unbound_by_default(self):
        arm = arm_enemy_attack((MASK_MELEE,), random.Random(5),
                               b228_ok=True, selector=0)
        self.assertIsNone(arm['weapon_code'])

    def test_arm_weapon_code_bound_stage(self):
        # Override to ranged (selector 0); no weapon effect selected:
        # fixed bit order over record+0x164 picks 0x80000 -> 11.
        arm = arm_enemy_attack((MASK_MELEE,), random.Random(5),
                               b228_ok=True, selector=0,
                               weapon_record164=0x80000,
                               weapon_selector_id=-1)
        self.assertEqual(arm['final_mask'], MASK_RANGED)
        self.assertEqual(arm['weapon_code'], 11)
        # Present-key switch branch: type 6, masked 0x40 -> 10.
        arm = arm_enemy_attack((MASK_MELEE,), random.Random(5),
                               b228_ok=False, selector=0,
                               weapon_record164=0,
                               weapon_selector_id=7,
                               weapon_getter_record=(6, 0),
                               weapon_key_present=True)
        self.assertEqual(arm['weapon_code'], 10)

    def test_arm_override_replaces_pick(self):
        arm = arm_enemy_attack((MASK_MELEE,), random.Random(5),
                               b228_ok=True, selector=0)
        self.assertEqual(arm['pick_mask'], MASK_MELEE)
        self.assertEqual(arm['final_mask'], MASK_RANGED)
        self.assertTrue(arm['overridden'])


class FleeTickTest(unittest.TestCase):
    def test_flee_gate_blocks(self):
        self.assertIsNone(flee_action(gate_ok=False, target_pos=(1, 2),
                                      target_key=9))

    def test_flee_unbound_weapon_code(self):
        got = flee_action(gate_ok=True, target_pos=(3, 4), target_key=9)
        self.assertEqual(got['mask'], MASK_FLEE)
        self.assertEqual(got['move_target'], (3, 4))
        self.assertEqual(got['target_key'], 9)
        self.assertIsNone(got['weapon_code'])

    def test_flee_bound_weapon_code_absent_order(self):
        # Masked 0x20 absent-key order: 0x80000 bit first -> 11.
        got = flee_action(gate_ok=True, target_pos=(0, 0), target_key=1,
                          weapon_record164=0xF0000, weapon_selector_id=7,
                          weapon_getter_record=(3, 0),
                          weapon_key_present=False)
        self.assertEqual(got['weapon_code'], 11)

    def test_hate_destination_first_ally_shaped(self):
        records = {9: (0x2, 0, 40, 50), 10: (0x2, 0, 60, 70)}
        # priority >= 2 entries are skipped even when ally-shaped
        self.assertEqual(
            pick_hate_destination([(9, 2), (10, 1)], records), (60, 70))
        # first match wins
        self.assertEqual(
            pick_hate_destination([(9, 0), (10, 0)], records), (40, 50))

    def test_hate_destination_skips_non_ally_and_missing(self):
        records = {9: (0x4, 0, 40, 50),          # flags&0x3e == 4 != 2
                   10: (0x2, 7, 60, 70),          # field150 set
                   11: (0x2, 0, 80, 90)}
        entries = [(8, 0), (9, 0), (10, 1), (11, 1)]
        self.assertEqual(pick_hate_destination(entries, records),
                         (80, 90))
        self.assertEqual(pick_hate_destination([], records), (0, 0))
        self.assertEqual(
            pick_hate_destination([(9, 0)], records), (0, 0))

    def test_tick_override_branches(self):
        self.assertEqual(tick_override(4, (5, 6), True),
                         {'action': 'move', 'dest': (5, 6),
                          'ap_after': 4})
        self.assertEqual(tick_override(3, (5, 6), True)['action'],
                         'end_turn')
        self.assertEqual(tick_override(9, (5, 6), False),
                         {'action': 'end_turn', 'dest': None,
                          'ap_after': 0})

    def test_tick_override_with_path_derives_path_ok(self):
        # ff28 semantics: frontier exhaustion on a small open grid is
        # failure even with AP to burn; budget exhaustion on a large
        # grid is success (partial path) and keeps AP.
        small = dict(width=5, height=5, pass_grid=[-1] * 25,
                     collision=lambda x, y: False, mgr_w=5, mgr_h=5,
                     footprint=[(0, 0)])
        self.assertEqual(
            tick_override_with_path(9, (3, 1), (1, 1), **small),
            {'action': 'end_turn', 'dest': None, 'ap_after': 0})
        large = dict(width=60, height=60, pass_grid=[-1] * 3600,
                     collision=lambda x, y: False, mgr_w=60, mgr_h=60,
                     footprint=[(0, 0)], budget=10)
        self.assertEqual(
            tick_override_with_path(9, (30, 30), (1, 1), **large),
            {'action': 'move', 'dest': (30, 30), 'ap_after': 9})
        # AP gate still applies after a successful path query.
        self.assertEqual(
            tick_override_with_path(3, (30, 30), (1, 1), **large)['action'],
            'end_turn')


class AiArmScenarioTest(unittest.TestCase):
    def test_ilon_events_carry_arm_provenance(self):
        result = simulate_battle(1)
        ilon = [e for e in result['events']
                if e.get('src') == 'ilon' and 'arm' in e and e['arm']]
        self.assertGreater(len(ilon), 0)
        for event in ilon:
            arm = event['arm']
            self.assertIn(arm['final_mask'], ILON_WEAPON_MASKS)
            self.assertEqual(arm['final_mask'], arm['pick_mask'])
            self.assertFalse(arm['overridden'])
            self.assertIn(arm['pick_mask'], ILON_WEAPON_MASKS)

    def test_both_live_masks_appear_across_seeds(self):
        seen = set()
        for seed in range(1, 21):
            for event in simulate_battle(seed)['events']:
                if event.get('arm'):
                    seen.add(event['arm']['final_mask'])
        self.assertEqual(seen, set(ILON_WEAPON_MASKS))

    def test_chain_only_on_ranged_hero_pick(self):
        for seed in range(1, 11):
            for event in simulate_battle(seed)['events']:
                if event.get('via') == 'chain':
                    self.assertEqual(event['src'], 'ilon')
                    self.assertEqual(event['tgt'], 'hero')
                    self.assertEqual(event['arm']['final_mask'],
                                     MASK_RANGED)

    def test_presentation_covers_all_strikes(self):
        result = simulate_battle(1)
        hits = [e for e in result['events'] if e.get('hit')]
        presented = presentation_events(result)
        # one attacker + one target presentation event per hit
        self.assertEqual(len(presented), 2 * len(hits))


class CastArmTest(unittest.TestCase):
    def test_silence_scan(self):
        self.assertFalse(is_silenced([]))
        self.assertFalse(is_silenced([1, 2, 0x48, 0x4A]))
        self.assertTrue(is_silenced([0x49]))
        self.assertTrue(is_silenced([7, 0x49, 9]))

    def test_chance_roll_clamps(self):
        rng = random.Random(1)
        self.assertFalse(any(chance_roll(0.0, rng) for _ in range(50)))
        self.assertFalse(any(chance_roll(-0.5, rng) for _ in range(50)))
        self.assertTrue(all(chance_roll(1.5, rng) for _ in range(50)))

    def test_chance_roll_seeded_sequence(self):
        # Random(0).random() starts 0.8444, 0.7580, 0.4206.
        rng = random.Random(0)
        self.assertEqual([chance_roll(0.5, rng) for _ in range(3)],
                         [False, False, True])

    def test_acquire_blocker_34ae8_semantics(self):
        # FUN_14034ae8: registered combat-flagged occupant at the
        # first blocked intermediate cell; everything else None.
        # Line (2,2)->(18,10): k=6 cell is (8,5).
        W = 20
        base = dict(width=W, height=W, blocked1000=lambda x, y: False,
                    admitted_id=1, registry={7: 'actor7'},
                    flags_of=lambda a: 2)

        def run(pg_cells=(), **over):
            pg = [-1] * (W * W)
            for (x, y, v) in pg_cells:
                pg[y * W + x] = v
            kw = dict(base)
            kw.update(over)
            return acquire_blocker((2, 2), (18, 10), pass_grid=pg, **kw)

        self.assertEqual(run(((8, 5, 7),)), 'actor7')
        self.assertIsNone(run(((8, 5, 7),), flags_of=lambda a: 0x40))
        self.assertIsNone(run(((8, 5, 7),), registry={}))
        self.assertIsNone(run(((8, 5, 7),), registry={7: None}))
        self.assertIsNone(run())  # clear line
        # wall: 0x1000-blocked empty cell -> occupant -1 -> None
        self.assertIsNone(run(
            blocked1000=lambda x, y: (x, y) == (8, 5)))
        # admitted occupant on a 0x1000 cell -> native skips (None)
        self.assertIsNone(run(
            ((8, 5, 1),), blocked1000=lambda x, y: (x, y) == (8, 5)))

    def test_matrix_gate_197c8_semantics(self):
        # FUN_140197c8/FUN_14016998: group leader supplies the
        # relation id; matrix[a][b] > 1 passes; OOB ids -> 2.
        matrix = [[0, 2, 0], [1, 0, 3], [0, 0, 0]]
        gid = {'caster': 7, 'nogroup': 0xFFFFFFFF}
        kw = dict(
            group_id_of=lambda a: gid[a[0]],
            relation_id_of=lambda a: a[1],
            matrix=matrix)
        # no group: caster own id 0 vs target id 1 -> matrix[0][1]=2 > 1
        self.assertTrue(matrix_gate(
            ('nogroup', 0), ('t', 1), group_leader_of=lambda g: None, **kw))
        # grouped: leader id 2 vs target 1 -> matrix[2][1]=0 -> False
        self.assertFalse(matrix_gate(
            ('caster', 0), ('t', 1),
            group_leader_of=lambda g: ('leader', 2), **kw))
        # grouped leader id 1 vs target 2 -> matrix[1][2]=3 -> True
        self.assertTrue(matrix_gate(
            ('caster', 0), ('t', 2),
            group_leader_of=lambda g: ('leader', 1), **kw))
        # unregistered group -> fail-closed False (native null deref)
        self.assertFalse(matrix_gate(
            ('caster', 0), ('t', 1), group_leader_of=lambda g: None, **kw))
        # OOB relation id -> rel 2 -> True
        self.assertTrue(matrix_gate(
            ('nogroup', 0), ('t', 99), group_leader_of=lambda g: None, **kw))

    def test_resolver_weapon_branch_flagged20(self):
        # FUN_14019b84: unflagged always picks; flagged picks in
        # range (dist-3<=range) without gate inputs; far + AP<cost
        # ends turn; failed 0.8/reach/gate flees; empty masks (after
        # AP+gate checks) move_only 6.
        masks = [MASK_MELEE, MASK_RANGED]
        kind, mask = resolver_weapon_branch(
            flagged20=False, dist=99, weapon_range=1, ap=0, ap_cost=9,
            masks=masks, rng=random.Random(3))
        self.assertEqual(kind, 'pick')
        self.assertIn(mask, masks)
        kind, mask = resolver_weapon_branch(
            flagged20=True, dist=8, weapon_range=5, ap=0, ap_cost=9,
            masks=masks, rng=random.Random(3))
        self.assertEqual(kind, 'pick')  # 8-3<=5 in range, AP ignored
        self.assertEqual(
            resolver_weapon_branch(
                flagged20=True, dist=20, weapon_range=5, ap=4, ap_cost=9,
                masks=masks, rng=random.Random(3)),
            ('end_turn', 0))
        for gates in (dict(roll08_ok=False, reach_ok=True, gate_ok=True),
                      dict(roll08_ok=True, reach_ok=False, gate_ok=True),
                      dict(roll08_ok=True, reach_ok=True, gate_ok=False)):
            self.assertEqual(
                resolver_weapon_branch(
                    flagged20=True, dist=20, weapon_range=5, ap=30,
                    ap_cost=9, masks=masks, rng=random.Random(3), **gates),
                ('flee', None))
        self.assertEqual(
            resolver_weapon_branch(
                flagged20=True, dist=20, weapon_range=5, ap=30, ap_cost=9,
                masks=[], rng=random.Random(3), roll08_ok=True,
                reach_ok=True, gate_ok=True),
            ('move_only', 6))
        kind, mask = resolver_weapon_branch(
            flagged20=True, dist=20, weapon_range=5, ap=30, ap_cost=9,
            masks=masks, rng=random.Random(3), roll08_ok=True,
            reach_ok=True, gate_ok=True)
        self.assertEqual(kind, 'pick')

    def test_resolver_weapon_tail_and_cast_exhausted(self):
        # Tail: no path -> end turn AP0; in-range execute move 0;
        # out-of-range move = ROUND(range*-0.5 + path) = 15 for
        # range 10 path 20; unaffordable out-of-range moves only;
        # in-range unaffordable ends turn.
        self.assertEqual(
            resolver_weapon_tail(ap=30, ap_cost=5, weapon_range=10,
                                 dist=3, path_cost=20, path_found=False),
            {'action': 'end_turn', 'ap_after': 0})
        self.assertEqual(
            resolver_weapon_tail(ap=30, ap_cost=5, weapon_range=10,
                                 dist=3, path_cost=20, path_found=True),
            {'action': 'execute', 'ap_after': 30, 'move_cost': 0})
        self.assertEqual(
            resolver_weapon_tail(ap=30, ap_cost=5, weapon_range=10,
                                 dist=25, path_cost=20, path_found=True),
            {'action': 'execute', 'ap_after': 30, 'move_cost': 15})
        self.assertEqual(
            resolver_weapon_tail(ap=10, ap_cost=5, weapon_range=10,
                                 dist=25, path_cost=20, path_found=True),
            {'action': 'move_only', 'ap_after': 10, 'range': 10})
        self.assertEqual(
            resolver_weapon_tail(ap=3, ap_cost=5, weapon_range=10,
                                 dist=3, path_cost=20, path_found=True),
            {'action': 'end_turn', 'ap_after': 0})
        # Cast tail: already-cast + p>=0.5 + picker miss -> AP0.
        self.assertTrue(resolver_cast_exhausted(
            already_cast=True, silenced=False, spell_count=2,
            cooldown_p=0.5, picker_found=False))
        self.assertFalse(resolver_cast_exhausted(
            already_cast=True, silenced=False, spell_count=2,
            cooldown_p=0.49, picker_found=False))
        self.assertFalse(resolver_cast_exhausted(
            already_cast=False, silenced=False, spell_count=2,
            cooldown_p=0.9, picker_found=False))
        self.assertFalse(resolver_cast_exhausted(
            already_cast=True, silenced=True, spell_count=2,
            cooldown_p=0.9, picker_found=False))

    def test_run_d_reference_derived_path(self):
        # Run D (hwbp-run-d.json): DIST 13 READ at 14019d24, move
        # addition 12 READ at 14019fe9 (ESI), range 7 READ. The path
        # result 16 is DERIVED, not read: 12 = TRUNC(16 - 0.5*7) and
        # no other integer path gives 12.
        dist = resolver_range_distance(53 - 43, 97 - 88)  # 10, 9
        self.assertEqual(dist, 13)
        from replay.ai_arm import _f32, RESOLVER_MOVE_COEF
        def move(path):
            return int(_f32(_f32(7) * RESOLVER_MOVE_COEF) + _f32(path))
        self.assertEqual(move(16), 12)
        self.assertEqual([move(p) for p in (15, 17)], [11, 13])
        # ap_cost 15 was not read in D; the F read for the same actor is
        # the only cost input, and any positive cost keeps move_only here
        self.assertEqual(
            resolver_weapon_tail(ap=12, ap_cost=15, weapon_range=7,
                                 dist=dist, path_cost=16,
                                 path_found=True),
            {'action': 'move_only', 'ap_after': 12, 'range': 7})
        # second decision at the recorded post-approach cell: dist 7 READ
        # = range -> move 0; AP 6 < cost -> end turn (native zeroes AP)
        dist = resolver_range_distance(53 - 47, 97 - 92)  # 6, 5
        self.assertEqual(dist, 7)
        self.assertEqual(resolver_move_cost(7, dist, 0), 0)
        self.assertEqual(
            resolver_weapon_tail(ap=6, ap_cost=15, weapon_range=7,
                                 dist=dist, path_cost=0,
                                 path_found=True),
            {'action': 'end_turn', 'ap_after': 0})

    def test_run_f_reference_read_path(self):
        # Run F (hwbp-run-f.json): for id2 the path result 8 is READ at
        # 14019f5d (EAX), with dist 7 (ESI) and range 5 (EDX). move =
        # TRUNC(8 - 2.5) = 5 (ROUND would give 6), 10 + 5 <= 27.
        dist = resolver_range_distance(53 - 47, 97 - 92)
        self.assertEqual(dist, 7)
        self.assertEqual(resolver_move_cost(5, dist, 8), 5)
        self.assertEqual(
            resolver_weapon_tail(ap=27, ap_cost=10, weapon_range=5,
                                 dist=dist, path_cost=8,
                                 path_found=True),
            {'action': 'execute', 'ap_after': 27, 'move_cost': 5})
        # id3 at the same cell distance, range 7 = dist: move 0 and the
        # cost 15 exceeds AP 10 -> end turn (the numeric path value is
        # unused there, but its -1 would have ended the turn earlier)
        self.assertEqual(
            resolver_weapon_tail(ap=10, ap_cost=15, weapon_range=7,
                                 dist=dist, path_cost=0,
                                 path_found=True),
            {'action': 'end_turn', 'ap_after': 0})

    def test_reach_forecast_contract(self):
        # FUN_14021754 at the resolver call (third arg 0 -> limit 500).
        blocked = lambda cell: cell == (9, 9)
        cost = lambda cell: 64
        self.assertEqual(resolver_path_forecast(
            (1, 1), (9, 9), blocked=blocked, route_cost=cost), PATH_NO_ROUTE)
        self.assertEqual(resolver_path_forecast(
            (1, 1), (1, 1), blocked=blocked, route_cost=cost), 0)
        self.assertEqual(resolver_path_forecast(
            (1, 1), (2, 2), blocked=blocked, route_cost=cost, kind=4), 0)
        self.assertEqual(resolver_path_forecast(
            (1, 1), (2, 2), blocked=lambda c: None, route_cost=cost),
            PATH_MAP_MISSING)
        self.assertEqual(resolver_path_forecast(
            (1, 1), (2, 2), blocked=blocked,
            route_cost=lambda c: 'no-route'), PATH_NO_ROUTE)
        self.assertEqual(resolver_path_forecast(
            (1, 1), (2, 2), blocked=blocked, route_cost=lambda c: None),
            PATH_COST_MISSING)
        # >> 3 of the accumulated length; the limit check is on the
        # accumulation itself (>= 500 returns 0x3d, not 62)
        for length, expected in ((63, 7), (64, 8), (499, 62),
                                 (500, PATH_REACH_LIMIT)):
            self.assertEqual(resolver_path_forecast(
                (1, 1), (2, 2), blocked=blocked,
                route_cost=lambda c, n=length: n), expected)
        # the resolver limit is the default 500; 8*AP+8 only with arg 1
        self.assertEqual(reach_limit_for(0), 8)
        self.assertEqual(reach_limit_for(12), 104)
        self.assertEqual(reach_limit_for(12, budgeted=False), 500)
        from ground_movement import reach_limit
        for ap in (0, 12, 40):
            self.assertEqual(reach_limit_for(ap), reach_limit(ap))
            self.assertEqual(reach_limit_for(ap, budgeted=False),
                             reach_limit(ap, budgeted=False))

    def test_weapon_ap_cost_getter(self):
        # FUN_1400a014: base 10 w/o record; governing skill >14 cuts
        # round619c(30*base*0.01); skill26>9 scales (1-0.05*g);
        # global flag stages 0x88/0x10/0x20/0x100.
        def skills(**over):
            out = [0] * 32
            for k, v in over.items():
                out[int(k[1:])] = v
            return out

        self.assertEqual(weapon_ap_cost(skills=skills()), 10)
        self.assertEqual(weapon_ap_cost(skills=skills(s14=15)), 7)
        self.assertEqual(weapon_ap_cost(
            skills=skills(s12=20), base_cost=20, weapon_type=0), 14)
        self.assertEqual(weapon_ap_cost(
            skills=skills(s12=14), base_cost=20, weapon_type=0), 20)
        # flagged record type2: governing skill 11, not type skill 10
        self.assertEqual(weapon_ap_cost(
            skills=skills(s10=20), base_cost=20, weapon_type=2,
            weapon_flags=0x10), 20)
        self.assertEqual(weapon_ap_cost(
            skills=skills(s11=15), base_cost=20, weapon_type=2,
            weapon_flags=0x10), 14)
        # flagged type3 falls to switch skill 9
        self.assertEqual(weapon_ap_cost(
            skills=skills(s9=15), base_cost=20, weapon_type=3,
            weapon_flags=0x10), 14)
        # skill26 scaling + missing-value refusal
        self.assertEqual(weapon_ap_cost(
            skills=skills(s26=10), base_cost=20, skill26_value=10), 10)
        with self.assertRaises(ValueError):
            weapon_ap_cost(skills=skills(s26=10), base_cost=20)
        # global stages: 10 ->*2=20 ->+7=27 ->+6(type0)=33 ->+6=39
        self.assertEqual(weapon_ap_cost(
            skills=skills(s26=10), base_cost=20, weapon_type=0,
            skill26_value=10, global_mode=True, flags_f8=0x1B8), 39)
        # type6 exempt from doubling; no-record global is identity
        self.assertEqual(weapon_ap_cost(
            skills=skills(), base_cost=10, weapon_type=6,
            global_mode=True, flags_f8=0x88), 10)
        self.assertEqual(weapon_ap_cost(
            skills=skills(s14=15), global_mode=True, flags_f8=0x1B8), 7)

    def test_weapon_masks_from_flags(self):
        # FUN_14018648: append order melee/ranged/special, capacity cap.
        self.assertEqual(weapon_masks_from_flags(0x1C0, 8),
                         [MASK_MELEE, MASK_RANGED, MASK_SPECIAL])
        self.assertEqual(weapon_masks_from_flags(0x1C0, 2),
                         [MASK_MELEE, MASK_RANGED])
        self.assertEqual(weapon_masks_from_flags(0x140, 8),
                         [MASK_MELEE, MASK_RANGED])
        self.assertEqual(weapon_masks_from_flags(0x80, 8), [MASK_SPECIAL])
        self.assertEqual(weapon_masks_from_flags(0, 8), [])
        self.assertEqual(weapon_masks_from_flags(0x20, 8), [])

    def test_arm_mode_gate_blocks_override_and_code(self):
        # FUN_1401d598 entry gate (actor+0x5f4 in {DAT_14088dbc, 5}):
        # closed gate keeps the pick, no override, no weapon code.
        arm = arm_enemy_attack((MASK_MELEE,), random.Random(5),
                               b228_ok=True, selector=0,
                               weapon_record164=0, mode_ok=False)
        self.assertEqual(arm['pick_mask'], MASK_MELEE)
        self.assertEqual(arm['final_mask'], MASK_MELEE)
        self.assertFalse(arm['overridden'])
        self.assertIsNone(arm['weapon_code'])
        self.assertFalse(arm['mode_gate'])
        open_arm = arm_enemy_attack((MASK_MELEE,), random.Random(5),
                                    b228_ok=True, selector=0,
                                    weapon_record164=0)
        self.assertEqual(open_arm['final_mask'], MASK_RANGED)
        self.assertTrue(open_arm['mode_gate'])

    def test_weapon_flags_word_derivation(self):
        # FUN_140557d0: no record -> melee; main types from record
        # fields; 3/4/5 world/kind rules; type6 skill gate.
        self.assertEqual(weapon_flags_word(), MASK_MELEE)
        self.assertEqual(weapon_flags_word(
            record_type=0, record_flags8=0x10, has_melee=True,
            has_ranged=True), 0x20 | MASK_MELEE | MASK_RANGED)
        self.assertEqual(weapon_flags_word(
            record_type=2, has_special=True), MASK_SPECIAL)
        self.assertEqual(weapon_flags_word(record_type=9), 0)
        self.assertEqual(weapon_flags_word(
            record_type=3, world_present=False), 0x20)
        self.assertEqual(weapon_flags_word(
            record_type=4, type345_kind=9), 0x20)
        self.assertEqual(weapon_flags_word(
            record_type=5, type345_kind=10), 0)
        self.assertEqual(weapon_flags_word(
            record_type=6, type6_skill8_ok=True, has_melee=True),
            0x20 | MASK_MELEE)
        # Builder chain: flags -> masks (Ilon-like bits 0x140).
        self.assertEqual(
            weapon_masks_from_flags(
                weapon_flags_word(record_type=0, has_melee=True,
                                  has_ranged=True), 8),
            [MASK_MELEE, MASK_RANGED])

    def test_cast_gate_truth_table(self):
        self.assertTrue(cast_gate(1, False, True))
        self.assertFalse(cast_gate(0, False, True))
        self.assertFalse(cast_gate(1, True, True))
        self.assertFalse(cast_gate(1, False, False))

    def test_pick_excludes_unaffordable_and_danger(self):
        spells = [(5, 5, False), (50, 5, False), (1, 1, True),
                  (3, 9, False)]
        rng = random.Random(4)
        for _ in range(30):
            picked = pick_cast_spell(spells, 10, 10, rng)
            self.assertIsNotNone(picked)
            self.assertIn(picked[0], (0, 3))
        self.assertIsNone(pick_cast_spell(spells, 0, 0, rng))
        self.assertIsNone(pick_cast_spell((), 10, 10, rng))

    def test_pick_returns_costs_of_choice(self):
        spells = [(7, 2, False)]
        self.assertEqual(pick_cast_spell(spells, 10, 10,
                                         random.Random(0)), (0, 7, 2))

    # dark_boiling_blood pinned fixture (tests/test_magic_cost.py):
    # base_EP 0/k_EP 12/school DARK(5), intel 11/skill17 1/school
    # skill 1 -> EP 13; special -25 PERMANENT|RELATIVE (0x81) ->
    # health out 20 at LIFE 80. AP: base 10/k 0 -> 10.
    SPELL = {'base_ep': 0, 'k_ep': 12, 'base_ap': 10, 'k_ap': 0,
             'school': 5, 'school_skill': 1, 'special_id': 0x30,
             'special_base': -25, 'special_k': 0,
             'special_flags': 0x81, 'aoe_danger': False}

    def _cast(self, **overrides):
        kwargs = dict(spells=[dict(self.SPELL)], pool_ep=30, pool_ap=20,
                      intel=11, skill17=1, global_mode=False, flags_f8=0,
                      silenced=False, cooldown_ok=True, target_life=80,
                      rng=random.Random(0))
        kwargs.update(overrides)
        return resolve_enemy_cast(**kwargs)

    def test_resolve_cast_end_to_end(self):
        result = self._cast()
        self.assertTrue(result['cast'])
        self.assertEqual(result['spell_index'], 0)
        self.assertEqual(result['mask'], MASK_CAST)
        self.assertEqual(result['enqueue'], 0xC)
        self.assertEqual(result['ep_cost'], 13)
        self.assertEqual(result['ep_after'], 17)
        self.assertEqual(result['ap_cost'], 10)
        self.assertEqual(result['ap_after'], 10)
        self.assertEqual(result['life_damage_out'], 20)
        self.assertEqual(result['target_life_after'], 60)

    def test_resolve_cast_gate_refusals(self):
        self.assertEqual(self._cast(silenced=True),
                         {'cast': False, 'reason': 'gate'})
        self.assertEqual(self._cast(cooldown_ok=False),
                         {'cast': False, 'reason': 'gate'})
        self.assertEqual(self._cast(spells=[]),
                         {'cast': False, 'reason': 'gate'})

    def test_resolve_cast_unaffordable_refused(self):
        self.assertEqual(self._cast(pool_ep=12),
                         {'cast': False, 'reason': 'no-affordable-spell'})
        self.assertEqual(self._cast(pool_ap=9),
                         {'cast': False, 'reason': 'no-affordable-spell'})

    def test_resolve_cast_danger_only_refused(self):
        spell = dict(self.SPELL, aoe_danger=True)
        self.assertEqual(self._cast(spells=[spell]),
                         {'cast': False, 'reason': 'no-affordable-spell'})


class AoeDangerTest(unittest.TestCase):
    TARGET = {'id': 99, 'x604': 100, 'y608': 100}

    def _actor(self, **kw):
        base = {'id': 7, 'present': True, 'flags14': 2, 'field150': 0,
                'life': 50, 'grid150c': 5, 'x604': 100, 'y608': 100}
        base.update(kw)
        return base

    @staticmethod
    def _matrix(value):
        return lambda a, b: value

    def test_octile_metric(self):
        self.assertEqual(octile_range_distance(0, 0), 0)
        self.assertEqual(octile_range_distance(10, 0), 10)
        self.assertEqual(octile_range_distance(10, 10), 14)
        self.assertEqual(octile_range_distance(3, 7), 8)
        self.assertEqual(octile_range_distance(-7, 3), 8)

    def test_range_zero_never_dangerous(self):
        m = self._matrix(2)
        self.assertFalse(spell_dangerous(
            0, 0, 1, self.TARGET, [self._actor()], m))
        self.assertFalse(spell_dangerous(
            0, 8, 1, self.TARGET, [self._actor()], m))

    def test_danger_filters(self):
        m = self._matrix(2)
        self.assertTrue(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor()], m))
        self.assertFalse(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor(id=99)], m))
        self.assertFalse(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor(life=0)], m))
        self.assertFalse(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor(field150=1)], m))
        self.assertFalse(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor(flags14=0)], m))
        self.assertFalse(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor(present=False)], m))
        self.assertFalse(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor()], self._matrix(1)))
        self.assertTrue(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor()], self._matrix(2)))

    def test_danger_range_band_strict_and_flag8(self):
        m = self._matrix(2)
        self.assertTrue(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor(x604=109)], m))
        self.assertFalse(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor(x604=110)], m))
        self.assertFalse(spell_dangerous(
            10, 0, 1, self.TARGET, [self._actor(x604=114)], m))
        self.assertTrue(spell_dangerous(
            10, 8, 1, self.TARGET, [self._actor(x604=114)], m))

    def test_resolve_world_danger_excludes_spell(self):
        world = {'caster_grid': 1, 'target': dict(self.TARGET),
                 'actors': [self._actor(x604=104)],
                 'matrix': self._matrix(2)}
        kwargs = dict(pool_ep=30, pool_ap=20, intel=11, skill17=1,
                      global_mode=False, flags_f8=0, silenced=False,
                      cooldown_ok=True, target_life=80, world=world,
                      rng=random.Random(0))
        s0 = dict(CastArmTest.SPELL, range=10, flags_10c=0,
                  aoe_danger=False)
        s1 = dict(CastArmTest.SPELL, range=2, flags_10c=0,
                  aoe_danger=False)
        result = resolve_enemy_cast(spells=[s0, s1], **kwargs)
        self.assertTrue(result['cast'])
        self.assertEqual(result['spell_index'], 1)
        s1d = dict(s1, range=10)
        self.assertEqual(
            resolve_enemy_cast(spells=[s0, s1d], **kwargs),
            {'cast': False, 'reason': 'no-affordable-spell'})

class RecordedResolverInputsTest(unittest.TestCase):
    """Resolver decisions replayed from the fields recorded live.

    Runs/ai-turn-relations-20261217/hwbp-exits-a.json (points
    14019c46 cast enqueue / 14019d24 in-range pick / 1401a0ec
    out-of-range pick / 1401a08c flee) and hwbp-exits-b.json
    (1401a147 / 14019ff8 end turns / move-only sites).
    """

    def test_unflagged_actors_pick_from_the_recorded_masks(self):
        # Group 21 at (47,92) -> group 219 at (51,96) and back (the
        # actor names come from the packaged-save dictionary, the
        # instance identity from pointer/key/group): the distance
        # comes from the recorded coordinates through the
        # resolver metric, not from a hand-passed 5.
        dist = resolver_range_distance(51 - 47, 96 - 92)
        self.assertEqual(dist, 5)
        rng = random.Random(1)
        # Both actors carry +0x678 with 0x20 clear: the recorded exits
        # were the mask pick.
        for masks in ([64, 256], [64]):
            action, mask = resolver_weapon_branch(
                flagged20=False, dist=dist, weapon_range=5, ap=5,
                ap_cost=None, masks=masks, rng=rng)
            self.assertEqual(action, 'pick')
            self.assertIn(mask, masks)

    def test_the_missing_weapon_cost_flips_the_tail(self):
        # Same recorded state (AP 12, in range): the tail executes or
        # ends the turn depending only on the weapon AP cost, which the
        # run did not record - so ap_cost is the first missing input.
        common = dict(ap=12, weapon_range=7, dist=5, path_cost=0,
                      path_found=True)
        self.assertEqual(resolver_weapon_tail(ap_cost=5, **common),
                         {'action': 'execute', 'ap_after': 12,
                          'move_cost': 0})
        self.assertEqual(resolver_weapon_tail(ap_cost=20, **common),
                         {'action': 'end_turn', 'ap_after': 0})


class RunFIntervalTest(unittest.TestCase):
    """Two id2 decisions of run F replayed from the raw records.

    Fixture tests/fixtures/ai-run-f-interval-20261217.json reduces
    runs/ai-turn-relations-20261217/hwbp-run-f.json (pid 10728,
    hwnd 525966, tid 17584); each value keeps its record point and
    source field, so a claim can be traced back to the raw hit.
    """

    @classmethod
    def setUpClass(cls):
        with open(ROOT / 'tests' / 'fixtures' /
                  'ai-run-f-interval-20261217.json') as fh:
            cls.data = json.load(fh)
        cls.records = cls.data['records']

    def test_mask_in_force_is_before_the_store(self):
        # 14019d24 IS the store `mov [ebp+0xf54], eax`: the hit fires
        # before it executes, so EAX is the new pick and +0xf54 the
        # mask in force until then. Only the last record separates
        # the two readings; the first three coincide.
        decisions = [r for r in self.records
                     if r['point'] == 'custom_14019d24']
        self.assertEqual(len(decisions), 3)
        for rec in decisions:
            self.assertIn(rec['eax_picked_mask'], rec['mask_candidates'])
        last = decisions[-1]
        self.assertEqual(last['eax_picked_mask'], 64)
        self.assertEqual(last['stored_mask_before'], MASK_CAST)
        self.assertNotEqual(last['eax_picked_mask'],
                            last['stored_mask_before'])
        self.assertEqual(decisions[0]['eax_picked_mask'],
                         decisions[0]['stored_mask_before'])

    def test_tail_outcomes_from_the_recorded_registers(self):
        first, npc = self.records[0], self.records[2]
        dist = resolver_range_distance(npc['self_pos'][0] - first['self_pos'][0],
                                       npc['self_pos'][1] - first['self_pos'][1])
        self.assertEqual(dist, first['dist'])
        self.assertEqual(resolver_weapon_tail(
            ap=first['ap'], ap_cost=self.records[1]['eax_weapon_cost'],
            weapon_range=first['weapon_range'], dist=dist, path_cost=0,
            path_found=True),
            {'action': 'end_turn', 'ap_after': 0})
        tail = self.records[4]
        self.assertEqual(resolver_weapon_tail(
            ap=tail['ap'], ap_cost=tail['eax_weapon_cost'],
            weapon_range=tail['weapon_range'], dist=dist,
            path_cost=self.records[3]['eax_path_cost'], path_found=True),
            {'action': 'execute', 'ap_after': 27, 'move_cost': 5})
        # second id2 decision: back in range, so the path result of the
        # earlier search is not reused. The tail of this decision was not
        # recorded; with its AP and the actor's last recorded weapon cost
        # both path costs give the same result.
        last = self.records[5]
        self.assertEqual(
            resolver_weapon_tail(
                ap=last['ap'], ap_cost=10,
                weapon_range=last['weapon_range'], dist=last['dist'],
                path_cost=999, path_found=True),
            resolver_weapon_tail(
                ap=last['ap'], ap_cost=10,
                weapon_range=last['weapon_range'], dist=last['dist'],
                path_cost=0, path_found=True))
        self.assertEqual(resolver_weapon_tail(
            ap=last['ap'], ap_cost=10,
            weapon_range=last['weapon_range'], dist=last['dist'],
            path_cost=999, path_found=True),
            {'action': 'end_turn', 'ap_after': 0})

    def test_interval_is_not_one_action(self):
        interval = self.data['interval']
        got = interval_attribution(
            ap_before=interval['observed']['ap'][0],
            ap_after=interval['observed']['ap'][1],
            ep_before=interval['observed']['ep'][0],
            ep_after=interval['observed']['ep'][1],
            already_cast_before=bool(interval['observed']['already_cast'][0]),
            already_cast_after=bool(interval['observed']['already_cast'][1]),
            admission_ap=interval['admission']['sum'])
        self.assertEqual(got, {'ap_delta': -19, 'cast_count_min': 1,
                               'cast_ep_cost': 2, 'single_action_cost': None,
                               'admission_price': 15,
                               'admission_is_debit': False})
        # Positive control: the price CAN coincide with the delta, so
        # the False above is a measurement, not a constant.
        self.assertTrue(interval_attribution(
            ap_before=20, ap_after=5, ep_before=5, ep_after=5,
            already_cast_before=True, already_cast_after=True,
            admission_ap=15)['admission_is_debit'])
        # Not proven is not absent: a cast before and after gives 0.
        self.assertEqual(interval_attribution(
            ap_before=20, ap_after=5, ep_before=5, ep_after=5,
            already_cast_before=True, already_cast_after=True,
            admission_ap=15)['cast_count_min'], 0)


class ResolverRangeDistanceTest(unittest.TestCase):
    """FUN_14019b84 truncates its octile distance (fldcw 0xC00)."""

    def test_examples(self):
        self.assertEqual(resolver_range_distance(0, 0), 0)
        self.assertEqual(resolver_range_distance(10, 0), 10)
        self.assertEqual(resolver_range_distance(0, -10), 10)
        self.assertEqual(resolver_range_distance(4, 4), 5)   # 5.5
        self.assertEqual(resolver_range_distance(8, 2), 8)   # 8.75
        self.assertEqual(resolver_range_distance(2, 8), 8)   # orientation
        self.assertEqual(resolver_range_distance(-8, 2), 8)  # sign
        self.assertEqual(resolver_range_distance(8, -2), 8)

    def test_truncation_differs_from_the_danger_metric(self):
        # (8,2) is 8.75: 8 truncated, 9 rounded. With range 8 and an
        # unaffordable mask the tail flips between end turn and move.
        self.assertEqual(resolver_range_distance(8, 2), 8)
        self.assertEqual(octile_range_distance(8, 2), 9)
        common = dict(ap=0, ap_cost=10, weapon_range=8, path_cost=0,
                      path_found=True)
        self.assertEqual(resolver_weapon_tail(
            dist=resolver_range_distance(8, 2), **common)['action'],
            'end_turn')
        self.assertEqual(resolver_weapon_tail(
            dist=octile_range_distance(8, 2), **common)['action'],
            'move_only')


if __name__ == '__main__':
    unittest.main()
