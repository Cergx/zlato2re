"""Scripted battle sim: determinism, invariants, outcome (row 16)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.target_selection import (HateEntry, TargetContext,
                                     TargetRecord, select_target)
from replay.combat_sim import (MAX_LIFE, ORDER, FAMILY_AMMO, begin_turn,
                               install_targeting,
                               combat_sfx_keys, new_battle_state,
                               new_skirmish, presentation_events,
                               simulate_battle, skirmish_action,
                               skirmish_end_turn, skirmish_move,
                               skirmish_start,
                               step_attack, set_life,
                               worn_ranged_family)


class CombatSimTest(unittest.TestCase):
    def test_step_attack_equivalence(self):
        # Viewer skirmish drives step_attack one action at a time;
        # stepping the frozen ORDER with the same seeds/RNG streams
        # must reproduce simulate_battle events/life/ammo exactly
        # (spell path excluded: round-end ticks live in the caller,
        # exercised by the spell tests below via simulate_battle).
        import random
        for seed in (1, 11):
            want = simulate_battle(seed)
            state = new_battle_state()
            rng = random.Random(seed)
            arm_rng = random.Random(seed ^ 0xA11CE)
            events = []
            for rnd in range(1, want['rounds'] + 1):
                for src, tgt in ORDER:
                    if not state['alive'][src] or not state['alive'][tgt]:
                        continue
                    begin_turn(state, src)
                    events.extend(step_attack(state, src, tgt, rng,
                                               arm_rng, rnd))
                    if not state['alive']['ilon']:
                        break
                    if not state['alive']['hero'] and not state['alive']['zem']:
                        break
                else:
                    continue
                break
            self.assertEqual(events, want['events'], 'seed %d' % seed)
            self.assertEqual(state['life'], want['life'])
            self.assertEqual(
                {s: tuple((u, l) for u, l in stacks)
                 for s, stacks in state['ammo'].items()},
                want['ammo_left'])

    def test_turn_ap_is_per_save_and_never_a_global_max(self):
        # A partial map (the training scenario adds only the NPC) is
        # completed from the loaded hero reserve; an explicit hero value
        # wins; nothing assumes the slot1 value 38.
        state = new_battle_state(hero_pools=(50, 25), turn_ap={'ilon': 20})
        self.assertEqual(state['turn_ap'], {'hero': 25, 'ilon': 20})
        state = new_battle_state(hero_pools=(50, 25),
                                 turn_ap={'hero': 7, 'ilon': 20})
        self.assertEqual(state['turn_ap'], {'hero': 7, 'ilon': 20})
        state = new_battle_state(hero_pools=(50, 25))
        self.assertEqual(state['turn_ap'], {'hero': 25})
        # the training shape: a pool AND a turn value for the NPC
        state = new_battle_state(hero_pools=(50, 25),
                                 pools={'ilon': [0, 20]},
                                 turn_ap={'ilon': 20})
        self.assertEqual(state['turn_ap'], {'hero': 25, 'ilon': 20})
        # begin_turn restores the declared turn value at the turn start
        state['pools']['hero'][1] = 3
        begin_turn(state, 'hero')
        self.assertEqual(state['pools']['hero'][1], 25)
        begin_turn(state, 'ilon')
        self.assertEqual(state['pools']['ilon'], [0, 20])

    def test_skirmish_turns_persist(self):
        # Action/turn/round separation: actions persist ammo/LIFE
        # within the hero turn; end_turn (Space) runs AI turns and
        # wraps the round; a dead Ilon ends the battle (no-ops).
        sk = new_skirmish(hero_ammo=((919, 3),), hero_pools=(50, 38),
                          hero_life=80, seed=1)
        st = sk['state']
        self.assertEqual(st['life'], {'hero': 80, 'zem': 44, 'ilon': 99})
        total_arrows = lambda: sum(
            left for _u, left in st['ammo']['hero'])
        for turn in range(3):
            before = total_arrows()
            events = skirmish_action(sk)
            self.assertLessEqual(total_arrows(), before)
            self.assertEqual(sk['round'], turn + 1)
            self.assertEqual(sk['current'], 'hero')
            self.assertTrue(events)
            passed = skirmish_end_turn(sk)
            self.assertTrue(passed)
            self.assertEqual(sk['round'], turn + 2)
            self.assertEqual(sk['current'], 'hero')
        # 3 arrows spent: hero action refuses no-ammo; Ilon cannot
        # die this turn and the turn stays with the hero.
        st['life']['ilon'] = 1
        events = skirmish_action(sk)
        self.assertEqual([e.get('refused') for e in events], ['no-ammo'])
        self.assertTrue(st['alive']['ilon'])
        self.assertEqual(skirmish_action(sk), events)
        # Restock and kill: battle over, further calls are no-ops.
        st['ammo']['hero'].append([919, 5])
        skirmish_action(sk)
        if not st['alive']['ilon']:
            life_hero = st['life']['hero']
            self.assertEqual(skirmish_action(sk), [])
            self.assertEqual(skirmish_end_turn(sk), [])
            self.assertEqual(st['life']['hero'], life_hero)

    def test_skirmish_ap_zero_refuses_without_costs(self):
        # AP admission (FUN_1400a014 <= +0x1504): turn AP 0 refuses
        # with no damage/ammo spend; the hero keeps the turn and
        # may still pass it explicitly (Space).
        sk = new_skirmish(hero_pools=(50, 0), seed=1)
        st = sk['state']
        events = skirmish_action(sk)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['refused'], 'no-ap')
        self.assertEqual(events[0]['ap_cost'], 12)
        self.assertEqual(st['life']['ilon'], 99)
        self.assertEqual(st['ammo']['hero'], [[919, 50], [920, 50]])
        self.assertEqual(sk['round'], 1)
        self.assertEqual(sk['current'], 'hero')
        passed = skirmish_end_turn(sk)
        self.assertEqual([e.get('src') for e in passed], ['ilon'])
        self.assertEqual(sk['round'], 2)

    def test_skirmish_no_ammo_no_retaliation(self):
        # A refused hero action (no-ammo) does not pass the turn:
        # Ilon acts only after an explicit end_turn.
        sk = new_skirmish(hero_ammo=(), seed=1)
        st = sk['state']
        events = skirmish_action(sk)
        self.assertEqual([e.get('src') for e in events], ['hero'])
        self.assertEqual(events[0]['refused'], 'no-ammo')
        self.assertEqual(st['life']['hero'], 80)
        self.assertEqual(sk['round'], 1)
        passed = skirmish_end_turn(sk)
        self.assertEqual([e.get('src') for e in passed], ['ilon'])
        self.assertLess(st['life']['hero'], 80)

    def test_skirmish_ap_debit_and_turn_reset(self):
        # C589 native shape: repeated hero actions in ONE turn
        # debit AP 38->26->14 (cost 12); end_turn recomputes AP
        # at the next hero turn (FUN_140182c0). EP never moves.
        sk = new_skirmish(hero_pools=(50, 38), seed=1)
        st = sk['state']
        ev1 = skirmish_action(sk)[0]
        self.assertEqual((ev1['ap_cost'], ev1['ap_after']), (12, 26))
        ev2 = skirmish_action(sk)[0]
        self.assertEqual((ev2['ap_cost'], ev2['ap_after']), (12, 14))
        self.assertEqual(st['pools']['hero'], [50, 14])
        self.assertEqual(sk['round'], 1)
        skirmish_end_turn(sk)
        self.assertEqual(sk['round'], 2)
        self.assertEqual(st['pools']['hero'], [50, 38])
        ev3 = skirmish_action(sk)[0]
        self.assertEqual(ev3['ap_after'], 26)
        self.assertEqual(st['pools']['hero'], [50, 26])

    def test_skirmish_out_of_range_refuses(self):
        # Range gate (FUN_14019b84 dist-3<=range): dist 100 cells
        # vs range 10 refuses before AP/ammo costs; turn held.
        sk = new_skirmish(positions={'hero': (0, 0), 'ilon': (100, 0)},
                          weapon_range={'hero': 10}, seed=1)
        st = sk['state']
        events = skirmish_action(sk)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['refused'], 'out-of-range')
        self.assertEqual(events[0]['dist'], 100)
        self.assertEqual(st['ammo']['hero'], [[919, 50], [920, 50]])
        self.assertEqual(st['pools']['hero'], [50, 38])
        self.assertEqual(sk['round'], 1)
        self.assertEqual(sk['current'], 'hero')

    def test_skirmish_in_range_dist_formula(self):
        # Native octile dist TRUNC(max+0.375*min): (3,4) -> 5.
        # range 2 admits (5-3<=2) and stamps dist on the event;
        # range 1 refuses (5-3>1) with the same dist pin.
        sk = new_skirmish(positions={'hero': (0, 0), 'ilon': (3, 4)},
                          weapon_range={'hero': 2}, seed=1)
        hero_ev = skirmish_action(sk)[0]
        self.assertNotIn('refused', hero_ev)
        self.assertEqual(hero_ev['dist'], 5)
        self.assertEqual(sk['state']['pools']['hero'], [50, 26])
        sk2 = new_skirmish(positions={'hero': (0, 0), 'ilon': (3, 4)},
                           weapon_range={'hero': 1}, seed=1)
        refused = skirmish_action(sk2)
        self.assertEqual(refused[0]['refused'], 'out-of-range')
        self.assertEqual(refused[0]['dist'], 5)

    def test_ai_turn_out_of_reach_refuses_and_never_fabricates_a_move(self):
        # The AI turn has a target (the port's declared side mapping:
        # Ilon -> hero) but no approach model. With the hero outside the
        # weapon reach the turn refuses out-of-range and stops: no 'move'
        # event, no AP debit, one attempt. The native ordinary-state
        # ghost wanders (route dest) with no target; the approach step
        # itself is not observed natively (no position samples).
        from replay.ai_arm import resolver_range_distance
        sk = new_skirmish(positions={'hero': (0, 0), 'ilon': (20, 20)},
                          weapon_range={'ilon': 1},
                          pools={'ilon': [0, 20]}, weapon_cost={'ilon': 5},
                          seed=1)
        st = sk['state']
        events = skirmish_end_turn(sk)
        ilon = [e for e in events if e.get('src') == 'ilon']
        self.assertEqual(len(ilon), 1)
        self.assertEqual(ilon[0]['refused'], 'out-of-range')
        self.assertEqual(ilon[0]['tgt'], 'hero')
        self.assertEqual(ilon[0]['dist'], resolver_range_distance(20, 20))
        self.assertEqual([e for e in events if 'move' in e], [])
        self.assertEqual(st['pools']['ilon'], [0, 20])
        self.assertEqual(st['life']['hero'], 80)

    def test_ai_turn_control_in_reach_executes(self):
        # Control for the refusal above: same turn machinery, hero in
        # reach -> the attack executes against the hero and debits the
        # modeled cost.
        sk = new_skirmish(positions={'hero': (0, 0), 'ilon': (1, 0)},
                          weapon_range={'ilon': 5},
                          pools={'ilon': [0, 20]}, weapon_cost={'ilon': 5},
                          seed=1)
        events = skirmish_end_turn(sk)
        ilon = [e for e in events
                if e.get('src') == 'ilon' and not e.get('refused')]
        self.assertTrue(ilon)
        self.assertEqual(ilon[0]['tgt'], 'hero')
        # one debit per execution from the 20-AP pool, 5 each - never a
        # double debit: the AP after each execution drops by exactly 5
        self.assertEqual([e['ap_after'] for e in ilon], [15, 10, 5, 0])
        self.assertEqual(sk['state']['pools']['ilon'], [0, 0])
        # the pool is exhausted -> the AP gate ends the turn once
        self.assertEqual([e.get('refused') for e in events
                          if e.get('refused')], ['no-ap'])

    def test_ai_target_is_the_declared_side_not_the_nearest_actor(self):
        # Zemfira stands next to Ilon and the hero far away. The turn
        # target is still the hero (the port's side mapping), so a
        # coordinate approach alone can never be read as target choice.
        sk = new_skirmish(include_zem=True,
                          positions={'hero': (0, 0), 'ilon': (10, 10),
                                     'zem': (11, 10)},
                          weapon_range={'ilon': 100}, seed=1)
        events = skirmish_end_turn(sk)
        ilon = [e for e in events if e.get('src') == 'ilon']
        self.assertTrue(ilon)
        self.assertEqual({e['tgt'] for e in ilon}, {'hero'})

    def test_ai_turn_no_action_against_a_dead_target(self):
        # A hero created dead ends the battle before any AI turn runs:
        # the pass is a no-op, nothing is executed against the corpse.
        sk = new_skirmish(hero_life=0,
                          positions={'hero': (0, 0), 'ilon': (1, 0)},
                          weapon_range={'ilon': 5}, seed=1)
        self.assertEqual(skirmish_end_turn(sk), [])


    def test_skirmish_zem_participation(self):
        # Party cycle: hero action, then end_turn runs Zemfira
        # once before Ilon; zem ammo from caller stacks only.
        sk = new_skirmish(include_zem=True, zem_ammo=((924, 7),),
                          seed=1)
        st = sk['state']
        skirmish_action(sk)
        passed = skirmish_end_turn(sk)
        self.assertEqual([e.get('src') for e in passed],
                         ['zem', 'ilon'])
        self.assertEqual(st['ammo']['zem'], [[924, 6]])
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk['current'], 'hero')
        # Without the flag Zemfira never acts (viewer default).
        sk2 = new_skirmish(seed=1)
        skirmish_action(sk2)
        self.assertNotIn('zem',
                         [e.get('src') for e in skirmish_end_turn(sk2)])

    def test_skirmish_hero_life_zero_dead_at_creation(self):
        # Invariant: hero_life goes through set_life — LIFE 0 at
        # creation means dead (alive synced), no actions/turns.
        sk = new_skirmish(hero_life=0, seed=1)
        st = sk['state']
        self.assertEqual(st['life']['hero'], 0)
        self.assertFalse(st['alive']['hero'])
        self.assertEqual(skirmish_action(sk), [])
        self.assertEqual(skirmish_end_turn(sk), [])
        # Over-max LIFE clamps to the modeled maximum.
        sk2 = new_skirmish(hero_life=9999, seed=1)
        self.assertEqual(sk2['state']['life']['hero'], 80)
        self.assertTrue(sk2['state']['alive']['hero'])

    def test_hero_ammo_family_from_equipped_weapon(self):
        # Ammo binding follows the equipped weapon family, not the
        # actor: crossbow family spends bolts (live C589 hero with
        # crossbow 702 spent uid922); bow family refuses bolts.
        sk = new_skirmish(hero_ammo=((922, 50),),
                          hero_ammo_family='WPN_bolt', seed=1)
        events = skirmish_action(sk)
        self.assertNotIn('refused', events[0])
        self.assertEqual(sk['state']['ammo']['hero'], [[922, 49]])
        sk2 = new_skirmish(hero_ammo=((922, 50),), seed=1)
        self.assertEqual(skirmish_action(sk2)[0]['refused'], 'no-ammo')
        # Family resolution from worn records (synthetic census):
        templates = {713: 'WPN_arrow', 702: 'WPN_bolt', 919: 'WPN_arrow',
                     922: 'WPN_bolt', 620: 'WPN_axe'}
        labels = {713: {'tech': 'BOW_1_01_1'},
                  702: {'tech': 'CBW_2_08_1'},
                  919: {'tech': 'ARW_1_0_1'},
                  922: {'tech': 'BLT_1_0_5'},
                  620: {'tech': 'AXE_1_01_1'}}
        self.assertEqual(
            worn_ranged_family(((4, 702, 1), (9, 922, 50)),
                               templates, labels), 'WPN_bolt')
        self.assertEqual(
            worn_ranged_family(((4, 713, 1),), templates, labels),
            'WPN_arrow')
        self.assertIsNone(
            worn_ranged_family(((9, 922, 50),), templates, labels))
        self.assertIsNone(
            worn_ranged_family(((4, 620, 1),), templates, labels))
        self.assertEqual(set(FAMILY_AMMO['WPN_bolt']), {922, 923, 924})

    def test_skirmish_los_gate(self):
        # LOS gate (explicit predicate): blocked line refuses
        # 'no-los' before AP/ammo costs and holds the turn; a
        # clear predicate admits; without both positions modeled
        # the predicate stays inert.
        blocked = lambda src, tgt, sp, tp: False
        sk = new_skirmish(positions={'hero': (0, 0), 'ilon': (5, 0)},
                          los=blocked, seed=1)
        st = sk['state']
        events = skirmish_action(sk)
        self.assertEqual(events[0]['refused'], 'no-los')
        self.assertEqual(st['pools']['hero'], [50, 38])
        self.assertEqual(st['ammo']['hero'], [[919, 50], [920, 50]])
        self.assertEqual(sk['current'], 'hero')
        self.assertEqual(sk['round'], 1)
        clear = lambda src, tgt, sp, tp: True
        sk2 = new_skirmish(positions={'hero': (0, 0), 'ilon': (5, 0)},
                           los=clear, seed=1)
        self.assertNotIn('refused', skirmish_action(sk2)[0])
        sk3 = new_skirmish(los=blocked, seed=1)
        self.assertNotIn('refused', skirmish_action(sk3)[0])

    def test_hero_spell_boiling_blood(self):
        # Opt-in spell join with native AP semantics: AP recomputes
        # at each hero turn start, so the EP13/AP20 cast is
        # affordable rounds 1-3 (EP 50->37->24->11); round 4 EP 11
        # < 13 refuses -> arrow fallback (weapon AP debit 12 ->
        # leftover 26). Round-1 cast hits for 25 at LIFE 99.
        result = simulate_battle(1, hero_spell='dark_boiling_blood')
        self.assertEqual(result['outcome'], 'victory')
        self.assertEqual(result['rounds'], 4)
        self.assertEqual(result['pools'], {'hero': (11, 26)})
        first = result['events'][0]
        self.assertEqual((first['via'], first['spell'], first['dmg']),
                         ('spell', 'dark_boiling_blood', 25))
        self.assertEqual(first['life']['ilon'], 74)
        hero_vias = [(e['round'], e['via']) for e in result['events']
                     if e.get('src') == 'hero']
        self.assertEqual(hero_vias, [(1, 'spell'), (2, 'spell'),
                                     (3, 'spell'), (4, 'mean')])
        self.assertNotIn('pools', simulate_battle(1))

    def test_learned_fireguard_cast(self):
        # RE-C651: 2966 one-before/one-5, not the pre-book 38 AP.
        import random
        from automation.host_paths import resolve_host_path
        from replay.hero_record import read_hero_sheet
        from replay.save_reader import load_world
        from replay.scenario_demo import spell_cast_projection
        from replay.spellbook import known_spells

        save = resolve_host_path('authoritative_zlato2') / 'Saves/slot1.sav'
        sheet = read_hero_sheet(load_world(save.read_bytes())[1])
        entry, = (s for s in known_spells(sheet) if s['id'] == 67)
        key = entry['tech']
        self.assertEqual((key, entry['lit']), ('shad_fireguard', 'Огненный щит'))
        row = (5, 28, 0x450, 10 << 8, -1)

        # The projection targets self. Price and buff match; the live
        # recipient below is Zemfira, not the caster.
        preview = spell_cast_projection((80, 50, 23), sheet[6], sheet[28],
                                        sheet[11:43], key)
        self.assertTrue(preview['cast'])
        self.assertEqual((preview['ep_cost'], preview['ap_cost']), (5, 10))
        self.assertEqual((preview['caster_ep'], preview['caster_ap']), (45, 13))
        self.assertEqual(preview['effect_row'], row[:4])

        # Below price only the fallback arrow spends AP.
        refused = simulate_battle(1, max_rounds=1, hero_spell=key,
                                  hero_pools=(4, 23))
        shot = refused['events'][0]
        self.assertEqual((shot['via'], shot['ap_cost']), ('mean', 12))
        self.assertEqual(refused['pools'], {'hero': (4, 11)})
        self.assertEqual(refused['records'], {'hero': [], 'zem': [], 'ilon': []})

        state = new_battle_state(hero_spell=key, hero_pools=(50, 23),
                                 turn_ap={'hero': 38})
        state['spell_args']['target_energy'] = 86
        action, = step_attack(state, 'hero', 'zem', random.Random(1),
                              random.Random(1 ^ 0xA11CE), 1)
        self.assertEqual((action['via'], action['spell'], action['tgt'],
                          action['dmg']), ('spell', key, 'zem', 0))
        self.assertEqual(state['life'], {'hero': 80, 'zem': 44, 'ilon': 99})
        self.assertEqual(state['pools']['hero'], [45, 13])
        self.assertEqual(state['records'], {'hero': [], 'zem': [row], 'ilon': []})
        begin_turn(state, 'hero')
        self.assertEqual(state['pools']['hero'], [45, 38])

        # Scripted battle always targets Ilon. Model-only continuation:
        # each end tick consumes 0x100, each turn restores the given AP.
        for rounds, ep, durations in ((1, 45, [9]), (2, 40, [8, 9])):
            battle = simulate_battle(1, max_rounds=rounds, hero_spell=key,
                                     hero_pools=(50, 23))
            casts = [(e['round'], e['spell'], e['tgt'], e['dmg'])
                     for e in battle['events'] if e.get('via') == 'spell']
            self.assertEqual(casts, [(n, key, 'ilon', 0)
                                     for n in range(1, rounds + 1)])
            self.assertEqual(battle['pools'], {'hero': (ep, 13)})
            self.assertEqual(battle['records'], {
                'hero': [], 'zem': [],
                'ilon': [(5, 28, 0x450, d << 8, -1) for d in durations]})

    def test_hero_spell_buff_records_tick(self):
        # Buff arm appends effect rows to the target; AP recompute
        # each turn keeps the EP9/AP15 cast affordable until EP
        # runs out (5 casts: EP 50->5); round-end ticks decrement
        # packed durations per elapsed round; round 6 falls back
        # to the arrow (AP leftover 38-12=26).
        result = simulate_battle(1, hero_spell='gods_ice_blood')
        self.assertEqual(result['outcome'], 'defeat')
        self.assertEqual(result['pools'], {'hero': (5, 26)})
        spells = [e for e in result['events'] if e.get('via') == 'spell']
        self.assertEqual(len(spells), 5)
        self.assertEqual(result['records']['ilon'],
                         [(3, 16, 0x450, 0x300, -1),
                          (3, 16, 0x450, 0x400, -1),
                          (3, 16, 0x450, 0x500, -1),
                          (3, 16, 0x450, 0x600, -1),
                          (3, 16, 0x450, 0x700, -1)])
        round6_hero = [e for e in result['events']
                       if e['round'] == 6 and e.get('src') == 'hero'][0]
        self.assertEqual(round6_hero['via'], 'mean')
        self.assertEqual(round6_hero['ap_cost'], 12)

    def test_infight_expiry_removal_stage(self):
        # dark_imbecility appends two timed 0x10 records on Ilon. The
        # round-4 end tick is isolated by max_rounds truncation: at
        # round 3 both records are live (1 s and 2 s), at round 4 the
        # older expires and is removed while the shifted record is
        # processed fully to 1 s (the documented wrapped path).
        before = simulate_battle(1, hero_spell='dark_imbecility',
                                 max_rounds=3)
        after = simulate_battle(1, hero_spell='dark_imbecility',
                                max_rounds=4)
        self.assertEqual(before['rounds'], 3)
        self.assertEqual(after['rounds'], 4)
        self.assertEqual(before['records']['ilon'],
                         [(73, 5, 0x450, 256, -1), (73, 5, 0x450, 512, -1)])
        self.assertEqual(after['records']['ilon'],
                         [(73, 5, 0x450, 256, -1)])
        # hand walk cross-check through the model over the same list
        from effect_rows import tick_timed_durations
        self.assertEqual(
            tick_timed_durations(list(before['records']['ilon']), 1),
            after['records']['ilon'])

    def test_deterministic_per_seed(self):
        self.assertEqual(simulate_battle(1), simulate_battle(1))

    def test_seeds_decide(self):
        for seed in (1, 2, 3, 7, 42):
            result = simulate_battle(seed)
            self.assertIn(result['outcome'], ('victory', 'defeat'))
            self.assertLessEqual(result['rounds'], 60)

    def test_life_monotonic_and_capped(self):
        result = simulate_battle(1)
        prev = dict(MAX_LIFE)
        for event in result['events']:
            if 'life' not in event:
                continue
            for name, value in event['life'].items():
                if prev[name] < 0:
                    # The prior hit snapshot can overkill; death resolution
                    # normalizes that fighter's later LIFE state to zero.
                    self.assertEqual(value, 0)
                else:
                    self.assertLessEqual(value, prev[name])
                self.assertLessEqual(value, MAX_LIFE[name])
            prev = event['life']

    def test_presentation_events_mapping(self):
        result = simulate_battle(1)
        events = presentation_events(result)
        self.assertEqual(events, presentation_events(result))
        hits = [e for e in result['events'] if e.get('hit')]
        # one attacker + one target event per hit; misses emit nothing
        self.assertEqual(len(events), 2 * len(hits))
        deaths = [e for e in result['events'] if 'death' in e]
        dies = [e for e in events if e['action'] == 'die']
        self.assertEqual(len(dies), len(deaths))
        for ev in events:
            self.assertIn(ev['action'], ('ss_attack', 'suffer', 'die'))
        # pairing: attacker event immediately precedes target event
        for i in range(0, len(events), 2):
            self.assertEqual(events[i]['action'], 'ss_attack')
            self.assertIn(events[i + 1]['action'], ('suffer', 'die'))
            self.assertEqual(events[i]['round'], events[i + 1]['round'])

    def test_combat_sfx_keys_resolve_hero_attack_only(self):
        import os
        from automation.host_paths import resolve_host_path
        from replay.pak_reader import Pak
        base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
        pak = Pak(os.path.join(base, 'sounds.pak'))
        result = simulate_battle(1)
        resolved = combat_sfx_keys(pak, result, {'hero': 'hero'})
        self.assertEqual(len(resolved), len(presentation_events(result)))
        hero_attacks = [e for e in resolved
                        if e['actor'] == 'hero' and e['action'] == 'ss_attack']
        self.assertTrue(hero_attacks)
        for ev in hero_attacks:
            self.assertTrue(ev['sfx'])
            self.assertTrue(all(k.startswith('sounds\\persons\\hero\\')
                                for k in ev['sfx']))
        # zem/ilon have no persons\\ res dir: honest silence, not guesses
        others = [e for e in resolved if e['actor'] != 'hero']
        self.assertTrue(all(e['sfx'] == [] for e in others))

    def test_ilon_hero_chain_crits_and_varies(self):
        # ai_arm wiring: the frozen ranged chain fires only on a
        # 0x100 pick; melee picks take the mean path. Pooled over
        # seeds so the claim is about the chain, not one stream.
        result = simulate_battle(1)
        strikes = [e for e in result['events']
                   if e.get('src') == 'ilon' and e.get('tgt') == 'hero'
                   and e.get('hit')]
        self.assertGreaterEqual(len(strikes), 1)
        chain_all = []
        for seed in range(1, 21):
            chain_all += [e for e in simulate_battle(seed)['events']
                          if e.get('via') == 'chain']
        self.assertGreaterEqual(len(chain_all), 2)
        self.assertTrue(any(e['crit'] for e in chain_all))
        self.assertGreater(len({e['dmg'] for e in chain_all}), 1)
        for event in chain_all:
            self.assertEqual(event['src'], 'ilon')
            self.assertEqual(event['tgt'], 'hero')
            self.assertEqual(event['arm']['final_mask'], 0x100)
        means = [e for e in result['events'] if e.get('via') == 'mean']
        self.assertGreater(len(means), 0)

    def test_victory_means_ilon_dead(self):
        result = simulate_battle(1)
        self.assertEqual(result['outcome'], 'victory')
        self.assertEqual(result['life']['ilon'], 0)
        deaths = [e.get('death') for e in result['events'] if 'death' in e]
        self.assertIn('ilon', deaths)

    def test_defeat_seed(self):
        result = simulate_battle(11)
        self.assertEqual(result['outcome'], 'defeat')
        self.assertEqual(result['life']['hero'], 0)
        self.assertEqual(result['life']['zem'], 0)
        self.assertGreater(result['life']['ilon'], 0)

    def test_hero_ammo_depletes_and_refuses(self):
        result = simulate_battle(1, hero_ammo=((919, 1), (920, 0)))
        hero_shots = [e for e in result['events'] if e.get('src') == 'hero']
        fired = [e for e in hero_shots if 'refused' not in e]
        refused = [e for e in hero_shots if e.get('refused') == 'no-ammo']
        self.assertEqual(len(fired), 1)
        self.assertGreater(len(refused), 0)
        self.assertTrue(all(e['dmg'] == 0 for e in refused))

    def test_hero_skips_non_arrow_stacks(self):
        result = simulate_battle(1, hero_ammo=((812, 100), (919, 1)))
        hero_shots = [e for e in result['events'] if e.get('src') == 'hero']
        fired = [e for e in hero_shots if 'refused' not in e]
        refused = [e for e in hero_shots if e.get('refused') == 'no-ammo']
        self.assertEqual(len(fired), 1)
        self.assertGreater(len(refused), 0)

    def test_arrow_uids_match_census(self):
        from replay.item_labels import load_item_labels
        from replay.weapon_ammo import load_weapon_templates
        from replay.combat_sim import ARROW_UIDS
        labels = load_item_labels()
        templates = load_weapon_templates()
        census = {uid for uid, fam in templates.items()
                  if fam == 'WPN_arrow'
                  and (labels.get(uid) or {}).get(
                      'tech', '').startswith('ARW_')}
        self.assertEqual(set(ARROW_UIDS), census)

    def test_bolt_uids_match_census(self):
        from replay.item_labels import load_item_labels
        from replay.weapon_ammo import load_weapon_templates
        from replay.combat_sim import BOLT_UIDS
        labels = load_item_labels()
        templates = load_weapon_templates()
        census = {uid for uid, fam in templates.items()
                  if fam == 'WPN_bolt'
                  and (labels.get(uid) or {}).get(
                      'tech', '').startswith('BLT_')}
        self.assertEqual(set(BOLT_UIDS), census)

    def test_worn_ammo_spends_before_backpack(self):
        # Same-session slot1 capture: worn BLT stack 50->49 on one
        # crossbow shot; backpack stacks of uid 922 untouched.
        from replay.combat_sim import BOLT_UIDS, worn_first_ammo
        worn = ((9, 922, 50), (4, 702, 1))
        backpack = ((9, 922, 50), (9, 922, 50), (9, 922, 44),
                    (18, 812, 64846))
        stacks = worn_first_ammo(worn, backpack, BOLT_UIDS)
        self.assertEqual(stacks, ((922, 50), (922, 50), (922, 50),
                                  (922, 44)))
        result = simulate_battle(1, max_rounds=1,
                                 zem_ammo=((922, 1),) + stacks[1:])
        self.assertEqual(result['ammo_left']['zem'],
                         ((922, 0), (922, 50), (922, 50), (922, 44)))

    def test_demo_hero_ammo_worn_first_and_wallet_items(self):
        # Viewer consumer: worn stacks precede backpack; SavedWallet
        # .items and plain iterables both accepted; no owner -> ().
        from types import SimpleNamespace

        from replay.combat_sim import demo_hero_ammo
        worn = ((10, 920, 7), (4, 702, 1))
        backpack = ((10, 919, 50), (18, 812, 100), (10, 920, 3))
        expected = ((920, 7), (919, 50), (920, 3))
        self.assertEqual(
            demo_hero_ammo(worn, SimpleNamespace(items=backpack)),
            expected)
        self.assertEqual(demo_hero_ammo(worn, backpack), expected)
        self.assertEqual(demo_hero_ammo(None, None), ())
        self.assertEqual(
            demo_hero_ammo((), SimpleNamespace(items=())), ())

    def test_demo_hero_ammo_flows_into_battle_spend(self):
        # Consumer pin: derived stacks are spent by simulate_battle,
        # worn stack first.
        from types import SimpleNamespace

        from replay.combat_sim import demo_hero_ammo
        stacks = demo_hero_ammo(
            ((10, 919, 2),), SimpleNamespace(items=((10, 920, 50),)))
        result = simulate_battle(1, max_rounds=1, hero_ammo=stacks)
        hero_events = [e for e in result['events'] if e.get('src') == 'hero']
        self.assertTrue(hero_events and 'refused' not in hero_events[0])
        self.assertEqual(result['ammo_left']['hero'][0], (919, 1))

    def test_zem_ammo_depletes_and_refuses(self):
        result = simulate_battle(1, zem_ammo=((924, 1),))
        zem_shots = [e for e in result['events'] if e.get('src') == 'zem']
        fired = [e for e in zem_shots if 'refused' not in e]
        refused = [e for e in zem_shots if e.get('refused') == 'no-ammo']
        self.assertEqual(len(fired), 1)
        self.assertGreater(len(refused), 0)


class SkirmishMovementTest(unittest.TestCase):
    """Movement inside one skirmish: shared position/AP/remainder.

    The GroundMovement executor has no turn ownership by design; the
    combat layer (skirmish_move) gates commands and owns the AP state.
    """

    def _skirmish(self, **kwargs):
        options = dict(hero_pools=(50, 38), seed=1,
                       positions={'ilon': (75, 82)},
                       weapon_range={'hero': 100})
        options.update(kwargs)
        return new_skirmish(**options)

    def test_executor_accepts_commands_after_exhaustion_without_owner(self):
        # Pinned offline case: AP 1, diagonal command, then the executor
        # takes another command BEFORE start_turn and walks it with no
        # drain (the charge still accumulates - live-run37). Executor-level
        # fact only, not a combat rule.
        from ground_movement import CombatMoveState, GroundMovement
        world = GroundMovement()
        world.combat = CombatMoveState(ap=1, max_ap=38)
        self.assertTrue(world.command_screen(718, 448, 0))
        for now_ms in range(0, 8000, 16):
            world.advance(now_ms)
        self.assertEqual(world.current_cell, (74, 82))
        self.assertEqual((world.combat.ap, world.combat.accumulator), (0, 2))
        self.assertFalse(world.combat.turn_active)
        self.assertEqual(world.combat.stopped, 'ap-exhausted')
        self.assertTrue(world.command_screen(694, 430, 8000))
        for now_ms in range(8000, 16000, 16):
            world.advance(now_ms)
        self.assertEqual(world.current_cell, (72, 80))
        self.assertEqual(world.combat.ap, 0)          # no drain while the gate is off
        self.assertEqual(world.combat.accumulator, 27)  # charge is not gated

    def test_charge_truncates_the_binary32_length(self):
        # 1401ff16 stores sqrt(vx^2+vy^2) as f32 at +0x158;
        # 14020773-1402079b truncates it (fldcw 0xc00, fistpll) into
        # +0x618; the tick adds it to +0x614. Horizontal hero walk speed
        # 5.83333349 -> 5 (round-half-away would give 6).
        from ground_movement import CombatMoveState, GroundMovement
        world = GroundMovement()
        world.combat = CombatMoveState(ap=38, max_ap=38)
        world.velocity = (5.833333492279053, 0.0)
        world._charge_combat()
        self.assertEqual(world.combat.accumulator, 5)
        self.assertEqual(world.combat.ap, 38)

    def test_charge_sequence_debits_and_carries_the_remainder(self):
        from ground_movement import CombatMoveState, GroundMovement
        world = GroundMovement()
        world.combat = CombatMoveState(ap=38, max_ap=38)
        world.velocity = (5.833333492279053, 0.0)
        trail = []
        for _ in range(3):
            world._charge_combat()
            trail.append((world.combat.ap, world.combat.accumulator))
        # costs 5,5,5: accumulators 5,10,7 -> debits 0,1,0
        self.assertEqual(trail, [(38, 5), (37, 2), (37, 7)])

    def test_charge_continues_while_the_turn_gate_is_off(self):
        # live-run37: +0x614 grows while the turn gate holds AP; only
        # the drain is gated. The arithmetic is still the native one.
        from ground_movement import CombatMoveState, GroundMovement
        world = GroundMovement()
        world.combat = CombatMoveState(ap=27, max_ap=38, turn_active=False)
        world.velocity = (5.833333492279053, 0.0)
        for _ in range(3):
            world._charge_combat()
        self.assertEqual(world.combat.ap, 27)
        self.assertEqual(world.combat.accumulator, 15)


    def test_one_battle_shares_position_ap_and_remainder(self):
        # End-to-end through the public commands: move, act, move on the
        # remaining AP, pass, new turn without route continuation.
        sk = self._skirmish()
        st = sk['state']
        moved = skirmish_move(sk, (74, 82), 0)
        self.assertEqual(moved[0]['move'], 'executed')
        self.assertEqual(moved[0]['cell'], (74, 82))
        self.assertEqual(st['positions']['hero'], (74, 82))
        self.assertEqual(st['pools']['hero'][1], 37)  # 3 ticks x 5 -> 1 debit
        self.assertEqual(moved[0]['acc_after'], 7)
        acted = skirmish_action(sk)
        self.assertEqual(acted[0]['ap_cost'], 12)
        self.assertEqual(st['pools']['hero'][1], 25)
        self.assertEqual(st['ammo']['hero'], [[919, 49], [920, 50]])
        moved2 = skirmish_move(sk, (73, 81), 20000)
        self.assertEqual(moved2[0]['cell'], (73, 81))
        self.assertEqual(st['pools']['hero'][1], 23)
        self.assertEqual(moved2[0]['acc_after'], 6)  # remainder carried
        skirmish_end_turn(sk)
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk['current'], 'hero')
        self.assertEqual(st['pools']['hero'][1], 38)  # restored at turn start
        self.assertEqual(sk['movement'].combat.accumulator, 0)
        self.assertFalse(sk['movement'].moving)
        pose = sk['movement'].controlled.float_world
        sk['movement'].advance(60000)
        self.assertEqual(sk['movement'].controlled.float_world, pose)

    def test_exhaustion_transitions_the_turn_exactly_once(self):
        # AP 1 with turn_ap 38: the move drains to 0, the cycle runs once
        # and begin_turn is the only place AP is restored.
        sk = self._skirmish(hero_pools=(50, 1), turn_ap={'hero': 38})
        st = sk['state']
        seen = []
        import replay.combat_sim as combat_sim
        real = combat_sim.step_attack
        def spy(state, src, tgt, rng, arm_rng, rnd):
            seen.append((src, state['pools']['hero'][1]))
            return real(state, src, tgt, rng, arm_rng, rnd)
        combat_sim.step_attack = spy
        try:
            events = skirmish_move(sk, (72, 80), 0)
        finally:
            combat_sim.step_attack = real
        self.assertEqual(events[0]['ap_after'], 0)
        self.assertTrue(any(src == 'ilon' for src, _ap in seen))
        self.assertEqual([ap for src, ap in seen if src == 'ilon'], [0])
        self.assertEqual(sk['round'], 2)
        self.assertEqual(st['pools']['hero'][1], 38)
        skirmish_end_turn(sk)
        self.assertEqual(sk['round'], 3)

    def test_refusals_keep_state(self):
        sk = self._skirmish()
        st = sk['state']
        sk['current'] = 'ilon'
        before = (st['pools']['hero'][1], list(st['ammo']['hero']),
                  sk['round'], st['positions'].get('hero'))
        out = skirmish_move(sk, (74, 82), 0)
        self.assertEqual(out, [{'move': 'refused', 'refused': 'not-hero-turn'}])
        self.assertEqual(before, (st['pools']['hero'][1], list(st['ammo']['hero']),
                                  sk['round'], st['positions'].get('hero')))
        sk['current'] = 'hero'
        out = skirmish_move(sk, (0, 0), 0)  # outside the captured terrain
        self.assertEqual(out[0]['refused'], 'route')
        set_life(st, 'ilon', 0)
        self.assertEqual(skirmish_move(sk, (74, 82), 0),
                         [{'move': 'refused', 'refused': 'battle-over'}])

    def test_dead_hero_cannot_move(self):
        sk = self._skirmish()
        set_life(sk['state'], 'hero', 0)
        self.assertEqual(skirmish_move(sk, (74, 82), 0),
                         [{'move': 'refused', 'refused': 'hero-down'}])

    def test_action_spending_last_ap_ends_turn_once(self):
        # After the action spends the last AP the turn handover happens
        # there, once; a following move is a normal new-turn command and
        # does not start another round.
        sk = self._skirmish(hero_pools=(50, 12))
        st = sk['state']
        acted = skirmish_action(sk)
        self.assertEqual(acted[0]['ap_after'], 0)
        self.assertEqual(sk['round'], 2)
        self.assertEqual(st['pools']['hero'][1], 12)  # begin_turn restore
        moved = skirmish_move(sk, (74, 82), 0)
        self.assertEqual(moved[0]['move'], 'executed')
        self.assertEqual(sk['round'], 2)

    def test_move_at_zero_ap_refuses_without_ticks_or_handover(self):
        sk = self._skirmish(hero_pools=(50, 0))
        st = sk['state']
        out = skirmish_move(sk, (74, 82), 0)
        self.assertEqual(out, [{'move': 'refused', 'refused': 'no-ap'}])
        self.assertEqual(skirmish_move(sk, (74, 82), 0), out)  # repeat input
        self.assertEqual((sk['round'], st['pools']['hero'][1]), (1, 0))
        self.assertNotIn('hero', st['positions'])
        self.assertEqual([e.get('src') for e in skirmish_end_turn(sk)], ['ilon'])
        self.assertEqual(sk['round'], 2)

    def test_position_mismatch_refuses_and_first_move_from_bound_executor(self):
        from ground_movement import GroundMovement
        sk = new_skirmish(positions={'hero': (74, 82), 'ilon': (70, 80)},
                          seed=1)
        st = sk['state']
        out = skirmish_move(sk, (0, 0), 0)
        self.assertEqual(out[0]['refused'], 'position-mismatch')
        self.assertEqual(st['positions']['hero'], (74, 82))
        world = GroundMovement()
        world.restore_position((894, 742), (894.0, 742.0), world.camera, 1,
                               False)
        sk2 = new_skirmish(positions={'hero': (74, 82), 'ilon': (75, 82)},
                           weapon_range={'hero': 100}, seed=1)
        moved = skirmish_move(sk2, (73, 81), 0, movement=world)
        self.assertEqual(moved[0]['move'], 'executed')
        self.assertEqual(moved[0]['cell'], (73, 81))
        self.assertEqual(sk2['state']['positions']['hero'], (73, 81))

    def test_viewer_ground_routing_and_return_to_ordinary_walk(self):
        from ground_movement import CombatMoveState, GroundMovement
        from replay.input_play import skirmish_owns_ground as _owns
        movement = GroundMovement()
        state = {'skirmish': None}
        self.assertFalse(_owns(state, movement))
        movement.combat = CombatMoveState(ap=0, max_ap=38)
        self.assertFalse(_owns(state, movement))
        self.assertIsNone(movement.combat)  # ordinary walking restored
        sk = new_skirmish(seed=1)
        state['skirmish'] = sk
        self.assertTrue(_owns(state, movement))
        set_life(sk['state'], 'ilon', 0)
        self.assertFalse(_owns(state, movement))

    def test_ai_turn_acts_once_and_returns_control_once(self):
        # No AP model for Ilon by default (no pool, no cost): one action,
        # AP untouched, control returns once.
        sk = self._skirmish()
        events = skirmish_end_turn(sk)
        self.assertEqual([e.get('src') for e in events], ['ilon'])
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk['current'], 'hero')
        self.assertEqual(sk['state']['pools']['hero'][1], 38)

    def test_ai_turn_unknown_cost_is_not_an_ap_fail(self):
        # A pool without a cost entry: the absence of an AP decrease is
        # NOT evidence of the resolver's AP gate, so the pool survives.
        sk = self._skirmish(pools={'ilon': [0, 40]}, turn_ap={'ilon': 40})
        events = skirmish_end_turn(sk)
        self.assertEqual([e.get('src') for e in events], ['ilon'])
        self.assertEqual(sk['state']['pools']['ilon'][1], 40)
        self.assertEqual(sk['round'], 2)

    def test_ai_turn_repeats_while_ap_covers_the_cost(self):
        # live-fields Ilon turn: AP 40 at the first COMMIT, 25 after the
        # first executed attack, TWO CALL_CALC in one turn. Cost 15 and
        # AP 40 admit exactly two actions; the third decision hits the
        # resolver AP gate (10 < 15) which zeroes AP and ends the turn.
        sk = self._skirmish(pools={'ilon': [0, 40]},
                            weapon_cost={'ilon': 15},
                            turn_ap={'hero': 38, 'ilon': 40})
        events = skirmish_end_turn(sk)
        actions = [e for e in events if e.get('src') == 'ilon'
                   and not e.get('refused')]
        self.assertEqual(len(actions), 2)
        self.assertEqual([e.get('refused') for e in events
                          if e.get('refused')], ['no-ap'])
        self.assertEqual(sk['state']['pools']['ilon'][1], 0)
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk['current'], 'hero')

    def test_ai_turn_action_count_follows_ap_and_cost(self):
        # The count is a decision, not a constant: same AP, other costs.
        for cost, expected in ((10, 4), (15, 2), (25, 1), (40, 1)):
            sk = self._skirmish(pools={'ilon': [0, 40]},
                                weapon_cost={'ilon': cost},
                                turn_ap={'hero': 38, 'ilon': 40})
            events = skirmish_end_turn(sk)
            actions = [e for e in events if e.get('src') == 'ilon'
                       and not e.get('refused')]
            self.assertEqual(len(actions), expected, cost)
            # one debit per executed action, no duplicate spend
            self.assertEqual(sk['state']['pools']['ilon'][1], 0, cost)

    def test_ai_turn_battle_end_breaks_the_loop(self):
        # A lethal first action ends the battle: no second decision.
        sk = self._skirmish(hero_life=1, pools={'ilon': [0, 40]},
                            weapon_cost={'ilon': 15},
                            turn_ap={'hero': 38, 'ilon': 40})
        events = skirmish_end_turn(sk)
        actions = [e for e in events if e.get('src') == 'ilon'
                   and not e.get('refused')]
        self.assertEqual(len(actions), 1)
        self.assertFalse(sk['state']['alive']['hero'])

    def test_action_affordable_before_move_refuses_after(self):
        # AP 12 admits the 12-cost shot; a 2-cell move drains below it.
        sk = self._skirmish(hero_pools=(50, 12), turn_ap={'hero': 38})
        st = sk['state']
        moved = skirmish_move(sk, (72, 80), 0)
        self.assertLess(st['pools']['hero'][1], 12)
        ammo, rnd, current = list(st['ammo']['hero']), sk['round'], sk['current']
        out = skirmish_action(sk)
        self.assertEqual(out[0]['refused'], 'no-ap')
        self.assertEqual(st['ammo']['hero'], ammo)
        self.assertEqual((sk['round'], sk['current']), (rnd, current))


class TurnOrderTest(unittest.TestCase):
    """Turn order from measured priorities (native queue rule)."""

    def test_priority_order_is_descending_and_ties_keep_given_order(self):
        # Native comparator 0x14016238 sorts the entry priority field
        # descending and returns 0 on equality; the port fixes the tie
        # order to the given one instead of pretending qsort's.
        from replay.combat_sim import order_by_priority
        self.assertEqual(
            order_by_priority(('hero', 'zem', 'ilon'),
                              {'hero': 10, 'zem': 30, 'ilon': 20}),
            ('zem', 'ilon', 'hero'))
        self.assertEqual(
            order_by_priority(('hero', 'zem'), {'hero': 5, 'zem': 5}),
            ('hero', 'zem'))
        self.assertEqual(
            order_by_priority(('zem', 'hero'), {'hero': 5, 'zem': 5}),
            ('zem', 'hero'))

    def test_native_priority_arithmetic(self):
        # FUN_1400d6e0: first term is trunc(S/4), not 3S/8. S=40 -> 10
        # and S=43 -> 10 (3S/8 would be 15/16), S=44 -> 11.
        from replay.combat_sim import native_priority, native_priority_value
        base = {10: 0, 11: 0, 12: 0}
        self.assertEqual(native_priority({**base, 6: 10, 7: 10, 8: 10, 9: 10}), 10)
        self.assertEqual(native_priority({**base, 6: 11, 7: 11, 8: 11, 9: 10}), 10)
        self.assertEqual(native_priority({**base, 6: 11, 7: 11, 8: 11, 9: 11}), 11)
        # negative S goes through the +3 sign correction: trunc toward 0
        self.assertEqual(native_priority({**base, 6: -10, 7: -10, 8: -10, 9: -10}), -10)
        self.assertEqual(native_priority({**base, 6: -11, 7: -11, 8: -11, 9: -10}), -10)
        self.assertEqual(native_priority({**base, 6: -11, 7: -11, 8: -11, 9: -11}), -11)
        # T is divided by 3 with truncation BEFORE the 0.9 weight:
        # T=10 -> 3*0.9 = 2 (not 10/3*0.9 = 3)
        self.assertEqual(native_priority({6: 0, 7: 0, 8: 0, 9: 0, 10: 10, 11: 0, 12: 0}), 2)
        # the doubling is applied before the final truncation
        self.assertEqual(native_priority({**base, 6: 10, 7: 10, 8: 10, 9: 10},
                                         double=True), 20)
        # the weight is the exact float32 at 0x1408DC60
        from replay.combat_sim import NATIVE_PRIORITY_SCALE
        self.assertEqual(NATIVE_PRIORITY_SCALE, 0.8999999761581421)
        # the f32 cast happens BEFORE the truncation: S=59, T=31 give
        # 14 + 9.0000004 = 22.99999976 as a double, but 23.0 as f32
        hero = {6: 8, 7: 15, 8: 14, 9: 22, 10: 11, 11: 9, 12: 11}
        self.assertEqual(native_priority_value(hero), 23.0)
        self.assertEqual(native_priority(hero), 23)
        # the id-24 worn initiative is a modifier of that f32 total
        self.assertEqual(native_priority(hero, modifiers=(40,)), 63)

    def test_block_attributes_keep_the_getter_order(self):
        # The block is +0x50 STR, +0x54 CON, +0x58 DEX (id 9),
        # +0x5c PER (id 8): DEX before PER, unlike IDSPEC numbering.
        from replay.combat_sim import block_attributes
        block = (8, 11, 20, 13, 9, 7, 11) + (0,) * 64
        self.assertEqual(block_attributes(block),
                         {6: 8, 7: 11, 9: 20, 8: 13, 10: 9, 11: 7, 12: 11})
        with self.assertRaises(ValueError):
            block_attributes((0,) * 70)

    def test_native_priority_from_save_blocks(self):
        # Placed-actor blocks from the slot1 fixture (save body, 71
        # dwords each): Zemfira S=49,T=41 -> 12+13*0.9f = 23.7000008;
        # Ilon S=68,T=40 -> 17+13*0.9f = 28.7000008. Both match the
        # native queue priorities 23 and 28; the truncation keeps the
        # exchangeable integer but the f32 value is the real output.
        from replay.combat_sim import native_priority, native_priority_value
        zem = {6: 13, 7: 8, 8: 12, 9: 16, 10: 16, 11: 16, 12: 9}
        ilon = {6: 19, 7: 15, 8: 18, 9: 16, 10: 14, 11: 11, 12: 15}
        self.assertEqual(native_priority_value(zem), 23.700000762939453)
        self.assertEqual(native_priority(zem), 23)
        self.assertEqual(native_priority_value(ilon), 28.700000762939453)
        self.assertEqual(native_priority(ilon), 28)

    def test_fractional_modifier_sees_the_untruncated_value(self):
        # Truncating before the id-24 pipeline would answer 22 here.
        from replay.combat_sim import native_priority, native_priority_value
        zem = {6: 13, 7: 8, 8: 12, 9: 16, 10: 16, 11: 16, 12: 9}
        self.assertEqual(native_priority(zem, modifiers=(-0.5,)), 23)
        self.assertEqual(int(native_priority_value(zem)) - 0.5, 22.5)
        self.assertEqual(int(int(native_priority_value(zem)) - 0.5), 22)

    def test_native_priority_refuses_missing_attribute(self):
        from replay.combat_sim import native_priority
        with self.assertRaises(KeyError):
            native_priority({6: 1, 7: 1, 8: 1, 10: 1, 11: 1, 12: 1})

    def test_priority_refuses_missing_inputs(self):
        from replay.combat_sim import order_by_priority
        with self.assertRaises(KeyError):
            order_by_priority(('hero', 'zem'), {'hero': 3})

    def test_new_skirmish_priority_and_explicit_order_override(self):
        sk = new_skirmish(include_zem=True,
                          turn_priority={'hero': 5, 'zem': 9, 'ilon': 7})
        self.assertEqual(sk['turn_order'], ('zem', 'ilon', 'hero'))
        # an explicit order still wins for old scenarios
        sk2 = new_skirmish(include_zem=True,
                           turn_order=('ilon', 'zem', 'hero'),
                           turn_priority={'hero': 5, 'zem': 9, 'ilon': 7})
        self.assertEqual(sk2['turn_order'], ('ilon', 'zem', 'hero'))
        # no priority input: the hero-first default stays
        self.assertEqual(new_skirmish(include_zem=True)['turn_order'],
                         ('hero', 'zem', 'ilon'))

    def test_hero_not_first_cycles_once_and_hands_back(self):
        # hero second: participants after him run first, the round
        # increments exactly once per full cycle, control returns.
        sk = new_skirmish(include_zem=True,
                          turn_order=('zem', 'hero', 'ilon'),
                          positions={'hero': (0, 0), 'ilon': (1, 0),
                                     'zem': (11, 10)},
                          weapon_range={'ilon': 5}, seed=1)
        skirmish_action(sk)
        self.assertEqual((sk['round'], sk['current']), (1, 'hero'))
        passed = skirmish_end_turn(sk)
        self.assertEqual([e.get('src') for e in passed], ['ilon', 'zem'])
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk['current'], 'hero')

    def test_priority_order_starts_at_the_queue_head(self):
        from replay.combat_sim import skirmish_start
        prio = {'hero': 20, 'ilon': 28, 'zem': 23}
        sk = new_skirmish(include_zem=True, turn_priority=prio)
        self.assertEqual(sk['turn_order'], ('ilon', 'zem', 'hero'))
        self.assertEqual(sk['current'], 'ilon')
        # an explicit order keeps the old hero entry (already-started turn)
        self.assertEqual(new_skirmish(include_zem=True, turn_order=(
            'ilon', 'zem', 'hero'))['current'], 'hero')
        # mid-turn entry can be forced with priority data present
        self.assertEqual(new_skirmish(include_zem=True,
                                      turn_priority=prio,
                                      current='hero')['current'], 'hero')
        # the head turn runs first, then hero input is due
        sk['state']['positions'] = {'hero': (0, 0), 'ilon': (1, 0),
                                    'zem': (11, 10)}
        events = skirmish_start(sk)
        self.assertEqual([e.get('src') for e in events], ['ilon', 'zem'])
        self.assertEqual(sk['current'], 'hero')
        self.assertEqual(sk['round'], 1)
        # no-op when the hero is already current
        self.assertEqual(skirmish_start(sk), [])

    def test_skirmish_start_skips_a_dead_participant(self):
        # Ilon's death ends this battle (victory), so the skipped
        # participant is Zemfira: the head still runs, then the hero.
        from replay.combat_sim import skirmish_start
        sk = new_skirmish(include_zem=True,
                          turn_priority={'hero': 20, 'ilon': 28, 'zem': 23})
        sk['state']['alive']['zem'] = False
        events = skirmish_start(sk)
        self.assertNotIn('zem', [e.get('src') for e in events])
        self.assertEqual([e.get('src') for e in events][:1], ['ilon'])
        self.assertEqual(sk['current'], 'hero')

    def test_dead_participant_is_skipped_in_the_cycle(self):
        sk = new_skirmish(include_zem=True, zem_ammo=((924, 7),),
                          positions={'hero': (0, 0), 'ilon': (1, 0),
                                     'zem': (11, 10)}, seed=1)
        sk['state']['alive']['zem'] = False
        events = skirmish_end_turn(sk)
        self.assertNotIn('zem', [e.get('src') for e in events])
        self.assertEqual(sk['state']['ammo']['zem'], [[924, 7]])
        self.assertEqual(sk['current'], 'hero')


class TargetSelectionTurnTest(unittest.TestCase):
    """AI turns take their target from the recovered picker."""

    @staticmethod
    def _table():
        return {1: TargetRecord(key=1, actor='hero', flags_14=2,
                                field_14fc=10),
                2: TargetRecord(key=2, actor='zem', flags_14=2,
                                field_14fc=10),
                3: TargetRecord(key=3, actor='ilon', flags_14=2,
                                field_14fc=10)}

    def _skirmish(self, hate, context=None, actor='ilon'):
        sk = new_skirmish(turn_priority={'hero': 10, 'zem': 30,
                                        'ilon': 20})
        if hate is not None:
            sk['targeting'] = {actor: {'hate': hate,
                                       'resolve': self._table().get,
                                       'context': context or TargetContext()}}
        return sk

    def test_nearest_and_prioritized_predict_different_targets(self):
        # zem has two candidates; neither the expected key nor the role
        # is an input - only the entries and the native context.
        from replay.combat_sim import _ai_target
        sk = self._skirmish([HateEntry(1, f2=1), HateEntry(2, f2=9)],
                            actor='zem')
        target, sel = _ai_target(sk, 'zem', 'ilon')
        self.assertEqual((target, sel.chosen_key), ('hero', 1))
        sk = self._skirmish([HateEntry(1, f2=1), HateEntry(2, f2=9)],
                            context=TargetContext(current=2),
                            actor='zem')
        target, sel = _ai_target(sk, 'zem', 'ilon')
        self.assertEqual((target, sel.chosen_key), ('zem', 2))

    def test_skirmish_start_runs_the_selected_target(self):
        sk = self._skirmish([HateEntry(1, f2=1)], context=TargetContext())
        self.assertEqual(sk['current'], 'ilon')
        events = skirmish_start(sk)
        self.assertEqual(events[0]['src'], 'ilon')
        self.assertEqual(events[0]['tgt'], 'hero')
        self.assertEqual(sk['current'], 'hero')

    def test_proven_empty_and_no_valid_skip_the_attack(self):
        for hate in ([], [HateEntry(9)]):
            sk = self._skirmish(hate)
            events = skirmish_start(sk)
            self.assertFalse([e for e in events if e.get('src') == 'ilon'])
            self.assertEqual(sk['current'], 'hero')

    def test_missing_source_keeps_the_role_default(self):
        from replay.combat_sim import _ai_target
        sk = self._skirmish(None)
        self.assertEqual(_ai_target(sk, 'ilon', 'hero'), ('hero', None))


class TargetAdmissionTest(unittest.TestCase):
    """Selection output vs execution admission, and per-tick re-decision."""

    @staticmethod
    def _resolve(st, names):
        def resolve(key):
            name = names[key]
            if not st['alive'].get(name):
                return None
            return TargetRecord(key, name, flags_14=2,
                                field_14fc=st['life'][name])
        return resolve

    def test_self_target_is_refused_before_any_cost(self):
        sk = new_skirmish(include_zem=True,
                          turn_order=('zem', 'hero', 'ilon'),
                          current='zem')
        st = sk['state']
        rng_before = sk['rng'].getstate()
        pools_before = {k: list(v) for k, v in st['pools'].items()}
        ammo_before = {k: [list(row) for row in v]
                       for k, v in st['ammo'].items()}
        sk['targeting'] = {'zem': {
            'hate': [HateEntry(1, f2=1), HateEntry(2, f2=9)],
            'context': TargetContext(current=2),
            'resolve': self._resolve(st, {1: 'hero', 2: 'zem'})}}
        events = skirmish_start(sk)
        self.assertEqual(events[0]['refused'], 'self-target')
        self.assertEqual(events[0]['tgt'], 'zem')
        self.assertEqual(sk['rng'].getstate(), rng_before)
        self.assertEqual(st['pools'], pools_before)
        self.assertEqual({k: [list(r) for r in v]
                          for k, v in st['ammo'].items()}, ammo_before)

    def test_unsupported_pair_is_refused_before_any_cost(self):
        # zem->hero has no PAIR_P entry: no probability or damage exists.
        sk = new_skirmish(include_zem=True,
                          turn_order=('zem', 'hero', 'ilon'),
                          current='zem')
        st = sk['state']
        rng_before = sk['rng'].getstate()
        sk['targeting'] = {'zem': {
            'hate': [HateEntry(1, f2=1)],
            'resolve': self._resolve(st, {1: 'hero'})}}
        events = skirmish_start(sk)
        self.assertEqual(events[0]['refused'], 'unsupported-pair')
        self.assertEqual(sk['rng'].getstate(), rng_before)
        self.assertEqual(st['life']['hero'], 80)

    def test_redecision_after_target_death(self):
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'),
                          current='ilon', pools={'ilon': [0, 40]},
                          weapon_cost={'ilon': 15},
                          turn_ap={'hero': 38, 'ilon': 40})
        st = sk['state']
        set_life(st, 'zem', 1)
        sk['targeting'] = {'ilon': {
            'hate': [HateEntry(1, f2=1), HateEntry(2, f2=9)],
            'context': TargetContext(current=2),
            'resolve': self._resolve(st, {1: 'hero', 2: 'zem'})}}
        events = skirmish_start(sk)
        kills = [e for e in events if e.get('death') == 'zem']
        self.assertEqual(len(kills), 1)
        self.assertFalse(st['alive']['zem'])
        attacks = [e for e in events if e.get('src') == 'ilon'
                   and not e.get('refused')]
        self.assertEqual(attacks[0]['ap_after'], 25)
        # The picker ran again: with zem dead only the hero resolves, so
        # the next action targets the hero (the picker re-run is proven;
        # the executed second attack is the model's, not a native trace).
        self.assertEqual(attacks[1]['tgt'], 'hero')

    def test_redecision_without_remaining_target_ends_the_turn(self):
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'),
                          current='ilon', pools={'ilon': [0, 40]},
                          weapon_cost={'ilon': 15},
                          turn_ap={'hero': 38, 'ilon': 40})
        st = sk['state']
        set_life(st, 'zem', 1)

        def resolve(key):
            # the hero stays alive but is not an admissible target
            name = {1: 'hero', 2: 'zem'}[key]
            if not st['alive'].get(name):
                return None
            return TargetRecord(key, name, flags_14=2,
                                field_150=1 if name == 'hero' else 0,
                                field_14fc=st['life'][name])

        sk['targeting'] = {'ilon': {
            'hate': [HateEntry(1, f2=1), HateEntry(2, f2=9)],
            'context': TargetContext(current=2),
            'resolve': resolve}}
        events = skirmish_start(sk)
        attacks = [e for e in events if e.get('src') == 'ilon'
                   and not e.get('refused')]
        self.assertEqual(len(attacks), 1)
        self.assertEqual(attacks[0]['ap_after'], 25)
        self.assertEqual(sk['current'], 'hero')
        self.assertEqual(st['pools']['ilon'][1], 25)

    def test_install_targeting_builds_from_the_live_state(self):
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'),
                          current='ilon',
                          positions={'ilon': (10, 10), 'hero': (10, 13),
                                      'zem': (14, 10)})
        st = sk['state']
        spec = install_targeting(sk, 'ilon')
        entries = spec['build']()
        # the source itself is excluded; keys default to turn_order indexes
        self.assertEqual([e.key for e in entries], [2, 3])
        self.assertEqual([e.f2 for e in entries], [3, 4])
        # resolve reads the current LIFE: a dead actor drops on rebuild
        set_life(st, 'zem', 0)
        sel = select_target(spec['build'](), spec['context'],
                            spec['resolve'])
        self.assertEqual(sel.chosen.actor, 'hero')
        # end-to-end: the selected target is executed
        events = skirmish_start(sk)
        self.assertEqual(events[0]['src'], 'ilon')
        self.assertEqual(events[0]['tgt'], 'hero')
        # the same path through the pass (skirmish_end_turn)
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'),
                          current='zem')
        install_targeting(sk, 'ilon')
        events = skirmish_end_turn(sk)
        ilon_events = [e for e in events if e.get('src') == 'ilon']
        self.assertEqual(ilon_events[0]['tgt'], 'hero')

    def test_install_targeting_proven_empty(self):
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'),
                          current='ilon')
        st = sk['state']
        spec = install_targeting(sk, 'ilon')
        for name in ('hero', 'zem'):
            set_life(st, name, 0)
        self.assertEqual(spec['build'](), [])
        self.assertEqual(select_target(spec['build'](), spec['context'],
                                       spec['resolve']).status,
                         'proven-empty')
        events = skirmish_start(sk)
        self.assertFalse([e for e in events if e.get('src') == 'ilon'])


class ReplayTargetingTest(unittest.TestCase):
    """Faithful-mode targeting: real keys, no invented zeros."""

    def test_replay_keys_do_not_follow_turn_order(self):
        pos = {'ilon': (10, 10), 'hero': (10, 12), 'zem': (14, 10)}
        rel = {'hero': 1, 'zem': 2, 'ilon': 2}
        grid = lambda x, y: 0
        a = new_skirmish(include_zem=True,
                         turn_order=('ilon', 'hero', 'zem'), current='ilon',
                         positions=pos)
        b = new_skirmish(include_zem=True,
                         turn_order=('hero', 'zem', 'ilon'), current='hero',
                         positions=pos)
        ka = install_targeting(a, 'ilon', mode='replay', relations=rel,
                               relation_grid=grid)['build']()
        kb = install_targeting(b, 'ilon', mode='replay', relations=rel,
                               relation_grid=grid)['build']()
        self.assertEqual([(e.key, e.f2) for e in ka],
                         [(e.key, e.f2) for e in kb])
        self.assertEqual([e.key for e in ka], [1, 2])  # hero, zem

    def test_replay_missing_inputs_refuse_instead_of_zero_filling(self):
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'), current='ilon')
        # no positions, no relations: the build reports missing
        install_targeting(sk, 'ilon', mode='replay')
        events = skirmish_start(sk)
        self.assertFalse([e for e in events if e.get('src') == 'ilon'])
        self.assertEqual(sk['current'], 'hero')

    def test_replay_relations_feed_the_grid(self):
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'), current='ilon',
                          positions={'ilon': (10, 10), 'hero': (10, 12),
                                      'zem': (10, 12)})
        grid = {(2, 1): 0, (2, 2): 2}
        install_targeting(sk, 'ilon', mode='replay',
                          relations={'hero': 1, 'zem': 2, 'ilon': 2},
                          relation_grid=lambda x, y: grid[(x, y)])
        events = skirmish_start(sk)
        self.assertEqual(events[0]['src'], 'ilon')
        self.assertEqual(events[0]['tgt'], 'hero')

    def test_run43b_entries_are_all_rejected_by_the_base_gate(self):
        # live-run43b: actor 3 (ilon) entries [key, f3, dist, f0] =
        # [1,1,13,2] and [2,1,9,2]; actor 2 identical f0 = 2.
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'), current='ilon',
                          pools={'ilon': [0, 40]}, weapon_cost={'ilon': 15})
        st = sk['state']
        rng_before = sk['rng'].getstate()
        install_targeting(sk, 'ilon', mode='replay', entries=[
            HateEntry(1, f3=1, f2=13, f0=2), HateEntry(2, f3=1, f2=9, f0=2)])
        events = skirmish_start(sk)
        self.assertFalse([e for e in events if e.get('src') == 'ilon'])
        self.assertEqual(sk['rng'].getstate(), rng_before)
        self.assertEqual(st['pools']['ilon'][1], 40)

    def test_distinguishing_relations_admit_a_candidate(self):
        # synthetic relation grid (no live source): one cell < 2 admits
        sk = new_skirmish(include_zem=True,
                          turn_order=('ilon', 'hero', 'zem'), current='ilon',
                          positions={'ilon': (10, 10), 'hero': (10, 12),
                                      'zem': (10, 12)})
        install_targeting(sk, 'ilon', mode='replay',
                          relations={'hero': 1, 'zem': 2, 'ilon': 2},
                          relation_grid=lambda x, y: {(2, 1): 0, (2, 2): 2}[(x, y)])
        events = skirmish_start(sk)
        self.assertEqual(events[0]['src'], 'ilon')
        self.assertEqual(events[0]['tgt'], 'hero')

    # run44 (live-run44-link, 2026-12-17): hero group 0, key2 (Zemfira)
    # 219, key3 (Ilon) 21; the first 64 columns of the sampled grid rows.
    RUN44_ROWS = {
        0: (3, 2, 2, 2, 2, 2, 2, 0, 2, 0, 2, 2, 2, 0, 2, 0, 2, 2, 2, 2, 2,
            2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
            2, 0, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
            2),
        21: (2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
             2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
             2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
             2, 2, 2),
        219: (2,) * 64,
    }
    RUN44_RELATIONS = {'hero': 0, 'zem': 219, 'ilon': 21}
    RUN44_NAMES = {1: 'hero', 2: 'zem', 3: 'ilon'}
    RUN44_ENTRIES = {
        'zem': [HateEntry(1, f3=1, f2=12, f0=2),
                HateEntry(3, f3=1, f2=21, f0=2)],
        'ilon': [HateEntry(1, f3=1, f2=10, f0=2),
                 HateEntry(2, f3=1, f2=21, f0=2)],
    }

    def _run44_resolve(self, key):
        name = self.RUN44_NAMES[key]
        return TargetRecord(key, name, flags_14=2, field_150=0,
                            field_14fc=10,
                            field_150c=self.RUN44_RELATIONS[name])

    def test_run44_linked_entries_are_all_rejected(self):
        # The applied cell is grid[entry candidate +0x150c][hero query]:
        # for actor2 key1 -> grid[0][0] = 3 and key3 -> grid[21][0] = 2;
        # for actor3 key1 -> 3 and key2 -> grid[219][0] = 2. Every entry
        # fails the base >= 2 gate, but not all bases are 2 (key1's is 3).
        for actor, entries in self.RUN44_ENTRIES.items():
            calls = []

            def grid(a, b, calls=calls):
                calls.append((a, b))
                return self.RUN44_ROWS[a][b]

            sel = select_target(entries,
                                TargetContext(hero_key=0, grid_score=grid),
                                self._run44_resolve)
            expected = [(0, 0)] + ([(21, 0)] if actor == 'zem'
                                  else [(219, 0)])
            self.assertEqual(calls, expected)
            self.assertEqual([self.RUN44_ROWS[a][b] for a, b in calls],
                             [3, 2])
            self.assertEqual(sel.status, 'no-valid-target')
            self.assertEqual(sel.rejected, ((1, 'score'),) + (
                (3 if actor == 'zem' else 2, 'score'),))
            self.assertEqual(sel.scored, ())

    def test_run44_replay_mode_reaches_no_attack(self):
        sk = new_skirmish(include_zem=True,
                          turn_order=('zem', 'hero', 'ilon'), current='zem',
                          pools={'zem': [0, 40]}, weapon_cost={'zem': 15})
        st = sk['state']
        install_targeting(
            sk, 'zem', mode='replay', relations=dict(self.RUN44_RELATIONS),
            entries=self.RUN44_ENTRIES['zem'],
            context=TargetContext(
                hero_key=0,
                grid_score=lambda a, b: self.RUN44_ROWS[a][b]))
        rng_before = sk['rng'].getstate()
        events = skirmish_start(sk)
        self.assertFalse([e for e in events if e.get('src') == 'zem'])
        self.assertEqual(sk['rng'].getstate(), rng_before)
        self.assertEqual(st['pools']['zem'][1], 40)

    def test_skipped_query_and_zero_cell_are_different_inputs(self):
        # hero_key == -1 models the native query SKIP (base stays f0);
        # hero_key == 0 with a zero cell models a successful lookup of a
        # stored 0 (the cell is applied and can admit). A miss would also
        # read 0: the native wrapper discards the lookup flag, so the
        # zero alone is not proof of a hit.
        entries = [HateEntry(1, f3=0, f2=0, f0=2)]
        rec = TargetRecord(1, 'hero', flags_14=2, field_14fc=10,
                           field_150c=0)
        skipped = select_target(entries, TargetContext(hero_key=-1),
                                lambda key: rec)
        self.assertEqual(skipped.status, 'no-valid-target')
        # one admitted candidate is 'chosen' although the native scratch
        # count is 0 afterwards: the picker pops the winner, so the count
        # never stands in for the result
        zero = select_target(entries,
                             TargetContext(hero_key=0,
                                           grid_score=lambda a, b: 0),
                             lambda key: rec)
        self.assertEqual(zero.status, 'chosen')
        self.assertEqual(zero.chosen_key, 1)


class ResolverOrdinaryLoopTest(unittest.TestCase):
    """Ordinary weapon-AI approach decision over the captured RL_5 map.

    The route world is the real captured native occupancy/terrain frame
    (NativeRouteWorld.load_native_occupancy): bounds [54, 64, 80, 90] of a
    100x118 world, 3x3 footprint, actor cells from that frame. The
    skirmish positions are SYNTHETIC: the frame's actors are not this
    battle's, and the controlled footprint clearing is exact only at the
    frame's control cell, so the AI actor stands there. The path comes
    from the map data inside the turn - no test passes path_found,
    path_result, a decision or a destination.

    The captured patch does not cover the D/F cells ((43,88), (47,92),
    (53,97), (51,96) all lie outside [54,64,80,90]), so the D/F numeric
    references stay in tests/test_ai_arm.py and this integration runs on a
    supported segment of the same map.
    """

    START = (73, 81)   # the captured control cell
    NEAR = (63, 79)    # dist 10 from START, route exists
    FAR = (75, 71)     # dist 10 from START, no route in the frame

    @classmethod
    def setUpClass(cls):
        from replay.ground_routes import NativeRouteWorld
        cls.world = NativeRouteWorld.load_native_occupancy()

    def _sk(self, **over):
        kwargs = dict(positions={'hero': self.NEAR, 'ilon': self.START},
                      weapon_range={'ilon': 10}, pools={'ilon': [0, 20]},
                      weapon_cost={'ilon': 5}, route_world=self.world,
                      seed=1)
        kwargs.update(over)
        return new_skirmish(**kwargs)

    @staticmethod
    def _resolver(events):
        return [e for e in events if e.get('via') == 'resolver']

    @staticmethod
    def _attacks(events):
        return [e for e in events if e.get('src') == 'ilon'
                and not e.get('refused')
                and e.get('via') not in ('resolver', 'approach')]

    def test_two_controls_same_dist_one_route(self):
        # Same dist (10), range (10) and AP (20) in both; the map is the
        # only difference: (63,79) is routable, (75,71) is not.
        sk = self._sk()
        events = skirmish_end_turn(sk)
        first = self._resolver(events)[0]
        self.assertEqual((first['dist'], first['range'], first['ap']), (10, 10, 20))
        self.assertEqual(first['outcome'], 'execute')
        self.assertEqual(first['path_state'], 'in-range')
        self.assertTrue(self._attacks(events))
        self.assertLess(sk['state']['life']['hero'], 80)
        sk2 = self._sk(positions={'hero': self.FAR, 'ilon': self.START})
        events2 = skirmish_end_turn(sk2)
        resolver2 = self._resolver(events2)
        self.assertEqual(len(resolver2), 1)
        self.assertEqual((resolver2[0]['dist'], resolver2[0]['range'],
                          resolver2[0]['ap']), (10, 10, 20))
        self.assertEqual(resolver2[0]['outcome'], 'no-route')
        self.assertEqual(resolver2[0]['path_state'], 'no-route')
        self.assertEqual(self._attacks(events2), [])
        self.assertEqual(sk2['state']['life']['hero'], 80)
        self.assertEqual(sk2['state']['pools']['ilon'], [0, 0])

    def test_approach_when_weapon_cost_exceeds_ap(self):
        # Out of range and ap_cost 15 > AP 12: move >= 0 always, so the
        # native approach branch is proven without the path length.
        sk = self._sk(weapon_range={'ilon': 5}, pools={'ilon': [0, 12]},
                      weapon_cost={'ilon': 15})
        st = sk['state']
        pools_before = {k: list(v) for k, v in st['pools'].items()}
        ammo_before = {k: [list(r) for r in v] for k, v in st['ammo'].items()}
        events = skirmish_end_turn(sk)
        decision = self._resolver(events)[0]
        self.assertEqual(decision['outcome'], 'move-only')
        self.assertEqual(decision['path_state'], 'cost-missing')
        self.assertIsNone(decision['move'])
        # no executed movement for the NPC and no AP debit
        # (the resolver event carries move=None, not a move command)
        self.assertEqual([e for e in events if isinstance(e.get('move'), str)],
                         [])
        self.assertEqual(st['pools']['ilon'], [0, 12])
        self.assertEqual(st['positions']['ilon'], self.START)
        # the hero's own state is never NPC data
        self.assertEqual(st['pools']['hero'], pools_before['hero'])
        self.assertEqual(st['ammo'], ammo_before)
        self.assertEqual(st['life']['hero'], 80)
        self.assertEqual(st['positions']['hero'], self.NEAR)

    def test_in_range_unaffordable_ends_turn(self):
        sk = self._sk(pools={'ilon': [0, 4]}, weapon_cost={'ilon': 5})
        events = skirmish_end_turn(sk)
        decision = self._resolver(events)[0]
        self.assertEqual(decision['outcome'], 'end-turn')
        self.assertEqual(decision['reason'], 'in range, unaffordable')
        self.assertEqual(self._attacks(events), [])
        self.assertEqual(sk['state']['pools']['ilon'], [0, 0])
        self.assertEqual(sk['state']['life']['hero'], 80)

    def test_no_route_retries_remaining_candidate(self):
        # zem is the picker's first candidate (nearer score) but stands on
        # an unroutable cell; the retry consumes it and the hero is next.
        sk = self._sk(include_zem=True,
                      turn_order=('hero', 'zem', 'ilon'), current='ilon',
                      positions={'hero': self.NEAR, 'zem': self.FAR,
                                 'ilon': self.START})
        install_targeting(sk, 'ilon', mode='synthetic',
                          entries=[HateEntry(2, f2=1), HateEntry(1, f2=9)])
        events = skirmish_start(sk)
        decisions = self._resolver(events)
        self.assertEqual([(d['tgt'], d['outcome']) for d in decisions][:2],
                         [('zem', 'no-route'), ('hero', 'execute')])
        attacks = self._attacks(events)
        self.assertTrue(attacks)
        self.assertEqual({e['tgt'] for e in attacks}, {'hero'})

    def test_no_route_without_remaining_candidate_ends_turn(self):
        sk = self._sk(include_zem=True,
                      turn_order=('hero', 'zem', 'ilon'), current='ilon',
                      positions={'hero': self.NEAR, 'zem': self.FAR,
                                 'ilon': self.START})
        install_targeting(sk, 'ilon', mode='synthetic',
                          entries=[HateEntry(2, f2=1)])
        events = skirmish_start(sk)
        decisions = self._resolver(events)
        self.assertEqual([d['outcome'] for d in decisions], ['no-route'])
        self.assertEqual(self._attacks(events), [])
        self.assertEqual(sk['state']['pools']['ilon'], [0, 0])

    def test_missing_map_never_zeroes_ap(self):
        # Target outside the captured patch: undecided, not an end turn.
        sk = self._sk(positions={'hero': (40, 40), 'ilon': self.START})
        events = skirmish_end_turn(sk)
        decision = self._resolver(events)[0]
        self.assertEqual(decision['outcome'], 'undecided')
        self.assertEqual(decision['path_state'], 'map-missing')
        self.assertEqual(sk['state']['pools']['ilon'], [0, 20])
        self.assertEqual(sk['state']['life']['hero'], 80)
        # Without a route world nothing changes: the old model stays.
        sk2 = self._sk(route_world=None)
        events2 = skirmish_end_turn(sk2)
        self.assertEqual(self._resolver(events2), [])

    def test_missing_length_out_of_range_is_undecided(self):
        # Route exists but no length source: AP is enough for the weapon
        # cost, so execute-vs-approach cannot be decided - never zero AP.
        sk = self._sk(weapon_range={'ilon': 5})
        events = skirmish_end_turn(sk)
        decision = self._resolver(events)[0]
        self.assertEqual(decision['outcome'], 'undecided')
        self.assertEqual(decision['path_state'], 'cost-missing')
        self.assertEqual(sk['state']['pools']['ilon'], [0, 20])

    def test_explicit_route_cost_reaches_the_numeric_tail(self):
        # SYNTHETIC length source (an explicit caller input, not a native
        # measurement): the tail's numeric branch is exercised as one
        # shared implementation. 64 >> 3 = 8, range 8 -> move 4.
        sk = self._sk(weapon_range={'ilon': 8}, pools={'ilon': [0, 20]},
                      resolver_route_cost=lambda start, route: 64)
        events = skirmish_end_turn(sk)
        decision = self._resolver(events)[0]
        self.assertEqual((decision['path'], decision['move'],
                          decision['outcome']), (8, 4, 'execute'))
        # dist 10 > range 8: admitted total price, but no strike from
        # the spot (the approach is part of the native execution)
        self.assertTrue(decision['admitted'])
        self.assertTrue(decision['approach'])
        self.assertEqual(self._attacks(events), [])
        self.assertEqual(sk['state']['pools']['ilon'], [0, 20])
        # A longer forecast (200 >> 3 = 25 -> move 21) does not fit AP:
        # the same inputs now choose the approach, AP untouched.
        sk2 = self._sk(weapon_range={'ilon': 8}, pools={'ilon': [0, 20]},
                       resolver_route_cost=lambda start, route: 200)
        events2 = skirmish_end_turn(sk2)
        decision2 = self._resolver(events2)[0]
        self.assertEqual((decision2['path'], decision2['move'],
                          decision2['outcome']), (25, 21, 'move-only'))
        self.assertEqual(sk2['state']['pools']['ilon'], [0, 20])
        self.assertEqual(self._attacks(events2), [])

    def _run_handoff(self, **opts):
        sk = self._sk(**opts)
        rng = sk['rng'].getstate()
        arm = sk['arm_rng'].getstate()
        events = skirmish_end_turn(sk)
        return sk, events, rng, arm

    def _assert_no_action(self, sk, rng, arm, position=START):
        st = sk['state']
        self.assertEqual(sk['rng'].getstate(), rng)
        self.assertEqual(sk['arm_rng'].getstate(), arm)
        self.assertEqual(st['pools']['ilon'], [0, 20])
        self.assertEqual(st['life']['hero'], 80)
        self.assertEqual(st['positions'].get('ilon'), position)
        self.assertEqual((sk['current'], sk['round']), ('hero', 2))

    def test_undecided_map_missing_never_attacks(self):
        # Target outside the captured patch but inside range: the old
        # fall-through produced four attacks and AP 20 -> 0.
        sk, events, rng, arm = self._run_handoff(
            positions={'hero': (53, 81), 'ilon': self.START},
            weapon_range={'ilon': 25})
        self.assertEqual([(e['via'], e['outcome']) for e in events],
                         [('resolver', 'undecided')])
        decision = events[0]
        self.assertEqual((decision['path_state'], decision['dist'],
                          decision['range'], decision['ap']),
                         ('map-missing', 20, 25, 20))
        self._assert_no_action(sk, rng, arm)

    def test_undecided_missing_length_in_the_gap_never_attacks(self):
        # range 9 < dist 10 <= range+3: step_attack's own gate would pass.
        sk, events, rng, arm = self._run_handoff(weapon_range={'ilon': 9})
        self.assertEqual([(e['via'], e['outcome']) for e in events],
                         [('resolver', 'undecided')])
        decision = events[0]
        self.assertEqual((decision['path_state'], decision['dist'],
                          decision['range']), ('cost-missing', 10, 9))
        self._assert_no_action(sk, rng, arm)

    def test_undecided_unknown_cost_never_attacks(self):
        # No weapon cost: the old code ran one attack without a debit,
        # so the AP pool alone could not catch it.
        sk, events, rng, arm = self._run_handoff(weapon_cost={})
        self.assertEqual([(e['via'], e['outcome']) for e in events],
                         [('resolver', 'undecided')])
        decision = events[0]
        self.assertIsNone(decision['ap_cost'])
        self.assertEqual(decision['reason'], 'AP or weapon cost missing')
        self._assert_no_action(sk, rng, arm)

    def test_execute_out_of_range_is_a_boundary_not_a_strike(self):
        # SYNTHETIC length source (explicit caller input): the tail admits
        # execute (8 + move <= AP), but dist > range means the native
        # execution includes closing the distance; no NPC approach
        # executor exists, so no strike from the spot and no debit.
        for weapon_range, expected_move in ((6, 5), (9, 3)):
            sk, events, rng, arm = self._run_handoff(
                weapon_range={'ilon': weapon_range},
                resolver_route_cost=lambda a, r: 64)
            self.assertEqual([(e['via'], e['outcome']) for e in events],
                             [('resolver', 'execute')])
            decision = events[0]
            self.assertTrue(decision['admitted'])
            self.assertTrue(decision['approach'])
            self.assertEqual((decision['path'], decision['move']),
                             (8, expected_move))
            self.assertEqual(decision['boundary'],
                             'no-npc-approach-executor')
            self._assert_no_action(sk, rng, arm)

    def test_execute_admission_is_not_execution_on_los_refusal(self):
        # los() refuses after the resolver admitted the in-range attack:
        # the resolver event claims no execution, step_attack records the
        # refusal and nothing is debited.
        sk = self._sk(los=lambda *args: False)
        rng, arm = sk['rng'].getstate(), sk['arm_rng'].getstate()
        ammo = repr(sk['state']['ammo'])
        events = skirmish_end_turn(sk)
        self.assertEqual(
            [(e['via'], e.get('outcome'), e.get('refused')) for e in events],
            [('resolver', 'execute', None), ('mean', None, 'no-los')])
        resolver, refused = events
        self.assertTrue(resolver['admitted'])
        self.assertNotIn('executed', resolver)
        self.assertNotIn('approach', resolver)
        self.assertEqual(refused['hit'], False)
        self.assertEqual(refused['dmg'], 0)
        st = sk['state']
        self.assertEqual(st['pools']['ilon'], [0, 20])
        self.assertEqual(st['life']['hero'], 80)
        self.assertEqual(repr(st['ammo']), ammo)
        self.assertEqual(sk['rng'].getstate(), rng)
        self.assertEqual(sk['arm_rng'].getstate(), arm)
        self.assertEqual((sk['current'], sk['round']), ('hero', 2))

    def test_execute_in_range_hit_is_recorded_by_step_attack(self):
        # The resolver event only admits; the hit and its debit come from
        # step_attack.
        for seed in range(200):
            sk = self._sk(seed=seed)
            events = skirmish_end_turn(sk)
            attacks = self._attacks(events)
            if attacks and attacks[0]['hit']:
                break
        else:
            self.fail('no deterministic hit seed found')
        self.assertLess(events.index(self._resolver(events)[0]),
                        events.index(attacks[0]))
        hit = attacks[0]
        self.assertNotIn('refused', hit)
        self.assertGreater(hit['dmg'], 0)
        self.assertEqual(hit['ap_after'], 15)  # one action debited 5
        self.assertLess(sk['state']['life']['hero'], 80)

    def test_a_miss_is_an_executed_attempt(self):
        # A miss is an executed attempt: the action debited AP and spent
        # draws, only the damage is zero.
        for seed in range(200):
            sk = self._sk(seed=seed)
            rng = sk['rng'].getstate()
            events = skirmish_end_turn(sk)
            attacks = self._attacks(events)
            if attacks and not attacks[0]['hit']:
                break
        else:
            self.fail('no deterministic miss seed found')
        miss = attacks[0]
        self.assertNotIn('refused', miss)
        self.assertEqual(miss['dmg'], 0)
        self.assertEqual(miss['ap_after'], 15)
        self.assertNotEqual(sk['rng'].getstate(), rng)

    def test_connected_resolver_with_missing_positions_is_undecided(self):
        # Once the route world is connected, missing inputs are an
        # explicit undecided - not the old silent attack model.
        for opts, state, position in (
                (dict(positions={}), 'positions-missing', None),
                (dict(weapon_range={}), 'range-missing', self.START)):
            sk, events, rng, arm = self._run_handoff(**opts)
            self.assertEqual([(e['via'], e['outcome']) for e in events],
                             [('resolver', 'undecided')])
            self.assertEqual(events[0]['path_state'], state)
            self._assert_no_action(sk, rng, arm, position=position)
        # without the route world the old model is unchanged
        sk = self._sk(route_world=None, weapon_range={})
        events = skirmish_end_turn(sk)
        self.assertEqual(self._resolver(events), [])

    def test_undecided_via_skirmish_start(self):
        # The other ordinary entry: the same single undecided, then the
        # turn hands over to the hero with no second AI turn.
        sk = self._sk(weapon_range={'ilon': 9}, current='ilon')
        events = skirmish_start(sk)
        self.assertEqual([(e['via'], e['outcome']) for e in events],
                         [('resolver', 'undecided')])
        self.assertEqual(sk['state']['pools']['ilon'], [0, 20])
        self.assertEqual((sk['current'], sk['round']), ('hero', 2))

    # --- one real approach step: the NPC walker over the isolated view ---
    # Explicit TEST profile and tick: no native NPC speed profile has been
    # recovered, so the hero's profile is never assumed. The route itself is
    # always computed from the captured map.
    APPROACH = {'profile_xy_step': (4.0, 3.0), 'walk_tick_ms': 53}

    def _approaches(self, events):
        return [e for e in events if e.get('via') == 'approach']

    def test_approach_executes_move_only_and_redicides_in_the_same_turn(self):
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      turn_ap={'ilon': 20}, npc_approach=self.APPROACH)
        hero_before = (dict(sk['state']['life']),
                       list(sk['state']['pools']['hero']),
                       tuple(sk['state']['positions']['hero']))
        events = skirmish_end_turn(sk)
        self.assertEqual(
            [(e['via'], e.get('outcome') or e.get('move')) for e in events],
            [('resolver', 'move-only'), ('approach', 'executed'),
             ('resolver', 'end-turn')])
        self.assertEqual(events[0]['ap'], 20)
        approach = events[1]
        self.assertEqual(approach['from'], self.START)
        self.assertNotEqual(approach['to'], self.START)
        self.assertGreater(approach['ticks'], 0)
        self.assertEqual(approach['stopped'], 'in-range')
        self.assertEqual(sk['state']['positions']['ilon'], approach['to'])
        # The next decision read the walked AP (16), not a begin_turn reset
        # to turn_ap 20: the turn was not restarted.
        self.assertEqual(approach['ap_after'], 16)
        self.assertEqual(events[2]['ap'], 16)
        self.assertEqual(sk['state']['pools']['ilon'], [0, 0])
        # Old and new position in the isolated occupancy: the footprint moved.
        view = self.world.isolated_view(
            {1: tuple(sk['state']['positions']['hero']),
             3: tuple(approach['to'])}, 3)
        self.assertEqual(view.occupancy[approach['to']], 3)
        self.assertNotIn(self.START, [cell for cell, eid in view.occupancy.items()
                                     if eid == 3])
        # The hero was untouched by the NPC's movement.
        self.assertEqual((dict(sk['state']['life']),
                          list(sk['state']['pools']['hero']),
                          tuple(sk['state']['positions']['hero'])), hero_before)
        self.assertEqual((sk['current'], sk['round']), ('hero', 2))

    def test_approach_after_execute_admission_walks_then_attacks(self):
        sk = self._sk(weapon_range={'ilon': 6},
                      resolver_route_cost=lambda actor, route: 64,
                      npc_approach=self.APPROACH)
        events = skirmish_end_turn(sk)
        self.assertEqual(
            [(e['via'], e.get('outcome') or e.get('move')) for e in events[:3]],
            [('resolver', 'execute'), ('approach', 'executed'),
             ('resolver', 'execute')])
        attacks = self._attacks(events)
        self.assertTrue(attacks)
        self.assertLessEqual(attacks[0]['dist'], 6)  # struck only after closing
        self.assertNotEqual(sk['state']['positions']['ilon'], self.START)
        self.assertEqual(sk['state']['positions']['ilon'],
                         self._approaches(events)[0]['to'])
        self.assertLess(sk['state']['life']['hero'], 80)
        self.assertEqual((sk['current'], sk['round']), ('hero', 2))

    def test_approach_executor_absent_keeps_the_decision_only(self):
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25})
        events = skirmish_end_turn(sk)
        self.assertEqual([(e['via'], e.get('outcome')) for e in events],
                         [('resolver', 'move-only')])
        self.assertEqual(sk['state']['positions']['ilon'], self.START)
        self.assertEqual(sk['state']['pools']['ilon'], [0, 20])

    def test_approach_blocked_target_never_moves(self):
        # An interior terrain cell: the captured patch is a window, so a
        # footprint crossing its border is unknown coverage, not a block.
        blocked = (55, 67)
        self.assertIn(blocked, self.world.terrain)
        sk = self._sk(positions={'hero': blocked, 'ilon': self.START},
                      weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      npc_approach=self.APPROACH)
        events = skirmish_end_turn(sk)
        self.assertEqual([(e['via'], e.get('outcome')) for e in events],
                         [('resolver', 'no-route')])
        self.assertEqual(self._approaches(events), [])
        self.assertEqual(sk['state']['positions']['ilon'], self.START)

    def test_approach_missing_data_moves_nothing(self):
        for opts in (dict(weapon_range={}), dict(positions={})):
            sk = self._sk(npc_approach=self.APPROACH, **opts)
            events = skirmish_end_turn(sk)
            self.assertEqual([(e['via'], e['outcome']) for e in events],
                             [('resolver', 'undecided')])
            self.assertEqual(self._approaches(events), [])

    def test_approach_ap_exhaustion_stops_without_repeat(self):
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      pools={'ilon': [0, 1]}, npc_approach=self.APPROACH)
        events = skirmish_end_turn(sk)
        approaches = self._approaches(events)
        self.assertEqual(len(approaches), 1)
        self.assertEqual(approaches[0]['stopped'], 'ap-exhausted')
        self.assertEqual(sk['state']['pools']['ilon'], [0, 0])
        self.assertEqual(self._attacks(events), [])

    def test_approach_via_skirmish_start(self):
        # The other ordinary entry drives the same approach once.
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      current='ilon', npc_approach=self.APPROACH)
        events = skirmish_start(sk)
        self.assertEqual(
            [(e['via'], e.get('outcome') or e.get('move')) for e in events],
            [('resolver', 'move-only'), ('approach', 'executed'),
             ('resolver', 'end-turn')])
        self.assertEqual(sk['state']['positions']['ilon'],
                         self._approaches(events)[0]['to'])
        self.assertEqual((sk['current'], sk['round']), ('hero', 2))

    def test_subcell_progress_is_not_no_progress(self):
        # One tick with a slow profile advances the float world but not
        # the cell: a published tick is progress, and the bound ends the
        # turn instead of repeating the same decision.
        slow = {'profile_xy_step': (1.0, 1.0), 'walk_tick_ms': 53,
                'max_ticks': 1}
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      npc_approach=slow)
        events = skirmish_end_turn(sk)
        self.assertEqual([e['via'] for e in events],
                         ['resolver', 'approach'])
        self.assertTrue(events[1]['progress'])
        self.assertFalse(events[1]['cell_progress'])
        self.assertEqual(events[1]['ticks'], 1)
        self.assertEqual(events[1]['stopped'], 'tick-limit')
        self.assertEqual(sk['state']['positions']['ilon'], self.START)

    # --- turn lifecycle: monotonic clock, command counters, remainder ---
    # The target is moved between turns as a controlled scenario input;
    # the walker instance is shared across commands and turns.

    def _turns(self, caps, hero_cells, **over):
        opts = dict(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                    turn_ap={'ilon': 20}, npc_approach=self.APPROACH)
        opts.update(over)
        sk = self._sk(**opts)
        out = []
        for cap, cell in zip(caps, hero_cells):
            sk['npc_approach'] = dict(sk['npc_approach'], max_ticks=cap)
            sk['state']['positions']['hero'] = cell
            walker = (sk.get('npc_movement') or {}).get('ilon')
            before = walker.steps if walker is not None else 0
            events = skirmish_end_turn(sk)
            walker = sk['npc_movement']['ilon']
            out.append({'events': events, 'ticks': walker.steps - before,
                        'steps': walker.steps, 'last_tick': walker.last_tick,
                        'moving': walker.moving,
                        'acc': walker.accumulator, 'cell': walker.cell,
                        'ap': walker.ap,
                        'pool': list(sk['state']['pools']['ilon'])})
        return sk, out

    def test_approach_ticks_count_the_current_command_only(self):
        sk, turns = self._turns((512, 512), ((63, 79), (60, 79)))
        first = self._approaches(turns[0]['events'])[0]
        second = self._approaches(turns[1]['events'])[0]
        self.assertEqual(first['ticks'], turns[0]['ticks'])
        self.assertEqual(first['total_steps'], turns[0]['steps'])
        self.assertGreater(second['ticks'], 0)
        self.assertEqual(second['ticks'], turns[1]['ticks'])
        self.assertEqual(second['total_steps'], turns[1]['steps'])
        self.assertLess(second['ticks'], second['total_steps'])
        self.assertLess(turns[0]['last_tick'], turns[1]['last_tick'])

    def test_tick_bound_counts_real_ticks_and_ends_the_turn(self):
        # Range 0 keeps the walk out of range, so the bound is reached.
        # The hero stands clear of the 14-tick stop: with it on the path the
        # placement prefix of the approach would end the walk first.
        sk, turns = self._turns((14, 14), ((59, 79), (59, 79)),
                               weapon_range={'ilon': 0})
        second = self._approaches(turns[1]['events'])
        self.assertEqual(len(second), 1)          # one command, never re-run
        self.assertEqual(second[0]['ticks'], 14)  # the bound counts ticks
        self.assertEqual(turns[1]['ticks'], 14)
        self.assertEqual(second[0]['stopped'], 'tick-limit')

    def test_turn_end_stops_the_walk_and_hands_control_once(self):
        sk, turns = self._turns((14, 14, 512), ((63, 79), (60, 79), (60, 79)))
        for turn in turns:
            self.assertFalse(turn['moving'])
            self.assertEqual(turn['ap'], turn['pool'][1])
            self.assertEqual(sk['current'], 'hero')
        self.assertEqual(sk['round'], 4)
        last_ticks = [t['last_tick'] for t in turns]
        self.assertEqual(last_ticks, sorted(last_ticks))  # monotonic clock
        for turn in turns:
            for event in self._approaches(turn['events']):
                if event['move'] == 'executed':
                    self.assertGreater(event['ticks'], 0)

    def test_zero_tick_command_is_not_executed(self):
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      npc_approach=dict(self.APPROACH, max_ticks=0))
        events = skirmish_end_turn(sk)
        approach = self._approaches(events)
        self.assertEqual(len(approach), 1)
        self.assertNotEqual(approach[0]['move'], 'executed')
        self.assertFalse(approach[0]['progress'])
        self.assertEqual(approach[0]['ticks'], 0)
        self.assertEqual(sk['state']['positions']['ilon'], self.START)
        self.assertFalse(sk['npc_movement']['ilon'].moving)

    def test_non_positive_profile_tick_refuses_without_spend_or_attack(self):
        # A zero or negative interval never advances the walker clock (the
        # pre-fix repro hung under a hard timeout in
        # runs/main-integration-20261217/hang_repro.py): it is refused
        # before any movement, with no AP spend and no attack.
        base = dict(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25})
        bad_profiles = (
            {'profile_xy_step': (6.0, 4.0), 'walk_tick_ms': 0},
            {'profile_xy_step': (6.0, 4.0), 'walk_tick_ms': 53,
             'idle_tick_ms': 0},
            {'profile_xy_step': (6.0, 4.0), 'walk_tick_ms': -1})
        for bad in bad_profiles:
            sk = self._sk(npc_approach={'ilon': dict(bad)}, **base)
            events = skirmish_end_turn(sk)
            approach = self._approaches(events)
            self.assertEqual(len(approach), 1, bad)
            self.assertEqual(approach[0]['move'], 'refused', bad)
            self.assertEqual(approach[0]['refused'], 'tick', bad)
            self.assertEqual(sk['state']['positions']['ilon'], self.START)
            self.assertEqual(sk['state']['pools']['ilon'], [0, 20])
            self.assertEqual(self._attacks(events), [])
            self.assertNotIn('npc_movement', sk)

    def test_accumulator_resets_at_turn_start(self):
        # 140182c0 turn start: the carried remainder is zeroed once, so
        # the second turn's first command starts from acc 0.
        sk, turns = self._turns((512, 512), ((63, 79), (60, 79)))
        first = self._approaches(turns[0]['events'])[0]
        second = self._approaches(turns[1]['events'])[0]
        self.assertGreater(first['acc_after'], 0)   # a remainder exists
        self.assertEqual(second['acc_before'], 0)   # reset at turn start

    def test_accumulator_reset_even_when_the_turn_does_not_move(self):
        sk, turns = self._turns((512,), ((63, 79),), turn_ap={})
        self.assertGreater(turns[0]['acc'], 0)   # a remainder exists
        sk['state']['pools']['ilon'] = [0, 0]    # no AP: the next turn stalls
        sk['state']['positions']['hero'] = (60, 79)
        events = skirmish_end_turn(sk)
        self.assertEqual(self._approaches(events)[-1]['move'], 'refused')
        self.assertEqual(sk['npc_movement']['ilon'].accumulator, 0)

    def test_changed_winner_is_honoured_after_the_approach(self):
        from replay.target_selection import HateEntry
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      turn_order=('hero', 'ilon'), include_zem=True,
                      turn_ap={'ilon': 40},
                      resolver_route_cost=lambda actor, route: 64,
                      positions={'hero': self.NEAR, 'zem': (66, 80),
                                 'ilon': self.START},
                      npc_approach=self.APPROACH)
        spec = install_targeting(sk, 'ilon',
                                 keys={'hero': 1, 'zem': 2, 'ilon': 3},
                                 entries=[HateEntry(1, f2=0)])
        orig = spec['build']
        calls = []

        def build():
            calls.append(1)
            if len(calls) >= 2:
                # After the approach the hero is no longer a candidate:
                # zem wins instead (controlled candidate-set change).
                return [HateEntry(2, f2=0)]
            return orig()
        spec['build'] = build
        events = skirmish_end_turn(sk)
        attacks = self._attacks(events)
        self.assertTrue(attacks)
        self.assertTrue(all(a['tgt'] == 'zem' for a in attacks))
        self.assertFalse([a for a in attacks if a['tgt'] == 'hero'])

    def test_remainder_carries_between_commands_in_one_turn(self):
        # Two approach commands in one turn: the second starts with the
        # first command's remainder (never reset mid-turn).
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      turn_order=('hero', 'ilon'), npc_approach=self.APPROACH)
        spec = install_targeting(sk, 'ilon')
        orig = spec['build']
        calls = []

        def build():
            rows = orig()
            calls.append(rows)
            if len(calls) == 2:
                # The target retreats between the two decisions of one
                # turn (controlled scenario input, not a native claim).
                sk['state']['positions']['hero'] = (60, 81)
            return rows
        spec['build'] = build
        events = skirmish_end_turn(sk)
        approaches = self._approaches(events)
        self.assertEqual(len(approaches), 2)
        self.assertEqual(approaches[1]['acc_before'], approaches[0]['acc_after'])
        self.assertGreaterEqual(len(calls), 2)  # the second pick ran

    def test_redicide_after_approach_consults_the_picker(self):
        # The second resolver event is a NEW pick, not a recompute of the
        # old target: the list builder runs again after the movement.
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      turn_order=('hero', 'ilon'), npc_approach=self.APPROACH)
        spec = install_targeting(sk, 'ilon')
        orig = spec['build']
        seen = []

        def build():
            seen.append(tuple(sk['state']['positions'].get('hero')))
            return orig()
        spec['build'] = build
        skirmish_end_turn(sk)
        self.assertEqual(len(seen), 2)  # turn start and after the approach

    def test_disappeared_target_is_not_attacked(self):
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      turn_order=('hero', 'ilon'), npc_approach=self.APPROACH)
        spec = install_targeting(sk, 'ilon')
        orig = spec['build']
        calls = []

        def build():
            calls.append(1)
            return orig() if len(calls) == 1 else []
        spec['build'] = build
        hero_life = sk['state']['life']['hero']
        events = skirmish_end_turn(sk)
        self.assertEqual(self._attacks(events), [])
        self.assertEqual(sk['state']['life']['hero'], hero_life)
        self.assertEqual([e.get('outcome') or e.get('move')
                          for e in self._resolver(events) + self._approaches(events)],
                         ['move-only', 'executed'])

    def test_single_begin_turn_per_ai_turn(self):
        from replay import combat_sim
        calls = []
        orig = combat_sim.begin_turn

        def counting(state, actor):
            calls.append(actor)
            return orig(state, actor)
        combat_sim.begin_turn = counting
        try:
            sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                          npc_approach=self.APPROACH)
            skirmish_end_turn(sk)
        finally:
            combat_sim.begin_turn = orig
        self.assertEqual(calls.count('ilon'), 1)

    def test_retry_exclusion_survives_the_redicide(self):
        from replay.target_selection import HateEntry
        blocked = (55, 67)  # an interior terrain cell: a proven no-route
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      turn_order=('hero', 'ilon'), include_zem=True,
                      positions={'hero': blocked, 'zem': self.NEAR,
                                 'ilon': self.START},
                      npc_approach=self.APPROACH)
        spec = install_targeting(
            sk, 'ilon', keys={'hero': 1, 'zem': 2, 'ilon': 3},
            entries=[HateEntry(1, f2=0), HateEntry(2, f2=20)])
        orig = spec['build']
        excludes = []

        def build():
            excludes.append(set(spec['exclude']))
            return orig()
        spec['build'] = build
        skirmish_end_turn(sk)
        # excludes[0]: turn start; excludes[1]: retry after the proven
        # no-route to the hero; excludes[2]: the re-selection after the
        # approach - the excluded target is still excluded.
        self.assertEqual(len(excludes), 3)
        self.assertEqual(excludes[0], set())
        self.assertEqual(excludes[1], {'hero'})
        self.assertEqual(excludes[2], {'hero'})

    def test_zero_ap_approach_never_moves(self):
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      pools={'ilon': [0, 0]}, npc_approach=self.APPROACH)
        events = skirmish_end_turn(sk)
        self.assertEqual([(e['via'], e.get('move'), e.get('refused'))
                          for e in events],
                         [('resolver', None, None), ('approach', 'refused',
                                                     'no-ap')])
        self.assertEqual(sk['state']['positions']['ilon'], self.START)

    def test_per_participant_profiles_are_independent(self):
        shared = dict(self.APPROACH, source='test-a')
        other = {'profile_xy_step': (1.0, 1.0), 'walk_tick_ms': 99,
                 'source': 'test-b'}
        base = dict(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25})
        alone = skirmish_end_turn(self._sk(
            npc_approach={'ilon': shared}, **base))
        first = self._approaches(alone)[0]
        self.assertEqual(first['profile_source'], 'test-a')
        # Another participant's entry never changes Ilon's walk.
        mixed = skirmish_end_turn(self._sk(
            npc_approach={'ilon': dict(shared), 'zem': dict(other)}, **base))
        second = self._approaches(mixed)[0]
        self.assertEqual(second['profile_source'], 'test-a')
        self.assertEqual((second['ticks'], second['to'], second['path']),
                         (first['ticks'], first['to'], first['path']))
        # No entry for the moving actor: no executor, the decision only.
        absent = skirmish_end_turn(self._sk(
            npc_approach={'zem': dict(other)}, **base))
        self.assertEqual([(e['via'], e.get('outcome')) for e in absent],
                         [('resolver', 'move-only')])
        # An incomplete entry is not an executor either.
        broken = skirmish_end_turn(self._sk(
            npc_approach={'ilon': {'profile_xy_step': (4.0, 3.0)}}, **base))
        self.assertEqual([(e['via'], e.get('outcome')) for e in broken],
                         [('resolver', 'move-only')])

    def test_two_sessions_with_different_profiles_do_not_leak(self):
        base = dict(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25})
        slow = skirmish_end_turn(self._sk(
            npc_approach={'ilon': {'profile_xy_step': (1.0, 1.0),
                                   'walk_tick_ms': 53}}, **base))
        fast = skirmish_end_turn(self._sk(
            npc_approach=dict(self.APPROACH), **base))
        self.assertGreater(self._approaches(slow)[0]['ticks'],
                           self._approaches(fast)[0]['ticks'])

    # Measured native profiles (runs/npc-profile-timing, 2026-12-17,
    # read-only): the action table entry selected while walking
    # (+0x5f4 index) for the RL_5 slot1 actors. Tick = entry word0 - 17
    # with the tick setting S = 0.
    MEASURED = {
        'ilon': {'profile_xy_step': (6.0, 4.0), 'walk_tick_ms': 68,
                 'source': 'rl5-slot1-id3-action-table-20261217'},
        'zem': {'profile_xy_step': (4.0, 3.0), 'walk_tick_ms': 68,
                'source': 'rl5-slot1-id2-action-table-20261217'},
        'hero': {'profile_xy_step': (5.833333492279053, 5.0),
                 'walk_tick_ms': 53,
                 'source': 'rl5-slot1-id1-action-table-20261217'},
    }

    def test_measured_npc_profile_reaches_the_walker(self):
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      npc_approach={'ilon': dict(self.MEASURED['ilon'])})
        events = skirmish_end_turn(sk)
        approach = self._approaches(events)[0]
        walker = sk['npc_movement']['ilon']
        self.assertEqual(approach['profile_source'],
                         'rl5-slot1-id3-action-table-20261217')
        self.assertEqual(walker.profile_xy_step, (6.0, 4.0))
        self.assertEqual(walker.walk_tick_ms, 68)
        # The measured profile drives the walk: the same route and tick
        # count publish a different fractional world than the test profile.
        measured = self._sk(
            weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
            npc_approach={'ilon': dict(self.MEASURED['ilon'], max_ticks=5)})
        other = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                         npc_approach=dict(self.APPROACH, max_ticks=5))
        skirmish_end_turn(measured)
        skirmish_end_turn(other)
        self.assertNotEqual(measured['npc_movement']['ilon'].float_world,
                            other['npc_movement']['ilon'].float_world)

    def test_measured_profiles_of_two_participants_are_independent(self):
        profiles = {'ilon': dict(self.MEASURED['ilon']),
                    'zem': dict(self.MEASURED['zem'])}
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      npc_approach=profiles)
        skirmish_end_turn(sk)
        self.assertEqual(sk['npc_movement']['ilon'].profile_xy_step,
                         (6.0, 4.0))
        # No hero substitution: the hero's measured entry never feeds Ilon.
        self.assertNotEqual(sk['npc_movement']['ilon'].profile_xy_step,
                            tuple(self.MEASURED['hero']['profile_xy_step']))

    def test_three_turns_both_limits_remainder_reset_and_no_hanging_route(self):
        from replay.combat_sim import install_targeting
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      turn_ap={'ilon': 20},
                      npc_approach={'ilon': dict(self.MEASURED['ilon'])})
        spec = install_targeting(sk, 'ilon')
        orig = spec['build']
        picks = []

        def build():
            picks.append(tuple(sk['state']['positions'].get('hero')))
            return orig()
        spec['build'] = build
        last_ticks = []
        for cap, cell in ((512, (63, 79)), (14, (60, 79)), (1, (58, 84))):
            sk['npc_approach']['ilon']['max_ticks'] = cap
            sk['state']['positions']['hero'] = cell
            events = skirmish_end_turn(sk)
            walker = sk['npc_movement']['ilon']
            last_ticks.append(walker.last_tick)
            approaches = self._approaches(events)
            self.assertTrue(approaches, cap)
            self.assertEqual(approaches[0]['acc_before'], 0)  # turn boundary
            self.assertFalse(walker.moving)          # no hanging route
            self.assertEqual(walker.route, ())
            self.assertEqual(walker.ap,
                             sk['state']['pools']['ilon'][1])  # pool wins
            self.assertEqual(sk['current'], 'hero')
        self.assertEqual(sk['round'], 4)
        self.assertEqual(last_ticks, sorted(set(last_ticks)))  # monotonic
        self.assertGreaterEqual(len(picks), 2)  # the picker re-ran

    def test_two_fights_share_the_snapshot_without_mutation(self):
        before = dict(self.world.occupancy)
        ignored = self.world.ignored_entity_id
        opts = dict(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                    npc_approach=self.APPROACH)
        first = skirmish_end_turn(self._sk(**opts))
        second = skirmish_end_turn(self._sk(**opts))
        self.assertEqual(first, second)
        self.assertEqual(self.world.occupancy, before)
        self.assertEqual(self.world.ignored_entity_id, ignored)

    def test_ordinary_walking_after_the_fight(self):
        from replay.ground_movement import GroundMovement
        sk = self._sk(weapon_range={'ilon': 6}, weapon_cost={'ilon': 25},
                      npc_approach=self.APPROACH)
        skirmish_end_turn(sk)
        mv = GroundMovement(use_native_occupancy=True)
        self.assertTrue(mv.command_cell((63, 79), 0))
        now = 0
        for _ in range(5000):
            if not mv.moving and not mv.turning:
                break
            now += mv.tick_ms + 1
            mv.advance(now)
        self.assertEqual(mv.current_cell, (63, 79))
        self.assertIsNone(mv.route_error)

class AttackAdmissionTest(unittest.TestCase):
    """attack_admission mirrors step_attack's gates exactly.

    Each case runs the pure prediction on the real state, checks that it
    moved nothing (state and RNG), then resolves the same state once with
    step_attack and joins the two: a refused attack must carry the SAME
    reason, an admitted one must produce a real action event (hit or
    miss). The order of simultaneous causes is the refusal order.
    """

    def _sk(self, **kwargs):
        options = dict(hero_pools=(50, 38), seed=1,
                       positions={'hero': (69, 86), 'ilon': (73, 81)},
                       weapon_range={'hero': 100})
        options.update(kwargs)
        return new_skirmish(**options)

    def _joined(self, sk, expected=None):
        import copy
        from replay.combat_sim import attack_admission
        st = sk['state']
        before = copy.deepcopy(st)
        rng_before = sk['rng'].getstate()
        allowed, reason, detail = attack_admission(st, 'hero', 'ilon')
        self.assertEqual(st, before, 'the prediction must not mutate')
        self.assertEqual(sk['rng'].getstate(), rng_before)
        trial = copy.deepcopy(sk)
        events = step_attack(trial['state'], 'hero', 'ilon',
                             trial['rng'], trial['arm_rng'], 1)
        refused = next((e for e in events if e.get('refused')), None)
        if refused is not None:
            self.assertIs(allowed, False)
            self.assertEqual(reason, refused['refused'])
        elif reason != 'down':
            self.assertIs(allowed, True)
            self.assertIsNone(reason)
            action = next(e for e in events if e.get('src') == 'hero')
            self.assertNotIn('refused', action)
            if 'dist' in detail:
                self.assertEqual(detail['dist'], action.get('dist'))
            if 'ap_cost' in detail:
                self.assertEqual(detail['ap_cost'], action.get('ap_cost'))
        if expected is not None:
            self.assertEqual(reason or 'allowed', expected)
        return allowed, reason, detail, events

    def test_baseline_is_admitted_and_may_miss(self):
        allowed, reason, detail, events = self._joined(self._sk())
        self.assertTrue(allowed)
        self.assertEqual(detail['ap_cost'], 12)
        self.assertEqual(detail['ap_have'], 38)
        self.assertEqual(len([e for e in events if e.get('src')]), 1)

    def test_insufficient_ap_refuses_before_ammo_and_rng(self):
        sk = self._sk(hero_pools=(50, 5))
        allowed, reason, detail, events = self._joined(sk, 'no-ap')
        self.assertEqual((detail['ap_cost'], detail['ap_have']), (12, 5))
        self.assertEqual(events[0]['ap_cost'], 12)
        # a refusal draws nothing: same RNG state on the trial copy
        fresh = self._sk(hero_pools=(50, 5))
        self.assertEqual(sk['rng'].getstate(), fresh['rng'].getstate())

    def test_empty_stack_refuses(self):
        sk = self._sk(hero_ammo=((919, 0), (920, 0)))
        self._joined(sk, 'no-ammo')
        # the compatible total is reported for a non-empty quiver
        sk = self._sk()
        _allowed, _reason, detail, _events = self._joined(sk)
        self.assertGreater(detail['ammo'], 0)

    def test_range_present_and_absent(self):
        far = self._sk(positions={'hero': (69, 86), 'ilon': (73, 81)},
                       weapon_range={'hero': 1})
        self._joined(far, 'out-of-range')
        # without a modeled range the distance is not a gate
        near = self._sk(weapon_range=None)
        allowed, reason, _detail, _events = self._joined(near)
        self.assertTrue(allowed)

    def test_los_present_and_absent(self):
        blocked = self._sk(los=lambda *a: False)
        self._joined(blocked, 'no-los')
        clear = self._sk(los=lambda *a: True)
        allowed, _reason, _detail, _events = self._joined(clear)
        self.assertTrue(allowed)
        # no predicate modeled: no visibility check invented
        absent = self._sk()
        allowed, _reason, _detail, _events = self._joined(absent)
        self.assertTrue(allowed)

    def test_simultaneous_causes_keep_the_refusal_order(self):
        # range precedes LOS precedes AP precedes ammo (step_attack)
        both = self._sk(weapon_range={'hero': 1}, hero_pools=(50, 0))
        self._joined(both, 'out-of-range')
        los_ap = self._sk(los=lambda *a: False, hero_pools=(50, 0))
        self._joined(los_ap, 'no-los')
        ap_ammo = self._sk(hero_pools=(50, 0),
                           hero_ammo=((919, 0), (920, 0)))
        self._joined(ap_ammo, 'no-ap')

    def test_down_actors_are_refused(self):
        sk = self._sk()
        set_life(sk['state'], 'ilon', 0)
        allowed, reason, _detail, events = self._joined(sk, 'down')
        self.assertIs(allowed, False)
        self.assertEqual(events, [])
        sk = self._sk()
        set_life(sk['state'], 'hero', 0)
        self._joined(sk, 'down')

    def test_armed_spell_is_a_named_boundary(self):
        from replay.combat_sim import attack_admission
        sk = self._sk()
        sk['state']['spell_entry'] = {'boundary': True}
        allowed, reason, _detail = attack_admission(
            sk['state'], 'hero', 'ilon')
        self.assertIsNone(allowed)
        self.assertEqual(reason, 'spell')

if __name__ == '__main__':
    unittest.main()
