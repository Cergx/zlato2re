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
# The RL_5 viewer save (copy of runtime/disposable/base slot1): hero and
# both placed participants stand inside the captured RL_5 map.
RL5_SAVE = FIXTURES / 'rl5-viewer-slot1.sav'
RL5_SHA = 'a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c'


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

    def test_viewer_path_map_inputs_only_with_a_movement(self):
        # Boundary marker (updated when the Viewer gained the map
        # inputs): with no RL_5 movement loaded the path feeds
        # pools/cost/priorities only; with the movement on the save's
        # own map it adds the save's positions and the executor's route
        # world, while the resolver cost, range and approach walker stay
        # training-only inputs.
        from replay.input_play import skirmish_inputs
        kwargs, refusal = skirmish_inputs(self._saved())
        self.assertIsNone(refusal)
        for name in ('positions', 'weapon_range', 'route_world',
                     'resolver_route_cost', 'npc_approach'):
            self.assertNotIn(name, kwargs)
        movement = self._rl5_movement()
        kwargs, refusal = skirmish_inputs(self._saved(RL5_SAVE),
                                          movement=movement)
        self.assertIsNone(refusal)
        self.assertEqual(kwargs['positions'],
                         {'hero': (73, 81), 'zem': (70, 81),
                          'ilon': (73, 78)})
        self.assertIs(kwargs['route_world'], movement.route_world)
        for name in ('weapon_range', 'resolver_route_cost', 'npc_approach'):
            self.assertNotIn(name, kwargs)
        kwargs, refusal = skirmish_inputs(self._saved(RL5_SAVE),
                                          movement=movement, training=True)
        self.assertIsNone(refusal)
        for name in ('weapon_range', 'resolver_route_cost', 'npc_approach'):
            self.assertIn(name, kwargs)

    def _rl5_movement(self):
        from replay.ground_movement import GroundMovement
        return GroundMovement(use_native_occupancy=True)

    def test_saved_participant_cells_bind_the_technical_names(self):
        # The cells are SAVED fields: the root object's leading pair and
        # each placed child's position pair, joined to the actor by the
        # sdb dynamic lit-name label - never by the placement tech name
        # (L0.P357_Evil_Ghost is Илон, not an enemy named by its string).
        from replay.input_play import saved_participant_cells
        rl5 = self._saved(RL5_SAVE)
        self.assertEqual(rl5['saved_save_sha256'], RL5_SHA)
        self.assertEqual(saved_participant_cells(rl5),
                         {'hero': (73, 81), 'zem': (70, 81),
                          'ilon': (73, 78)})
        other = self._saved()
        self.assertEqual(saved_participant_cells(other),
                         {'hero': (56, 86), 'zem': (53, 97),
                          'ilon': (43, 88)})
        door = self._saved(OTHER_SAVE)
        self.assertEqual(saved_participant_cells(door), {'hero': (257, 113)})

    def test_rl5_scene_rebuilds_one_occupancy(self):
        # The default snapshot is a command-time frame (id2/id3 elsewhere);
        # at skirmish start the bound save cells replace exactly the
        # participant footprints, with no duplicate or stale cell.
        from replay.input_play import skirmish_inputs
        movement = self._rl5_movement()
        world = movement.route_world
        self.assertEqual(world.control_cell, (73, 81))
        old = {(x, y) for (x, y), occupant in world.occupancy.items()
               if occupant in (2, 3)}
        self.assertIn((76, 69), {(x, y) for (x, y), o in
                                world.occupancy.items() if o == 2})
        kwargs, refusal = skirmish_inputs(self._saved(RL5_SAVE),
                                          movement=movement)
        self.assertIsNone(refusal)
        self.assertEqual(world.control_cell, (73, 81))
        per_id = {}
        for cell, occupant in world.occupancy.items():
            per_id.setdefault(occupant, set()).add(cell)
        self.assertEqual(len(per_id[2]), 9)
        self.assertEqual(len(per_id[3]), 9)
        self.assertFalse(old & (per_id[2] | per_id[3]))
        self.assertEqual(per_id[2], {(70 + dx, 81 + dy)
                                     for dx in (-1, 0, 1)
                                     for dy in (-1, 0, 1)})
        self.assertEqual(per_id[3], {(73 + dx, 78 + dy)
                                     for dx in (-1, 0, 1)
                                     for dy in (-1, 0, 1)})

    def test_incompatible_map_keeps_the_limited_model(self):
        # 52ab's participants sit outside the captured RL_5 patch: the
        # ordinary path keeps its limited model (no positions), the
        # training scenario refuses with the reason, and the measured
        # Ilon-turn profile of THIS save state is still applied.
        from replay.input_play import skirmish_inputs
        movement = self._rl5_movement()
        saved = self._saved()
        kwargs, refusal = skirmish_inputs(saved, movement=movement)
        self.assertIsNone(refusal)
        self.assertNotIn('positions', kwargs)
        self.assertEqual(kwargs['pools'], {'ilon': [0, 40]})
        self.assertEqual(kwargs['weapon_cost'], {'ilon': 15})
        kwargs, refusal = skirmish_inputs(saved, movement=movement,
                                          training=True)
        self.assertIsNone(kwargs)
        self.assertIn('outside the captured occupancy patch', refusal)

    def test_training_inputs_are_declared_not_transplanted(self):
        # a52e has no measured profile: the training parameters apply and
        # the 52ab measurement (AP 40, cost 15) is nowhere in them.
        from replay.combat_sim import ai_turn_profile
        from replay.input_play import SKIRMISH_TRAINING, skirmish_inputs
        saved = self._saved(RL5_SAVE)
        self.assertIsNone(ai_turn_profile(saved['saved_save_sha256']))
        kwargs, refusal = skirmish_inputs(saved, movement=self._rl5_movement(),
                                          training=True)
        self.assertIsNone(refusal)
        declared = SKIRMISH_TRAINING['actors']['ilon']
        self.assertEqual(kwargs['pools']['ilon'], [0, declared['turn_ap']])
        self.assertEqual(kwargs['weapon_cost']['ilon'],
                         declared['weapon_cost'])
        self.assertEqual(kwargs['weapon_range']['ilon'],
                         declared['weapon_range'])
        self.assertNotEqual((declared['turn_ap'], declared['weapon_cost']),
                            (40, 15))

    def test_end_turn_approaches_after_the_hero_retreats(self):
        # The viewer's handler sequence: start skirmish, hero ground move,
        # occupancy sync, End turn. The NPC closes the distance through its
        # walker and its AP is debited once per executed step charge.
        from replay.combat_sim import (new_skirmish, skirmish_end_turn,
                                       skirmish_move)
        from replay.input_play import SKIRMISH_TRAINING, skirmish_inputs
        movement = self._rl5_movement()
        kwargs, refusal = skirmish_inputs(self._saved(RL5_SAVE),
                                          movement=movement, training=True)
        self.assertIsNone(refusal)
        sk = new_skirmish(**kwargs)
        moved = skirmish_move(sk, (69, 86), 0, movement=movement)
        self.assertEqual(moved[0]['cell'], (69, 86))
        movement.sync_participants(sk['state']['positions'])
        events = skirmish_end_turn(sk)
        approaches = [e for e in events if e.get('via') == 'approach']
        self.assertEqual(len(approaches), 1)
        approach = approaches[0]
        self.assertEqual((approach['src'], approach['tgt']), ('ilon', 'hero'))
        self.assertEqual(approach['from'], (73, 78))
        self.assertNotEqual(approach['to'], approach['from'])
        self.assertEqual(approach['stopped'], 'in-range')
        self.assertGreater(approach['ticks'], 0)
        self.assertEqual(approach['ap_before'], 20)
        self.assertLess(approach['ap_after'], approach['ap_before'])
        self.assertEqual(sk['state']['positions']['ilon'], approach['to'])
        # the attacks after the approach debit exactly the declared cost
        executions = [e for e in events
                      if e.get('via') in ('mean', 'chain')]
        cost = SKIRMISH_TRAINING['actors']['ilon']['weapon_cost']
        self.assertEqual([e['ap_after'] for e in executions],
                         [approach['ap_after'] - cost,
                          approach['ap_after'] - 2 * cost])
        # the shared executor's occupancy is the same arrangement
        movement.sync_participants(sk['state']['positions'])
        self.assertEqual(movement.route_world.control_cell, (69, 86))

    def test_second_turn_restores_ap_without_repeat_approach(self):
        # In range after the first approach: the next turn restores the
        # declared AP once (begin_turn) and never walks again.
        from replay.combat_sim import (new_skirmish, skirmish_end_turn,
                                       skirmish_move)
        from replay.input_play import skirmish_inputs
        movement = self._rl5_movement()
        kwargs, _refusal = skirmish_inputs(self._saved(RL5_SAVE),
                                           movement=movement, training=True)
        sk = new_skirmish(**kwargs)
        skirmish_move(sk, (69, 86), 0, movement=movement)
        movement.sync_participants(sk['state']['positions'])
        skirmish_end_turn(sk)
        events = skirmish_end_turn(sk)
        resolvers = [e for e in events if e.get('via') == 'resolver']
        self.assertEqual(resolvers[0]['ap'], 20)  # restored at turn start
        self.assertFalse([e for e in events if e.get('via') == 'approach'])
        self.assertEqual(sk['state']['pools']['ilon'][1], 0)  # AP gate

    def test_undecided_without_ap_cost_never_approaches(self):
        # Ordinary saved inputs: positions and map, but no AP/cost source
        # for Ilon - the connected resolver is undecided and the turn
        # stops at the decision: no walker, no AP write.
        from replay.combat_sim import (new_skirmish, skirmish_end_turn,
                                       skirmish_move)
        from replay.input_play import skirmish_inputs
        movement = self._rl5_movement()
        kwargs, _refusal = skirmish_inputs(self._saved(RL5_SAVE),
                                           movement=movement)
        sk = new_skirmish(**kwargs)
        skirmish_move(sk, (69, 86), 0, movement=movement)
        movement.sync_participants(sk['state']['positions'])
        before = sk['state']['positions']['ilon']
        events = skirmish_end_turn(sk)
        outcomes = [e['outcome'] for e in events
                    if e.get('via') == 'resolver']
        self.assertEqual(outcomes, ['undecided'])
        self.assertFalse([e for e in events if e.get('via') == 'approach'])
        self.assertNotIn('npc_movement', sk)
        self.assertEqual(sk['state']['positions']['ilon'], before)

    def test_reload_starts_a_fresh_skirmish(self):
        # Repeated load: a new skirmish gets the initial state, no carried
        # walker, AP or position from the finished one.
        from replay.combat_sim import (new_skirmish, skirmish_end_turn,
                                       skirmish_move)
        from replay.input_play import skirmish_inputs
        movement = self._rl5_movement()
        kwargs, _refusal = skirmish_inputs(self._saved(RL5_SAVE),
                                           movement=movement, training=True)
        first = new_skirmish(**kwargs)
        skirmish_move(first, (69, 86), 0, movement=movement)
        skirmish_end_turn(first)
        self.assertIn('npc_movement', first)
        second = new_skirmish(**kwargs)
        self.assertNotIn('npc_movement', second)
        self.assertEqual(second['state']['positions']['ilon'], (73, 78))
        self.assertEqual(second['state']['pools']['ilon'], [0, 20])
        self.assertEqual(first['state']['positions']['ilon'], (73, 81))

    def test_marker_drawing_places_the_crosshair_and_label(self):
        # The PORT_ONLY marker is drawn at the world position (camera space
        # already applied) with its label beside it - never a sprite.
        from PIL import Image, ImageDraw
        from replay.input_play import MARKER_COLOR, draw_target_markers
        img = Image.new('RGB', (48, 24))
        draw_target_markers(ImageDraw.Draw(img),
                            [{'world_position': (10, 10),
                              'hit_radius': 4, 'label': 'Z'}])
        self.assertEqual(img.getpixel((10 - 4, 10)), MARKER_COLOR)
        self.assertEqual(img.getpixel((10, 10 - 4)), MARKER_COLOR)
        # the label sits centred ABOVE the crosshair (never over a
        # neighbouring participant); the default font is antialiased, so
        # any inked pixel above the crosshair proves it
        label_box = img.crop((0, 0, 47, 10 - 4))
        self.assertTrue(any(pixel != (0, 0, 0)
                            for pixel in label_box.getdata()))

    def test_explicit_save_file_entries(self):
        # The --save-file load parses the chosen copy itself (read-only,
        # no slot browsing or overwrite) and keeps its file name.
        from replay.input_play import explicit_save_entries
        entries, name = explicit_save_entries(RL5_SAVE)
        self.assertEqual(name, 'rl5-viewer-slot1.sav')
        self.assertEqual(entries['saved_save_sha256'], RL5_SHA)
        self.assertEqual(entries['saved_hero_position'], (73, 81))

    def test_play_has_no_unbound_explicit_save(self):
        # The viewer's play() must take the save as an explicit argument:
        # a name it reads from nowhere is a NameError even without the flag.
        import inspect
        import replay.input_play as ip
        self.assertNotIn('explicit_save',
                         inspect.getclosurevars(ip.play).unbound)

    def test_main_forwards_the_explicit_save_to_play(self):
        # Both viewer calls pass exactly what --save-file parsed (or None):
        # no global name and no state leak between invocations.
        from unittest import mock
        import replay.input_play as ip
        for argv, expected in (
                (['--play', 'rl_5'], None),
                (['--play', 'rl_5', '--save-file', str(RL5_SAVE)],
                 ip.explicit_save_entries(RL5_SAVE))):
            calls = []
            with mock.patch.object(ip, 'play',
                                   lambda *a, **k: calls.append(k)):
                ip.main(argv)
            self.assertEqual(len(calls), 1)
            self.assertIn('explicit_save', calls[0])
            got = calls[0]['explicit_save']
            if expected is None:
                self.assertIsNone(got)
            else:
                self.assertEqual(got[1], expected[1])
                self.assertEqual(got[0]['saved_save_sha256'], RL5_SHA)

    def test_save_file_cli_conflicts_refuse_before_the_window(self):
        from replay.input_play import main
        for argv in (
                ['--slice', '--save-file', str(RL5_SAVE)],
                ['--play', 'rl_5', '--save-file', str(RL5_SAVE),
                 '--resume-checkpoint', 'session.json'],
                ['--play', 'rl_5', '--save-file', str(RL5_SAVE),
                 '--checkpoint-path', 'session.json']):
            with self.assertRaises(SystemExit) as caught:
                main(argv)
            self.assertEqual(caught.exception.code, 2)

    def test_explicit_save_file_cli_refuses_unreadable_input_before_tk(self):
        from replay.input_play import main
        with self.assertRaises(SystemExit) as caught:
            main(['--play', 'rl_5', '--save-file',
                  str(FIXTURES / 'missing.sav')])
        self.assertEqual(caught.exception.code, 2)

    def test_markers_are_labelled_cell_centres_without_the_hero(self):
        from replay.input_play import skirmish_markers
        sk = {'state': {'positions': {'hero': (69, 86), 'ilon': (73, 81),
                                      'zem': (70, 81)}}}
        markers = skirmish_markers(sk)
        self.assertEqual([m['label'] for m in markers],
                         ['ilon marker (PORT_ONLY)', 'zem marker (PORT_ONLY)'])
        self.assertEqual({m['world_position'] for m in markers},
                         {(73 * 12 + 6, 81 * 9 + 4), (70 * 12 + 6, 81 * 9 + 4)})
        self.assertEqual(skirmish_markers(None), ())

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

