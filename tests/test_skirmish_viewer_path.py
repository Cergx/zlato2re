"""Viewer skirmish path: save load -> skirmish inputs -> AI turn.

The tests call the same module-level functions the Viewer callbacks
use (replay.input_play.read_save_state / skirmish_inputs) on real
save fixtures - no dict is injected after loading.
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

FIXTURES = HERE / 'fixtures' / 'skirmish'
# The slot1 save the live-fields Ilon turn was observed on.
VERIFIED_SAVE = FIXTURES / 'ilon-turn-slot1.sav'
VERIFIED_SHA = ('52ab4d398e9826a368e36b9e652d3e'
                '32429f55598ff2a4a31e0d6bdcd2f5ca6b')
# A different save state (L1_3, no ranged weapon worn).
OTHER_SAVE = FIXTURES / 'door-l1_3-slot.sav'


class SkirmishViewerPathTest(unittest.TestCase):
    def _saved(self, path=VERIFIED_SAVE):
        from replay.input_play import read_save_state
        return read_save_state(path)

    def test_verified_save_resolves_the_ilon_profile(self):
        from replay.combat_sim import ai_turn_profile
        from replay.input_play import skirmish_inputs
        saved = self._saved()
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

    def test_viewer_path_passes_no_resolver_map_inputs(self):
        # Boundary marker (update it when the Viewer gains these): the
        # Viewer path feeds pools/cost/priorities only. The resolver
        # approach integration lives in the skirmish API - route_world,
        # positions and weapon_range are explicit new_skirmish inputs.
        from replay.input_play import skirmish_inputs
        kwargs, refusal = skirmish_inputs(self._saved())
        self.assertIsNone(refusal)
        for name in ('positions', 'weapon_range', 'route_world',
                     'resolver_route_cost'):
            self.assertNotIn(name, kwargs)

    def test_viewer_turn_two_executions_one_handover(self):
        # Same initialization and pass as the Viewer: saved state ->
        # skirmish_inputs -> new_skirmish -> skirmish_end_turn.
        from replay.combat_sim import new_skirmish, skirmish_end_turn
        from replay.input_play import skirmish_inputs
        kwargs, refusal = skirmish_inputs(self._saved())
        self.assertIsNone(refusal)
        sk = new_skirmish(**kwargs)
        events = skirmish_end_turn(sk)
        actions = [e for e in events
                   if e.get('src') == 'ilon' and not e.get('refused')]
        # live-fields: two CALL_CALC in one turn with AP 40 and cost 15.
        # A double debit would leave 10 after one action and fail the
        # count; a lost second action fails it too.
        self.assertEqual(len(actions), 2)
        # the native COMMIT target was the hero in 10/10 commits
        # (target key 1, target_ptr = the hero row); the port's turn
        # keeps that target for every execution
        self.assertEqual({e['tgt'] for e in actions}, {'hero'})
        self.assertEqual(sk['state']['pools']['ilon'][1], 0)
        self.assertEqual((sk['round'], sk['current']), (2, 'hero'))
        # the third decision is the AP gate (10 < 15); in live-fields the
        # hero was already dead, so no third decision exists there
        self.assertEqual([e.get('refused') for e in events
                          if e.get('refused')], ['no-ap'])

    def test_computed_priorities_reproduce_the_native_queue(self):
        from replay.combat_sim import new_skirmish
        from replay.input_play import skirmish_inputs, skirmish_priorities
        saved = self._saved()
        # The live run39 queue was [(1, 63), (3, 28), (2, 23)] - these
        # values are computed from the save's own blocks, never
        # substituted from that observation.
        self.assertEqual(skirmish_priorities(saved),
                         {'hero': 63, 'ilon': 28, 'zem': 23})
        kwargs, refusal = skirmish_inputs(saved)
        self.assertIsNone(refusal)
        self.assertEqual(kwargs['turn_priority'],
                         {'hero': 63, 'ilon': 28, 'zem': 23})
        # the Viewer attaches to the hero's (resumed) turn ...
        self.assertEqual(kwargs['current'], 'hero')
        sk = new_skirmish(**kwargs)
        self.assertEqual((sk['turn_order'], sk['current']),
                         (('hero', 'ilon'), 'hero'))
        # ... while the computed order swaps the default zem/ilon order
        self.assertEqual(
            new_skirmish(**{**kwargs, 'include_zem': True})['turn_order'],
            ('hero', 'ilon', 'zem'))

    def test_npc_block_change_moves_the_computed_priority(self):
        # Discriminating control on changed inputs: Zemfira's STR
        # 13 -> 16 makes S 49 -> 52, the base term 12 -> 13 and the f32
        # 23.7000008 -> 24.7000008 (truncated 23 -> 24).
        from replay.input_play import skirmish_priorities
        saved = dict(self._saved())
        children = list(saved['saved_children'])
        index = [child.name_id for child in children].index(46)
        block = list(children[index].attrs)
        block[0] += 3
        children[index] = children[index]._replace(attrs=tuple(block))
        saved['saved_children'] = tuple(children)
        self.assertEqual(skirmish_priorities(self._saved())['zem'], 23)
        self.assertEqual(skirmish_priorities(saved)['zem'], 24)
        # the hero's inputs are untouched by the NPC edit
        self.assertEqual(skirmish_priorities(saved)['hero'], 63)

    def test_other_save_reload_keeps_the_limited_model(self):
        # Reload another state exactly as the load callback does: parse
        # it, assign the entries, drop the old skirmish.
        from replay.combat_sim import ai_turn_profile
        from replay.input_play import skirmish_inputs
        state = dict(self._saved())
        other = self._saved(OTHER_SAVE)
        self.assertNotEqual(other['saved_save_sha256'], VERIFIED_SHA)
        self.assertIsNone(ai_turn_profile(other['saved_save_sha256']))
        state.update(other)
        state['skirmish'] = None
        kwargs, refusal = skirmish_inputs(state)
        self.assertIsNone(kwargs)
        self.assertIn('no ranged weapon', refusal)

    def test_first_divergence_at_the_native_lethal_state(self):
        # Native turn: hero LIFE 1 at the start, CALL1 [3,1,272,32,0] a
        # defense early-exit (no LIFE change; CALL2 still reads life_pre
        # 1), CALL2 [3,1,1281,19,0] 19 -> dead: TWO executions. The
        # port's mean strike has no parry outcome, so from the same LIFE
        # the first port action is lethal: ONE execution. RNG-outcome
        # gap, not a turn gap.
        from replay.combat_sim import (new_skirmish, set_life,
                                       skirmish_end_turn)
        from replay.input_play import skirmish_inputs
        kwargs, _refusal = skirmish_inputs(self._saved())
        sk = new_skirmish(**kwargs)
        set_life(sk['state'], 'hero', 1)
        events = skirmish_end_turn(sk)
        actions = [e for e in events
                   if e.get('src') == 'ilon' and not e.get('refused')]
        self.assertEqual(len(actions), 1)
        self.assertFalse(sk['state']['alive']['hero'])

    # live-fields CALL_CALC records: (event code, value, life_pre).
    NATIVE_TURN_EVENTS = ((0x110, 32, 1), (0x501, 19, 1))

    def test_observed_native_sequence_ends_the_battle_on_the_second(self):
        # Verification level: OBSERVED outcomes (hits.jsonl) applied to
        # the port's state; the port RNG is not involved. 0x110 is the
        # defense early-exit (value preserved, no LIFE loss), 0x501 the
        # hit that deals its value.
        from replay.combat_sim import battle_over, new_skirmish, set_life
        from replay.input_play import skirmish_inputs
        kwargs, _refusal = skirmish_inputs(self._saved())
        st = new_skirmish(**kwargs)['state']
        set_life(st, 'hero', 1)
        for code, value, life_pre in self.NATIVE_TURN_EVENTS:
            self.assertEqual(st['life']['hero'], life_pre)
            if code == 0x110:
                continue  # defense early-exit keeps LIFE
            set_life(st, 'hero', st['life']['hero'] - value)
        self.assertTrue(battle_over(st))


if __name__ == '__main__':
    unittest.main()
