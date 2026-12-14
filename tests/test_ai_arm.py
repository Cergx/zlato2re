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
                           d598_resolve, rng_weapon_pick)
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


if __name__ == '__main__':
    unittest.main()
