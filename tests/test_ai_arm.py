"""AI arming model + end-to-end battle scenario (corrected resolver).

Unit: RNG pick bounds, d598 override-or-keep table (both keep
branches), cast mask. Scenario: simulate_battle Ilon turns carry arm
provenance, both live-observed masks appear across seeds, chain
fires only on ranged picks, presentation events cover every strike.
"""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.ai_arm import (ILON_WEAPON_MASKS, MASK_CAST, MASK_MELEE,
                           MASK_RANGED, MASK_SPECIAL, arm_enemy_attack,
                           cast_gate, chance_roll, d598_resolve,
                           is_silenced, pick_cast_spell, rng_weapon_pick)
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

    def test_arm_override_replaces_pick(self):
        arm = arm_enemy_attack((MASK_MELEE,), random.Random(5),
                               b228_ok=True, selector=0)
        self.assertEqual(arm['pick_mask'], MASK_MELEE)
        self.assertEqual(arm['final_mask'], MASK_RANGED)
        self.assertTrue(arm['overridden'])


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


if __name__ == '__main__':
    unittest.main()
