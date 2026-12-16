"""Viewer skirmish path: save load -> skirmish creation -> AI turn.

The tests drive the same module-level functions the Viewer callbacks
use (replay.input_play.read_save_state / skirmish_inputs): the real
fixture save is parsed, never a dict injected after loading.
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)
FIXTURE = HERE / 'fixtures' / 'skirmish' / 'ilon-turn-slot1.sav'
VERIFIED_SHA = ('52ab4d398e9826a368e36b9e652d3e'
                '32429f55598ff2a4a31e0d6bdcd2f5ca6b')


class SkirmishViewerPathTest(unittest.TestCase):
    def _loaded(self):
        from replay.input_play import read_save_state
        return read_save_state(FIXTURE)

    def _skirmish(self, **overrides):
        from replay.combat_sim import new_skirmish
        from replay.input_play import skirmish_inputs
        kwargs, refusal = skirmish_inputs(self._loaded())
        self.assertIsNone(refusal)
        kwargs.update(overrides)
        return new_skirmish(**kwargs)

    def test_verified_save_resolves_the_turn_profile(self):
        from replay.combat_sim import ai_turn_profile
        from replay.input_play import skirmish_inputs
        saved = self._loaded()
        self.assertEqual(saved['saved_save_sha256'], VERIFIED_SHA)
        self.assertEqual(saved['saved_cast'][0], (80, 50, 38))
        profile = ai_turn_profile(saved['saved_save_sha256'])
        self.assertEqual(profile['actors'],
                         {'ilon': {'turn_ap': 40, 'weapon_cost': 15}})
        self.assertEqual(profile['trace'],
                         'runs/mask-source-live/live-fields')
        kwargs, refusal = skirmish_inputs(saved)
        self.assertIsNone(refusal)
        self.assertEqual(kwargs['hero_pools'], (50, 38))
        self.assertEqual(kwargs['hero_life'], 80)
        self.assertEqual(kwargs['pools'], {'ilon': [0, 40]})
        self.assertEqual(kwargs['weapon_cost'], {'ilon': 15})
        self.assertEqual(kwargs['turn_ap'], {'hero': 38, 'ilon': 40})

    def test_end_to_end_turn_two_executions_one_handover(self):
        # Same initialization and pass as the Viewer: saved state ->
        # skirmish_inputs -> new_skirmish -> skirmish_end_turn.
        from replay.combat_sim import skirmish_end_turn
        sk = self._skirmish()
        events = skirmish_end_turn(sk)
        actions = [e for e in events
                   if e.get('src') == 'ilon' and not e.get('refused')]
        # live-fields: two CALL_CALC in one turn; the third decision
        # hits the AP gate (10 < 15). The hero survives here (LIFE 80),
        # unlike the native turn where the second execution was lethal.
        self.assertEqual(len(actions), 2)
        self.assertEqual(sk['state']['pools']['ilon'][1], 0)
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk['current'], 'hero')
        self.assertEqual([e.get('refused') for e in events
                          if e.get('refused')], ['no-ap'])

    def test_other_save_identity_keeps_the_limited_model(self):
        # Same parsed save, other identity: no profile, no Ilon pool,
        # no turn AP - parameters never leak by actor name.
        from replay.combat_sim import ai_turn_profile
        from replay.input_play import skirmish_inputs
        saved = self._loaded()
        self.assertIsNone(ai_turn_profile('a' * 64))
        saved['saved_save_sha256'] = 'a' * 64
        kwargs, refusal = skirmish_inputs(saved)
        self.assertIsNone(refusal)
        self.assertNotIn('pools', kwargs)
        self.assertNotIn('weapon_cost', kwargs)
        self.assertNotIn('turn_ap', kwargs)

    def test_unwearable_save_refuses_before_the_turn(self):
        from replay.input_play import skirmish_inputs
        saved = self._loaded()
        saved['saved_worn'] = []
        kwargs, refusal = skirmish_inputs(saved)
        self.assertIsNone(kwargs)
        self.assertIn('no ranged weapon', refusal)

    def test_first_divergence_with_the_native_lethal_state(self):
        # Native turn: hero LIFE 1 at turn start, CALL1 [3,1,272,32,0]
        # a defense early-exit (no LIFE change), CALL2 [3,1,1281,19,0]
        # 19 -> dead: TWO executions. The port's mean strike has no
        # parry outcome, so at the same starting LIFE the first port
        # action is lethal: ONE execution. That is the first
        # divergence, and it is an RNG-outcome gap, not a turn gap.
        from replay.combat_sim import set_life, skirmish_end_turn
        sk = self._skirmish()
        set_life(sk['state'], 'hero', 1)
        events = skirmish_end_turn(sk)
        actions = [e for e in events
                   if e.get('src') == 'ilon' and not e.get('refused')]
        self.assertEqual(len(actions), 1)
        self.assertFalse(sk['state']['alive']['hero'])

    def test_battle_end_on_the_second_action(self):
        # Death on the SECOND action: the hero's LIFE is one point
        # above the port's measured first-hit damage, so the first
        # action is survivable and the second is lethal. The loop must
        # stop there (no third decision, no AP-gate event).
        from replay.combat_sim import set_life, skirmish_end_turn
        first = self._skirmish()
        set_life(first['state'], 'hero', 80)
        first_events = skirmish_end_turn(first)
        first_hit = [e for e in first_events
                     if e.get('src') == 'ilon' and not e.get('refused')][0]
        sk = self._skirmish()
        set_life(sk['state'], 'hero', first_hit['dmg'] + 1)
        events = skirmish_end_turn(sk)
        actions = [e for e in events
                   if e.get('src') == 'ilon' and not e.get('refused')]
        self.assertEqual(len(actions), 2)
        self.assertFalse(sk['state']['alive']['hero'])
        self.assertIsNone(next((e for e in events if e.get('refused')),
                               None))


if __name__ == '__main__':
    unittest.main()