class SkirmishHiddenWindowTest(unittest.TestCase):
    """The real Viewer through main -> play -> registered widgets.

    The Tk root is a test subclass that withdraws itself before the first
    update, suppresses zoomed/focus and runs a bounded driver instead of
    mainloop, destroying its own window in finally. Nothing touches the
    desktop: no window is shown, no focus is taken, no physical click is
    sent. Only hidden-window state and the drawn image are checked - never
    visible layout.
    """

    def test_training_sequence_in_a_hidden_window(self):
        self._run()

    def _run(self):
        import re
        import tempfile
        import tkinter
        from unittest import mock
        import skirmish_ui
        from replay.input_play import main

        captured, errors, steps = [], [], []

        class HiddenTk(tkinter.Tk):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                self.withdraw()  # hidden before the first update

            def state(self, *a, **k):
                if a and a[0] == 'zoomed':
                    return None  # suppressed: never maximize
                return super().state(*a, **k)

            def focus_force(self, *a, **k):
                return None

            def focus_set(self, *a, **k):
                return None

            def mainloop(self, *a, **k):
                try:
                    self.report_callback_exception = (
                        lambda *exc: errors.append(exc))
                    driver(self)
                finally:
                    self.destroy()

        real_cls = skirmish_ui.SkirmishUI
        baseline = {}

        class Capture(real_cls):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                if not captured:
                    # first callback: nothing has run yet, so this is the
                    # coherent pre-training state the load left behind
                    combat = self.movement.combat
                    baseline.update({
                        'saved_cast': self.state.get('saved_cast'),
                        'hero_cell': tuple(self.movement.current_cell),
                        'hero_world': self.movement.controlled.world_position,
                        'hero_float': self.movement.controlled.float_world,
                        'executor_ap': combat.ap if combat else None,
                        'executor': combat,
                    })
                captured.append(self)

        def widgets(root):
            stack = [root]
            while stack:
                widget = stack.pop()
                yield widget
                stack.extend(widget.winfo_children())

        def find(root):
            training = end = attack = ground = None
            grounds = 0
            for widget in widgets(root):
                if isinstance(widget, tkinter.Button):
                    text = str(widget.cget('text'))
                    if text.startswith('Training skirmish'):
                        training = widget
                    elif text.startswith('Skirmish end turn'):
                        end = widget
                    elif text.startswith('Skirmish attack'):
                        attack = widget
                elif (isinstance(widget, tkinter.Label)
                      and 'on_image_click' in str(widget.bind('<Button-1>'))):
                    ground = widget
                    grounds += 1
            self.assertEqual(grounds, 1, 'one bound ground image label')
            return training, end, attack, ground

        def click(widget, x, y):
            # The registered <Button-1> Tcl command with the event fields
            # substituted exactly as Tk would: a synthetic pointer event
            # is dropped on an unmapped widget, the binding command is not.
            script = str(widget.bind('<Button-1>'))
            found = re.search(r'\[(\d+\S+)', script)
            self.assertIsNotNone(found, script)
            widget.tk.call(found.group(1), '0', '1', '0', '0', '??', '0',
                           '0', '0', str(x), str(y), '??', '0', '??', '??',
                           str(widget), '4', '0', '0', '??')

        def label_ap(text):
            found = re.search(r'AP (-?\d+)', text)
            return int(found.group(1)) if found else None

        def record(name, root, ground):
            root.update()
            ui = captured[-1]
            sk = ui.state.get('skirmish')
            cast = ui.state.get('saved_cast')
            combat = ui.movement.combat
            step = {
                'name': name,
                'training': bool(ui.state.get('skirmish_training')),
                'button': str(ui.training_button.cget('text')),
                'round': sk['round'] if sk else None,
                'label': str(ui.label.cget('text')),
                'label_ap': label_ap(str(ui.label.cget('text'))),
                'life': sk['state']['life']['hero'] if sk else None,
                'pools': list(sk['state']['pools']['hero']) if sk else None,
                'turn_ap': dict(sk['state']['turn_ap']) if sk else None,
                'executor_ap': combat.ap if combat else None,
                'executor_max': combat.max_ap if combat else None,
                'executor_obj': combat,
                'saved_cast': cast[0] if cast else None,
                'hero_cell': tuple(ui.movement.current_cell),
                'hero_world': ui.movement.controlled.world_position,
                'hero_float': ui.movement.controlled.float_world,
                'ilon': (sk['state']['positions'].get('ilon')
                         if sk else None),
                'markers': len(ui.markers()),
                'snapshot': ui.state.get(
                    'skirmish_training_snapshot') is not None,
                'image': bool(ground.cget('image')),
            }
            steps.append(step)
            return step

        def driver(root):
            training, end, attack, ground = find(root)
            self.assertIsNotNone(training)
            self.assertIsNotNone(end)
            self.assertIsNotNone(attack)
            self.assertIsNotNone(ground)
            training.invoke()
            on = record('training on', root, ground)
            self.assertTrue(on['training'])
            camera = captured[-1].movement.camera
            # cell (69,86) -> world (834,778) -> image point (world - camera)
            click(ground, 834 - camera[0], 778 - camera[1])
            record('first click (69,86)', root, ground)
            end.invoke()
            record('end turn 1', root, ground)
            training.invoke()
            record('training off', root, ground)
            training.invoke()
            record('training on again', root, ground)
            end.invoke()
            record('re-on end turn', root, ground)
            attack.invoke()
            record('re-on second turn attack', root, ground)
            # a different save arrives through the real browser callback
            browse = next(
                w for w in widgets(root) if isinstance(w, tkinter.Button)
                and str(w.cget('text')).startswith('Browse save slots'))
            browse.invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if isinstance(w, tkinter.Toplevel)]
            self.assertEqual(len(tops), 1)
            table = next(w for w in widgets(tops[0])
                         if w.winfo_class() == 'Treeview')
            if not table.get_children():
                self.skipTest('no configured save slots to reload')
            wallet = next(
                w for w in widgets(tops[0]) if isinstance(w, tkinter.Button)
                and str(w.cget('text')).startswith('Preview wallet'))
            wallet.invoke()
            reloaded = record('save reloaded', root, ground)
            from replay.input_play import read_save_state
            from automation.host_paths import resolve_host_path
            path = (resolve_host_path('authoritative_zlato2', must_exist=True)
                    / 'Saves' / captured[-1].state['saved_wallet_slot'])
            parsed = read_save_state(path)
            self.assertEqual(reloaded['saved_cast'], parsed['saved_cast'][0])

        with mock.patch.object(tkinter, 'Tk', HiddenTk), \
                mock.patch.object(skirmish_ui, 'SkirmishUI', Capture):
            with tempfile.TemporaryDirectory(dir=str(ROOT / 'runs'), prefix='hidden-window-') as out:
                main(['--play', 'rl_5', '--save-file', str(RL5_SAVE),
                      '--output', out])
        self.assertEqual(errors, [])
        self.steps = steps
        by_name = {step['name']: step for step in steps}
        load = baseline
        on = by_name['training on']
        click = by_name['first click (69,86)']
        turn = by_name['end turn 1']
        off = by_name['training off']
        again = by_name['training on again']
        second_turn = by_name['re-on end turn']
        second_attack = by_name['re-on second turn attack']
        reloaded = by_name['save reloaded']
        # the training starts from the save's own reserve, never a global max
        self.assertEqual(on['turn_ap'],
                         {'hero': load['saved_cast'][0][2], 'ilon': 20})
        self.assertEqual(on['button'], 'Training skirmish: ON (PORT_ONLY)')
        # one reserve in model, executor, saved_cast and the UI
        for step in (click, turn):
            sources = {step['pools'][1], step['executor_ap'],
                       step['saved_cast'][2], step['label_ap']}
            self.assertEqual(len(sources), 1, step)
            self.assertEqual(step['saved_cast'][0], step['life'])
            self.assertEqual(step['executor_max'], step['turn_ap']['hero'])
        self.assertEqual(click['hero_cell'], (69, 86))
        self.assertTrue(click['image'])
        self.assertEqual(turn['round'], 2)
        self.assertEqual(turn['ilon'], (73, 81))
        self.assertEqual(turn['hero_cell'], (69, 86))
        self.assertIn('Skirmish r2 turn=hero', turn['label'])
        self.assertEqual(turn['markers'], 2)
        # OFF restores the pre-training state whole
        self.assertFalse(off['training'])
        self.assertEqual(off['button'], 'Training skirmish: off')
        self.assertIsNone(off['saved_cast'] and None)
        self.assertEqual(off['saved_cast'], load['saved_cast'][0])
        self.assertEqual(off['hero_cell'], load['hero_cell'])
        self.assertEqual(off['hero_world'], load['hero_world'])
        self.assertEqual(off['hero_float'], load['hero_float'])
        self.assertEqual(off['executor_ap'], load['executor_ap'])
        self.assertIs(off['executor_obj'], load['executor'])
        self.assertEqual(off['markers'], 0)
        # ON again builds from the restored save: round 1, Ilon at her start
        self.assertEqual(again['round'], 1)
        self.assertEqual(again['ilon'], (73, 78))
        self.assertEqual(again['life'], again['saved_cast'][0])
        # a second turn that spends AP: still one reserve everywhere and
        # the restore at OFF never double-restores inside the turn
        self.assertEqual(second_turn['round'], 2)
        for step in (second_turn, second_attack):
            # the executor is unbound until a movement command exists
            sources = {value for value in
                       (step['pools'][1], step['executor_ap'],
                        step['saved_cast'][2], step['label_ap'])
                       if value is not None}
            self.assertGreaterEqual(len(sources), 1, step)
            self.assertEqual(len(sources), 1, step)
        self.assertLess(second_attack['pools'][1], second_turn['pools'][1])
        # the new save is never overwritten by the old snapshot
        self.assertFalse(reloaded['training'])
        self.assertFalse(reloaded['snapshot'])
        self.assertIsNone(reloaded['round'])
        self.assertEqual(reloaded['markers'], 0)
        self.assertEqual(reloaded['button'], 'Training skirmish: off')
        self.assertNotEqual(reloaded['saved_cast'], load['saved_cast'][0])



if __name__ == '__main__':
    unittest.main()
