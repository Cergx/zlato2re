"""Scripted battle sim: determinism, invariants, outcome (row 16)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.combat_sim import (MAX_LIFE, ORDER, begin_turn,
                               combat_sfx_keys, new_battle_state,
                               new_skirmish, presentation_events,
                               simulate_battle, skirmish_turn, step_attack)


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

    def test_skirmish_turns_persist(self):
        # Viewer skirmish loop: state persists across turns — ammo
        # spends, LIFE moves both ways, round advances; a dead
        # Ilon stops retaliation and further turns are no-ops.
        sk = new_skirmish(hero_ammo=((919, 3),), hero_pools=(50, 38),
                          hero_life=80, seed=1)
        st = sk['state']
        self.assertEqual(st['life'], {'hero': 80, 'zem': 44, 'ilon': 99})
        total_arrows = lambda: sum(
            left for _u, left in st['ammo']['hero'])
        for turn in range(3):
            before = total_arrows()
            events = skirmish_turn(sk)
            self.assertLessEqual(total_arrows(), before)
            self.assertEqual(sk['round'], turn + 2)
            self.assertTrue(events)
        # Force the endgame: Ilon near death, one turn kills him;
        # the next turn must be a no-op (no retaliation draws).
        st['life']['ilon'] = 1
        events = skirmish_turn(sk)
        # 3 arrows spent: a 4th hero action refuses no-ammo, the
        # turn does NOT pass and Ilon cannot die this turn.
        self.assertEqual([e.get('refused') for e in events], ['no-ammo'])
        self.assertTrue(st['alive']['ilon'])
        self.assertEqual(skirmish_turn(sk), events)
        # Restock and kill: retaliation stops after death.
        st['ammo']['hero'].append([919, 5])
        skirmish_turn(sk)
        if not st['alive']['ilon']:
            life_hero = st['life']['hero']
            self.assertEqual(skirmish_turn(sk), [])
            self.assertEqual(st['life']['hero'], life_hero)

    def test_skirmish_ap_zero_refuses_without_costs(self):
        # AP admission (FUN_1400a014 <= +0x1504): hero_pools AP 0
        # refuses with no damage, no ammo spend, no Ilon action,
        # no round advance (RE-C572 affordability_rule).
        sk = new_skirmish(hero_pools=(50, 0), seed=1)
        st = sk['state']
        events = skirmish_turn(sk)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['refused'], 'no-ap')
        self.assertEqual(events[0]['ap_cost'], 12)
        self.assertEqual(st['life']['ilon'], 99)
        self.assertEqual(st['ammo']['hero'], [[919, 50], [920, 50]])
        self.assertEqual(sk['round'], 1)

    def test_skirmish_no_ammo_no_retaliation(self):
        # A refused hero action (no-ammo) does not pass the turn:
        # Ilon does not act and the round does not advance.
        sk = new_skirmish(hero_ammo=(), seed=1)
        st = sk['state']
        events = skirmish_turn(sk)
        self.assertEqual([e.get('src') for e in events], ['hero'])
        self.assertEqual(events[0]['refused'], 'no-ammo')
        self.assertEqual(st['life']['hero'], 80)
        self.assertEqual(sk['round'], 1)

    def test_skirmish_ap_debit_and_turn_reset(self):
        # Ordinary hero attack debits weapon AP (C582 live slot1
        # bow: AP 38 -> 26, cost 12); next turn recomputes AP at
        # turn start (FUN_140182c0), so the debit does not
        # accumulate across turns. EP never moves on weapon shots.
        sk = new_skirmish(hero_pools=(50, 38), seed=1)
        st = sk['state']
        for _ in range(2):
            events = skirmish_turn(sk)
            hero_ev = [e for e in events if e.get('src') == 'hero'][0]
            self.assertEqual(hero_ev['ap_cost'], 12)
            self.assertEqual(hero_ev['ap_after'], 26)
            self.assertEqual(st['pools']['hero'], [50, 26])

    def test_skirmish_out_of_range_refuses(self):
        # Range gate (FUN_14019b84 dist-3<=range): dist 100 cells
        # vs range 10 refuses before AP/ammo costs; turn not passed.
        sk = new_skirmish(positions={'hero': (0, 0), 'ilon': (100, 0)},
                          weapon_range={'hero': 10}, seed=1)
        st = sk['state']
        events = skirmish_turn(sk)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['refused'], 'out-of-range')
        self.assertEqual(events[0]['dist'], 100)
        self.assertEqual(st['ammo']['hero'], [[919, 50], [920, 50]])
        self.assertEqual(st['pools']['hero'], [50, 38])
        self.assertEqual(sk['round'], 1)

    def test_skirmish_in_range_dist_formula(self):
        # Native octile dist ROUND(max+0.375*min): (3,4) -> 5.
        # range 2 admits (5-3<=2) and stamps dist on the event;
        # range 1 refuses (5-3>1) with the same dist pin.
        sk = new_skirmish(positions={'hero': (0, 0), 'ilon': (3, 4)},
                          weapon_range={'hero': 2}, seed=1)
        events = skirmish_turn(sk)
        hero_ev = [e for e in events if e.get('src') == 'hero'][0]
        self.assertNotIn('refused', hero_ev)
        self.assertEqual(hero_ev['dist'], 5)
        self.assertEqual(sk['state']['pools']['hero'], [50, 26])
        sk2 = new_skirmish(positions={'hero': (0, 0), 'ilon': (3, 4)},
                           weapon_range={'hero': 1}, seed=1)
        refused = skirmish_turn(sk2)
        self.assertEqual(refused[0]['refused'], 'out-of-range')
        self.assertEqual(refused[0]['dist'], 5)

    def test_skirmish_zem_participation(self):
        # Optional party cycle: hero -> Zemfira -> Ilon; zem ammo
        # spends from the caller-supplied stacks only.
        sk = new_skirmish(include_zem=True, zem_ammo=((924, 7),),
                          seed=1)
        st = sk['state']
        events = skirmish_turn(sk)
        self.assertEqual([e.get('src') for e in events],
                         ['hero', 'zem', 'ilon'])
        self.assertEqual(st['ammo']['zem'], [[924, 6]])
        self.assertEqual(sk['round'], 2)
        # Without the flag Zemfira never acts (viewer default).
        sk2 = new_skirmish(seed=1)
        self.assertNotIn('zem',
                         [e.get('src') for e in skirmish_turn(sk2)])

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


if __name__ == '__main__':
    unittest.main()
