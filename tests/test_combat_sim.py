"""Scripted battle sim: determinism, invariants, outcome (row 16)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.combat_sim import (MAX_LIFE, ORDER, combat_sfx_keys,
                               new_battle_state, new_skirmish,
                               presentation_events, simulate_battle,
                               skirmish_turn, step_attack)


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
        if not st['alive']['ilon']:
            life_hero = st['life']['hero']
            self.assertEqual(skirmish_turn(sk), [])
            self.assertEqual(st['life']['hero'], life_hero)

    def test_hero_spell_boiling_blood(self):
        # Opt-in spell join: round-1 cast debits EP13/AP20 and hits
        # for 25 (HEALTH_CURRENT -25 relative at LIFE 99); round 2
        # AP 18 < 20 refuses by affordability -> arrow fallback.
        result = simulate_battle(1, hero_spell='dark_boiling_blood')
        self.assertEqual(result['outcome'], 'victory')
        self.assertEqual(result['rounds'], 3)
        self.assertEqual(result['pools'], {'hero': (37, 18)})
        first = result['events'][0]
        self.assertEqual((first['via'], first['spell'], first['dmg']),
                         ('spell', 'dark_boiling_blood', 25))
        self.assertEqual(first['life']['ilon'], 74)
        round2_hero = [e for e in result['events']
                       if e['round'] == 2 and e['src'] == 'hero'][0]
        self.assertEqual(round2_hero['via'], 'mean')
        self.assertNotIn('pools', simulate_battle(1))

    def test_hero_spell_buff_records_tick(self):
        # Buff arm appends effect rows to the target; round-end
        # ticks decrement packed durations (0x800 -> 0x200/0x300
        # after 6/5 ticks); third cast refuses on AP.
        result = simulate_battle(1, hero_spell='gods_ice_blood')
        self.assertEqual(result['pools'], {'hero': (32, 8)})
        spells = [e for e in result['events'] if e.get('via') == 'spell']
        self.assertEqual(len(spells), 2)
        self.assertEqual(result['records']['ilon'],
                         [(3, 16, 0x450, 0x200, -1),
                          (3, 16, 0x450, 0x300, -1)])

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
