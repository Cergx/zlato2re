"""Viewer skirmish path: save load -> skirmish inputs -> AI turn.

The tests call the same module-level functions the Viewer callbacks
use (replay.input_play.read_save_state / skirmish_inputs) on real
save fixtures - no dict is injected after loading.
"""
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

FIXTURES = HERE / 'fixtures' / 'skirmish'


def widget_map_view(root, ui, ground, source_size=(1024, 768)):
    """MapView derived from what the widgets show, not from internals.

    The displayed image size and the label's own size give the image
    rectangle; the fit factor is the displayed size over the rendered
    source frame. This is exactly what a user's click goes through.
    """
    from viewer_layout import MapView, displayed_image_rect
    image = str(ground.cget('image'))
    image_size = (int(root.tk.call('image', 'width', image)),
                  int(root.tk.call('image', 'height', image)))
    rect = displayed_image_rect(
        (ground.winfo_width(), ground.winfo_height()), image_size,
        anchor=ground.cget('anchor'))
    fit = (image_size[0] / source_size[0], image_size[1] / source_size[1])
    return MapView(ui.movement.camera, 1, rect, fit)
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

    def test_ground_geometry_is_one_rule_for_hover_and_click(self):
        # The pure rule both the click and the hover preview use: MapView
        # source of the installed image and camera, integer truncation,
        # the 630 movement boundary, surface priority and Zemfira's
        # dialogue target. The hero has no special rule here: its own
        # cell is an ordinary command the executor answers as current.
        from unittest import mock
        from replay.input_play import ground_command_point
        camera = (176, 294)
        rect = (10, 20, 1024, 768)
        fit = (1.0, 1.0)
        self.assertEqual(
            ground_command_point(110, 320, camera, 1, rect, fit),
            (100, 300, False))
        # a fractional source still truncates to the native integer pixel
        self.assertEqual(
            ground_command_point(110, 320, camera, 1, rect, (1.5, 1.5)),
            (int(100 / 1.5), int(300 / 1.5), False))
        # padding around the image is never a movement command
        self.assertIsNone(ground_command_point(5, 320, camera, 1, rect, fit))
        self.assertIsNone(ground_command_point(110, 5, camera, 1, rect, fit))
        # the 630 movement boundary
        self.assertIsNone(ground_command_point(110, 650, camera, 1, rect, fit))
        self.assertEqual(
            ground_command_point(110, 649, camera, 1, rect, fit),
            (100, 629, False))
        # an inventory, a window or an open display owns the pointer
        self.assertIsNone(ground_command_point(
            110, 320, camera, 1, rect, fit, inventory_visible=True))
        self.assertIsNone(ground_command_point(
            110, 320, camera, 1, rect, fit, windows=[None, object()]))
        self.assertIsNone(ground_command_point(
            110, 320, camera, 1, rect, fit, display_closed=False))
        # Zemfira's dialogue target wins over a movement command
        marker = {'screen_point': (100, 300)}
        with mock.patch('dialogue_entry.zemfira_target_hit',
                        lambda sx, sy, cam: (sx, sy) == (100, 300)):
            self.assertEqual(
                ground_command_point(110, 320, camera, 1, rect, fit,
                                     zemfira_target=marker),
                (100, 300, True))
            self.assertEqual(
                ground_command_point(111, 320, camera, 1, rect, fit,
                                     zemfira_target=marker),
                (101, 300, False))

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

    The Tk root is a test subclass created at one client size, withdrawn
    before the first update, with zoomed and focus suppressed and a
    bounded driver instead of mainloop, destroying its own window in
    finally. Nothing touches the desktop: no window is shown, no focus is
    taken, no physical click is sent. Only hidden-window state and the
    drawn image are checked - never visible layout.
    """

    def _hidden_run(self, width, height, driver, launch=(), save=None):
        import hashlib
        """Run main/play in one hidden window of this client size.

        An unmapped toplevel receives no Configure from the window
        system, so one is generated with the real size and each slave's
        pack options are re-applied to lay the tree out down to nested
        masters. `launch` appends optional command-line arguments to the
        default RL_5 invocation. Returns the recorded steps and the
        pre-training baseline.
        """
        import re
        import tempfile
        import tkinter
        from unittest import mock
        import skirmish_ui
        from replay.input_play import main

        captured, errors, steps = [], [], []
        baseline = {}
        images = []
        photos = []

        class HiddenTk(tkinter.Tk):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                self.withdraw()  # hidden before the first update
                self.geometry('%dx%d' % (width, height))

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
                    def report(*exc):
                        # Record AND print immediately: a silent pending
                        # error used to leave a spinning wait behind.
                        import traceback
                        errors.append(exc)
                        traceback.print_exception(*exc)
                    self.report_callback_exception = report
                    bound_driver(self)
                finally:
                    self.destroy()

        real_cls = skirmish_ui.SkirmishUI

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

        def arrange(master):
            # Re-applying each slave's OWN pack options forces the packer to
            # lay an unmapped window out (a withdrawn toplevel receives no
            # window-system Configure, and pack defers arrangement until
            # then). Re-packing every slave IN ORDER keeps the packing order:
            # pack moves a slave to the end, so the full round trip over the
            # list restores it. Re-packing in arbitrary order does NOT - it
            # reverses the order and hands the expanded status the width
            # before the buttons, which is the distortion this replaces.
            for slave in list(master.pack_slaves()):
                slave.pack_configure(**slave.pack_info())
            for slave in list(master.pack_slaves()):
                arrange(slave)

        def force_layout(root, size=None, named=()):
            if size is not None:
                # A withdrawn toplevel cannot change its real size after the
                # first update (geometry is ignored), so a size other than
                # the created one is a SIMULATED client width: it exercises
                # the product's Configure handler, and widget geometry is
                # checked against the real container, never the simulated one.
                root.event_generate('<Configure>', width=size[0],
                                    height=size[1])
            root.update_idletasks()
            arrange(root)
            root.update_idletasks()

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

        def send(widget, sequence, x=0, y=0):
            # The registered Tcl binding with the event fields substituted
            # exactly as Tk would: a synthetic pointer event is dropped on
            # an unmapped widget, the binding command is not.
            script = str(widget.bind(sequence))
            self.assertTrue(script, sequence)
            found = re.search(r'\[(\d+\S+)', script)
            self.assertIsNotNone(found, script)
            values = {'%#': '0', '%b': '0', '%f': '0', '%h': '1',
                      '%k': '0', '%s': '0', '%t': '0', '%w': '1',
                      '%x': str(x), '%y': str(y), '%A': '??', '%E': '0',
                      '%K': '??', '%N': '0', '%W': str(widget),
                      '%T': '0', '%X': '0', '%Y': '0', '%D': '0'}
            # the wrapper expects the FULL substitution tuple, in order
            widget.tk.call(found.group(1), *[values.get(field, '??')
                                             for field in
                                             widget._subst_format])

        def label_ap(text):
            found = re.search(r'AP (-?\d+)', text)
            return int(found.group(1)) if found else None

        def last_image():
            # The image INSTALLED on the ground label - not merely the last
            # masterless PhotoImage created (other widgets make those too).
            ground = ctx.get('ground')
            if ground is not None and photos:
                current = str(ground.cget('image'))
                for photo, image in zip(reversed(photos), reversed(images)):
                    if str(photo) == current:
                        return image
            return images[-1] if images else None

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
                'photo': str(ground.cget('image')),
                'last_photo': str(photos[-1]) if photos else None,
                'route': tuple(ui.movement.route),
                'camera': tuple(ui.movement.camera),
                'current': sk['current'] if sk else None,
                'ammo': (dict(sk['state']['ammo'])
                         if sk and sk['state'].get('ammo') else None),
                'rng': sk['rng'].getstate() if sk else None,
                'arm_rng': sk['arm_rng'].getstate() if sk else None,
                'report': str(ui.state['skirmish_report_label'].cget('text'))
                if ui.state.get('skirmish_report_label') is not None
                else None,
            }
            steps.append(step)
            return step

        ctx = {'root': None, 'captured': captured, 'steps': steps,
               'errors': errors,
               'find': find, 'click': click, 'send': send,
               'record': record,
               'force_layout': force_layout, 'last_image': last_image,
               'widgets': widgets}

        def bound_driver(root):
            ctx['root'] = root
            training, end, attack, ground = find(root)
            ctx['ground'] = ground
            force_layout(root, (width, height), (training, end, attack))
            driver(ctx)

        from PIL import ImageTk
        real_photo = ImageTk.PhotoImage

        pixels = ctx['pixels'] = {}
        ctx['photo_by_name'] = {}

        def capturing_photo(*a, **k):
            # Only the masterless ground-image creations are recorded.
            photo = real_photo(*a, **k)
            if not k and len(a) == 1 and hasattr(a[0], 'getpixel'):
                images.append(a[0])
                photos.append(photo)
                pixels[str(photo)] = hashlib.sha1(
                    a[0].tobytes()).hexdigest()
                ctx['latest'] = a[0]
                ctx['photo_by_name'][str(photo)] = photo
                # the compose snapshot that produced THIS image, bound to
                # the strict PhotoImage name: a later sample reads the
                # scene of the shown frame, never of a newer one
                ctx.setdefault('snap_by_name', {})[str(photo)] = \
                    ctx['compose_snap']
            return photo

        import replay.input_play as _input_play
        real_compose = _input_play.compose
        ctx['compose_snap'] = None

        def spy_compose(scene, player, sprite, scale=1, debug=False,
                        viewport_offset=None, extra_persons=(),
                        player_anchor=None):
            ctx['compose_snap'] = {
                'scene': scene, 'scale': scale,
                'camera': (tuple(ctx['movement'].camera)
                           if ctx.get('movement') is not None else None),
                'player_xy': (None if player is None
                              else (player.x, player.y)),
                'sprite': None if sprite is None else sprite.copy(),
                'player_anchor': (None if player_anchor is None
                                  else tuple(player_anchor)),
                'viewport': None if viewport_offset is None
                else tuple(viewport_offset),
                'bodies': [{'action': b.get('action'),
                            'actor': b.get('actor'),
                            'world_position': (b['x'], b['y']),
                            'anchor': tuple(b['_anchor']),
                            'frame': b['_sprite'].copy()}
                           for b in extra_persons],
            }
            return real_compose(
                scene, player, sprite, scale=scale, debug=debug,
                viewport_offset=viewport_offset,
                extra_persons=extra_persons, player_anchor=player_anchor)

        with mock.patch.object(tkinter, 'Tk', HiddenTk), \
                mock.patch.object(skirmish_ui, 'SkirmishUI', Capture), \
                mock.patch.object(_input_play, 'compose',
                                  spy_compose), \
                mock.patch.object(ImageTk, 'PhotoImage', capturing_photo):
            with tempfile.TemporaryDirectory(
                    dir=str(ROOT / 'runs'),
                    prefix='hidden-window-') as out:
                main(['--play', 'rl_5', '--save-file',
                      str(RL5_SAVE if save is None else save),
                      '--output', out] + list(launch))
        self.assertEqual(errors, [])
        return steps, baseline

    def test_training_sequence_in_a_hidden_window(self):
        def driver(ctx):
            import tkinter
            root, click, record = ctx['root'], ctx['click'], ctx['record']
            training, end, attack, ground = ctx['find'](root)
            self.assertIsNotNone(training)
            self.assertIsNotNone(end)
            self.assertIsNotNone(attack)
            self.assertIsNotNone(ground)
            training.invoke()
            on = record('training on', root, ground)
            self.assertTrue(on['training'])
            # cell (69,86) -> world (834,778) -> the widget point through
            # the same map transformation the product uses
            view = widget_map_view(root, ctx['captured'][-1], ground)
            point = view.world_to_widget((834, 778))
            click(ground, int(round(point[0])), int(round(point[1])))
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
                w for w in ctx['widgets'](root) if isinstance(w, tkinter.Button)
                and str(w.cget('text')).startswith('Browse save slots'))
            browse.invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if isinstance(w, tkinter.Toplevel)]
            self.assertEqual(len(tops), 1)
            table = next(w for w in ctx['widgets'](tops[0])
                         if w.winfo_class() == 'Treeview')
            if not table.get_children():
                self.skipTest('no configured save slots to reload')
            wallet = next(
                w for w in ctx['widgets'](tops[0])
                if isinstance(w, tkinter.Button)
                and str(w.cget('text')).startswith('Preview wallet'))
            wallet.invoke()
            reloaded = record('save reloaded', root, ground)
            from replay.input_play import read_save_state
            from automation.host_paths import resolve_host_path
            path = (resolve_host_path('authoritative_zlato2', must_exist=True)
                    / 'Saves' / ctx['captured'][-1].state['saved_wallet_slot'])
            parsed = read_save_state(path)
            self.assertEqual(reloaded['saved_cast'], parsed['saved_cast'][0])

        steps, baseline = self._hidden_run(1366, 700, driver)
        self.steps = steps
        by_name = {step['name']: step for step in steps}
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
                         {'hero': baseline['saved_cast'][0][2], 'ilon': 20})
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
        self.assertEqual(off['saved_cast'], baseline['saved_cast'][0])
        self.assertEqual(off['hero_cell'], baseline['hero_cell'])
        self.assertEqual(off['hero_world'], baseline['hero_world'])
        self.assertEqual(off['hero_float'], baseline['hero_float'])
        self.assertEqual(off['executor_ap'], baseline['executor_ap'])
        self.assertIs(off['executor_obj'], baseline['executor'])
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
        self.assertNotEqual(reloaded['saved_cast'], baseline['saved_cast'][0])

    def test_participant_bodies_in_the_composed_frame(self):
        """Both participants are drawn as packaged standing frames.
    
        The join is the save's own dynamic lit-name id, so each actor keeps
        its own record, cell and frame even though Ilon's family (M14) is
        declared by three person scripts - the reverse count is a diagnostic
        field, not a refusal. With the debug layer off (the training default)
        the composed image contains ONLY the persons: the expected colour of
        every body pixel is computed from the port's feet-Y painter order
        (hero + bodies), so a body that were not drawn, or drawn in another
        order, fails. The toggle is proved round-trip: ON differs from OFF
        exactly on the grid colour, OFF again is pixel-identical, and camera,
        hero cell and AP are unchanged. The incompatible save keeps one
        labelled marker per participant. The window is 1440x1040 so the
        fitted image is exactly the 1024x768 source frame. The draw order
        between persons is PORT_ONLY (feet-Y convention, not native order).
        """
        saved_frames = {}
    
        def driver(ctx):
            import tkinter
            from PIL import Image, ImageChops
            import replay.input_play as input_play
            from scene_render import _appearance_paks
            root, record = ctx['root'], ctx['record']
            training, end, attack, ground = ctx['find'](root)
    
            def ui():
                return ctx['captured'][-1]
    
            model_by_frame = {}

            def capture(name, keep=True):
                # The product's own refresh callback: the composed image is
                # read synchronously WITH the immutable snapshot bound to
                # the installed PhotoImage - one state, one model, no live
                # re-read afterwards.
                ctx['movement'] = ui().movement
                ui().refresh()
                root.update_idletasks()
                image = ctx['last_image']()
                shown = str(ground.cget('image'))
                snapshot = ctx['snap_by_name'].get(shown)
                self.assertIsNotNone(snapshot, (name, shown))
                model_by_frame[name] = (image, snapshot)
                if keep:
                    saved_frames[name] = image
                return image
    
            def bodies_now():
                scripts_pak, persons_pak = _appearance_paks()
                return input_play.skirmish_participant_bodies(
                    ui().state, ui().state.get('skirmish'),
                    persons_pak, scripts_pak)
    
            painter_cache = {}

            def painter_model(name):
                # The product's own list and key (: [player] + bodies,
                # stable-sorted on feet Y), but taken ONCE for the checked
                # frame from its immutable snapshot - never per pixel and
                # never from the live state.
                if name in painter_cache:
                    return painter_cache[name]
                _image, snapshot = model_by_frame[name]
                hero_anchor = snapshot['player_anchor'] or (
                    snapshot['sprite'].width // 2,
                    snapshot['sprite'].height)
                persons = [{'x': snapshot['player_xy'][0],
                            'y': snapshot['player_xy'][1],
                            'anchor': hero_anchor,
                            'frame': snapshot['sprite']}]
                for body in snapshot['bodies']:
                    persons.append({'x': body['world_position'][0],
                                    'y': body['world_position'][1],
                                    'anchor': body['anchor'],
                                    'frame': body['frame']})
                persons.sort(key=lambda person: person['y'])
                painter_cache[name] = persons
                return persons
    
            def expected_colour(name, x, y):
                # The LAST painter with an opaque pixel at (x, y) in world
                # coordinates - every sprite here has binary alpha.
                colour = None
                for person in painter_model(name):
                    frame = person['frame']
                    fx = x - (person['x'] - person['anchor'][0])
                    fy = y - (person['y'] - person['anchor'][1])
                    if not (0 <= fx < frame.width
                            and 0 <= fy < frame.height):
                        continue
                    pixel = frame.getpixel((fx, fy))
                    if pixel[3] == 255:
                        colour = pixel[:3]
                return colour
    
            def check_bodies(name, camera=None, tag=None):
                image, snapshot = model_by_frame[name]
                if camera is not None:
                    self.assertEqual(snapshot['camera'], tuple(camera), name)
                camera = snapshot['camera']
                checked = 0
                for body in snapshot['bodies']:
                    actor = body['actor']
                    frame = body['frame']
                    x0 = (body['world_position'][0] - camera[0]
                          - body['anchor'][0])
                    y0 = (body['world_position'][1] - camera[1]
                          - body['anchor'][1])
                    visible = 0
                    for yy in range(frame.height):
                        for xx in range(frame.width):
                            red, green, blue, alpha = frame.getpixel((xx, yy))
                            if alpha != 255:
                                continue
                            # the painter model works in world pixels
                            expected = expected_colour(
                                name, x0 + xx + camera[0],
                                y0 + yy + camera[1])
                            self.assertIsNotNone(expected,
                                                 (tag, actor, xx, yy))
                            shown = image.getpixel((x0 + xx, y0 + yy))[:3]
                            self.assertEqual(shown, expected,
                                             (tag, actor, xx, yy))
                            if shown == (red, green, blue):
                                visible += 1
                    # the body paints most of itself: it is not only covered
                    self.assertGreater(visible, 200, (tag, actor))
                    checked += 1
                return checked
    
            training.invoke()
            on_step = record('training on', root, ground)
            self.assertTrue(on_step['training'])
            # training default: the diagnostic layer is OFF
            self.assertFalse(ui().state['debug_layer'])
            camera = on_step['camera']
            self.assertEqual(on_step['hero_cell'], (73, 81))
            start = capture('training start clean')
            bodies, refusals = bodies_now()
            self.assertEqual(refusals, {})
            self.assertEqual(set(bodies), {'zem', 'ilon'})
            self.assertEqual(bodies['zem']['family'], 'l0.p1044_zemfira')
            self.assertEqual(bodies['zem']['family_scripts'], 1)
            self.assertEqual(bodies['ilon']['family'], 'l0.m14_ghost_guard')
            self.assertEqual(bodies['ilon']['family_scripts'], 3)
            positions = dict(ui().state['skirmish']['state']['positions'])
            boxes = []
            for actor, body in bodies.items():
                frame = body['frame']
                self.assertEqual(
                    body['world_position'],
                    (positions[actor][0] * 12 + 6,
                     positions[actor][1] * 9 + 4))
                x0 = body['world_position'][0] - camera[0] - frame.width // 2
                y0 = body['world_position'][1] - camera[1] - frame.height
                boxes.append((x0, y0, x0 + frame.width,
                              y0 + frame.height))
            self.assertEqual(check_bodies('training start clean', camera), 2)
            # The initial cells (73,81) hero and (73,78) Ilon really overlap:
            # some of Ilon's opaque pixels are painted over by the hero.
            # Read from the SAME bound snapshot as the image, so a hero
            # phase change at the publication boundary cannot swap the
            # model under the check.
            _image, start_snap = model_by_frame['training start clean']
            ilon = next(b for b in start_snap['bodies']
                        if b['actor'] == 'ilon')
            ilon_frame = ilon['frame']
            ilon_x0 = (ilon['world_position'][0] - camera[0]
                       - ilon['anchor'][0])
            ilon_y0 = (ilon['world_position'][1] - camera[1]
                       - ilon['anchor'][1])
            covered = 0
            for yy in range(ilon_frame.height):
                for xx in range(ilon_frame.width):
                    red, green, blue, alpha = ilon_frame.getpixel((xx, yy))
                    if alpha != 255:
                        continue
                    if expected_colour('training start clean',
                                       ilon_x0 + xx + camera[0],
                                       ilon_y0 + yy + camera[1]) != (
                            red, green, blue):
                        covered += 1
            self.assertGreater(covered, 0)
            # no marker and no marker label is left for a drawn participant
            self.assertNotIn(
                (255, 150, 40),
                [colour for _, colour in start.convert('RGB').getcolors(1 << 20)])
            # nearest-neighbour fragment around all participants: feet,
            # overlap and transparency at source pixels
            hero_frame = ui().presentation.frame()
            boxes.append((int(ui().movement.controlled.x)
                          - hero_frame.width // 2,
                          int(ui().movement.controlled.y)
                          - hero_frame.height,
                          int(ui().movement.controlled.x)
                          + hero_frame.width // 2,
                          int(ui().movement.controlled.y)))
            left = max(0, min(box[0] for box in boxes) - 8)
            top = max(0, min(box[1] for box in boxes) - 8)
            right = min(start.width, max(box[2] for box in boxes) + 8)
            bottom = min(start.height, max(box[3] for box in boxes) + 8)
            crop = start.crop((left, top, right, bottom))
            saved_frames['participants zoom'] = crop.resize(
                (crop.width * 8, crop.height * 8), Image.NEAREST)
    
            # the debug layer toggle: OFF -> ON -> OFF
            toggle = next(widget for widget in ctx['widgets'](root)
                          if isinstance(widget, tkinter.Button)
                          and str(widget.cget('text')).startswith(
                              'Debug layer'))
            self.assertEqual(str(toggle.cget('text')), 'Debug layer: off')
            self.assertEqual(str(toggle.cget('state')), 'normal')
            grid = (54, 136, 106)

            def colours(image):
                return {colour: count for count, colour in
                        image.convert('RGB').getcolors(1 << 20)}

            self.assertNotIn(grid, colours(start))
            toggle.invoke()
            self.assertEqual(str(toggle.cget('text')), 'Debug layer: on')
            debug_on = capture('training start debug')
            self.assertGreater(colours(debug_on).get(grid, 0), 100)
            toggle.invoke()
            self.assertEqual(str(toggle.cget('text')), 'Debug layer: off')
            again = capture('after toggle', keep=False)
            self.assertNotIn(grid, colours(again))
            # Every difference the round trip leaves outside the hero's own
            # sprite box is a debug-overlay pixel: the hero's idle frame
            # advances with each refresh of the hidden window (the product
            # updates its presentation clock there), the grid and the
            # on-image diagnostic text exist only while the layer is ON.
            hero_frame = ui().presentation.frame()
            hero_x = int(ui().movement.controlled.x) - camera[0]
            hero_y = int(ui().movement.controlled.y) - camera[1]
            hero_box = (hero_x - hero_frame.width // 2 - 1,
                        hero_y - hero_frame.height - 1,
                        hero_x + hero_frame.width // 2 + 1,
                        hero_y + 1)
            text_band = 40  # the overlay text starts at y=8, two short lines
            for name, image in (('round trip', again),
                                ('debug on', debug_on)):
                diff = ImageChops.difference(image.convert('RGB'),
                                            start.convert('RGB'))
                for index, value in enumerate(diff.getdata()):
                    if value == (0, 0, 0):
                        continue
                    x, y = index % diff.width, index // diff.width
                    if y < text_band or (hero_box[0] <= x <= hero_box[2]
                                        and hero_box[1] <= y <= hero_box[3]):
                        continue
                    self.assertEqual(image.getpixel((x, y))[:3], grid,
                                     (name, x, y))
            # hiding the layer changed nothing but drawing
            toggle_step = record('toggle round trip', root, ground)
            self.assertEqual(toggle_step['camera'], on_step['camera'])
            self.assertEqual(toggle_step['hero_cell'], on_step['hero_cell'])
            self.assertEqual(toggle_step['executor_ap'],
                             on_step['executor_ap'])
    
            # an incompatible save: no matching child, both markers stay
            children = ui().state['saved_children']
            self.assertTrue(children)
            ui().state['saved_children'] = ()
            incompatible = capture('incompatible save')
            bodies, refusals = bodies_now()
            ui().state['saved_children'] = children
            self.assertEqual(bodies, {})
            self.assertEqual(set(refusals), {'zem', 'ilon'})
            for actor, cell in positions.items():
                if actor == 'hero':
                    continue
                wx = cell[0] * 12 + 6 - camera[0]
                wy = cell[1] * 9 + 4 - camera[1]
                self.assertEqual(
                    incompatible.getpixel((wx - 6, wy))[:3],
                    (255, 150, 40))
            capture('bodies back', keep=False)
            self.assertEqual(check_bodies('bodies back', camera), 2)
    
            # the camera pan moves the bodies exactly with the camera
            pan = next(widget for widget in ctx['widgets'](root)
                       if isinstance(widget, tkinter.Button)
                       and str(widget.cget('text')) == 'Pan view left')
            pan.invoke()
            panned_step = record('panned', root, ground)
            self.assertNotEqual(panned_step['camera'], camera)
            panned = capture('panned')
            self.assertEqual(
                check_bodies('panned', panned_step['camera']), 2)
            # the opposite button: repeating the first one is a no-op at the
            # camera bound and proved nothing
            next(widget for widget in ctx['widgets'](root)
                 if isinstance(widget, tkinter.Button)
                 and str(widget.cget('text')) == 'Pan view right').invoke()
            self.assertEqual(
                record('panned back', root, ground)['camera'], camera)
    
            # the hero moves; then the first End turn: Ilon approaches and
            # his body follows the model to the new cell
            view = widget_map_view(root, ui(), ground)
            point = view.world_to_widget((69 * 12 + 6, 86 * 9 + 4))
            ctx['click'](ground, int(round(point[0])), int(round(point[1])))
            moved_step = record('hero move', root, ground)
            self.assertEqual(moved_step['hero_cell'], (69, 86))
            moved = capture('hero moved')
            self.assertEqual(
                check_bodies('hero moved', moved_step['camera']), 2)
            self.assertEqual(bodies_now()[0]['zem']['world_position'],
                             (70 * 12 + 6, 81 * 9 + 4))
            ilon_before = moved_step['ilon']
            end.invoke()
            turn_step = record('end turn', root, ground)
            self.assertNotEqual(turn_step['ilon'], ilon_before)
            self.assertEqual(turn_step['round'], 2)
            turned = capture('end turn')
            self.assertEqual(
                check_bodies('end turn', turn_step['camera']), 2)
            ilon_body = bodies_now()[0]['ilon']
            walker = (ui().state['skirmish'].get('npc_movement')
                      or {}).get('ilon')
            # The body follows the EXECUTED walker position, not the cell
            # centre: the walker stopped three pixels above the centre and
            # the next redraw does not jump it.
            self.assertTrue(ilon_body['walker_bound'])
            self.assertEqual(tuple(ilon_body['world_position']),
                             tuple(walker.float_world))
            self.assertEqual(walker.stopped, 'in-range')
            self.assertEqual((turn_step['ilon'][0] * 12 + 6,
                              turn_step['ilon'][1] * 9 + 4),
                             (882, 733))
            self.assertEqual(tuple(walker.float_world), (882.0, 730.0))
            # the controls stay usable, and a window resize re-fits the
            # display without changing the composed source frame
            for widget in (training, end, attack):
                self.assertTrue(widget.winfo_exists())
            # A resize re-fits the display: the composed image is
            # resampled to the new window, so it is NOT the old image -
            # but the debug toggle still reaches the compositor there.
            ctx['force_layout'](root, (1280, 720), (training, end, attack))
            resized = capture('resized window', keep=False)
            self.assertNotEqual(resized.size, turned.size)
            self.assertLess(resized.width, turned.width)
            self.assertAlmostEqual(resized.width / resized.height,
                                   turned.width / turned.height, places=2)
            self.assertGreater(len(resized.getcolors(1 << 20)), 100)
            toggle.invoke()
            resized_debug = capture('resized debug', keep=False)
            toggle.invoke()
            self.assertNotEqual(list(resized_debug.getdata()),
                                list(resized.getdata()))
    
        steps, _baseline = self._hidden_run(1440, 1040, driver)
        out_dir = ROOT / 'runs' / 'skirmish-clean-20261218' / 'frames'
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, image in saved_frames.items():
            self.assertIsNotNone(image, name)
            image.save(str(out_dir / ('viewer-%s.png'
                                      % name.replace(' ', '-'))))
        by_name = {step['name']: step for step in steps}
        self.assertEqual(by_name['training on']['camera'],
                         by_name['toggle round trip']['camera'])
        self.assertEqual(by_name['training on']['hero_cell'],
                         by_name['toggle round trip']['hero_cell'])
    

    SIZES = ((1280, 720), (1366, 700), (1366, 768), (1920, 1000))

    def test_layout_and_clicks_at_desktop_sizes(self):
        table = []
        for width, height in self.SIZES:
            with self.subTest(client=(width, height)):
                table.append(self._acceptance_at(width, height))
        self.layout_table = table

    def _acceptance_at(self, width, height):
        import tkinter

        collected = {}

        def inside(rect, box):
            return (box[0] <= rect[0] and rect[0] + rect[2] <= box[0] + box[2]
                    and box[1] <= rect[1]
                    and rect[1] + rect[3] <= box[1] + box[3])

        def driver(ctx):
            root, click, record = ctx['root'], ctx['click'], ctx['record']
            training, end, attack, ground = ctx['find'](root)
            for widget in (training, end, attack, ground):
                self.assertIsNotNone(widget)

            def abs_rect(widget):
                # winfo_rootx is meaningless in an unmapped window: accumulate
                x = y = 0
                node = widget
                while node is not root:
                    x += node.winfo_x()
                    y += node.winfo_y()
                    node = node.master
                return (x, y, widget.winfo_width(), widget.winfo_height())

            def visible_rect(widget):
                # The part actually visible: the widget's rectangle clipped by
                # EVERY ancestor up to the root, not just the root window.
                def intersect(a, b):
                    if a is None or b is None:
                        return None
                    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
                    x1 = min(a[0] + a[2], b[0] + b[2])
                    y1 = min(a[1] + a[3], b[1] + b[3])
                    if x1 <= x0 or y1 <= y0:
                        return None
                    return (x0, y0, x1 - x0, y1 - y0)
                rect = abs_rect(widget)
                node = widget.master
                while node is not None:
                    if node is root:
                        box = (0, 0, root.winfo_width(), root.winfo_height())
                    else:
                        box = abs_rect(node)
                    rect = intersect(rect, box)
                    node = node.master
                return rect
            # -- layout before training: the panel and the bar are real --
            def check_layout(tag):
                frame = str(ground.cget('image'))
                image = (int(root.tk.call('image', 'width', frame)),
                         int(root.tk.call('image', 'height', frame)))
                rect = (ground.winfo_x(), ground.winfo_y(),
                        ground.winfo_width(), ground.winfo_height())
                window = (0, 0, root.winfo_width(), root.winfo_height())
                self.assertTrue(inside(rect, window), (tag, rect, window))
                # the label is exactly the displayed image: no padding
                # around it and no clipped part of it
                self.assertEqual(image[0], rect[2], tag)
                self.assertEqual(image[1], rect[3], tag)
                ratio = image[0] / image[1]
                self.assertAlmostEqual(ratio, 1024 / 768, delta=0.01, msg=tag)
                for widget in (training, end, attack):
                    box = abs_rect(widget)
                    self.assertTrue(inside(box, window), (tag, box))
                    # no part of the button is clipped by any ancestor
                    self.assertEqual(visible_rect(widget), box, (tag, box))
                    self.assertGreaterEqual(box[3], 20, (tag, box))
                # the map label itself is fully visible, not cropped
                self.assertEqual(visible_rect(ground), rect, tag)
                # the compact status keeps a visible slot in the bar; its
                # text may be elided by its own width, never by an ancestor
                status_label = next(
                    w for w in training.master.winfo_children()
                    if isinstance(w, tkinter.Label))
                status_box = abs_rect(status_label)
                self.assertTrue(inside(status_box, window),
                                (tag, status_box))
                self.assertEqual(visible_rect(status_label), status_box,
                                 tag)
                # the details viewport is visible, not a 1-pixel strip
                canvas = next(
                    w for w in ctx['widgets'](root)
                    if isinstance(w, tkinter.Canvas) and any(
                        w.type(item) == 'window' for item in w.find_all()))
                self.assertGreater(canvas.winfo_height(), 100, tag)
                panel = abs_rect(canvas)
                self.assertTrue(inside(panel, window), (tag, panel))
                # no overlap between the map and the panel
                self.assertFalse(
                    rect[0] < panel[0] + panel[2]
                    and panel[0] < rect[0] + rect[2]
                    and rect[1] < panel[1] + panel[3]
                    and panel[1] < rect[1] + rect[3], tag)
                return {'size': (width, height), 'tag': tag,
                        'map_rect': rect, 'image': image,
                        'panel_rect': panel, 'click': None,
                        'status': (abs_rect(status_label),
                                   status_label.winfo_reqwidth(),
                                   str(status_label.cget('text'))),
                        'buttons': [(str(w.cget('text'))[:20],) + abs_rect(w)
                                    for w in (training, end, attack)]}

            layouts = [check_layout('before')]
            training.invoke()
            layout_on = check_layout('training on')
            layouts.append(layout_on)
            collected['layouts'] = layouts
            view = widget_map_view(root, ctx['captured'][-1], ground)
            point = view.world_to_widget((834, 778))
            # the cell centre really is inside the displayed image
            self.assertTrue(inside((int(point[0]), int(point[1]), 1, 1),
                                   (0, 0, layout_on['image'][0],
                                    layout_on['image'][1])))
            layout_on['click'] = (int(round(point[0])), int(round(point[1])))
            click(ground, int(round(point[0])), int(round(point[1])))
            clicked = record('click (69,86)', root, ground)
            self.assertEqual(clicked['hero_cell'], (69, 86))
            end.invoke()
            turned = record('end turn', root, ground)
            self.assertEqual(turned['round'], 2)
            sources = {turned['pools'][1], turned['executor_ap'],
                       turned['saved_cast'][2], turned['label_ap']}
            self.assertEqual(len(sources), 1, turned)
            self.assertEqual(turned['executor_max'], turned['turn_ap']['hero'])
            training.invoke()
            off = record('training off', root, ground)
            self.assertFalse(off['training'])
            self.assertEqual(off['saved_cast'], ctx['captured'][-1]
                             .state['saved_cast'][0])
            training.invoke()
            again = record('training on again', root, ground)
            self.assertEqual(again['round'], 1)
            self.assertEqual(again['ilon'], (73, 78))
            # -- resize in both directions after ON --
            # Height stays the window's own: a hidden toplevel cannot change
            # its real layout height, so a taller simulated client would
            # claim space the window does not have. Width drives the map,
            # the panel mode and the fit.
            for size in ((width - 120, height), (width + 160, height),
                         (700, height), (width, height)):
                training, end, attack, ground = ctx['find'](root)
                ctx['force_layout'](root, size, (training, end, attack))
                after = check_layout('resized %s' % (size,))
                # the hero must MOVE to the clicked cell, so a wrong
                # mapping cannot pass by landing nowhere; OFF/ON after each
                # walk restores the turn reserve and the start position
                view = widget_map_view(root, ctx['captured'][-1], ground)
                point = view.world_to_widget((834, 778))
                click(ground, int(round(point[0])), int(round(point[1])))
                moved = record('click after resize %s' % (size,), root, ground)
                self.assertEqual(moved['hero_cell'], (69, 86),
                                 (size, moved['hero_cell']))
                training.invoke()
                record('off after resize %s' % (size,), root, ground)
                training.invoke()
                record('on after resize %s' % (size,), root, ground)
                self.assertEqual(ctx['captured'][-1].movement.current_cell,
                                 (73, 81))
            # -- another camera: the transform follows the real pan ----
            pan = next(w for w in ctx['widgets'](root)
                       if isinstance(w, tkinter.Button)
                       and str(w.cget('text')) == 'Pan view left')
            camera_before = tuple(ctx['captured'][-1].movement.camera)
            pan.invoke()
            root.update()
            ui = ctx['captured'][-1]
            self.assertNotEqual(tuple(ui.movement.camera), camera_before)
            target = ((73, 81) if ui.movement.current_cell == (69, 86)
                      else (69, 86))
            view = widget_map_view(root, ui, ground)
            point = view.world_to_widget((target[0] * 12 + 6,
                                          target[1] * 9 + 4))
            click(ground, int(round(point[0])), int(round(point[1])))
            panned = record('click with panned camera', root, ground)
            self.assertEqual(panned['hero_cell'], target)
            # -- clicks on padding or outside the image never command ----
            rect = view.image_rect
            for x, y in ((rect[0] - 5, 10), (10, rect[1] - 5),
                         (rect[0] + rect[2] + 5, 10)):
                click(ground, x, y)
            outside = record('click outside the image', root, ground)
            self.assertEqual(outside['hero_cell'], (69, 86))
            # no new command: the completed route is exactly as it was
            self.assertEqual(outside['route'], panned['route'])

        steps, baseline = self._hidden_run(width, height, driver)
        return {'client': (width, height), 'layout': collected['layouts'],
                'steps': [{key: step[key] for key in
                           ('name', 'round', 'training', 'pools',
                            'executor_ap', 'executor_max', 'saved_cast',
                            'label_ap', 'life', 'hero_cell', 'ilon',
                            'markers')} for step in steps]}


def _ilon_area(image, view, sk):
    """Hash of the pixels ONLY around Ilon's current world position."""
    import hashlib
    if image is None or sk is None:
        return None
    walker = (sk.get('npc_movement') or {}).get('ilon')
    if walker is None or walker.float_world is None:
        return None
    x, y = view.world_to_widget(tuple(walker.float_world))
    box = (int(x) - 48, int(y) - 56, int(x) + 48, int(y) + 56)
    if box[0] < 0 or box[1] < 0 or box[2] > image.width or box[3] > image.height:
        return None
    return hashlib.sha1(image.crop(box).tobytes()).hexdigest()[:10]



def _attack_row(vector, rows):
    """The declared five-row PORT_ONLY model, written independently."""
    import math
    dx, dy = vector
    if not dx and not dy:
        return None
    k = int(round(math.atan2(-dx, -dy) * 8 / (2 * math.pi))) % 8
    row = min(k, 8 - k)
    return row if 0 <= row < rows else None

def _pad_record_independent(persons, family, anim):
    """(cols, rows, frame_w, frame_h, ax, ay) parsed from the raw .pad."""
    import struct
    from scene_render import ANIM_ACTION
    back = chr(92)
    raw = persons.read('persons' + back + family + back + family + '.pad')
    action = ANIM_ACTION[anim]
    end = struct.unpack_from('<I', raw, 4)[0]
    off = 12
    while off + 44 <= end:
        got, size = struct.unpack_from('<2I', raw, off)
        if size < 40 or off + 4 + size > end:
            break
        if got == action:
            _dur, n, width, height = struct.unpack_from('<4I', raw, off + 8)
            tsz = struct.unpack_from('<I', raw, off + 40)[0]
            ax, ay = struct.unpack_from('<2i', raw, off + 24)
            rows = tsz // 8 // n if n else 0
            return (n, rows, width, height, ax, ay)
        off += 4 + size
    return None


def _sheet_cell(persons, family, anim, row, column, record):
    """One RGBA cell cut row-major from the decoded csx, no product code."""
    from PIL import Image
    from csx import decode
    cols, rows, fw, fh, _ax, _ay = record
    back = chr(92)
    raw = persons.read('persons' + back + family + back + 'animation'
                       + back + anim + '.csx')
    c = decode(raw)
    im = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
    px = im.load()
    ox, oy = (column % cols) * fw, (row % rows) * fh
    for y in range(fh):
        for x in range(fw):
            v = c.pixels[(oy + y) * c.width + ox + x]
            if v == -1:
                continue
            pal = c.palette[v]
            px[x, y] = (pal[2], pal[1], pal[0], 255 - pal[3])
    return im


def _expected_region(base, snap, region, ilon_world, ilon_cell, ilon_anchor,
                     skip_actor=None, player_override=None, under=None,
                     installed=(629, 472)):
    """The whole composed frame rebuilt independently for one sample.

    ``player_override`` replaces the production hero sprite with an
    independently assembled (world, cell, anchor) - the criterion never
    reads the tested image. ``under`` adds a layer below it at the same
    world point (insertion order decides the equal-Y tie).
    """
    from PIL import Image
    canvas = base.copy()
    layers = []
    for body in snap['bodies']:
        if (skip_actor is not None
                and tuple(round(v) for v in body['world_position'])
                == tuple(skip_actor)):
            continue
        layers.append((body['world_position'][1], body['frame'],
                       body['world_position'], body['anchor']))
    if under is not None:
        world, cell, anchor = under
        layers.append((world[1], cell, world, anchor))
    if player_override is not None:
        world, cell, anchor = player_override
        layers.append((world[1], cell, world, anchor))
    elif snap['sprite'] is not None:
        anchor = snap['player_anchor'] or (snap['sprite'].width // 2,
                                          snap['sprite'].height)
        layers.append((snap['player_xy'][1], snap['sprite'],
                       snap['player_xy'], anchor))
    if ilon_cell is not None:
        layers.append((ilon_world[1], ilon_cell, ilon_world, ilon_anchor))
    for _y, image, position, anchor in sorted(layers, key=lambda l: l[0]):
        canvas.alpha_composite(image.convert('RGBA'),
                               (int(round(position[0])) - anchor[0],
                                int(round(position[1])) - anchor[1]))
    # the verified Viewer transform for this fixed scenario: the world
    # cut at the camera pasted at (0, 0) of a black 1024x768 frame, then
    # NEAREST over the whole grid to the installed 629x472, and only then
    # the fixed region in PhotoImage coordinates
    x, y = snap['camera']
    frame = Image.new('RGB', (1024, 768))
    frame.paste(canvas.convert('RGB').crop((x, y, x + 1024, y + 720)))
    return frame.resize(installed, Image.Resampling.NEAREST).crop(region)

def _compare(actual, expected):
    """Exact RGB comparison: (diffs, bbox, first differing pixel)."""
    import numpy as np
    a = np.asarray(actual)
    b = np.asarray(expected)
    if a.shape != b.shape:
        return None
    mask = (a != b).any(axis=2)
    count = int(mask.sum())
    if not count:
        return 0, None, None
    ys, xs = np.nonzero(mask)
    return (count, (int(xs.min()), int(ys.min()),
                    int(xs.max()), int(ys.max())),
            (int(xs[0]), int(ys[0])))


class TrainingWearHiddenWindowTest(SkirmishHiddenWindowTest):
    """The --training-wear option through the real Viewer in a hidden Tk.

    Same hidden window rules as the parent: withdrawn before the first
    update, no focus, bounded driver, destroy in finally. The option is an
    extra launch argument; the scenario is driven through the registered
    widget commands and the map's own Tcl binding.
    """

    ARTIFACTS = ROOT / 'runs' / 'training-wear-hidden'
    COMPARED = ('training', 'button', 'round', 'label_ap', 'life', 'pools',
                'turn_ap', 'executor_ap', 'executor_max', 'saved_cast',
                'hero_cell', 'ilon', 'markers', 'rng', 'arm_rng', 'current',
                'ammo', 'route', 'camera')

    def _driver(self, flag, snaps):
        def driver(ctx):
            import tkinter
            from unittest import mock
            import replay.input_play as ip
            root, record, click = ctx['root'], ctx['record'], ctx['click']
            training, end, attack, ground = ctx['find'](root)
            real = ip.compose_movement_view
            observed = []
            # frozen game clock: the stance column cannot drift between the
            # recorded composition and the widget read under machine load
            import time
            # above the mover's last processed tick (a shared executor may
            # carry a clock from an earlier run in the same process), then
            # frozen: the stance column cannot drift under machine load
            last_tick = (ctx['captured'][-1].movement.tick_clock
                         if ctx['captured'] else None)
            clock = [max(time.monotonic(), (last_tick or 0) + 1000)]
            clk = mock.patch.object(time, 'monotonic', lambda: clock[0])
            clk.start()
            self.addCleanup(clk.stop)

            def recording(*a, **k):
                out = real(*a, **k)
                presentation = k.get('presentation')
                wear = None
                if presentation is not None and hasattr(presentation, 'anchor'):
                    wear = (presentation.frame(), presentation.anchor())
                observed.append((a, k, out, real, wear))
                return out
            patcher = mock.patch.object(ip, 'compose_movement_view', recording)
            patcher.start()
            self.addCleanup(patcher.stop)

            def button(prefix):
                return next(w for w in ctx['widgets'](root)
                            if isinstance(w, tkinter.Button)
                            and str(w.cget('text')).startswith(prefix))

            def snap(name):
                # flush the pending idle repaint before reading the widget
                root.update_idletasks()
                step = record(name, root, ground)
                entry = {'step': step, 'image': ctx['last_image'](),
                         'composition': observed[-1][2] if observed else None,
                         'wear': observed[-1][4] if observed else None,
                         'call': ((observed[-1][0], observed[-1][1],
                                   observed[-1][3]) if observed else None)}
                snaps[name] = entry
                return entry

            root.update()
            snaps['initial'] = {
                'step': {'name': 'initial', 'training': False,
                         'image': bool(ground.cget('image'))},
                'image': ctx['last_image'](), 'composition': None,
                'call': None}
            training.invoke()
            on = snap('training_on')
            self.assertTrue(on['step']['training'])
            if flag:
                # The real report label already carries the appearance
                # right after ON - no extra action.
                self.assertIn('Training wear ON', on['step']['report'])
                self.assertIn('xbows_guns/rt_stay r1c1', on['step']['report'])
                self.assertIn('PORT_ONLY', on['step']['report'])
                self.assertIn('RGB565', on['step']['report'])
            on['view'] = widget_map_view(root, ctx['captured'][-1], ground)
            point = on['view'].world_to_widget((834, 778))
            click(ground, int(round(point[0])), int(round(point[1])))
            moved = snap('moved')
            self.assertEqual(moved['step']['hero_cell'], (69, 86))
            end.invoke()
            turn = snap('end_turn')
            self.assertEqual(turn['step']['round'], 2)
            button('Pan view left').invoke()
            root.update()
            panorama = snap('panorama')
            self.assertNotEqual(panorama['step']['camera'],
                                turn['step']['camera'])
            debug = button('Debug layer')
            debug.invoke()
            root.update()
            snap('debug_on')
            self.assertIn('Debug layer: on',
                          str(button('Debug layer').cget('text')))
            debug.invoke()
            root.update()
            snap('debug_off')
            training.invoke()
            off = snap('training_off')
            self.assertFalse(off['step']['training'])
            self.assertIsNone(off['step']['report'] or None)
            training.invoke()
            again = snap('training_on_again')
            self.assertTrue(again['step']['training'])
            if flag:
                self.assertIn('Training wear ON', again['step']['report'])
            # the image installed in the map widget is the last captured one
            for entry in snaps.values():
                if entry['step'].get('image') \
                        and entry['step'].get('last_photo'):
                    self.assertEqual(entry['step']['photo'],
                                     entry['step']['last_photo'])
        return driver

    def _save_artifacts(self, label, snaps):
        out = self.ARTIFACTS / label
        out.mkdir(parents=True, exist_ok=True)
        import hashlib
        import json
        manifest = []
        for name, entry in snaps.items():
            row = {'step': name}
            for kind in ('image', 'composition'):
                image = entry.get(kind)
                if image is None:
                    continue
                path = out / ('%s-%s.png' % (name, kind))
                image.save(path)
                row[kind] = {
                    'path': str(path.relative_to(ROOT)),
                    'size': list(image.size),
                    'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
            row['training'] = entry['step']['training']
            row['report'] = entry['step'].get('report')
            for key in ('pixels', 'fitted'):
                if key in entry:
                    row[key] = entry[key]
            if 'hero_cell' in entry['step']:
                row['hero_cell'] = list(entry['step']['hero_cell'])
                row['camera'] = list(entry['step']['camera'])
            manifest.append(row)
        path = out / 'manifest.json'
        path.write_text(json.dumps(manifest, indent=1), encoding='utf-8')
        return manifest

    def test_stance_cycle_reaches_the_widget_in_idle(self):
        """The existing scheduler delivers different stance columns, no input.

        The movement clock is the only time source of the phase:
        ``time.monotonic`` is replaced with a controlled value, the real
        ``movement_tick`` after callback is pumped, and nothing is clicked
        or refreshed by hand. The column is read at compose time, so each
        image is joined to the column it was drawn from, and each checked
        widget image must be the real fit of that composition.
        """
        rows = []
        off_ticks = []

        def driver(ctx):
            import hashlib
            import time
            from unittest import mock
            import replay.input_play as ip
            root, record = ctx['root'], ctx['record']
            training, end, _attack, ground = ctx['find'](root)
            real = ip.compose_movement_view
            observed = []

            def recording(*a, **k):
                out = real(*a, **k)
                observed.append((k.get('presentation'), out, real))
                return out
            patcher = mock.patch.object(ip, 'compose_movement_view', recording)
            patcher.start()
            self.addCleanup(patcher.stop)
            root.update()
            clock = [time.monotonic()]   # above the mover's last tick

            def pump():
                # one real scheduler interval: the 16 ms tick becomes due
                deadline = time.perf_counter() + 0.04
                while time.perf_counter() < deadline:
                    root.update()
                    time.sleep(0.005)
                root.update()

            def row(step):
                ui = ctx['captured'][-1]
                presentation, _out, _real = observed[-1]
                return {'step': step, 'tick_clock': ui.movement.tick_clock,
                        'column': getattr(presentation, 'column', None),
                        'base': getattr(presentation, '_base', None),
                        'image_sha256': hashlib.sha256(
                            ctx['last_image']().tobytes()).hexdigest()}

            with mock.patch.object(time, 'monotonic', lambda: clock[0]):
                pump()
                training.invoke()
                root.update()
                on_tick = ctx['captured'][-1].movement.tick_clock
                self.assertIsNotNone(on_tick)
                pump()
                for step in range(14):
                    clock[0] += 0.071
                    pump()
                    entry = row(step)
                    rows.append(entry)
                    if step in (0, 3, 6, 9, 12):
                        self._check_installed({
                            'image': ctx['last_image'](),
                            'composition': observed[-1][1],
                            'step': record('cycle %d' % step, root, ground),
                            'view': widget_map_view(
                                root, ctx['captured'][-1], ground)})
                end.invoke()
                root.update()
                pump()
                clock[0] += 0.071
                pump()
                end_row = row('end turn')
                end_row['training'] = bool(
                    ctx['captured'][-1].state.get('skirmish_training'))
                rows.append(end_row)
                mark = len(observed)
                training.invoke()          # OFF
                root.update()
                off_tick = ctx['captured'][-1].movement.tick_clock
                off_ticks.append(off_tick)
                training.invoke()          # ON again
                root.update()
                pump()                     # frozen clock: only the repaint
                fresh = [entry for entry in observed[mark:]
                         if hasattr(entry[0], 'column')]
                self.assertTrue(fresh, 'no wear composition after ON again')
                rows.append(row('on again'))

        self._hidden_run(1280, 720, driver, ['--training-wear'])
        cycle = [row for row in rows if isinstance(row['step'], int)]
        self.assertEqual(len(cycle), 14)
        for row in cycle:
            self.assertIsNotNone(row['tick_clock'])
            self.assertIsNotNone(row['column'])
        base = cycle[0]['tick_clock'] - (cycle[0]['column'] - 1) * 71
        for row in cycle:
            self.assertEqual(
                row['column'],
                (1 + (row['tick_clock'] - base) // 71) % 12, row)
        # the mover advanced: the phase is not standing still
        self.assertGreater(cycle[-1]['tick_clock'], cycle[0]['tick_clock'])
        # the widget image is a one-to-one function of the stance column
        by_column = {}
        for row in cycle:
            if row['column'] in by_column:
                self.assertEqual(by_column[row['column']],
                                 row['image_sha256'], row)
            else:
                by_column[row['column']] = row['image_sha256']
        self.assertGreaterEqual(len(by_column), 10)
        self.assertEqual(len(set(by_column.values())), len(by_column))
        end_row = [row for row in rows if row['step'] == 'end turn'][0]
        self.assertTrue(end_row['training'])
        self.assertEqual(
            end_row['column'],
            (1 + (end_row['tick_clock'] - base) // 71) % 12)
        again = [row for row in rows if row['step'] == 'on again'][0]
        off_row = {'tick_clock': off_ticks[0]}
        # ON recaptures the phase base: the first ON update is column 1 and
        # the column then follows the same 71 ms arithmetic. The read may
        # legitimately land several ticks after ON under load, so the exact
        # instant is not pinned - the restart and the formula are.
        self.assertGreaterEqual(again['base'], off_row['tick_clock'])
        self.assertEqual(
            again['column'],
            (1 + (again['tick_clock'] - again['base']) // 71) % 12)
        # no cross-state image comparison here: the ON-again sample lives in
        # a different world state (the turn ran), so the column->image
        # bijection is only claimed inside the cycle rows above
        self._save_cycle_table(rows)

    def _save_cycle_table(self, rows):
        import json
        out = self.ARTIFACTS / 'flag-stance'
        out.mkdir(parents=True, exist_ok=True)
        (out / 'cycle.json').write_text(
            json.dumps(rows, indent=1), encoding='utf-8')

    def test_training_wear_through_the_viewer(self):
        flag, plain = {}, {}
        self._hidden_run(1280, 720, self._driver(True, flag), ['--training-wear'])
        self._hidden_run(1280, 720, self._driver(False, plain))
        for name in flag:
            if name == 'initial':  # the minimal pre-UI snapshot
                continue
            mine, other = flag[name]['step'], plain[name]['step']
            for key in self.COMPARED:
                self.assertEqual(mine[key], other[key], (name, key))
        self.assertIsNotNone(flag['training_on']['composition'])
        self._check_composition(flag['training_on'])
        self._check_installed(flag['training_on'])
        self._check_replacement(flag['training_on'], plain['training_on'])
        self._save_artifacts('flag-1280x720', flag)
        self._save_artifacts('no-flag-1280x720', plain)

    def test_stance_direction_follows_real_routes(self):
        """Two real ground routes, one straight and one mirrored stance.

        The heading is never assigned: it is read from the shared
        GroundMovement by the presentation, and the report label of the real
        widget is compared with the verified table. Targets are fixed from
        the scenario's supported cells (NW and NE of the hero).
        """
        rows = []

        def driver(ctx):
            import json as _json
            import re
            from training_wear import stance_cell
            from unittest import mock
            import replay.input_play as ip
            root, record, click = ctx['root'], ctx['record'], ctx['click']
            training, _end, _attack, ground = ctx['find'](root)
            real = ip.compose_movement_view
            compositions = []

            def recording(*a, **k):
                out = real(*a, **k)
                compositions.append(out)
                return out
            patcher = mock.patch.object(ip, 'compose_movement_view', recording)
            patcher.start()
            self.addCleanup(patcher.stop)
            root.update()
            training.invoke()
            root.update()
            supported = sorted(tuple(c) for c in
                               ctx['captured'][-1].movement.supported_cells)
            hero = tuple(record('start', root, ground)['hero_cell'])

            def stance(step):
                match = re.search(
                    r'stance heading (\S+) -> row (\d+) (mirrored|straight)',
                    step.get('report') or '')
                self.assertIsNotNone(match, step.get('report'))
                return match.group(1), int(match.group(2)), match.group(3)

            def quadrant(cell, sx, sy):
                return ((cell[0] - hero[0]) * sx > 0
                        and (cell[1] - hero[1]) * sy > 0)

            targets = []
            for sx, sy in ((-1, -1), (1, 1), (1, -1), (-1, 1)):
                candidates = [c for c in supported if quadrant(c, sx, sy)]
                targets.extend(sorted(candidates, key=lambda c: (
                    abs(c[0] - hero[0]) + abs(c[1] - hero[1]), c))[:2])
            self.assertTrue(targets, (hero, supported))
            for index, cell in enumerate(targets):
                before = tuple(record('prev%d' % index, root,
                                      ground)['hero_cell'])
                view = widget_map_view(root, ctx['captured'][-1], ground)
                point = view.world_to_widget((cell[0] * 12 + 6,
                                              cell[1] * 9 + 4))
                click(ground, int(round(point[0])), int(round(point[1])))
                step = record('move%d' % index, root, ground)
                after = tuple(step['hero_cell'])
                entry = stance(step)
                if after == before:
                    rows.append({'route': index, 'target': list(cell),
                                 'refused': 'hero did not move'})
                    continue
                self.assertNotEqual(entry[0], 'unknown')
                self.assertEqual((entry[1], entry[2] == 'mirrored'),
                                 stance_cell(int(entry[0])), entry)
                rows.append({'route': index, 'target': list(cell),
                             'hero': list(after), 'heading': entry[0],
                             'row': entry[1], 'mirror': entry[2],
                             'image': ctx['last_image'](),
                             'composition': compositions[-1]})
                if {r.get('mirror') for r in rows} >= {'straight', 'mirrored'}:
                    break
        self._hidden_run(1280, 720, driver, ['--training-wear'])
        self.assertEqual({r['mirror'] for r in rows if 'mirror' in r},
                         {'straight', 'mirrored'}, rows)
        self.assertTrue(any('refused' in r for r in rows)
                        or len(rows) == 2, rows)
        out = self.ARTIFACTS / 'flag-stance-routes'
        out.mkdir(parents=True, exist_ok=True)
        import json
        (out / 'routes.json').write_text(
            json.dumps([{k: v for k, v in r.items()
                         if k not in ('image', 'composition')}
                        for r in rows], indent=1, ensure_ascii=False),
            encoding='utf-8')
        for index, entry in enumerate(rows):
            if 'image' in entry:
                entry['image'].save(out / ('route-%d-widget.png' % index))
            if 'composition' in entry:
                entry['composition'].save(
                    out / ('route-%d-composition.png' % index))

    def _fit_world(self, canvas, size):
        """NEAREST fit of a 1024x768 RGBA world canvas to the photo size."""
        import numpy as np
        from PIL import Image
        return np.asarray(Image.fromarray(canvas, 'RGBA').resize(
            size, Image.NEAREST))

    def _covered_mask(self, sample, size, over_hero=True):
        """Pixels a body not lower in world Y may draw over the hero.

        The equal-Y tie-break is not established, so an equal-Y body is
        conservatively treated as covering. ``over_hero=False`` masks
        every body of the sample (the background model of the wider
        check: any body pixel is not background).
        """
        import numpy as np
        from PIL import Image
        hero_y = sample['player'][1]
        mask = np.zeros((768, 1024), dtype=bool)
        for body in sample['bodies']:
            if over_hero and body['world_position'][1] < hero_y:
                continue
            alpha = np.asarray(body['frame'])[..., 3] > 0
            x = int(body['world_position'][0] - sample['camera'][0]
                    - body['anchor'][0])
            y = int(body['world_position'][1] - sample['camera'][1]
                    - body['anchor'][1])
            region = mask[max(y, 0):y + alpha.shape[0],
                          max(x, 0):x + alpha.shape[1]]
            cut = alpha[max(-y, 0):, max(-x, 0):]
            region |= cut[:region.shape[0], :region.shape[1]]
        fitted = np.asarray(Image.fromarray(
            (mask * 255).astype('uint8'), 'L').resize(size, Image.NEAREST))
        return fitted > 0

    ACTIONS = ('suffer', 'suffer', None, None, 'suffer', 'die')
    LIVES = (56, 35, 35, 35, 11, 0)
    COLUMNS = (0, 5, 6, 10, 11)
    # The r3 opaque-pixel table of the earlier acceptance: a reference for
    # row 3 only, never presented as measured for another row.
    R3_OPAQUE = {
        'suffer': [609, 622, 631, 622, 631, 638, 624, 619, 614, 607,
                   604, 605],
        'die': [608, 621, 595, 602, 607, 589, 505, 453, 491, 519,
                509, 521]}
    # The two admissible orders, bottom-up, given as the expected relation
    # set (elbarms below weapon, armor below helmet) - not read from the
    # product's order helper.
    REACTION_ORDERS = (('base', 'armor', 'elbarms', 'helmet', 'weapon'),
                       ('base', 'armor', 'helmet', 'elbarms', 'weapon'))
    # The verified HAD/IAD record tags of the two reaction actions.
    REACTION_TAGS = {'suffer': 0x80, 'die': 0x100, 'ss_attack': 0x400}
    # The hero counter-attack presentation: the mandatory columns and the
    # opaque-pixel table of the mirrored r1 at support (655, 485), before
    # any overlap of the neighbours.
    ATTACK_COLUMNS = (0, 5, 11)
    ATTACK_OPAQUE = [538, 558, 559, 561, 548, 558, 549, 549, 536, 516,
                     517, 522]

    def test_hero_reactions_through_the_hidden_viewer(self):
        # The new flag through the real hidden Tk 1280x720: the hero walks
        # to the training spot with the documented click, then the six
        # attempts run under a clock this driver advances, so every
        # mandatory column (c0, c5, c6, c10, c11) is captured at an exact
        # model time. Every capture is one shown frame: the installed
        # ground PhotoImage by its strict name, its pixels via
        # ImageTk.getimage, and the compose snapshot bound to that name -
        # all read between two pumps. The expected frame is assembled
        # independently (raw HAD/IAD records + csx.decode, own cell cut,
        # the two bottom-up orders); misses are checked against the
        # ordinary stance during their own result hold. Real time stays
        # the source of this test's timeouts only.
        import json
        import time as _time
        data = {'attempts': [], 'frames': [], 'misses': []}

        def driver(ctx):
            root = ctx['root']
            training, end, _attack, ground = ctx['find'](root)
            ui = self._training_walk_to_spot(root, training, ground, ctx)
            self._reaction_route(root, ui, end, ground, ctx, data)

        self._hidden_run(1280, 720, driver, [
            '--training-wear', '--training-walk', '--training-npc-walk',
            '--training-npc-attacks', '--training-hero-reactions'])

        # -- the six attempts: action, LIFE, AP and the cast ---------------
        attempts = data['attempts']
        self.assertEqual(tuple(a['action'] for a in attempts),
                         self.ACTIONS)
        self.assertEqual(tuple(a['life'] for a in attempts), self.LIVES)
        # AP 17 belongs to the moment BEFORE the first attack: Ilon's pool
        # at the first decision stage, not after the result spends it.
        first_decision = next(s for s in data['stage_log']
                              if s['stage'] == 'decision')
        self.assertEqual(first_decision['ilon_ap'], 17, data['stage_log'])
        # Ilon's approach: his walker cell and float world before the first
        # attack (recorded, and the documented figures asserted).
        self.assertEqual(first_decision['ilon_cell'], (73, 81))
        self.assertEqual(tuple(int(v) for v in first_decision['ilon_world']),
                         (882, 730))
        # the per-attempt saved_cast is recorded in the manifest; only the
        # two documented readings are asserted: after the walk and final.
        final = data['final']
        self.assertEqual(final['saved_cast'][0], (80, 50, 38))
        self.assertIsNone(final['reaction'])  # no stale reaction after death

        # -- one shown frame per mandatory column, per reaction ----------
        import numpy as np
        from PIL import Image
        import training_wear
        wear = training_wear.wear_pak()
        entries = list(training_wear.TRAINED_WORN)
        out = self.ARTIFACTS / 'hero-reactions'
        out.mkdir(parents=True, exist_ok=True)
        for stale in out.iterdir():
            if stale.is_file():
                stale.unlink()
        manifest = []
        order_gaps = []
        seen_columns = {}
        kept = []
        self.assertTrue(data['frames'])
        for frame in data['frames']:
            entry = self._check_reaction_frame(
                frame, wear, entries, out)
            manifest.append({key: value for key, value in entry.items()
                             if key not in ('actual', 'expected',
                                            'compare', 'covered',
                                            'bodies_all')})
            order_gaps.append(entry['order_diffs'])
            seen_columns.setdefault(frame['attempt'], []).append(
                frame['column'])
            kept.append(entry)
        self.assertEqual({a: sorted(c) for a, c in seen_columns.items()},
                         {a: list(self.COLUMNS) for a in (1, 2, 5, 6)})
        # The two admissible orders are pixel-identical on every checked
        # frame of this row (order_diffs all 0), so both orders match for
        # the same pixels; the comparator's discrimination is proven by
        # the per-frame negative controls, and the order-sensitive case
        # stays die r4c7, which refuses instead of choosing.
        data['order_gaps'] = order_gaps
        # a wider-than-mask check with a real background model: every pixel
        # that no sample draws on must show the SAME world pixel everywhere
        # (one camera); a second body would break this equality
        union_mask = np.zeros_like(kept[0]['compare'])
        covered_union = np.zeros_like(union_mask)
        for entry in kept:
            union_mask |= entry['compare']
            covered_union |= entry['covered'] | entry['bodies_all']
        background = ~union_mask & ~covered_union
        self.assertGreater(int(background.sum()), 1000)
        values = [entry['actual'][background] for entry in kept]
        first = values[0]
        differing = max(int((value != first).any(axis=1).sum())
                        for value in values[1:])
        self.assertEqual(differing, 0)
        # -- the misses: the ordinary stance during their own hold ------
        for miss in data['misses']:
            self._check_miss_frame(miss)

        # -- the wide independent check on ONE fixed region -------------
        # the background is the hero-free lightmap plus the real
        # neighbours of the snapshot; the reaction is inserted at the
        # hero's own world Y. The region is computed before comparing.
        import input_play as _ip
        base = _ip._lightmap_base(data['frames'][0]['scene'])
        region = self._wide_region(data['frames'], wear, entries)
        wide = [self._check_wide_frame(frame, wear, entries, region, base)
                for frame in data['frames']]
        # -- the checker must fail on corrupted samples -----------------
        proofs = self._prove_checker_sensitivity(
            data['frames'], wear, entries, region, base)

        # -- minima over every checked record, per action ----------------
        minima = {}
        for entry in manifest:
            for key, value in entry['controls'].items():
                if isinstance(value, int):
                    minima.setdefault(entry['action'], {}).setdefault(
                        key, []).append(value)
        minima = {action: {key: min(values)
                           for key, values in controls.items()}
                  for action, controls in minima.items()}
        # -- manifest names match the files on disk ----------------------
        names = {entry['name'] for entry in manifest}
        pngs = {path.name for path in out.glob('*.png')}
        for name in names:
            for kind in ('actual', 'expected', 'mask', 'diff'):
                self.assertIn('%s-%s.png' % (name, kind), pngs)
        self.assertEqual(len(pngs), len(names) * 4)

        (out / 'manifest.json').write_text(
            json.dumps({'attempts': attempts, 'final': final,
                        'samples': manifest,
                        'background_pixels': int(background.sum()),
                        'wide_region': list(region),
                        'wide': [{'attempt': frame['attempt'],
                                  'action': frame['action'],
                                  'column': frame['column'],
                                  'rows': rows}
                                 for frame, rows in zip(data['frames'],
                                                       wide)],
                        'sensitivity': proofs,
                        'minima': minima},
                       indent=1, ensure_ascii=False, default=str),
            encoding='utf-8')

    def test_hero_counterattacks_through_the_hidden_viewer(self):
        # --training-hero-attacks through the real hidden Tk 1280x720: the
        # same documented route (real click at the view-mapped point,
        # arrival, one End turn), then four real Attack callbacks under a
        # clock this driver advances. The executed attempt presents the
        # ss_attack row of the frozen hero->Ilon direction; c0/c5/c11 of
        # each of the three attacks and the return to the stance are
        # captured as one shown frame (the installed ground PhotoImage by
        # its strict name, ImageTk.getimage and the compose snapshot bound
        # to that name), and the fourth Attack shows no shot pose at all.
        import json
        data = {'frames': [], 'returns': [], 'attempts': [], 'refused': []}

        def driver(ctx):
            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            ui = self._training_walk_to_spot(root, training, ground, ctx)
            self._counterattack_route(root, ui, end, attack, ground, ctx,
                                      data)

        self._hidden_run(1280, 720, driver, [
            '--training-wear', '--training-walk', '--training-npc-walk',
            '--training-npc-attacks', '--training-hero-reactions',
            '--training-hero-attacks'])
        # -- the four results: the model's own, never hardcoded ----------
        attempts = data['attempts']
        self.assertEqual(len(attempts), 3)
        self.assertEqual([a['row'] for a in attempts], [1, 1, 1])
        self.assertEqual([a['mirrored'] for a in attempts], [True] * 3)
        for attempt in attempts:
            self.assertEqual(tuple(attempt['vector']), (51, -49))
            self.assertEqual(len(attempt['events']), 1)
            event = attempt['events'][0]
            self.assertEqual((event['src'], event['tgt']), ('hero', 'ilon'))
            self.assertNotIn('refused', event)
            # the shown line and the pools are the event's own numbers
            self.assertIn('AP %d' % event['ap_after'], attempt['line'])
            self.assertEqual(attempt['ap'], event['ap_after'])
        self.assertIn('no-ap', data['refused'][0]['label'])
        # the ammo stacks: one spent per executed attempt, the first one
        stacks = [a['ammo'] for a in attempts]
        self.assertEqual([sum(left for _u, left in s) for s in stacks],
                         [sum(left for _u, left in stacks[0]) - n
                          for n in (0, 1, 2)])
        for index in range(1, len(stacks)):
            before = stacks[index - 1]
            after = stacks[index]
            self.assertEqual([uid for uid, _l in after],
                             [uid for uid, _l in before])
            spent = [(uid, l0 - l1) for (uid, l0), (_u, l1)
                     in zip(before, after) if l0 != l1]
            self.assertEqual(len(spent), 1)
            self.assertEqual(spent[0][1], 1)
        # -- the three shown attacks against the independent pose --------
        import numpy as np
        from PIL import Image
        import training_wear
        wear = training_wear.wear_pak()
        entries = list(training_wear.TRAINED_WORN)
        out = self.ARTIFACTS / 'hero-counterattack'
        out.mkdir(parents=True, exist_ok=True)
        # the directory is never cleared: only this test's own outputs are
        # overwritten by name, and the previous manifest is kept aside for
        # comparison before the new one replaces it
        if (out / 'manifest.json').exists():
            (out / 'manifest-previous.json').write_bytes(
                (out / 'manifest.json').read_bytes())
        import input_play as _ip
        base = _ip._lightmap_base(data['frames'][0]['scene'])
        region = self._attack_region(data['frames'], wear, entries)
        self._last_region = region
        manifest = []
        controls = {}
        for frame in data['frames']:
            entry = self._check_attack_frame(frame, wear, entries, base,
                                            region, out)
            manifest.append({key: value for key, value in entry.items()
                             if key not in ('actual', 'expected')})
            for key, value in entry['controls'].items():
                controls.setdefault(key, []).append(value)
        # one return to the ordinary stance per attack, no stale record
        for entry in data['returns']:
            self.assertIsNone(entry['attack'])
            entry['column'] = None
            self._check_miss_frame(entry)
            entry['ilon'] = self._check_ilon_region(entry, base)
        # the fourth attack: the refusal, Ilon in his stance
        refused_entry = data['refused'][0]['entry']
        refused_entry['column'] = None
        refused_entry['attempt'] = 4
        refused_ilon = self._check_ilon_region(refused_entry, base)
        refused_body = [b for b in refused_entry['bodies']
                        if tuple(round(v) for v in b['world_position'])
                        == (882, 730)]
        self.assertEqual(len(refused_body), 1)
        self.assertEqual(refused_body[0]['action'], 'tb_stay')
        # the fixed region never crosses the window it lives in
        window = data['frames'][0]['window']
        self.assertTrue(window[0] <= region[0] and region[2] <= window[2]
                        and window[1] <= region[1] and region[3] <= window[3])
        block = {
            'region': list(region),
            'compared': manifest[0]['compared'],
            'attempts': [{key: value for key, value in a.items()
                          if key != 'events'} for a in attempts],
            'events': [a['events'] for a in attempts],
            'refused': [{'label': r['label']} for r in data['refused']],
            'refused_ilon': refused_ilon,
            'returns_ilon': [entry['ilon'] for entry in data['returns']],
            'frames': manifest,
            'controls_min': {key: min(values)
                             for key, values in controls.items()},
            'opaque_reference': self.ATTACK_OPAQUE,
            'notes': [
                'PORT_ONLY: 12 columns of 85 ms chosen from the HAD word; '
                'the native rate is not established',
                'the direction is the five-row model of the frozen '
                'hero->Ilon vector; heading 3 is never changed',
                'the compare is the whole fixed region, exact RGB, over '
                'the lightmap background without the hero plus the real '
                'neighbours of the snapshot'],
        }
        (out / 'manifest.json').write_text(
            json.dumps(block, indent=1, default=str), encoding='utf-8')

    def _counterattack_route(self, root, ui, end, attack, ground, ctx, data):
        """One End turn, then four real Attack callbacks, under one clock.

        The turn is stepped exactly like the reaction route (7 ms of model
        clock per pump, the real clock only runs the deadline); every
        Attack is the registered button callback, and the presentation
        locks the next order until the clock passes 1020 ms. One atomic
        capture per mandatory column and one of the return to the stance.
        """
        import time as _time
        from unittest import mock
        real = _time.monotonic
        clock = [int(real() * 1000)]

        def fake():
            return clock[0] / 1000.0

        def pump(until, limit, advance=None):
            return self._clocked_pump(root, clock, real, until, limit,
                                      advance)

        frames, returns = data['frames'], data['returns']
        with mock.patch.object(_time, 'monotonic', fake):
            end.invoke()
            deadline = real() + 240
            while real() < deadline and ui.state.get('npc_turn') is not None:
                pump(lambda: True, 0.05, advance=7)
            self.assertIsNone(ui.state.get('npc_turn'))
            for number in range(1, 5):
                attack.invoke()
                record = ui.state.get('hero_attack')
                if number == 4:
                    # the refused attempt: no shot pose at all, now or
                    # after any later pump
                    self.assertIsNone(record)
                    for _ in range(5):
                        pump(lambda: True, 0.02, advance=7)
                        self.assertIsNone(ui.state.get('hero_attack'))
                    entry = self._atomic_frame(ctx, ground, ui)
                    data['refused'].append({'label': entry['label'],
                                            'entry': entry})
                    break
                self.assertIsNotNone(record, number)
                started = record['started']
                sk = ui.state.get('skirmish') or {}
                attempt = {
                    'attempt': number, 'started': started,
                    'vector': tuple(record['vector']),
                    'row': record['row'], 'mirrored': record['mirrored'],
                    'line': record['line'],
                    'events': [dict(ev) for ev in record['events']],
                    # both RNG streams after the action, for comparison
                    'rng': (sk['rng'].getstate()
                            if sk.get('rng') is not None else None),
                    'arm_rng': (sk['arm_rng'].getstate()
                                if sk.get('arm_rng') is not None else None),
                    'round': sk.get('round'), 'current': sk.get('current'),
                    'saved_cast': [tuple(e) if isinstance(e, (list, tuple))
                                   else e for e in
                                   ui.state.get('saved_cast') or ()],
                    'ap': None, 'ammo': None}
                for column in self.ATTACK_COLUMNS:
                    clock[0] = started + column * 85 + 10

                    def reached(column=column):
                        current = ui.state.get('hero_attack') or {}
                        return current.get('column') == column

                    self.assertTrue(pump(reached, 30), (number, column))
                    entry = self._atomic_frame(ctx, ground, ui)
                    self.assertEqual(entry['attack']['column'], column)
                    entry['attempt'] = number
                    entry['column'] = column
                    entry['set_elapsed'] = clock[0] - started
                    frames.append(entry)
                    if attempt['ap'] is None:
                        attempt['ap'] = entry['ap']
                        attempt['ammo'] = entry['ammo']
                clock[0] = started + 1020
                self.assertTrue(pump(
                    lambda: ui.state.get('hero_attack') is None, 30), number)
                entry = self._atomic_frame(ctx, ground, ui)
                entry['attempt'] = number
                returns.append(entry)
                data['attempts'].append(attempt)

    VICTORY_OFFSETS = (0, 425, 935, 1020, 1275)
    # the die row's opaque pixels after the fit at (706, 412), before any
    # overlap of the neighbours
    DIE_OPAQUE = [629, 667, 651, 658, 673, 707, 711, 725, 764, 716, 593,
                  527, 596, 622, 608, 611]

    def test_training_victory_through_the_hidden_viewer(self):
        # The victory route through the real hidden Tk 1280x720, no walk
        # click: Training ON, Attack x3, End turn, x3, End turn, x2. The
        # eighth shot is lethal: the fight is published, the hero shows its
        # row to 1020 and then the ordinary stance while Ilon's death keeps
        # running to 1360, and only then the snapshot is restored once.
        # The eighth attempt is captured at c0/c5/c11/c12/c15 plus the
        # frame after the restore, each as one shown frame (installed
        # PhotoImage by strict name, ImageTk.getimage, the bound compose
        # snapshot between two pumps).
        import json
        data = {'frames': [], 'after': None}
        def driver(ctx):
            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            root.update()
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            ctx['movement'] = ui.movement
            ctx['record']('training_on', root, ground)
            self._victory_route(root, ui, end, attack, ground, ctx, data)
        self._hidden_run(1280, 720, driver, [
            '--training-wear', '--training-walk', '--training-npc-walk',
            '--training-npc-attacks', '--training-hero-reactions',
            '--training-hero-attacks'])
        frames = data['frames']
        self.assertEqual([f['offset'] for f in frames],
                         list(self.VICTORY_OFFSETS))
        offsets = [f['offset'] for f in frames]
        records = [f['attack'] for f in frames]
        self.assertTrue(all(r.get('victory') for r in records))
        self.assertEqual([r['target_column'] for r in records],
                         [min(15, o // 85) for o in offsets])
        # the hero's own index ends at 1020; the death does not
        self.assertEqual([r['column'] for r in records],
                         [0, 5, 11, None, None])
        # one start for every capture: no second timer
        self.assertEqual(len({r['started'] for r in records}), 1)
        after = data['after']
        self.assertIsNone(after['attack'])
        self.assertFalse(after['training'])
        self.assertIn('Ilon down', after['label'])
        self.assertIn('hero LIFE 10', after['label'])
        self.assertEqual(after['saved_cast'][0], (80, 50, 38))

        import numpy as np
        from PIL import Image
        import training_wear
        from scene_render import _appearance_paks
        scripts, persons = _appearance_paks()
        wear = training_wear.wear_pak()
        entries = list(training_wear.TRAINED_WORN)
        out = self.ARTIFACTS / 'ilon-victory'
        out.mkdir(parents=True, exist_ok=True)
        import input_play as _ip
        base = _ip._lightmap_base(frames[0]['scene'])
        size = frames[0]['size']
        sx, sy = size[0] / 1024.0, size[1] / 768.0
        # the death frame of the route, on the installed size
        self.assertEqual(frames[0]['camera'], (176, 294))
        self.assertEqual((882 - 176, 706 - 294), (706, 412))
        self.assertEqual((706 - 104, 412 - 82), (602, 330))
        region = (max(int(np.floor(602 * sx)) - 8, 0),
                  max(int(np.floor(330 * sy)) - 8, 0),
                  min(int(np.ceil((602 + 148) * sx)) + 8, size[0]),
                  min(int(np.ceil((330 + 142) * sy)) + 8, size[1]))
        self.assertTrue(region[2] < size[0] and region[3] < size[1], region)
        manifest = []
        for frame in frames:
            manifest.append(self._check_victory_frame(
                frame, base, region, persons, scripts, wear, entries, out))
        block = {'region': list(region), 'frames': manifest,
                 'after': {'label': after['label'],
                           'saved_cast0': list(after['saved_cast'][0])},
                 'notes': [
                     'the die direction and pace are the PORT_ONLY model, '
                     'not native measurements',
                     'the opaque table is before the hero overlap; the '
                     'visible remains are listed separately']}
        (out / 'manifest.json').write_text(
            json.dumps(block, indent=1, default=str), encoding='utf-8')

    def test_victory_restore_and_fresh_battle_at_both_sizes(self):
        """Victory restores the snapshot exactly once, then plays again.

        The full eight-shot victory route (real Attack and End turn
        callbacks, clocked) at 1280x720 and 1440x1040. The restore of the
        pre-training snapshot is counted: exactly one. The final readout is
        kept through the death reaction, and a fresh Training ON from the
        restored state accepts a new world order.
        """
        import skirmish_ui
        flags = ('--training-wear', '--training-walk', '--training-npc-walk',
                 '--training-npc-attacks', '--training-hero-reactions',
                 '--training-hero-attacks')
        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                data = {'frames': [], 'after': None}
                restores = []

                def driver(ctx, data=data, restores=restores):
                    import time as _time
                    import tkinter
                    from unittest import mock
                    root = ctx['root']
                    training, end, attack, ground = ctx['find'](root)
                    root.update()
                    training.invoke()
                    root.update()
                    ui = ctx['captured'][-1]
                    ctx['movement'] = ui.movement
                    real = skirmish_ui._restore_training_snapshot

                    def counting(*a, **k):
                        restores.append(1)
                        return real(*a, **k)
                    skirmish_ui._restore_training_snapshot = counting
                    try:
                        self._victory_route(root, ui, end, attack, ground,
                                            ctx, data)
                    finally:
                        skirmish_ui._restore_training_snapshot = real
                    self.assertFalse(ui.training())
                    self.assertIn('Ilon down',
                                  str(ui.label.cget('text')))
                    # the restored state is inspectable again: the same map
                    # HUD hit opens the saved snapshot and closes cleanly
                    from ui_panel import scaled_point_in_rect
                    from viewer_layout import displayed_image_rect
                    photo = ctx['photo_by_name'][str(ground.cget('image'))]
                    display = (photo.width(), photo.height())
                    rect = displayed_image_rect(
                        (max(1, ground.winfo_width()),
                         max(1, ground.winfo_height())), display)
                    inside = (rect[0] + round(43 * display[0] / 1024),
                              rect[1] + round(649 * display[1] / 768))
                    self.assertTrue(scaled_point_in_rect(
                        (12, 639, 63, 21), inside[0] - rect[0],
                        inside[1] - rect[1], display, (1024, 768)))
                    created = []
                    real_top = tkinter.Toplevel

                    class HiddenTop(real_top):
                        def __init__(self, *a, **k):
                            super().__init__(*a, **k)
                            created.append(self)
                            self.withdraw()

                        def deiconify(self):
                            return None

                        def lift(self):
                            return None
                    with mock.patch.object(tkinter, 'Toplevel', HiddenTop):
                        ctx['click'](ground, *inside)
                        root.update()
                        self.assertEqual(len(created), 1)
                        self.assertFalse(created[0].winfo_ismapped())
                        created[0].destroy()
                    # a fresh battle from the restored state, real bindings
                    training.invoke()
                    root.update()
                    self.assertTrue(ui.training())
                    data['round_after_restore'] = ui.state['skirmish']['round']
                    view = widget_map_view(root, ui, ground)
                    xy = tuple(round(v) for v in view.world_to_widget(
                        (69 * 12 + 6, 86 * 9 + 4)))
                    ctx['click'](ground, *xy)
                    self.assertIsNotNone(ui.state.get('walk_command'))
                    stop = _time.monotonic() + 120
                    while _time.monotonic() < stop:
                        root.update()
                        if ui.state.get('walk_command') is None:
                            break
                        _time.sleep(0.002)
                    data['fresh'] = {
                        'walked': ui.state.get('walk_command') is None,
                        'cell': tuple(ui.movement.current_cell),
                        'round': ui.state['skirmish']['round'],
                        'ap': ui.movement.combat.ap}
                    self.assertEqual(data['fresh']['round'],
                                     data['round_after_restore'])

                self._hidden_run(width, height, driver, flags)
                self.assertEqual(len(restores), 1)
                self.assertFalse(data['after']['training'])
                self.assertTrue(data['fresh']['walked'])
                self.assertEqual(data['fresh']['cell'], (69, 86))
                self.assertLess(data['fresh']['ap'], 38)

    def _victory_route(self, root, ui, end, attack, ground, ctx, data):
        """Eight real Attack callbacks and two End turns, clocked.

        Every order waits for the previous command to finish; the eighth
        shot is captured on its own victory timeline. Only the model clock
        is replaced, never the real one.
        """
        import time as _time
        from unittest import mock
        real = _time.monotonic
        clock = [int(real() * 1000)]

        def fake():
            return clock[0] / 1000.0

        def pump(until, limit, advance=None):
            return self._clocked_pump(root, clock, real, until, limit,
                                      advance)

        shots = 0
        with mock.patch.object(_time, 'monotonic', fake):
            for round_no in range(3):
                for _n in range(3 if round_no < 2 else 2):
                    attack.invoke()
                    shots += 1
                    record = ui.state.get('hero_attack')
                    self.assertIsNotNone(record, shots)
                    started = record['started']
                    if shots < 8:
                        self.assertIsNone(record.get('victory'), shots)
                        clock[0] = started + 1020
                        self.assertTrue(pump(
                            lambda: ui.state.get('hero_attack') is None,
                            60), shots)
                        continue
                    self.assertTrue(record.get('victory'))
                    for offset in self.VICTORY_OFFSETS:
                        clock[0] = started + offset
                        target = min(15, offset // 85)

                        def reached(target=target):
                            current = ui.state.get('hero_attack') or {}
                            return current.get('target_column') == target

                        name0 = str(ground.cget('image'))
                        self.assertTrue(pump(reached, 30), offset)
                        # the repaint of the record's change is coalesced:
                        # wait for the INSTALLED image to change before the
                        # atomic read (the clock does not advance meanwhile)
                        pump(lambda: str(ground.cget('image')) != name0, 5)
                        entry = self._atomic_frame(ctx, ground, ui)
                        entry['offset'] = offset
                        data['frames'].append(entry)
                    clock[0] = started + 1360
                    self.assertTrue(pump(
                        lambda: ui.state.get('hero_attack') is None, 30))
                    entry = self._atomic_frame(ctx, ground, ui)
                    entry['column'] = None
                    entry['attempt'] = 8
                    data['after'] = entry
                if round_no < 2:
                    end.invoke()
                    deadline = real() + 240
                    while (real() < deadline
                           and ui.state.get('npc_turn') is not None):
                        pump(lambda: True, 0.05, advance=7)
                    self.assertIsNone(ui.state.get('npc_turn'))

    def test_victory_presentation_keeps_the_hover_stationary(self):
        """The lethal shot's presentation never revives the old target.

        The victory route of the pixel test runs again without any walk:
        three Attacks, End turn, three, End turn, two. Before the eighth
        shot the pointer is placed on a visible Ilon pixel (LIFE 19) and
        then never moves. On the publication (LIFE 0, ammo 721, hero LIFE
        10) and at c0, +1020, +1275, +1359, after +1360 and after a
        repeated refresh the same stationary pointer must show no
        crosshair, no LIFE preview and no promise of an available Attack
        while Ilon is not alive; a click during the presentation adds no
        attack and no route. After the end the snapshot is restored once,
        Training is OFF with the Ilon-down status kept, later ticks change
        nothing, and a repeated ON binds only the fresh battle.
        Every substitution is the model clock, restored by its context.
        """
        import json
        data = {'entries': [], 'after': {}, 're_on': {}}

        def driver(ctx):
            import time as _time
            from unittest import mock

            import skirmish_ui
            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            root.update()
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            ctx['movement'] = ui.movement
            hint = ui.state['skirmish_lmb_hint']
            real = _time.monotonic
            clock = [int(real() * 1000)]

            def fake():
                return clock[0] / 1000.0

            def pump(until, limit, advance=None):
                return self._clocked_pump(root, clock, real, until, limit,
                                          advance)

            def motion(point):
                ctx['send'](ground, '<Motion>', x=point[0], y=point[1])
                root.update()

            def entry(tag, extra=None):
                sk = ui.state.get('skirmish') or {}
                st = sk.get('state') or {}
                record = ui.state.get('hero_attack')
                row = {
                    'tag': tag, 'clock': clock[0],
                    'photo': str(ground.cget('image')),
                    'cursor': str(ground.cget('cursor')),
                    'hint': str(hint.cget('text')),
                    'attack_button': str(attack.cget('state')),
                    'training_button': str(training.cget('text')),
                    'label': str(ui.label.cget('text')),
                    'report': str(ui.state['skirmish_report_label']
                                  .cget('text')),
                    'ilon_alive': (st.get('alive') or {}).get('ilon'),
                    'ilon_life': (st.get('life') or {}).get('ilon'),
                    'hero_life': (st.get('life') or {}).get('hero'),
                    'ap': list((st.get('pools') or {}).get('hero') or ()),
                    'ammo': sum(n for _uid, n in
                                (st.get('ammo') or {}).get('hero') or ()),
                    'column': None if record is None
                    else record.get('target_column'),
                    'started': None if record is None else record['started'],
                    'victory': None if record is None
                    else bool(record.get('victory')),
                    'walk': ui.state.get('walk_command') is not None,
                    'route': list(ui.movement.route),
                    'saved_cast': [list(item) if isinstance(
                        item, (list, tuple)) else item
                        for item in (ui.state.get('saved_cast') or ())],
                    'snapshot': ui.state.get(
                        'skirmish_training_snapshot') is not None,
                }
                row.update(extra or {})
                data['entries'].append(row)
                return row

            def terminal(tag, during=False, finished=False):
                row = entry(tag)
                if finished:
                    self.assertIsNone(ui.state.get('hero_attack'), row)
                self.assertNotEqual(row['cursor'], 'crosshair', row)
                self.assertNotIn('LIFE', row['hint'], row)
                if during:
                    self.assertTrue(row['victory'], row)
                    self.assertFalse(row['ilon_alive'], row)
                    # The button cannot act without a living enemy: the
                    # hint must not promise it is available.
                    self.assertNotIn('stays available', row['hint'], row)
                    self.assertNotIn('use the Attack button',
                                     row['hint'], row)
                return row

            with mock.patch.object(_time, 'monotonic', fake):
                shots = 0
                hover = None
                old_points = set()
                for round_no in range(3):
                    for _n in range(3 if round_no < 2 else 2):
                        if shots == 7:
                            sk = ui.state['skirmish']
                            self.assertEqual(sk['state']['life']['ilon'], 19)
                            hover = self._lmb_visible_point(
                                ctx, ground, ui)
                            old_points = set(
                                self._lmb_available(ctx, ground, ui)[1])
                            motion(hover)
                            row = entry('hover before the eighth')
                            self.assertEqual(row['cursor'], 'crosshair',
                                             row)
                            self.assertIn('LIFE 19', row['hint'])
                        attack.invoke()
                        shots += 1
                        record = ui.state.get('hero_attack')
                        self.assertIsNotNone(record, shots)
                        started = record['started']
                        if shots < 8:
                            clock[0] = started + 1020
                            self.assertTrue(pump(
                                lambda: ui.state.get('hero_attack') is None,
                                60), shots)
                            continue
                        self.assertTrue(record.get('victory'))
                        # The pointer stays where it was: no Motion below.
                        name0 = str(ground.cget('image'))
                        for offset in (0, 1020, 1275, 1359):
                            clock[0] = started + offset
                            target = min(15, offset // 85)
                            if offset == 0:
                                eighth = ui.state.get('hero_attack')
                            self.assertTrue(pump(
                                lambda target=target: (
                                    ui.state.get('hero_attack') or {}
                                ).get('target_column') == target,
                                30), (offset,
                                      ui.state.get('hero_attack'),
                                      (eighth or {}).get('target_columns'),
                                      (eighth or {}).get(
                                          'reaction_refusals'),
                                      ui.state.get('training_wear_detail')))
                            # flush the pending repaint of the publication
                            pump(lambda: True, 0.02)
                            row = terminal('victory +%d' % offset,
                                           during=True)
                            self.assertEqual(row['ilon_life'], 0, row)
                            self.assertEqual(row['ammo'], 721, row)
                            self.assertEqual(row['hero_life'], 10, row)
                            # the route may drain on its own while the
                            # presentation runs; the click must add no
                            # attack, no walk, no AP and no ammo change
                            before = (row['started'], row['column'],
                                      row['ap'], row['ammo'], row['walk'])
                            ctx['click'](ground, *hover)
                            root.update()
                            after = entry('click at +%d' % offset)
                            self.assertEqual(
                                (after['started'], after['column'],
                                 after['ap'], after['ammo'],
                                 after['walk']),
                                before, after)
                        restores = []
                        real_restore = skirmish_ui._restore_training_snapshot

                        def counting_restore(state, movement, snap):
                            restores.append(1)
                            return real_restore(state, movement, snap)

                        restore_patch = mock.patch.object(
                            skirmish_ui, '_restore_training_snapshot',
                            counting_restore)
                        restore_patch.start()
                        self.addCleanup(restore_patch.stop)
                        clock[0] = started + 1360
                        self.assertTrue(pump(
                            lambda: ui.state.get('hero_attack') is None, 30))
                        row = terminal('after +1360', finished=True)
                        self.assertFalse(ui.state.get('skirmish_training'))
                        self.assertIn('Ilon down', row['label'])
                        self.assertEqual(row['saved_cast'][0],
                                         [80, 50, 38])
                        self.assertFalse(row['snapshot'])
                        # later ticks change nothing: one restore only
                        for _tick in range(3):
                            clock[0] += 500
                            pump(lambda: True, 0.02)
                        later = terminal('later ticks')
                        self.assertEqual(later['report'], row['report'])
                        self.assertEqual(later['saved_cast'],
                                         row['saved_cast'])
                        self.assertFalse(later['snapshot'])
                        # exactly one restore, no second one from old ticks
                        self.assertEqual(len(restores), 1)
                        ui.refresh()
                        root.update()
                        data['after'] = terminal('repeated refresh')
                        # A repeated ON is a fresh battle: the hover must
                        # carry its numbers, not the old mask's.
                        training.invoke()
                        root.update()
                        fresh = entry('training ON again')
                        self.assertTrue(ui.state.get('skirmish_training'))
                        self.assertNotEqual(fresh['photo'], data['after'][
                            'photo'])
                        new_point = self._lmb_visible_point(
                            ctx, ground, ui)
                        motion(new_point)
                        shown = entry('hover after ON again')
                        self.assertEqual(shown['cursor'], 'crosshair',
                                         shown)
                        # the hint carries the FRESH battle's LIFE, never
                        # the finished one's
                        self.assertIn('LIFE %d' % shown['ilon_life'],
                                      shown['hint'])
                        self.assertGreater(shown['ilon_life'], 50)
                        new_points = set(
                            self._lmb_available(ctx, ground, ui)[1])
                        stale = sorted(old_points - new_points)
                        data['re_on'] = {
                            'old_photo': data['after']['photo'],
                            'new_photo': shown['photo'],
                            'stale_candidates': len(stale)}
                        if stale:
                            motion(stale[0])
                            row = entry('old mask point after ON again')
                            self.assertNotEqual(row['cursor'], 'crosshair',
                                                row)
                        else:
                            data['re_on']['reason'] = (
                                'the standing pose is unchanged: no stale '
                                'geometry exists to distinguish')
                    if round_no < 2:
                        end.invoke()
                        deadline = real() + 240
                        while (real() < deadline
                               and ui.state.get('npc_turn') is not None):
                            pump(lambda: True, 0.05, advance=7)
                        self.assertIsNone(ui.state.get('npc_turn'))

        self._hidden_run(1280, 720, driver, (
            '--training-wear', '--training-walk',
            '--training-npc-walk', '--training-npc-attacks',
            '--training-hero-reactions', '--training-hero-attacks'))
        out = os.path.join('runs', 'training-wear-hidden', 'target-hover')
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'victory-presentation.json'), 'w',
                  encoding='utf-8') as handle:
            json.dump(data, handle, ensure_ascii=False, indent=1,
                      default=str)

    def test_two_victories_share_the_body_cache(self):
        """Two victories in one process: the second die uses the cache.

        The victory route runs twice in one hidden Viewer through OFF/ON.
        A counter around participant_body.resolve_participant_reaction
        proves that the first run resolves die c0 and the second one is
        answered by the shared per-archive cache, while both records carry
        the declared 16 columns at publication (no compositor write).
        Each run restores exactly once and leaves no crosshair.
        """
        import json
        data = {'runs': []}

        def driver(ctx):
            from unittest import mock
            import skirmish_ui
            import participant_body

            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            root.update()
            # A cold start for the cache proof: this is the shared
            # per-archive body cache (a cache, not battle state) and this
            # run repopulates it; without this an earlier victory test in
            # the same process would already have answered run 1.
            # The hidden run executes replay.input_play: bind that exact
            # module, never a second top-level copy with its own caches.
            import replay.input_play as _ip
            _ip._PARTICIPANT_BODIES_CACHE.clear()
            real_resolve = participant_body.resolve_participant_reaction
            real_restore = skirmish_ui._restore_training_snapshot
            for index in (1, 2):
                calls = []
                restores = []

                def counting_resolve(*a, **k):
                    calls.append((a[6], k.get('anim')))
                    return real_resolve(*a, **k)

                def counting_restore(state, movement, snap):
                    restores.append(1)
                    return real_restore(state, movement, snap)

                run = {'frames': []}
                with mock.patch.object(participant_body,
                                       'resolve_participant_reaction',
                                       counting_resolve), \
                        mock.patch.object(skirmish_ui,
                                          '_restore_training_snapshot',
                                          counting_restore):
                    training.invoke()
                    root.update()
                    ui = ctx['captured'][-1]
                    ctx['movement'] = ui.movement
                    self.assertTrue(ui.training())
                    self._victory_route(root, ui, end, attack, ground, ctx,
                                        run)
                frames = run['frames']
                self.assertTrue(frames)
                published = frames[0]['attack']
                self.assertTrue(published.get('victory'))
                self.assertEqual(published.get('target_columns'), 16)
                self.assertIsNone(run['after']['attack'])
                self.assertFalse(run['after']['training'])
                self.assertNotEqual(str(ground.cget('cursor')), 'crosshair')
                data['runs'].append({
                    'run': index,
                    'die_columns': sorted({c[0] for c in calls
                                           if c[1] == 'die'}),
                    'frame0_ilon': [b.get('action')
                                    for b in frames[0]['bodies']
                                    if b.get('actor') == 'ilon'],
                    'restores': len(restores),
                    'target_columns': published.get('target_columns'),
                    'frames': len(frames)})
            # the first run resolves die c0; the second one is answered
            # by the shared body cache, so it never resolves it again
            self.assertIn(0, data['runs'][0]['die_columns'], data)
            self.assertNotIn(0, data['runs'][1]['die_columns'], data['runs'])
            for run in data['runs']:
                self.assertEqual(run['restores'], 1, run)

        self._hidden_run(1280, 720, driver, (
            '--training-wear', '--training-walk',
            '--training-npc-walk', '--training-npc-attacks',
            '--training-hero-reactions', '--training-hero-attacks'))
        out = os.path.join('runs', 'training-wear-hidden', 'victory-clock')
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'two-victories.json'), 'w',
                  encoding='utf-8') as handle:
            json.dump(data, handle, ensure_ascii=False, indent=1, default=str)

    def _lmb_available(self, ctx, ground, ui):
        """The display pixels of the installed frame where the enemy is
        visible, computed independently (raw layers, my own sort)."""
        name = str(ground.cget('image'))
        if ctx['snap_by_name'][name]['camera'] is None:
            ui.refresh()
            ground.update_idletasks()
            name = str(ground.cget('image'))
        self.assertIsNotNone(ctx['snap_by_name'][name]['camera'], name)
        return (ctx['snap_by_name'][name],
                self._lmb_points_for(
                    ctx['snap_by_name'][name], ui,
                    ctx['photo_by_name'][name]))

    WORLD_SIZE = (1024, 768)

    def _world_alpha_layer(self, image, world, anchor):
        """The opaque pixels of one drawn layer on the 1024x768 grid."""
        import numpy as np
        width, height = self.WORLD_SIZE
        layer = np.zeros((height, width), dtype=bool)
        arr = np.asarray(image)
        x0 = int(round(world[0])) - anchor[0]
        y0 = int(round(world[1])) - anchor[1]
        xs = slice(max(0, x0), min(width, x0 + arr.shape[1]))
        ys = slice(max(0, y0), min(height, y0 + arr.shape[0]))
        ax = xs.start - x0
        ay = ys.start - y0
        layer[ys, xs] = arr[ay:ay + (ys.stop - ys.start),
                            ax:ax + (xs.stop - xs.start), 3] > 0
        return layer

    def _display_points(self, layer, camera, frame_size, displayed):
        """The display pixels whose source pixel is in `layer`.

        PIL NEAREST samples the source at int((x + 0.5) * src / dst):
        the centre of each destination pixel, truncated (measured on
        the real 1024->629 downscale). The display set is built with
        exactly that inverse, never a float fit factor.
        """
        import numpy as np
        sx = ((np.arange(displayed[0]) + 0.5) * frame_size[0]
              / displayed[0]).astype(int)
        sy = ((np.arange(displayed[1]) + 0.5) * frame_size[1]
              / displayed[1]).astype(int)
        wx = sx + camera[0]
        wy = sy + camera[1]
        ok_x = (wx >= 0) & (wx < layer.shape[1])
        ok_y = (wy >= 0) & (wy < layer.shape[0])
        sub = np.zeros((len(sy), len(sx)), dtype=bool)
        sub[np.ix_(ok_y, ok_x)] = layer[np.ix_(wy[ok_y], wx[ok_x])]
        return {(int(x), int(y)) for y, x in np.argwhere(sub)}

    def _lmb_points_for(self, snap, ui, photo):
        camera = snap['camera']
        target = next(b for b in snap['bodies'] if b['actor'] == 'ilon')
        available = self._world_alpha_layer(
            target['frame'], target['world_position'], target['anchor'])
        front = [{
            'y': int(round(b['world_position'][1])),
            'layer': self._world_alpha_layer(
                b['frame'], b['world_position'], b['anchor'])}
            for b in snap['bodies'] if b is not target]
        hero = snap['sprite']
        hero_anchor = snap['player_anchor'] or (hero.width // 2,
                                               hero.height)
        front.append({'y': int(round(snap['player_xy'][1])),
                      'layer': self._world_alpha_layer(
                          hero, snap['player_xy'], hero_anchor)})
        targets_y = int(round(target['world_position'][1]))
        for person in front:
            if person['y'] > targets_y:
                available &= ~person['layer']
        frame_size = tuple(ui.movement.scenario['frame_size'])
        displayed = (photo.width(), photo.height())
        return self._display_points(available, camera, frame_size,
                                    displayed)

    def _lmb_visible_point(self, ctx, ground, ui, block=7):
        """A fully visible block of the enemy body, in widget coordinates."""
        snap, points = self._lmb_available(ctx, ground, ui)
        for dx, dy in sorted(points, key=lambda q: (q[1], q[0])):
            if all((dx + u, dy + v) in points
                   for v in range(block) for u in range(block)):
                return dx, dy
        self.fail('no fully visible target block')

    def test_lmb_attack_on_the_visible_enemy(self):
        """LMB on a visible enemy body is ONE Attack, the same path as the
        button, and never a walk.

        Red first: without the flag the same click starts a walk. With it
        the first-turn direct click gives hit 20, Ilon LIFE 79, AP 26,
        ammo 728 and keeps the hero at (73,81); a second click during the
        presentation adds nothing. The route (ground click to (69,86),
        End turn, four attacks) is then replayed twice - once by clicks on
        the independently computed visible body, once by the Attack
        button - and every recorded field is compared action by action.
        """
        from unittest.mock import patch
        import combat_sim

        hover_seen = []

        def scenario(ctx, mode, route):
            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            ctx['movement'] = ui.movement
            records = []
            actions = []
            real_action = combat_sim.skirmish_action

            def spy(sk, *args, **kwargs):
                out = real_action(sk, *args, **kwargs)
                actions.append([dict(ev) for ev in out])
                return out

            def pump_until(predicate, timeout=30):
                import time as _time
                limit = _time.perf_counter() + timeout
                while not predicate():
                    root.update()
                    self.assertLess(_time.perf_counter(), limit)

            def idle():
                return (ui.state.get('hero_attack') is None
                        and ui.state.get('npc_turn') is None
                        and ui.state.get('walk_command') is None)

            def record(tag):
                import re
                sk = ui.state.get('skirmish') or {}
                st = sk.get('state') or {}
                records.append({
                    'tag': tag,
                    'actions': len(actions),
                    # the wear stance column is a wall-clock phase: a
                    # presentation token, never a battle-model value
                    'line': re.sub(
                        r'\br\d+c\d+\b', 'rXcX',
                        ui.state['skirmish_report_label'].cget('text')),
                    'rng': sk['rng'].getstate(),
                    'arm_rng': sk['arm_rng'].getstate(),
                    'ammo': [[u, n] for u, n in
                             st.get('ammo', {}).get('hero', ())],
                    'saved_cast': repr(ui.state.get('saved_cast')),
                    'pools': {k: list(v)
                              for k, v in (st.get('pools') or {}).items()},
                    'life': dict(st.get('life') or {}),
                    'actor': sk.get('current'),
                    'round': sk.get('round'),
                    'positions': {k: tuple(v) for k, v in
                                  (st.get('positions') or {}).items()},
                    'route': tuple(tuple(c) for c in
                                   (ui.movement.route or ())),
                    'occupancy': tuple(ui.movement.route_world.occupancy
                                       or ()),
                    'hero_cell': tuple(ui.movement.current_cell),
                    'hero_world': tuple(
                        ui.movement.controlled.world_position),
                })

            def act():
                if mode == 'click':
                    x, y = self._lmb_visible_point(ctx, ground, ui)
                    ctx['click'](ground, x, y)
                elif mode == 'hoverclick':
                    # the preview is observed first, then the same click
                    x, y = self._lmb_visible_point(ctx, ground, ui)
                    ctx['send'](ground, '<Motion>', x=x, y=y)
                    root.update()
                    hover = (str(ground.cget('cursor')),
                             str(ui.state['skirmish_lmb_hint'].cget(
                                 'text')))
                    hover_seen.append(hover)
                    self.assertIn('LMB Ilon', hover[1])
                    ctx['click'](ground, x, y)
                else:
                    attack.invoke()
                root.update()

            with patch.object(combat_sim, 'skirmish_action', spy):
                if route == 'first':
                    act()
                    before = len(actions)
                    x, y = self._lmb_visible_point(ctx, ground, ui)
                    ctx['click'](ground, x, y)
                    self.assertEqual(len(actions), before)
                    pump_until(idle)
                    record('first attack')
                    self.assertEqual(len(actions), 1)
                    return records
                # the documented route: walk first, then four attacks
                view = widget_map_view(root, ui, ground)
                gx, gy = view.world_to_widget((834, 778))
                ctx['click'](ground, round(gx), round(gy))
                pump_until(lambda: ui.state.get('walk_command') is None)
                self.assertEqual(tuple(ui.movement.current_cell), (69, 86))
                record('walk')
                end.invoke()
                pump_until(lambda: (ui.state.get('npc_turn') is None
                                    and ui.state.get('hero_attack') is None))
                record('end turn')
                for index in range(4):
                    act()
                    pump_until(idle)
                    record('route attack %d' % (index + 1))
                # Debug is a diagnostic layer, never a target source
                import tkinter as _tk
                toggle = next(w for w in ctx['widgets'](root)
                              if isinstance(w, _tk.Button)
                              and str(w.cget('text')).startswith(
                                  'Debug layer'))
                toggle.invoke()
                act()
                pump_until(idle)
                record('attack debug on')
                toggle.invoke()
                root.update()
                # pan away: the old place must not attack any more
                _name_old = str(ground.cget('image'))
                old_points = self._lmb_points_for(
                    ctx['snap_by_name'][_name_old], ui,
                    ctx['photo_by_name'][_name_old])
                next(w for w in ctx['widgets'](root)
                     if isinstance(w, _tk.Button)
                     and str(w.cget('text')) == 'Pan view left').invoke()
                root.update()
                _name_new = str(ground.cget('image'))
                new_points = self._lmb_points_for(
                    ctx['snap_by_name'][_name_new], ui,
                    ctx['photo_by_name'][_name_new])
                only_old = sorted(old_points - new_points)
                self.assertTrue(only_old)
                ap_before = ui.state['skirmish']['state']['pools']['hero'][1]
                ctx['click'](ground, only_old[0][0], only_old[0][1])
                self.assertIsNone(ui.state.get('hero_attack'))
                self.assertEqual(
                    ui.state['skirmish']['state']['pools']['hero'][1],
                    ap_before)
                next(w for w in ctx['widgets'](root)
                     if isinstance(w, _tk.Button)
                     and str(w.cget('text')) == 'Pan view right').invoke()
                root.update()
                # OFF then ON: the mask is rebuilt for the new training
                training.invoke()
                training.invoke()
                root.update()
                act()
                pump_until(idle)
                record('attack after off/on')
            return records

        def run(route, mode, flags, size=(1280, 720)):
            box = {}

            def driver(ctx):
                box['records'] = scenario(ctx, mode, route)
            self._hidden_run(
                size[0], size[1], driver,
                ['--training-wear', '--training-walk', '--training-npc-walk',
                 '--training-npc-attacks', '--training-hero-reactions']
                + (['--training-hero-attacks'] if flags else []))
            return box['records']

        first = run('first', 'click', True)
        second = run('first', 'click', True, size=(1440, 1040))
        self.assertEqual(first[0]['life']['ilon'], 79)
        self.assertEqual(first[0]['pools']['hero'][1], 26)
        self.assertEqual(sum(n for _u, n in first[0]['ammo']), 728)
        self.assertEqual(first[0]['hero_cell'], (73, 81))
        self.assertEqual(second[0]['life']['ilon'], 79)
        self.assertEqual(second[0]['pools']['hero'][1], 26)
        self.assertEqual(sum(n for _u, n in second[0]['ammo']), 728)
        clicks = run('route', 'click', True)
        buttons = run('route', 'button', True)
        self.assertEqual(clicks, buttons)
        # the same route with a hover before every click: the preview
        # reads and draws nothing that the battle could observe
        hovers = run('route', 'hoverclick', True)
        self.assertEqual(len(hovers), len(clicks))
        for with_hover, plain in zip(hovers, clicks):
            self.assertEqual(with_hover['tag'], plain['tag'])
            for key, value in plain.items():
                if key == 'tag':
                    continue
                self.assertEqual(with_hover[key], value,
                                 (with_hover['tag'], key))
        # the preview itself: available first, and the no-AP attempt
        # that follows the third shot is shown as unavailable
        self.assertEqual(hover_seen[0][0], 'crosshair')
        self.assertTrue(any(cursor == 'X_cursor'
                            and 'AP 2 < shot 12' in line
                            for cursor, line in hover_seen), hover_seen)
        later = [r for r in clicks if r['tag'].startswith('route attack ')]
        self.assertEqual([r['pools']['hero'][1] for r in later], [26, 14, 2, 2])
        self.assertEqual([sum(n for _u, n in r['ammo']) for r in later],
                         [728, 727, 726, 726])
        self.assertEqual([r['life']['ilon'] for r in later], [99, 99, 79, 79])
        # the red control: without the flag the same click walks
        red = {}
        def red_driver(ctx):
            root = ctx['root']
            training, _end, _attack, ground = ctx['find'](root)
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            ctx['movement'] = ui.movement
            x, y = self._lmb_visible_point(ctx, ground, ui)
            ctx['click'](ground, x, y)
            root.update()
            red.update({'hero_attack': ui.state.get('hero_attack'),
                        'walk': ui.state.get('walk_command')})
        self._hidden_run(
            1280, 720, red_driver,
            ['--training-wear', '--training-walk', '--training-npc-walk',
             '--training-npc-attacks', '--training-hero-reactions'])
        self.assertIsNone(red['hero_attack'])
        self.assertIsNotNone(red['walk'])

    def test_wide_frame_identity_rejects_a_hero_substitution(self):
        """Same hero -> same frame; another pose or support -> different."""
        import numpy as np
        from PIL import Image
        base = Image.new('RGBA', (1024, 720), (10, 20, 30, 255))
        body = np.zeros((8, 8, 4), dtype=np.uint8)
        body[2:6, 2:6] = (200, 100, 50, 255)
        hero = np.zeros((6, 6, 4), dtype=np.uint8)
        hero[1:5, 1:5] = (250, 250, 250, 255)
        other = np.zeros((6, 6, 4), dtype=np.uint8)
        other[2:4, 2:4] = (250, 250, 250, 255)
        frame = {
            'bodies': [{'frame': Image.fromarray(body, 'RGBA'),
                        'world_position': (350, 300), 'anchor': (2, 2)}],
            'camera': (0, 0), 'player': (300, 300), 'support': (300, 300),
            'size': (629, 472), 'save': None, 'worn': None}
        cells = [('base', hero, 0, 0)]

        def render(hero_cells, ax):
            return self._wide_frame(
                frame, base, None, None, (0, 0, 629, 472), row=0, ax=ax,
                ay=3, action='x', cells=hero_cells,
                ilon=((350, 300), Image.fromarray(body, 'RGBA'),
                      (2, 2)))[0][1].tobytes()

        first = render(cells, 3)
        self.assertEqual(first, render(cells, 3))
        self.assertNotEqual(first, render([('base', other, 0, 0)], 3))
        self.assertNotEqual(first, render(cells, 4))

    def test_lmb_hover_feedback_before_the_click(self):
        """Hovering a visible enemy pixel previews the shot before it.

        Red control first: with the preview disabled the same hover shows
        nothing, so the test observes the feedback itself. Available shows
        the target, its LIFE, remaining AP with the shot cost and the ammo
        on the existing LMB hint line; unavailable shows a distinct
        cursor and the concrete reason; transparent, hero-covered,
        Zemfira-only, ground and HUD points, a pan away and a Leave all
        keep the old routing. The answer follows the battle on a
        STATIONARY pointer (busy -> available, OFF/ON) and 200 motions
        with a frozen clock rebuild nothing and change no state.
        """
        from unittest.mock import patch
        import json
        import os
        import time as _time
        import tkinter.font
        import combat_sim
        import skirmish_ui

        def driver(ctx, size_mode):
            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            send = ctx['send']
            entries = []
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            ctx['movement'] = ui.movement
            hint = ui.state['skirmish_lmb_hint']
            default_cursor = str(ground.cget('cursor'))

            def current():
                return self._lmb_available(ctx, ground, ui)

            def motion(px, py):


                send(ground, '<Motion>', x=px, y=py)
                root.update()

            def idle():
                return (ui.state.get('hero_attack') is None
                        and ui.state.get('npc_turn') is None
                        and ui.state.get('walk_command') is None)

            def text():
                return str(hint.cget('text'))

            def cursor():
                return str(ground.cget('cursor'))

            def entry(tag, extra=None):
                row = {'tag': tag, 'cursor': cursor(), 'hint': text(),
                       'image': str(ground.cget('image'))}
                row.update(extra or {})
                entries.append(row)
                return row

            def visible_point():
                snap, points = current()
                return self._lmb_visible_point(ctx, ground, ui), points

            point, points = visible_point()
            x, y = point
            main_text = str(ui.label.cget('text'))
            report_text = str(ui.state['skirmish_report_label'].cget('text'))

            # -- red control: no preview path, no feedback -----------------
            with patch.object(skirmish_ui.SkirmishUI, 'attack_preview',
                              lambda self: None):
                motion(x, y)
                entry('red control (preview disabled)')
                self.assertNotEqual(cursor(), 'crosshair')
            motion(x + 2, y)
            motion(x, y)

            # -- available body pixel -------------------------------------
            row = entry('available')
            self.assertEqual(cursor(), 'crosshair', row)
            line = text()
            self.assertIn('LMB Ilon LIFE', line)
            self.assertIn('AP', line)
            self.assertIn('ammo', line)
            self.assertIn('shot', line)
            self.assertNotIn('hit', line.lower())
            font = tkinter.font.Font(root, font=hint.cget('font'))
            self.assertLessEqual(font.measure(line), hint.winfo_width(),
                                 'the hint must fit the real widget')
            self.assertEqual(str(ui.label.cget('text')), main_text)
            self.assertEqual(
                str(ui.state['skirmish_report_label'].cget('text')),
                report_text)
            row['fits'] = font.measure(line)
            row['width'] = hint.winfo_width()

            # -- transparent edge -----------------------------------------
            edge = next(p for p in ((x - 1, y), (x, y - 1), (x + 1, y),
                                    (x, y + 1)) if p not in points)
            motion(*edge)
            entry('transparent edge')
            self.assertNotEqual(cursor(), 'crosshair')

            # -- a target pixel covered by a front body ------------------
            snap, points = current()
            frame_size = tuple(ui.movement.scenario['frame_size'])
            photo = ctx['photo_by_name'][str(ground.cget('image'))]
            displayed = (photo.width(), photo.height())
            hero = snap['sprite']
            hero_anchor = snap['player_anchor'] or (hero.width // 2,
                                                   hero.height)
            hero_set = self._display_points(
                self._world_alpha_layer(hero, snap['player_xy'],
                                        hero_anchor),
                snap['camera'], frame_size, displayed)
            ilon = next(b for b in snap['bodies'] if b['actor'] == 'ilon')
            ilon_display = self._display_points(
                self._world_alpha_layer(ilon['frame'], ilon['world_position'],
                                        ilon['anchor']),
                snap['camera'], frame_size, displayed)
            covered = sorted(ilon_display - points)
            self.assertTrue(covered, 'nothing covers the target body')
            motion(*covered[0])
            entry('covered pixel',
                  {'by_hero': covered[0] in hero_set})
            self.assertNotEqual(cursor(), 'crosshair')

            # -- a Zemfira-only pixel -------------------------------------
            zem = next(b for b in snap['bodies'] if b['actor'] == 'zem')
            zem_set = self._display_points(
                self._world_alpha_layer(zem['frame'], zem['world_position'],
                                        zem['anchor']),
                snap['camera'], frame_size, displayed)
            only_zem = sorted(zem_set - points)
            self.assertTrue(only_zem, 'no Zemfira-only pixel')
            motion(*only_zem[0])
            entry('zemfira')
            self.assertNotEqual(cursor(), 'crosshair')

            # -- ground and outside the image ------------------------------
            ground_point = next(
                (px, py) for py in range(displayed[1] - 1, 0, -17)
                for px in range(1, displayed[0], 17)
                if (px, py) not in points | hero_set | zem_set)
            motion(*ground_point)
            entry('ground')
            self.assertNotEqual(cursor(), 'crosshair')

            # -- Leave restores the cursor and the ordinary hint ----------
            send(ground, '<Leave>')
            root.update()
            entry('leave')
            self.assertEqual(cursor(), default_cursor)
            self.assertNotIn('LMB Ilon', text())

            # -- pan away: the old place is no longer a target ------------
            old_points = set(points)
            pan_left = next(w for w in ctx['widgets'](root)
                            if isinstance(w, tkinter.Button)
                            and str(w.cget('text')) == 'Pan view left')
            pan_right = next(w for w in ctx['widgets'](root)
                             if isinstance(w, tkinter.Button)
                             and str(w.cget('text')) == 'Pan view right')
            pan_left.invoke()
            root.update()
            _snap2, points2 = current()
            only_old = sorted(old_points - points2)
            self.assertTrue(only_old)
            motion(*only_old[0])
            entry('old place after pan')
            self.assertNotEqual(cursor(), 'crosshair')
            pan_right.invoke()
            root.update()

            # -- Debug ON is a diagnostic layer, not a target source -----
            debug = next(w for w in ctx['widgets'](root)
                         if isinstance(w, tkinter.Button)
                         and str(w.cget('text')).startswith('Debug layer'))
            debug.invoke()
            root.update()
            point, _points = visible_point()
            motion(*point)
            entry('debug on')
            self.assertEqual(cursor(), 'crosshair')
            debug.invoke()
            root.update()

            # -- 200 motions, frozen clock: nothing is rebuilt ------------
            import replay.input_play as ip_module
            point, points = visible_point()
            x, y = point
            composes = []
            real_compose = ip_module.compose
            sk = ui.state['skirmish']

            def counting_compose(*a, **k):
                composes.append(1)
                return real_compose(*a, **k)

            image_name = str(ground.cget('image'))
            before = (sk['rng'].getstate(), sk['arm_rng'].getstate(),
                      dict(sk['state']['pools']),
                      tuple(ui.movement.route),
                      tuple(ui.movement.current_cell))
            crosshairs = 0
            with patch.object(ip_module, 'compose',
                              counting_compose), patch(
                                  'time.monotonic', return_value=123.0):
                for index in range(200):
                    px = x - 15 + (index % 40)
                    py = y + ((index // 40) % 3) - 1
                    motion(px, py)
                    want = (px, py) in points
                    self.assertEqual(cursor() == 'crosshair', want,
                                     (index, px, py))
                    crosshairs += int(want)
            after = (sk['rng'].getstate(), sk['arm_rng'].getstate(),
                     dict(sk['state']['pools']),
                     tuple(ui.movement.route),
                     tuple(ui.movement.current_cell))
            self.assertGreater(crosshairs, 0)
            self.assertLess(crosshairs, 200)
            self.assertEqual(composes, [])
            self.assertEqual(str(ground.cget('image')), image_name)
            self.assertEqual(before, after)
            entries.append({'tag': 'motion series', 'n': 200,
                            'crosshair': crosshairs,
                            'composes': len(composes)})

            # -- busy -> available on a stationary pointer ---------------
            actions = []
            real_action = combat_sim.skirmish_action

            def spy(model, *args, **kwargs):
                out = real_action(model, *args, **kwargs)
                actions.append([dict(ev) for ev in out])
                return out

            point, _points = visible_point()
            motion(*point)
            with patch.object(combat_sim, 'skirmish_action', spy):
                ctx['click'](ground, *point)
                root.update()
                self.assertIsNotNone(ui.state.get('hero_attack'))
                ap_busy = sk['state']['pools']['hero'][1]
                entry('busy after the click')
                self.assertNotEqual(cursor(), 'crosshair')
                _snap, points_busy = current()
                if point in points_busy:
                    # still a target pixel: the reason is the feedback
                    self.assertIn('no shot now', text())
                    self.assertIn('hero attack in progress', text())
                else:
                    # the body moved out from under the pointer
                    self.assertNotIn('LMB Ilon LIFE', text())
                # a click during the presentation adds nothing
                before_actions = len(actions)
                ctx['click'](ground, *point)
                root.update()
                self.assertEqual(len(actions), before_actions)
                self.assertEqual(sk['state']['pools']['hero'][1], ap_busy)
                limit = _time.perf_counter() + 60
                while not idle():
                    root.update()
                    self.assertLess(_time.perf_counter(), limit)
                root.update()
            entry('after the presentation without a new motion')
            remembered = ui.state.get('lmb_hover_point')
            self.assertIsNotNone(remembered)
            _snap, points_now = current()
            self.assertEqual(cursor() == 'crosshair',
                             remembered in points_now)
            if remembered in points_now:
                self.assertIn('LMB Ilon LIFE', text())

            # -- second attack, then a refused click is consumed ---------
            point, points = visible_point()
            for candidate in sorted(points):
                motion(*candidate)
                if cursor() == 'crosshair':
                    point = candidate
                    break
            self.assertEqual(cursor(), 'crosshair')
            ctx['click'](ground, *point)
            root.update()
            limit = _time.perf_counter() + 60
            while not idle():
                root.update()
                self.assertLess(_time.perf_counter(), limit)
            root.update()
            self.assertEqual(sk['state']['pools']['hero'][1], 14)
            # one more shot spends the rest: 14 -> 2
            point, points = visible_point()
            for candidate in sorted(points):
                motion(*candidate)
                if cursor() == 'crosshair':
                    point = candidate
                    break
            ctx['click'](ground, *point)
            root.update()
            limit = _time.perf_counter() + 60
            while not idle():
                root.update()
                self.assertLess(_time.perf_counter(), limit)
            root.update()
            self.assertEqual(sk['state']['pools']['hero'][1], 2)
            motion(*point)
            entry('not enough AP')
            self.assertNotEqual(cursor(), 'crosshair')
            self.assertIn('no shot - AP 2 < shot 12', text())
            route_before = tuple(ui.movement.route)
            ap_before = sk['state']['pools']['hero'][1]
            ammo_before = sum(n for _u, n in sk['state']['ammo']['hero'])
            ctx['click'](ground, *point)
            root.update()
            entry('refused click')
            self.assertEqual(sk['state']['pools']['hero'][1], ap_before)
            self.assertEqual(
                sum(n for _u, n in sk['state']['ammo']['hero']), ammo_before)
            self.assertIsNone(ui.state.get('walk_command'))
            self.assertEqual(tuple(ui.movement.route), route_before)

            # -- discard: the training ends, no target survives -----------
            point, _points = visible_point()
            motion(*point)
            self.assertIn('LMB Ilon', text())
            ui.discard('test discard')
            root.update()

            entry('after discard')
            self.assertNotEqual(cursor(), 'crosshair')
            self.assertNotIn('LMB Ilon LIFE', text())
            training.invoke()
            root.update()
            sk = ui.state['skirmish']

            # -- OFF then ON: the hint drops and comes back -------------
            if ui.state.get('skirmish_training'):
                training.invoke()
                root.update()
            entry('training off')
            # outside the active training: no target preview, no cursor
            self.assertNotIn('LMB Ilon LIFE', text())
            self.assertEqual(cursor(), default_cursor)
            training.invoke()
            root.update()
            entry('training on')
            point, _points = visible_point()
            motion(*point)
            self.assertIn('LMB Ilon', text())
            return entries, (displayed, frame_size)

        # old path without the flag: the hover adds nothing
        def no_flag_driver(ctx):
            root = ctx['root']
            training, _end, _attack, ground = ctx['find'](root)
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            ctx['movement'] = ui.movement
            x, y = self._lmb_visible_point(ctx, ground, ui)
            default = str(ground.cget('cursor'))
            if str(ground.bind('<Motion>')):
                ctx['send'](ground, '<Motion>', x=x, y=y)
                root.update()
            self.assertEqual(str(ground.cget('cursor')), default)
            self.assertEqual(
                str(ui.state['skirmish_lmb_hint'].cget('text')), '')

        self._hidden_run(1280, 720, no_flag_driver, launch=(
            '--training-wear', '--training-walk',
            '--training-npc-walk', '--training-npc-attacks',
            '--training-hero-reactions'))

        for width, height in ((1280, 720), (1440, 1040)):
            entries, sizes = [], None
            box = {}

            def wrapped(ctx, width=width, height=height):
                rows, sizes = driver(ctx, (width, height))
                box['rows'] = rows
                box['sizes'] = sizes

            self._hidden_run(width, height, wrapped, launch=(
                '--training-wear', '--training-walk',
                '--training-npc-walk', '--training-npc-attacks',
                '--training-hero-reactions', '--training-hero-attacks'))
            out = os.path.join('runs', 'training-wear-hidden', 'target-hover')
            os.makedirs(out, exist_ok=True)
            with open(os.path.join(out, 'manifest-%dx%d.json'
                                   % (width, height)), 'w',
                      encoding='utf-8') as handle:
                json.dump({'window': [width, height],
                           'displayed': list(box['sizes'][0]),
                           'frame': list(box['sizes'][1]),
                           'entries': box['rows']}, handle,
                          ensure_ascii=False, indent=1)

    def test_hud_takes_priority_over_the_body(self):
        """An opaque static-HUD pixel refuses the LMB aim under it.

        The RL_5 run draws the static GPanel HUD over the world, but the
        admitted inventory/journal rectangles are built only for l1_3, so
        the surface check has no rectangle to refuse in RL_5. The test
        reads the ACTUAL values of this run by pointed observation: the
        HUD layer and the frame size at the real overlay call, the
        installed PhotoImage's size and the label-derived image rectangle.
        The HUD's opaque display pixels are computed with the exact
        inverse of BOTH NEAREST stages (HUD->frame, frame->display) and
        cross-checked against the installed PhotoImage pixel.
        The enemy body is brought under the panel by panorama (the point
        stays a visible body pixel: the mask is built before the overlay),
        the pointer moves from an available Ilon pixel to that point
        through the registered Tcl binding WITHOUT Leave, and the LMB must
        keep the HUD priority: no crosshair, no LIFE preview, no attack
        and no walk. The control disables only the HUD-opacity check for
        the same point and mask: the aim appears, so the refusal is
        attributable to the covering surface, not to the mask. Transparent
        HUD-band pixels are not refused by the check as a whole band.
        """
        import json
        data = {'entries': [], 'notes': [
            'the HUD surface is the installed static layer; the overlap '
            'is natural (Pan view up), not synthetic',
            'the mutation control disables only the HUD-opacity helper']}

        def driver(ctx):
            import time as _time
            import tkinter
            from unittest import mock
            import numpy as np
            from PIL import ImageTk
            import replay.input_play as ip
            from viewer_layout import displayed_image_rect

            root = ctx['root']
            training, _end, _attack, ground = ctx['find'](root)
            hint = None
            real_overlay = ip._overlay_static_hud
            overlays = []
            layer_box = {}

            def recording_overlay(frame, hud_layer):
                overlays.append({'frame': tuple(frame.size),
                                 'hud': (None if hud_layer is None
                                         else tuple(hud_layer.size))})
                layer_box['layer'] = hud_layer
                return real_overlay(frame, hud_layer)

            def entry(tag, extra=None):
                sk = ctx['captured'][-1].state.get('skirmish') or {}
                st = sk.get('state') or {}
                row = {'tag': tag,
                       't': round(_time.monotonic(), 3),
                       'photo': str(ground.cget('image')),
                       'cursor': str(ground.cget('cursor')),
                       'hint': ('' if hint is None
                                else str(hint.cget('text'))),
                       'life': (st.get('life') or {}).get('hero'),
                       'ap': list((st.get('pools') or {}).get('hero') or ()),
                       'attack': ctx['captured'][-1].state.get(
                           'hero_attack') is not None,
                       'walk': ctx['captured'][-1].state.get(
                           'walk_command') is not None}
                row.update(extra or {})
                data['entries'].append(row)
                return row

            def motion(point):
                ctx['send'](ground, '<Motion>', x=point[0], y=point[1])
                root.update()

            overlay_patcher = mock.patch.object(
                ip, '_overlay_static_hud', recording_overlay)
            overlay_patcher.start()
            try:
                training.invoke()
                root.update()
                ui = ctx['captured'][-1]
                ctx['movement'] = ui.movement
                hint = ui.state['skirmish_lmb_hint']
                ui.refresh()
                root.update_idletasks()
                root.update()
                self.assertTrue(overlays)
                hud = layer_box['layer']
                self.assertIsNotNone(hud)
                frame_size = overlays[-1]['frame']
                name = str(ground.cget('image'))
                photo = ctx['photo_by_name'][name]
                display = (photo.width(), photo.height())
                image_rect = displayed_image_rect(
                    (max(1, ground.winfo_width()),
                     max(1, ground.winfo_height())),
                    display, anchor=ground.cget('anchor'))
                # The inverse of BOTH NEAREST stages, as PIL samples them:
                # int((dst + 0.5) * src / dst).
                rgba = np.asarray(hud.convert('RGBA'))
                columns = np.arange(display[0])
                rows = np.arange(display[1])
                fx = ((columns + 0.5) * frame_size[0] / display[0]).astype(int)
                fy = ((rows + 0.5) * frame_size[1] / display[1]).astype(int)
                if tuple(hud.size) != tuple(frame_size):
                    hx = ((fx + 0.5) * hud.width / frame_size[0]).astype(int)
                    hy = ((fy + 0.5) * hud.height / frame_size[1]).astype(int)
                else:
                    hx, hy = fx, fy
                alpha = rgba[hy[:, None], hx[None, :], 3]
                ys, xs = np.nonzero(alpha)
                hud_points = {(int(image_rect[0] + x),
                               int(image_rect[1] + y))
                              for y, x in zip(ys, xs)}
                in_widget = {
                    point for point in hud_points
                    if (image_rect[0] <= point[0]
                        < image_rect[0] + display[0]
                        and image_rect[1] <= point[1]
                        < image_rect[1] + display[1])}
                occupied_rows = sorted({y for _x, y in hud_points})
                band = ((occupied_rows[0], occupied_rows[-1])
                        if occupied_rows else None)
                transparent_in_band = 0
                if band is not None:
                    for y in range(band[0], band[1] + 1):
                        for x in range(display[0]):
                            if alpha[y, x] == 0:
                                transparent_in_band += 1
                data['hud'] = {
                    'installed_photo': name,
                    'frame': list(frame_size),
                    'display': list(display),
                    'image_rect': list(image_rect),
                    'hud_size': list(hud.size),
                    'hud_alphas': sorted({int(v) for v in np.unique(alpha)}),
                    'opaque_display_pixels': len(in_widget),
                    'occupied_rows': list(band) if band else None,
                    'x_span': ([min(p[0] for p in in_widget),
                                max(p[0] for p in in_widget)]
                               if in_widget else None),
                    'transparent_pixels_in_band': transparent_in_band,
                }
                # A per-pixel surface, not the whole band: the panel's rows
                # contain transparent pixels too.
                self.assertGreater(transparent_in_band, 0)
                # Every opaque point of this run's HUD is outside the
                # admitted button rectangles: RL_5 builds none (the rects
                # are computed only for l1_3 in replay/input_play.py).
                data['button_rects'] = {'inventory': None, 'journal': None}

                point = self._lmb_visible_point(ctx, ground, ui)
                motion(point)
                self.assertEqual(str(ground.cget('cursor')), 'crosshair')
                entry('ilon available', {'point': list(point)})

                # Panorama: put the body under the panel (the HUD stays
                # fixed, the world moves). The mask is composed before
                # _overlay_static_hud, so the body bit survives. First
                # pan up to the camera clamp, then sweep the body across
                # the panel in a bounded zigzag; every position is
                # checked against the exact same two sets.
                buttons = {str(w.cget('text')): w
                           for w in ctx['widgets'](root)
                           if isinstance(w, tkinter.Button)}

                def pan(direction):
                    before = tuple(ui.movement.camera)
                    buttons[direction].invoke()
                    root.update()
                    return tuple(ui.movement.camera) != before

                hit = None
                points = set()
                moves = 0
                while pan('Pan view up'):
                    moves += 1
                    _snap, points = self._lmb_available(ctx, ground, ui)
                    common = sorted(points & in_widget)
                    if common:
                        hit = common[0]
                        break
                    if moves >= 30:
                        break
                for _ in range(3):
                    pan('Pan view left')
                for row in range(5):
                    if row and not pan('Pan view down'):
                        break
                    for column in range(7):
                        _snap, points = self._lmb_available(ctx, ground, ui)
                        common = sorted(points & in_widget)
                        if common:
                            hit = common[0]
                            break
                        if column < 6:
                            pan('Pan view right' if row % 2 == 0
                                 else 'Pan view left')
                    if hit:
                        break
                data['pan'] = {'steps': moves, 'hit': hit,
                               'camera': list(ui.movement.camera)}
                bbox = ((min(p[0] for p in points), min(p[1] for p in points),
                         max(p[0] for p in points), max(p[1] for p in points))
                        if points else None)
                nearest = None
                if points and in_widget:
                    body_arr = np.array(sorted(points))
                    hud_arr = np.array(sorted(in_widget))
                    nearest = int(np.abs(
                        body_arr[:, None, :] - hud_arr[None, :, :]
                    ).sum(axis=2).min())
                self.assertIsNotNone(
                    hit, ('no natural body/HUD intersection in 40 pan steps',
                          data['hud'], 'body bbox', bbox, 'rows', sorted(
                              {p[1] for p in points}), 'camera',
                          tuple(ui.movement.camera), 'nearest', nearest))

                # The installed PhotoImage really shows the HUD there.
                name = str(ground.cget('image'))
                photo = ctx['photo_by_name'][name]
                ix, iy = hit[0] - image_rect[0], hit[1] - image_rect[1]
                self.assertGreater(int(alpha[iy, ix]), 0)
                hud_pixel = rgba[hy[iy], hx[ix]]
                shown = np.asarray(ImageTk.getimage(photo).convert('RGBA'))
                if int(hud_pixel[3]) == 255:
                    self.assertEqual(
                        tuple(int(v) for v in shown[iy, ix]),
                        tuple(int(v) for v in hud_pixel))

                # A HUD point away from the body: ordinary cursor, no
                # target text - it passes even without a priority check,
                # so it is no substitute for the overlap below.
                plain = sorted(p for p in in_widget if p not in points)
                self.assertTrue(plain)
                motion(plain[len(plain) // 2])
                row = entry('hud point away from the body',
                            {'point': list(plain[len(plain) // 2])})
                self.assertNotEqual(row['cursor'], 'crosshair', row)

                # The distinguishing point: visible body AND opaque HUD.
                import skirmish_ui
                previews = []
                real_preview = skirmish_ui.SkirmishUI.attack_preview

                def spy_preview(self_ui):
                    out = real_preview(self_ui)
                    previews.append(out)
                    return out

                with mock.patch.object(skirmish_ui.SkirmishUI,
                                       'attack_preview', spy_preview):
                    before_n = len(previews)
                    motion(hit)
                    row = entry('body under the HUD',
                                {'point': list(hit),
                                 'previewed': len(previews) > before_n})
                    self.assertNotEqual(row['cursor'], 'crosshair', row)
                    self.assertNotIn('LMB Ilon LIFE', row['hint'], row)

                    # The same point with only the HUD-opacity check
                    # disabled: the aim appears, so the refusal above is
                    # the covering surface, not the mask.
                    with mock.patch.object(ip, '_static_hud_alpha_at',
                                           lambda *a, **k: 0):
                        before_n = len(previews)
                        # the hint updates on a CHANGED hover point
                        motion((hit[0] + 1, hit[1]))
                        motion(hit)
                        row = entry('same point, HUD check disabled',
                                    {'point': list(hit),
                                     'previewed': len(previews) > before_n})
                        self.assertEqual(row['cursor'], 'crosshair', row)
                        self.assertTrue(row['previewed'], row)

                # Clicking the covered body point: no attack, no walk.
                sk = ui.state['skirmish']
                before = {
                    'ap': tuple(sk['state']['pools']['hero']),
                    'ammo': tuple(sorted(
                        (uid, left) for uid, left in
                        (sk['state'].get('ammo') or {}).get('hero') or ())),
                    'route': tuple(ui.movement.route),
                    'cell': tuple(ui.movement.current_cell),
                    'walk': ui.state.get('walk_command')}
                ctx['click'](ground, *hit)
                root.update()
                after = {
                    'ap': tuple(sk['state']['pools']['hero']),
                    'ammo': tuple(sorted(
                        (uid, left) for uid, left in
                        (sk['state'].get('ammo') or {}).get('hero') or ())),
                    'route': tuple(ui.movement.route),
                    'cell': tuple(ui.movement.current_cell),
                    'walk': ui.state.get('walk_command')}
                entry('click on the covered point',
                      {'point': list(hit), 'changed': before != after})
                self.assertIsNone(ui.state.get('hero_attack'))
                self.assertEqual(before, after)

                # Restoration without Leave: a body pixel outside the HUD
                # brings the crosshair back on the same binding.
                _snap, points_now = self._lmb_available(ctx, ground, ui)
                restore = next(p for p in sorted(points_now)
                               if p not in in_widget)
                motion(restore)
                row = entry('restored outside the HUD',
                            {'point': list(restore)})
                self.assertEqual(row['cursor'], 'crosshair', row)
            finally:
                overlay_patcher.stop()

        self._hidden_run(1280, 720, driver, (
            '--training-wear', '--training-walk',
            '--training-npc-walk', '--training-npc-attacks',
            '--training-hero-reactions', '--training-hero-attacks'))
        out = os.path.join('runs', 'training-wear-hidden', 'target-hover')
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'hud-priority.json'), 'w',
                  encoding='utf-8') as handle:
            json.dump(data, handle, ensure_ascii=False, indent=1, default=str)

    def test_refresh_never_installs_a_stale_frame(self):
        """A nested refresh for a newer state wins over the outer one.

        End turn, then force the order: an after(0) callback advances the
        presentation to its next column and refreshes while the outer
        refresh is still inside its own update(). After the queue drains
        the installed frame must belong to the CURRENT state, not to the
        older composition. The debug layer gives the same control outside
        combat, and the mocked clock only ever moves forward.
        """
        import numpy as np
        from PIL import ImageTk

        def driver(ctx):
            import time
            import tkinter
            from unittest.mock import patch
            root = ctx['root']
            training, end, _attack, ground = ctx['find'](root)
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            ctx['movement'] = ui.movement

            def grab():
                name = str(ground.cget('image'))
                return name, np.asarray(
                    ImageTk.getimage(ctx['photo_by_name'][name])
                    .convert('RGB'))[202:284, 400:460].copy()

            def diff(a, b):
                return int((a != b).any(axis=2).sum())

            view = widget_map_view(root, ui, ground)
            x, y = view.world_to_widget((834, 778))
            ctx['click'](ground, round(x), round(y))
            deadline = time.perf_counter() + 10
            while ui.state.get('walk_command') is not None:
                root.update()
                self.assertLess(time.perf_counter(), deadline)
            clock = [time.monotonic() + 1]
            with patch.object(time, 'monotonic', lambda: clock[0]):
                end.invoke()
                start = int(clock[0] * 1000) + 100
                turn = None
                for d in range(0, 4000, 10):
                    ui.npc_turn_tick(start + d)
                    turn = ui.state['npc_turn']
                    if turn.get('pose'):
                        break
                pose = turn['pose']
                self.assertGreaterEqual(
                    pose['started'] + 100, int(clock[0] * 1000))
                clock[0] = (pose['started'] + 100) / 1000
                ui.refresh()
                _name0, frame0 = grab()
                inner = []

                def change():
                    clock[0] = (pose['started'] + 185) / 1000
                    ui.npc_turn_tick(pose['started'] + 85)
                    ui.refresh()
                    inner.append(grab())

                root.after(0, change)
                ui.refresh()
                self.assertEqual(len(inner), 1)
                self.assertNotEqual(diff(frame0, inner[0][1]), 0)
                _name_final, final = grab()
                self.assertEqual(diff(final, inner[0][1]), 0,
                                 'the stale outer composition was installed')
                # outside combat: a debug-layer ON in the nested callback
                toggle = next(w for w in ctx['widgets'](root)
                              if isinstance(w, tkinter.Button)
                              and str(w.cget('text')).startswith(
                                  'Debug layer'))
                self.assertEqual(str(toggle.cget('text')), 'Debug layer: off')
                _name_before, before = grab()
                debug_inner = []

                def change_debug():
                    toggle.invoke()
                    ui.refresh()
                    debug_inner.append(grab())

                root.after(0, change_debug)
                ui.refresh()
                self.assertEqual(len(debug_inner), 1)
                self.assertEqual(str(toggle.cget('text')), 'Debug layer: on')
                _name_after, after = grab()
                self.assertNotEqual(diff(after, before), 0)
                self.assertEqual(diff(after, debug_inner[0][1]), 0)
                toggle.invoke()
                root.update()
                # the target mask belongs to the installed frame: a pixel
                # the OLD composition had available but the NEW one does
                # not must not attack (a stale mask would)
                old_points = self._lmb_points_for(
                    ctx['snap_by_name'][_name0], ui,
                    ctx['photo_by_name'][_name0])
                new_points = self._lmb_points_for(
                    ctx['snap_by_name'][inner[0][0]], ui,
                    ctx['photo_by_name'][inner[0][0]])
                only_old = sorted(old_points - new_points)
                self.assertTrue(only_old)
                ap_before = (ui.state['skirmish']['state']['pools']
                             ['hero'][1])
                ctx['click'](ground, only_old[0][0], only_old[0][1])
                self.assertIsNone(ui.state.get('hero_attack'))
                self.assertEqual(
                    ui.state['skirmish']['state']['pools']['hero'][1],
                    ap_before)

        self._hidden_run(1280, 720, driver,
                         ['--training-wear', '--training-walk',
                          '--training-npc-walk', '--training-npc-attacks',
                          '--training-hero-reactions',
                          '--training-hero-attacks'])

    def _check_victory_frame(self, frame, base, region, persons, scripts,
                             wear, entries, out):
        """The eighth shot: independent hero AND Ilon in the fixed region.

        The hero reference is the variant that matches the whole region
        exactly; that same reference is then re-used unchanged for every
        negative control, so a control never borrows another variant's
        hero. Each variant carries what it is (action, row, mirror,
        column): after +1020 the winner must be the ordinary stance
        cycle, not the attack row or the static fallback.
        """
        import numpy as np
        from PIL import Image
        import training_wear as _tw
        record = frame['attack']
        offset = frame['offset']
        target_column = record['target_column']
        window, size = frame['window'], frame['size']
        actual = frame['image'][region[1] - window[1]:region[3] - window[1],
                                region[0] - window[0]:region[2] - window[0],
                                :3]
        # Ilon: die r4 straight from the reversed shot vector, its own PAD
        # support - cut by hand from the raw records
        die = _pad_record_independent(persons, 'l0.m14_ghost_guard', 'die')
        self.assertEqual(die[:4], (16, 5, 148, 142))
        ilon_world = (882, 706)
        ilon_cell = _sheet_cell(persons, 'l0.m14_ghost_guard', 'die', 4,
                                target_column, die)
        ilon_anchor = (die[4], die[5])
        # the hero: his own r0 row before 1020, the ordinary stance after
        variants = []
        if offset < 1020:
            column = record['column'] if record.get('column') is not None \
                else 0
            cells, (hax, hay) = self._independent_cells(
                wear, 'ss_attack', entries, 0, column)
            variants.append((cells, (hax, hay),
                             {'action': 'ss_attack', 'row': 0,
                              'mirror': False, 'column': column}))
        else:
            cells11, (hax11, _hay11) = self._independent_cells(
                wear, 'ss_attack', entries, 0, 11)
            variants.append((cells11, (hax11, _hay11),
                             {'action': 'ss_attack', 'row': 0,
                              'mirror': False, 'column': 11,
                              'diagnostic': True}))
            # brute force over every stance row and column: the drawn one
            # is identified, never assumed
            resolved = _tw.training_wear_frame(frame['save'], frame['worn'])
            if resolved.get('sprite') is not None:
                static = np.asarray(resolved['sprite'].convert('RGBA'))
                variants.append(([('base', static, 0, 0)],
                                 (static.shape[1] // 2, static.shape[0]),
                                 {'action': 'static_sprite',
                                  'diagnostic': True}))
            for heading_try in range(8):
                stance_frames, stance_rect = _tw.stance_cycle(
                    frame['save'], frame['worn'], heading_try)
                anchor = _tw.stance_anchor(stance_rect[2], heading_try > 4)
                for index, stance in enumerate(stance_frames):
                    cell = np.asarray(stance.convert('RGBA'))
                    variants.append(([('base', cell, 0, 0)],
                                     (anchor[0], anchor[1]),
                                     {'action': 'stance_cycle',
                                      'row': heading_try,
                                      'mirror': heading_try > 4,
                                      'column': index}))
        bodies_here = [b for b in frame['bodies']
                       if tuple(round(v) for v in b['world_position'])
                       == ilon_world]
        self.assertEqual(len(bodies_here), 1)
        gaps = []
        variant_gaps = []
        best = None
        for variant_index, (cells, (hax, hay), _label) in enumerate(variants):
            expected = self._wide_frame(
                frame, base, wear, entries, region, row=0, ax=hax, ay=hay,
                action='ss_attack', cells=cells,
                ilon=(ilon_world, ilon_cell, ilon_anchor))
            counts = []
            for _order, image, _hero in expected:
                wrong = (actual != np.asarray(image)[..., :3]).any(axis=2)
                count = int(wrong.sum())
                counts.append(count)
                gaps.append(count)
                if best is None or count < best[0]:
                    best = (count, variant_index,
                            np.argwhere(wrong)[:4].tolist())
            variant_gaps.append(min(counts))
        self.assertEqual(min(gaps), 0, (offset, gaps, best))
        hero_cells, (hero_ax, hero_ay), hero_label = variants[best[1]]
        if offset >= 1020:
            self.assertEqual(hero_label['action'], 'stance_cycle',
                             (offset, hero_label))
        name = 'victory-%04d' % offset
        Image.fromarray(actual, 'RGB').save(out / ('%s-actual.png' % name))
        # the opaque table of the die row at the installed size, before any
        # overlap, and the number really visible after the hero and Zemfira
        canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
        x0 = ilon_world[0] - frame['camera'][0] - ilon_anchor[0]
        y0 = ilon_world[1] - frame['camera'][1] - ilon_anchor[1]
        rgba = np.asarray(ilon_cell)
        canvas[y0:y0 + rgba.shape[0], x0:x0 + rgba.shape[1]] = rgba
        fitted = self._fit_world(canvas, size)
        mine = fitted[..., 3] > 0
        self.assertEqual(int(mine.sum()), self.DIE_OPAQUE[target_column])
        later = np.zeros_like(mine)
        for image, world, anchor in (
                [(np.asarray(b['frame'].convert('RGBA')),
                  b['world_position'], b['anchor'])
                 for b in frame['bodies']
                 if b['world_position'][1] > ilon_world[1]]
                + ([] if frame['sprite'] is None else
                   [(np.asarray(frame['sprite'].convert('RGBA')),
                     frame['player'], frame['player_anchor'] or (
                         frame['sprite'].width // 2,
                         frame['sprite'].height))])):
            layer = np.zeros((768, 1024, 4), dtype=np.uint8)
            lx = int(round(world[0])) - frame['camera'][0] - anchor[0]
            ly = int(round(world[1])) - frame['camera'][1] - anchor[1]
            layer[ly:ly + image.shape[0], lx:lx + image.shape[1]] = image
            later |= self._fit_world(layer, size)[..., 3] > 0
        visible = int((mine & ~later).sum())
        # negative controls, all against the SAME fixed hero reference
        stay = _pad_record_independent(persons, 'l0.m14_ghost_guard',
                                       'tb_stay')
        suffer_rec = _pad_record_independent(persons, 'l0.m14_ghost_guard',
                                             'suffer')
        stay_cell = _sheet_cell(persons, 'l0.m14_ghost_guard', 'tb_stay', 3,
                               0, stay)
        stay_anchor = (stay[4], stay[5])

        def placed_mask(cell_alt, anchor_alt):
            canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
            cx = ilon_world[0] - frame['camera'][0] - anchor_alt[0]
            cy = ilon_world[1] - frame['camera'][1] - anchor_alt[1]
            arr = np.asarray(cell_alt)
            canvas[cy:cy + arr.shape[0], cx:cx + arr.shape[1]] = arr
            return self._fit_world(canvas, size)[..., 3] > 0

        def images_alt(ilon_alt, hero=None, under=None):
            hcells, hax, hay = hero or (hero_cells, hero_ax, hero_ay)
            expected = self._wide_frame(
                frame, base, wear, entries, region, row=0, ax=hax, ay=hay,
                action='ss_attack', cells=hcells,
                ilon=ilon_alt, under=under)
            return [np.asarray(image)[..., :3] for _order, image, _hero
                    in expected]

        def count(cell_alt, anchor_alt, under=None, hero=None,
                  allowed=None):
            counts = []
            outside = 0
            for image in images_alt((ilon_world, cell_alt, anchor_alt),
                                    hero=hero, under=under):
                wrong = (actual != image).any(axis=2)
                counts.append(int(wrong.sum()))
                if allowed is not None:
                    outside = max(outside, int((wrong & ~allowed).sum()))
            return min(counts), outside

        identity, _o = count(ilon_cell, ilon_anchor)
        self.assertEqual(identity, 0, (offset, 'identity'))
        # a hero-only substitution (pose, then support) must break it
        alt_hero = [v[:2] for v in variants if v[2] != hero_label]
        if not alt_hero:
            frames_alt, rect_alt = _tw.stance_cycle(frame['save'],
                                                   frame['worn'], 1)
            alt_hero = [([('base', np.asarray(frames_alt[0].convert('RGBA')),
                           0, 0)], _tw.stance_anchor(rect_alt[2], False))]
        pose_break, _o = count(ilon_cell, ilon_anchor,
                               hero=(alt_hero[0][0], alt_hero[0][1][0],
                                     alt_hero[0][1][1]))
        support_break, _o = count(ilon_cell, ilon_anchor,
                                  hero=(hero_cells, hero_ax + 1, hero_ay))
        self.assertGreater(pose_break, 0, (offset, 'pose'))
        self.assertGreater(support_break, 0, (offset, 'support'))
        controls = {}
        for control_name, cell_alt, anchor_alt in (
                ('stance', stay_cell, stay_anchor),
                ('suffer', _sheet_cell(persons, 'l0.m14_ghost_guard',
                                       'suffer', 3, 0, suffer_rec),
                 (suffer_rec[4], suffer_rec[5])),
                ('next_column', _sheet_cell(persons, 'l0.m14_ghost_guard',
                                            'die', 4,
                                            (target_column + 1) % 16, die),
                 ilon_anchor),
                ('old_support', ilon_cell, (36, 80))):
            alt = placed_mask(cell_alt, anchor_alt)
            value, outside = count(
                cell_alt, anchor_alt,
                allowed=(mine | alt)[region[1]:region[3],
                                     region[0]:region[2]])
            self.assertGreater(value, 0, (offset, control_name))
            # every difference lies inside the two Ilon bodies
            self.assertEqual(outside, 0, (offset, control_name))
            controls[control_name] = value
        # the double body: the stance drawn UNDER the die - its differences
        # can only live in the stance's remainder not hidden by the upper
        # body or by the front participants
        remainder = placed_mask(stay_cell, stay_anchor) & ~mine & ~later
        double, double_out = count(
            ilon_cell, ilon_anchor,
            under=(ilon_world, stay_cell, stay_anchor),
            allowed=remainder[region[1]:region[3], region[0]:region[2]])
        self.assertEqual(double_out, 0, (offset, 'double_body'))
        if int(remainder.sum()) == 0:
            self.assertEqual(double, 0, (offset, 'double_body hidden'))
        else:
            self.assertGreater(double, 0, (offset, 'double_body'))
        controls['double_body'] = double
        same_result = [dict(variants[index][2],
                            anchor=list(variants[index][1]))
                       for index, value in enumerate(variant_gaps)
                       if value == 0]
        return {'offset': offset, 'best': best, 'target_column': target_column,
                'visible': visible,
                'hero': dict(hero_label, anchor=[hero_ax, hero_ay]),
                'same_result': same_result,
                'controls': controls,
                'identity': identity,
                'pose_substitution': pose_break,
                'support_substitution': support_break,
                'double_remainder': int(remainder.sum()),
                'min_gap': min(gaps), 'gaps': gaps,
                'ilon_opaque': int(mine.sum()),
                'support': [ilon_world[0] - frame['camera'][0],
                            ilon_world[1] - frame['camera'][1]]}

    def test_hero_death_holds_the_cast(self):
        """The killing result holds its 800 ms with the final cast.

        The documented walk click, then three End turns under a clock
        this driver advances. Before the LAST result of the third turn the
        pointer is placed on a visible Ilon pixel. In the death packet
        (chain 22) hero LIFE goes 11 -> 0; while the 800 ms result holds,
        at its start, in the middle and before its end, a point that stays
        on Ilon's visible body must refuse the shot because the battle is
        over, and a point that left the pose must show the ordinary cursor
        (then be re-aimed at a confirmed visible pixel). No hover or click
        in the hold adds an action, an AP/ammo debit or an exception.
        After the hold the cast is restored once to saved_cast[0] =
        (80, 50, 38), Training is OFF with the hero-down status kept and
        no combat forecast remains. The ordinary animation is not
        required to stand still.
        """
        import json
        data = {'entries': []}

        def driver(ctx):
            import time as _time
            from unittest import mock

            root = ctx['root']
            training, end, _attack, ground = ctx['find'](root)
            ui = self._training_walk_to_spot(root, training, ground, ctx)
            hint = ui.state['skirmish_lmb_hint']
            real = _time.monotonic
            clock = [int(real() * 1000)]
            hover = None

            def fake():
                return clock[0] / 1000.0

            def pump(until, limit, advance=None):
                return self._clocked_pump(root, clock, real, until, limit,
                                          advance)

            def motion(point):
                ctx['send'](ground, '<Motion>', x=point[0], y=point[1])
                root.update()

            def entry(tag, extra=None):
                sk = ui.state.get('skirmish') or {}
                st = sk.get('state') or {}
                turn = ui.state.get('npc_turn') or {}
                reaction = turn.get('hero_reaction')
                row = {
                    'tag': tag, 'clock': clock[0],
                    'photo': str(ground.cget('image')),
                    'cursor': str(ground.cget('cursor')),
                    'hint': str(hint.cget('text')),
                    'label': str(ui.label.cget('text')),
                    'report': str(ui.state['skirmish_report_label']
                                  .cget('text')),
                    'line': ui.state.get('npc_attack_line'),
                    'training': bool(ui.state.get('skirmish_training')),
                    'hero_life': (st.get('life') or {}).get('hero'),
                    'ilon_life': (st.get('life') or {}).get('ilon'),
                    'ap': ((st.get('pools') or {}).get('hero')
                           or [None, None])[1],
                    'ammo': sum(n for _uid, n in
                                (st.get('ammo') or {}).get('hero') or ()),
                    'reaction': None if reaction is None
                    else dict(reaction),
                    'pose_stage': (turn.get('pose') or {}).get('stage'),
                    'pose_started': (turn.get('pose') or {}).get('started'),
                    'due': turn.get('due'),
                    'attack': ui.state.get('hero_attack') is not None,
                    'walk': ui.state.get('walk_command') is not None,
                    'saved_cast': [list(item) if isinstance(
                        item, (list, tuple)) else item
                        for item in (ui.state.get('saved_cast') or ())],
                }
                row.update(extra or {})
                data['entries'].append(row)
                return row

            def points_now():
                if ui.state.get('skirmish') is None:
                    return set()
                return set(self._lmb_available(ctx, ground, ui)[1])

            def unchanged(row, tag):
                after = entry(tag)
                self.assertEqual(
                    (after['ap'], after['ammo'], after['attack'],
                     after['walk'], after['hero_life']),
                    (row['ap'], row['ammo'], row['attack'],
                     row['walk'], row['hero_life']), after)
                return after

            with mock.patch.object(_time, 'monotonic', fake):
                last_due = None
                death_started = None
                life_before = None
                for turn_index in range(3):
                    if not ui.training():
                        break
                    end.invoke()
                    stop = real() + 240
                    first_result = False
                    while real() < stop:
                        pump(lambda: True, 0.05, advance=7)
                        turn = ui.state.get('npc_turn')
                        if turn is None:
                            break
                        due = turn.get('due')
                        if due is None or due == last_due:
                            continue
                        last_due = due
                        pose = turn.get('pose') or {}
                        if pose.get('stage') != 'result':
                            continue
                        started = (pose.get('started')
                                   if pose.get('started') is not None
                                   else due - 800)
                        if turn_index == 2 and not first_result:
                            first_result = True
                            life_before = entry(
                                'the non-lethal result')['hero_life']
                            # a busy attempt during the lethal response
                            # never promises an unconditional return
                            end.invoke()
                            wait_row = entry('busy during the lethal turn')
                            self.assertIn('may end the battle',
                                          wait_row['label'], wait_row)
                            # finish this reaction's own 800 ms, then aim
                            # at the living Ilon before the next result
                            clock[0] = started + 800
                            self.assertTrue(pump(
                                lambda: (ui.state.get('npc_turn') or {})
                                .get('hero_reaction') is None, 30))
                            hover = self._lmb_visible_point(
                                ctx, ground, ui)
                            motion(hover)
                            row = entry('hover before the death result')
                            # the NPC turn owns the action: a refusal, never
                            # a promised shot
                            self.assertNotEqual(row['cursor'],
                                                'crosshair', row)
                            self.assertIn('no shot', row['hint'], row)
                            continue
                        if (turn_index == 2 and first_result
                                and death_started is None):
                            death_started = started
                            self.assertEqual(life_before, 11)
                            self.assertEqual(
                                (turn.get('hero_reaction') or {})
                                .get('action'), 'die')
                            for offset, tag in ((10, 'start'),
                                                (400, 'middle'),
                                                (790, 'before the end')):
                                clock[0] = death_started + offset
                                pump(lambda: True, 0.02)
                                row = entry('death hold %s' % tag)
                                self.assertEqual(row['hero_life'], 0, row)
                                self.assertEqual(
                                    (row['reaction'] or {}).get('action'),
                                    'die', row)
                                points = points_now()
                                if hover in points:
                                    self.assertNotEqual(
                                        row['cursor'], 'crosshair', row)
                                    self.assertIn('no shot', row['hint'],
                                                  row)
                                    self.assertIn('the battle is over',
                                                  row['hint'], row)
                                    aim = hover
                                else:
                                    # the pose left the pointer: the
                                    # ordinary cursor, then a confirmed
                                    # visible pixel
                                    self.assertNotEqual(
                                        row['cursor'], 'crosshair', row)
                                    self.assertTrue(points, row)
                                    aim = sorted(points)[0]
                                    motion(aim)
                                    aimed = entry(
                                        'death hold %s re-aimed' % tag)
                                    self.assertNotEqual(
                                        aimed['cursor'], 'crosshair',
                                        aimed)
                                    # the point may sit under the HUD at some
                                    # sizes: the honest invariant is that no
                                    # shot is promised, not the exact line
                                    self.assertNotIn('LMB Ilon LIFE',
                                                     aimed['hint'], aimed)
                                ctx['click'](ground, *aim)
                                root.update()
                                unchanged(row, 'death hold %s click' % tag)
                            clock[0] = death_started + 800
                            self.assertTrue(pump(
                                lambda: (ui.state.get('npc_turn') or {})
                                .get('hero_reaction') is None, 30))
                            deadline = real() + 240
                            while real() < deadline and ui.training():
                                pump(lambda: True, 0.05, advance=7)
                            self.assertFalse(ui.training())
                            row = entry('after the restore')
                            self.assertEqual(row['saved_cast'][0],
                                             [80, 50, 38])
                            self.assertNotIn('LMB Ilon LIFE',
                                             row['hint'], row)
                            self.assertNotEqual(row['cursor'],
                                                'crosshair', row)
                            self.assertIn('hero down',
                                          (row['label'] + ' '
                                           + row['report']).casefold(), row)
                            pump(lambda: True, 0.05, advance=7)
                            later = entry('later ticks')
                            self.assertEqual(later['saved_cast'],
                                             row['saved_cast'])
                            self.assertFalse(later['training'])
                    if turn_index < 2:
                        self.assertIsNone(ui.state.get('npc_turn'))
                self.assertIsNotNone(death_started)

            # the same HUD hit reopens the snapshot after the defeat
            # (Training is still off here)
            from ui_panel import scaled_point_in_rect
            from viewer_layout import displayed_image_rect
            import tkinter as _tk
            from unittest import mock as _mock
            photo = ctx['photo_by_name'][str(ground.cget('image'))]
            display = (photo.width(), photo.height())
            rect = displayed_image_rect(
                (max(1, ground.winfo_width()),
                 max(1, ground.winfo_height())), display)
            inside = (rect[0] + round(43 * display[0] / 1024),
                      rect[1] + round(649 * display[1] / 768))
            self.assertTrue(scaled_point_in_rect(
                (12, 639, 63, 21), inside[0] - rect[0],
                inside[1] - rect[1], display, (1024, 768)))
            reopened = []
            real_top = _tk.Toplevel

            class HiddenTop(real_top):
                def __init__(self, *a, **k):
                    super().__init__(*a, **k)
                    reopened.append(self)
                    self.withdraw()

                def deiconify(self):
                    return None

                def lift(self):
                    return None
            with _mock.patch.object(_tk, 'Toplevel', HiddenTop):
                ctx['click'](ground, *inside)
                root.update()
                self.assertEqual(len(reopened), 1)
                self.assertFalse(reopened[0].winfo_ismapped())
                reopened[0].destroy()
            # a fresh battle from the restored state, through the bindings
            training.invoke()
            root.update()
            self.assertTrue(ui.training())
            view = widget_map_view(root, ui, ground)
            xy = tuple(round(v) for v in view.world_to_widget(
                (69 * 12 + 6, 86 * 9 + 4)))
            ctx['click'](ground, *xy)
            data['fresh_command'] = ui.state.get('walk_command') is not None
            # the restarted battle's order completes, not merely starts
            import time as _time2
            stop = _time2.monotonic() + 120
            while _time2.monotonic() < stop:
                root.update()
                if ui.state.get('walk_command') is None:
                    break
                _time2.sleep(0.002)
            data['fresh_cell'] = tuple(ui.movement.current_cell)
            data['fresh_round'] = ui.state['skirmish']['round']

        import skirmish_ui
        real_restore = skirmish_ui._restore_training_snapshot

        def counting_restore(*a, **k):
            data.setdefault('restores', []).append(1)
            return real_restore(*a, **k)
        skirmish_ui._restore_training_snapshot = counting_restore
        out = os.path.join('runs', 'training-wear-hidden', 'target-hover')
        os.makedirs(out, exist_ok=True)
        try:
            for width, height in ((1280, 720), (1440, 1040)):
                with self.subTest(size=(width, height)):
                    data.clear()
                    data['entries'] = []
                    self._hidden_run(width, height, driver, (
                        '--training-wear', '--training-walk',
                        '--training-npc-walk', '--training-npc-attacks',
                        '--training-hero-reactions',
                        '--training-hero-attacks'))
                    # exactly one automatic restore, then a fresh order
                    # that really completed
                    self.assertEqual(len(data.get('restores') or ()), 1)
                    self.assertTrue(data['fresh_command'])
                    self.assertEqual(data['fresh_cell'], (69, 86))
                    self.assertEqual(data['fresh_round'], 1)
                    with open(os.path.join(
                            out, 'hero-death-hold-%dx%d.json' % (
                                width, height)), 'w',
                            encoding='utf-8') as handle:
                        json.dump(data, handle, ensure_ascii=False,
                                  indent=1, default=str)
        finally:
            skirmish_ui._restore_training_snapshot = real_restore

    def _training_walk_to_spot(self, root, training, ground, ctx):
        """Training ON, the documented click, and the arrival asserts.

        The real registered click callback at the view-mapped point, the
        walk command awaited through the viewer's own ticks, and the
        documented route: cell (69, 86), world (831, 779), heading 3,
        saved cast (80, 50, 30). The expectation is never re-fitted to
        the actual.
        """
        import time as _time
        root.update()
        training.invoke()
        root.update()
        ui = ctx['captured'][-1]
        ctx['movement'] = ui.movement
        # Training ON is recorded before the walk click; the walk gets
        # its own record after the arrival asserts.
        ctx['record']('training_on', root, ground)
        view = widget_map_view(root, ui, ground)
        point = view.world_to_widget((834, 778))
        ctx['click'](ground, int(round(point[0])), int(round(point[1])))
        self.assertIsNotNone(ui.state.get('walk_command'))
        deadline = _time.monotonic() + 15
        while ui.state.get('walk_command') is not None:
            root.update()
            self.assertLess(_time.monotonic(), deadline)
            self.assertFalse(ctx['errors'])
        # The documented route. The no-click start route is the control
        # kept in runs/hero-reactions-manifest-before-route-fix.json:
        # cell (73, 81), world (882, 733), heading 1. The expectation is
        # never re-fitted to that actual.
        self.assertEqual(tuple(ui.movement.current_cell), (69, 86))
        self.assertEqual(tuple(ui.movement.controlled.world_position),
                         (831, 779))
        self.assertEqual(ui.movement.heading, 3)
        self.assertEqual(tuple(ui.state['saved_cast'][0]), (80, 50, 30))
        ctx['record']('walked', root, ground)
        return ui

    @staticmethod
    def _clocked_pump(root, clock, real, until, limit, advance=None):
        """Pump the hidden root for ``limit`` real seconds.

        Only the model clock handed to the viewer is advanced, never the
        real one the deadlines run on.
        """
        import time as _time
        stop = real() + limit
        while real() < stop:
            if advance is not None:
                clock[0] += advance
            root.update()
            if until():
                return True
            _time.sleep(0.002)
        return False

    def _atomic_frame(self, ctx, ground, ui):
        import numpy as np
        from PIL import ImageTk
        # ONE shown frame, no pump between the reads: the installed
        # ground PhotoImage by its strict name (no fallback), its
        # pixels, and the compose snapshot bound to that very name.
        installed = str(ground.cget('image'))
        photo = ctx['photo_by_name'][installed]
        snap = ctx['snap_by_name'][installed]
        image = np.asarray(ImageTk.getimage(photo).convert('RGBA'))
        size = (image.shape[1], image.shape[0])
        turn = ui.state.get('npc_turn') or {}
        reaction = turn.get('hero_reaction')
        sk = ui.state.get('skirmish') or {}
        st = sk.get('state') or {}
        ilon = (sk.get('npc_movement') or {}).get('ilon')
        support = None
        if snap.get('camera') and snap.get('player_xy'):
            support = (snap['player_xy'][0] - snap['camera'][0],
                       snap['player_xy'][1] - snap['camera'][1])
        window = None
        if support is not None:
            sx, sy = size[0] / 1024.0, size[1] / 768.0
            cx, cy = int(round(support[0] * sx)), int(round(support[1] * sy))
            window = (max(cx - 140, 0), max(cy - 180, 0),
                      min(cx + 140, size[0]), min(cy + 180, size[1]))
            image = image[window[1]:window[3], window[0]:window[2]]
        return {
            'photo': installed, 'image': image, 'window': window,
            'size': size,
            'camera': (tuple(snap['camera'])
                       if snap.get('camera') else None),
            'player': (tuple(snap['player_xy'])
                       if snap.get('player_xy') else None),
            'support': support,
            'bodies': [dict(body) for body in snap.get('bodies') or ()],
            'reaction': None if reaction is None else dict(reaction),
            'attack': (None if ui.state.get('hero_attack') is None
                       else dict(ui.state['hero_attack'])),
            'ammo': ([(uid, left) for uid, left in
                      ((st.get('ammo') or {}).get('hero') or ())]
                     if st else None),
            'label': str(ui.label.cget('text'))
                     if ui.label is not None else None,
            'detail': ui.state.get('training_wear_detail'),
            'training': ui.training(),
            'sprite': snap.get('sprite'),
            'player_anchor': snap.get('player_anchor'),
            'pose': (None if turn.get('pose') is None
                     else dict(turn['pose'])),
            'due': turn.get('due'),
            'life': (st.get('life') or {}).get('hero'),
            'ap': ((st.get('pools') or {}).get('hero')
                   or [None, None])[1],
            'ilon_ap': ((st.get('pools') or {}).get('ilon')
                        or [None, None])[1],
            'saved_cast': [tuple(e) if isinstance(e, (list, tuple))
                           else e for e in
                           ui.state.get('saved_cast') or ()],
            'line': ui.state.get('npc_attack_line'),
            'heading': ui.movement.heading,
            'cell': tuple(ui.movement.current_cell),
            'world': tuple(ui.movement.controlled.world_position),
            'ilon_cell': None if ilon is None else tuple(ilon.cell),
            'ilon_world': (None if ilon is None
                           or ilon.float_world is None
                           else tuple(ilon.float_world)),
            'scene': snap.get('scene'),
            'save': ui.state.get('saved_save_sha256'),
            'worn': list(ui.state.get('saved_worn') or ()),
        }


    def _reaction_route(self, root, ui, end, ground, ctx, data):
        """Run the training turns under a clock this driver advances.

        Real time is never frozen: the test's own deadlines keep the real
        monotonic reading, only the model clock passed to the viewer tick
        is replaced, so each mandatory column is captured at an exact
        model time instead of whenever a real tick landed.
        """
        import time as _time
        from unittest import mock
        import numpy as np
        from PIL import ImageTk
        real = _time.monotonic
        clock = [int(real() * 1000)]

        def fake():
            return clock[0] / 1000.0

        def pump(until, limit, advance=None):
            return self._clocked_pump(root, clock, real, until, limit,
                                      advance)

        atomic = lambda: self._atomic_frame(ctx, ground, ui)

        attempts, frames, misses = (data['attempts'], data['frames'],
                                    data['misses'])
        last_due = [None]
        with mock.patch.object(_time, 'monotonic', fake):
            for turn_index in range(3):
                if not ui.training():
                    break
                end.invoke()
                stop = real() + 240
                while real() < stop:
                    pump(lambda: True, 0.05, advance=7)
                    turn = ui.state.get('npc_turn')
                    if turn is None:
                        break
                    due = turn.get('due')
                    if due is None or due == last_due[0]:
                        continue
                    last_due[0] = due
                    pose = turn.get('pose') or {}
                    entry = atomic()
                    # every stage is logged for the AP / Ilon approach
                    # checks; only a result publication is an attempt
                    data.setdefault('stage_log', []).append({
                        'turn': turn_index,
                        'stage': pose.get('stage'),
                        'due': due, 'ap': entry['ap'],
                        'ilon_ap': entry['ilon_ap'],
                        'ilon_cell': entry['ilon_cell'],
                        'ilon_world': entry['ilon_world'],
                        'line': entry['line'],
                    })
                    if pose.get('stage') != 'result':
                        continue
                    started = ((entry['pose'] or {}).get('started')
                               if entry['pose'] else due - 800)
                    attempt = {
                        'attempt': len(attempts) + 1,
                        'turn': turn_index,
                        'published_ms': started,
                        'published_real_ms': int(real() * 1000),
                        'action': (None if entry['reaction'] is None
                                   else entry['reaction']['action']),
                        'life': entry['life'], 'ap': entry['ap'],
                        'ilon_ap': entry['ilon_ap'],
                        'saved_cast': entry['saved_cast'],
                        'heading': entry['heading'],
                        'line': entry['line'],
                        'ilon_cell': entry['ilon_cell'],
                        'ilon_world': entry['ilon_world'],
                    }
                    attempts.append(attempt)
                    for column in self.COLUMNS:
                        clock[0] = started + column * 800 // 12 + 10

                        def reached(column=column):
                            reaction = (ui.state.get('npc_turn') or {}).get(
                                'hero_reaction')
                            return (reaction is not None
                                    and reaction['column'] == column)

                        if attempt['action'] is None:
                            pump(lambda: True, 0.05)
                            miss = atomic()
                            miss['attempt'] = attempt['attempt']
                            miss['column'] = column
                            miss['set_elapsed'] = clock[0] - started
                            miss['published_real_ms'] = \
                                attempt['published_real_ms']
                            miss['observed_real_ms'] = int(real() * 1000)
                            misses.append(miss)
                            continue
                        self.assertTrue(pump(reached, 30), (attempt, column))
                        frame = atomic()
                        self.assertEqual(frame['reaction']['column'], column)
                        frame['attempt'] = attempt['attempt']
                        frame['column'] = column
                        frame['action'] = attempt['action']
                        frame['set_elapsed'] = clock[0] - started
                        frame['model_ms'] = column * 800 // 12
                        frame['observed_real_ms'] = int(real() * 1000)
                        frame['published_real_ms'] = \
                            attempt['published_real_ms']
                        frames.append(frame)
                    clock[0] = started + 800
                    if attempt['action'] is None:
                        pump(lambda: (ui.state.get('npc_turn') or {}).get(
                            'due') != due, 30)
                    else:
                        # at +800 the reaction is removed - even when Ilon
                        # is back in his stance long before
                        self.assertTrue(pump(lambda: (ui.state.get(
                            'npc_turn') or {}).get('hero_reaction') is None,
                            30), attempt)
        entry = atomic()
        data['final'] = {
            'saved_cast': entry['saved_cast'],
            'reaction': entry['reaction'],
            'training': ui.training(),
        }

    def _place_candidate(self, cells, order, support, ax, ay, size):
        """Fit one candidate pose with the accepted placement rule.

        One helper for the true pose and for every alternative: the frame
        origin is the candidate's OWN base cell rectangle, the support
        (ax, ay) is local to that rectangle, and the painted frame's own
        origin is added back. An alternative must never be placed by a
        shorter formula than the positive one.
        """
        import numpy as np
        painted, (ox, oy) = self._paint(cells, order)
        base_x = [x for kind, _c, x, _y in cells if kind == 'base'][0]
        base_y = [y for kind, _c, _x, y in cells if kind == 'base'][0]
        canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
        x0 = support[0] - ax + ox - base_x
        y0 = support[1] - ay + oy - base_y
        canvas[y0:y0 + painted.shape[0], x0:x0 + painted.shape[1]] = painted
        return self._fit_world(canvas, size)

    def _check_reaction_frame(self, frame, wear, entries, out):
        """Verify one captured reaction frame against the independent one."""
        import numpy as np
        from PIL import Image
        action, column = frame['action'], frame['column']
        attempt = frame['attempt']
        self.assertEqual(frame['camera'], (176, 294))
        self.assertEqual(frame['player'], (831, 779))
        self.assertEqual(frame['support'], (655, 485))
        self.assertEqual(frame['reaction']['heading'], 3)
        self.assertEqual(frame['heading'], 3)  # movement heading untouched
        row, mirrored = min(3, 8 - 3), 3 > 4
        self.assertEqual((row, mirrored), (3, False))
        cells, (ax, ay) = self._independent_cells(
            wear, action, entries, row, column)
        window = frame['window']
        size = frame['size']
        actual = frame['image'][..., :3]
        fitted_frames = [self._place_candidate(
            cells, order, frame['support'], ax, ay, size)
            for order in self.REACTION_ORDERS]
        sample = {'player': frame['player'], 'camera': frame['camera'],
                  'bodies': frame['bodies']}
        covered = self._covered_mask(sample, size)
        bodies_all = self._covered_mask(sample, size, over_hero=False)
        compare_full = np.zeros((size[1], size[0]), dtype=bool)
        for fitted in fitted_frames:
            compare_full |= fitted[..., 3] > 0
        compare_full &= ~covered
        compare = compare_full[window[1]:window[3], window[0]:window[2]]
        self.assertGreater(int(compare.sum()), 100)
        diffs = []
        expected_window = None
        for index, fitted in enumerate(fitted_frames):
            expected = fitted[window[1]:window[3], window[0]:window[2]]
            if index == 0:
                expected_window = expected
            wrong = compare & (actual != expected[..., :3]).any(axis=2)
            where = np.argwhere(wrong)[:6].tolist()
            self.assertEqual(
                int(wrong.sum()), 0,
                (action, attempt, column, index, where,
                 [(tuple(p), tuple(actual[p[0], p[1]]),
                   tuple(expected[p[0], p[1], :3])) for p in where]))
            diffs.append(int(wrong.sum()))
        order_diffs = int(((fitted_frames[0] != fitted_frames[1])
                           .any(axis=2))[window[1]:window[3],
                                          window[0]:window[2]][compare].sum())
        opaque = int((fitted_frames[0][..., 3] > 0).sum())
        # the earlier r3 table cross-checks MY reference on row 3 only
        self.assertEqual(opaque, self.R3_OPAQUE[action][column],
                         (action, column))
        controls = {}
        if column == 6:
            # every alternative goes through the SAME placement helper
            import training_wear as _tw
            def count_against(fitted, mask):
                expected = fitted[window[1]:window[3],
                                  window[0]:window[2]]
                return int((mask & (actual != expected[..., :3])
                            .any(axis=2)).sum())
            # 1) IDENTITY: the true pose through the alternatives path
            fitted = self._place_candidate(
                cells, self.REACTION_ORDERS[0], frame['support'], ax, ay,
                size)
            wrong = count_against(fitted, compare)
            self.assertEqual(wrong, 0)
            controls['identity'] = wrong
            # 2) the ordinary stance instead of the reaction
            stance_frames, rect = _tw.stance_cycle(
                frame['save'], frame['worn'], 3)
            anchor = _tw.stance_anchor(rect[2], False)
            self.assertEqual(tuple(anchor), _tw.HAD_SUPPORT_LOCAL)
            rgba = np.asarray(stance_frames[0].convert('RGBA'))
            canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
            x0 = frame['support'][0] - anchor[0]
            y0 = frame['support'][1] - anchor[1]
            self.assertTrue(0 <= x0 and 0 <= y0)
            canvas[y0:y0 + rgba.shape[0], x0:x0 + rgba.shape[1]] = rgba
            fitted = self._fit_world(canvas, size)
            fitted = np.array(fitted[window[1]:window[3],
                                     window[0]:window[2]])
            fitted[..., :3] &= np.array([248, 252, 248], dtype=np.uint8)
            wrong = int(((fitted[..., 3] > 0)
                         & (actual != fitted[..., :3]).any(axis=2)).sum())
            self.assertGreater(wrong, 0)  # the stance is NOT the reaction
            controls['stance'] = wrong
            # 3) another column: the candidate's OWN base rect, true support
            cells2, _ = self._independent_cells(
                wear, action, entries, row, (column + 1) % 12)
            fitted = self._place_candidate(
                cells2, self.REACTION_ORDERS[0], frame['support'], ax, ay,
                size)
            wrong = count_against(fitted, compare)
            self.assertGreater(wrong, 0)
            controls['column'] = wrong
            # 4) the old local support ONLY: same cells, same frame origin
            fitted = self._place_candidate(
                cells, self.REACTION_ORDERS[0], frame['support'],
                _tw.HAD_SUPPORT_LOCAL[0], _tw.HAD_SUPPORT_LOCAL[1], size)
            wrong = count_against(fitted, compare)
            self.assertGreater(wrong, 0)
            controls['support'] = wrong
            # 5) the realistic double body: the previous stance r3c0 with
            # support (25, 88) stays UNDER the reaction at the same world
            # point; both are painted in the common source grid and
            # neither is clipped by the other's frame
            reaction_full, (rox, roy) = self._paint(
                cells, self.REACTION_ORDERS[0])
            base_x = [x for kind, _c, x, _y in cells
                      if kind == 'base'][0]
            base_y = [y for kind, _c, _x, y in cells
                      if kind == 'base'][0]
            rx = frame['support'][0] - ax + rox - base_x
            ry = frame['support'][1] - ay + roy - base_y
            reaction_canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
            self.assertTrue(0 <= rx and 0 <= ry)
            reaction_canvas[ry:ry + reaction_full.shape[0],
                             rx:rx + reaction_full.shape[1]] = reaction_full
            solid = reaction_canvas[..., 3] == 255

            def under(stance_image):
                rgba = np.asarray(stance_image.convert('RGBA')).copy()
                rgba[..., :3] &= np.array([248, 252, 248], dtype=np.uint8)
                canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
                canvas[y0:y0 + rgba.shape[0], x0:x0 + rgba.shape[1]] = rgba
                canvas[solid] = reaction_canvas[solid]  # reaction on top
                fitted = self._fit_world(canvas, size)
                exp = fitted[window[1]:window[3], window[0]:window[2]]
                union = exp[..., 3] > 0
                raw = int((union & (actual != exp[..., :3])
                           .any(axis=2)).sum())
                front = int((union & ~covered[
                    window[1]:window[3], window[0]:window[2]]
                    & (actual != exp[..., :3]).any(axis=2)).sum())
                on_mask = int((compare & (actual != exp[..., :3])
                               .any(axis=2)).sum())
                return raw, front, on_mask
            raw, front, on_mask = under(stance_frames[0])
            self.assertGreater(raw, 0)
            self.assertEqual(on_mask, 0)  # 0 by construction on the mask
            controls['double_union'] = raw
            controls['double_union_excluding_front'] = front
            controls['double_on_reaction_mask'] = on_mask
            variants = [under(image)[0] for image in stance_frames]
            controls['double_variants'] = [min(variants), max(variants)]
        name = '%s-a%d-c%02d' % (action, attempt, column)
        Image.fromarray(actual, 'RGB').save(out / ('%s-actual.png' % name))
        Image.fromarray(expected_window[..., :3], 'RGB').save(
            out / ('%s-expected.png' % name))
        mask_image = np.zeros(actual.shape[:2], dtype=np.uint8)
        mask_image[compare] = 255
        Image.fromarray(mask_image, 'L').save(out / ('%s-mask.png' % name))
        diff = np.zeros_like(actual)
        where = compare & (actual != expected_window[..., :3]).any(axis=2)
        diff[where] = np.abs(
            actual.astype(int) - expected_window[..., :3].astype(int)
        )[where].clip(0, 255).astype(np.uint8)
        Image.fromarray(diff, 'RGB').save(out / ('%s-diff.png' % name))
        return {
            'name': name,
            'attempt': attempt, 'action': action, 'column': column,
            'photo': frame['photo'],
            'publication_ms': frame['reaction']['started'],
            'set_elapsed': frame['set_elapsed'],
            'model_ms': frame['model_ms'],
            'observed_real_ms': frame['observed_real_ms'],
            'display_lag_ms': frame['observed_real_ms']
            - frame['published_real_ms'] - frame['set_elapsed'],
            'heading': frame['reaction']['heading'],
            'camera': list(frame['camera']),
            'player': list(frame['player']),
            'support': list(frame['support']),
            'life': frame['life'], 'ap': frame['ap'],
            'saved_cast0': list(frame['saved_cast'][0]),
            'opaque_measured': opaque,
            'compared': int(compare.sum()),
            'diff_orders': diffs,
            'order_diffs': order_diffs,
            'controls': controls,
            'actual': actual, 'expected': expected_window[..., :3],
            'compare': compare, 'covered': covered[
                window[1]:window[3], window[0]:window[2]],
            'bodies_all': bodies_all[
                window[1]:window[3], window[0]:window[2]],
        }

    def _check_miss_frame(self, miss):
        """A miss during its result hold shows the ordinary stance."""
        import numpy as np
        import training_wear
        heading = miss['heading']
        frames, rect = training_wear.stance_cycle(
            miss['save'], miss['worn'], heading)
        row, mirrored = min(heading, 8 - heading), heading > 4
        anchor = training_wear.stance_anchor(rect[2], mirrored)
        actual = miss['image'][..., :3]
        window, size = miss['window'], miss['size']
        covered = self._covered_mask(miss, size)[
            window[1]:window[3], window[0]:window[2]]
        matches = []
        for frame in frames:
            canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
            x0 = miss['support'][0] - anchor[0]
            y0 = miss['support'][1] - anchor[1]
            rgba = np.asarray(frame.convert('RGBA'))
            canvas[y0:y0 + rgba.shape[0], x0:x0 + rgba.shape[1]] = rgba
            fitted = np.array(self._fit_world(canvas, size)[
                window[1]:window[3], window[0]:window[2]])
            fitted[..., :3] &= np.array([248, 252, 248], dtype=np.uint8)
            mask = (fitted[..., 3] > 0) & ~covered
            matches.append(bool(not (mask & (actual != fitted[..., :3])
                                      .any(axis=2)).any()))
        self.assertTrue(any(matches), (miss['attempt'], miss['column'],
                                       matches))

    def _attack_region(self, frames, wear, entries):
        """The fixed PhotoImage rect of the counter-attack acceptance.

        Computed from the frames' own support, the assembled attack base
        rect and the stance BEFORE any comparison (never shrunk after a
        mismatch), with an 8 px margin and clipped inside the photo.
        Every true candidate's drawn pixels are asserted inside it by
        ``_check_attack_frame``.
        """
        import numpy as np
        import training_wear as _tw
        frame = frames[0]
        support = frame['support']
        size = frame['size']
        sx, sy = size[0] / 1024.0, size[1] / 768.0
        _frames, rect = _tw.attack_cycle(frame['save'], frame['worn'], 1,
                                        True)
        stance_frames, stance_rect = _tw.stance_cycle(
            frame['save'], frame['worn'], 3)
        rects = [(support[0] - rect[2], support[1] - 98, rect[2], rect[3]),
                 (support[0] - 40, support[1] - 98, rect[2], rect[3]),
                 (support[0] - _tw.HAD_SUPPORT_LOCAL[0],
                  support[1] - _tw.HAD_SUPPORT_LOCAL[1],
                  stance_rect[2], stance_rect[3])]
        wx0 = min(r[0] for r in rects)
        wy0 = min(r[1] for r in rects)
        wx1 = max(r[0] + r[2] for r in rects)
        wy1 = max(r[1] + r[3] for r in rects)
        margin = 8
        region = (int((wx0 - margin) * sx), int((wy0 - margin) * sy),
                  int(np.ceil((wx1 + margin) * sx)),
                  int(np.ceil((wy1 + margin) * sy)))
        self.assertTrue(0 <= region[0] and 0 <= region[1]
                        and region[2] <= size[0] and region[3] <= size[1],
                        region)
        return region

    def _check_attack_frame(self, frame, wear, entries, base, region, out):
        """Verify one captured counter-attack column independently.

        The direction is recomputed from the recorded vector with the
        five-row model (never trusted from the record), the pose is cut
        from the raw HAD/IAD records by hand and composed over the
        hero-free lightmap and the real neighbours at the hero's world
        point - the whole fixed region, exact RGB, both admissible orders.
        Every false candidate goes through the SAME composition helper.
        """
        import numpy as np
        from PIL import Image
        import training_wear as _tw
        from participant_body import attack_direction
        record = frame['attack']
        column = frame['column']
        direction = attack_direction(tuple(record['vector']), 5)
        self.assertEqual(direction, (record['row'], record['mirrored']))
        self.assertEqual(direction, (1, True))
        self.assertEqual(tuple(frame['support']), (655, 485))
        row, mirrored = direction
        cells, (ax_had, ay) = self._independent_cells(
            wear, 'ss_attack', entries, row, column)
        _frames, rect = _tw.attack_cycle(frame['save'], frame['worn'], row,
                                        mirrored)
        ax = rect[2] - ax_had if mirrored else ax_had
        self.assertEqual((ax, ay), (29, 98))
        # the whole frame is reflected ONCE about the base rect's axis,
        # then placed with the mirrored support - the same rule the
        # product's attack_frame uses
        cells = self._mirror_cells(cells) if mirrored else cells
        expected = self._wide_frame(frame, base, wear, entries, region,
                                    row=row, ax=ax, action='ss_attack',
                                    cells=cells)
        window = frame['window']
        actual = frame['image'][region[1] - window[1]:region[3] - window[1],
                                region[0] - window[0]:region[2] - window[0],
                                :3]
        diffs = []
        for order, image, _hero in expected:
            wrong = (actual != np.asarray(image)[..., :3]).any(axis=2)
            where = np.argwhere(wrong)[:6].tolist()
            self.assertEqual(
                int(wrong.sum()), 0,
                (frame['attempt'], column, order, where, frame['detail'],
                 frame['training']))
            diffs.append(int(wrong.sum()))
        # the opaque table of the earlier acceptance (mirrored r1, before
        # any overlap of the neighbours)
        fitted = self._place_candidate(cells, self.REACTION_ORDERS[0],
                                       frame['support'], ax, ay,
                                       frame['size'])
        opaque = int((fitted[..., 3] > 0).sum())
        self.assertEqual(opaque, self.ATTACK_OPAQUE[column], column)
        # -- Ilon in his own fixed region -----------------------------
        ilon = self._check_ilon_region(frame, base, cells, ax, ay)
        # coverage: every drawn pixel of the true candidate is inside the
        # fixed region
        ys, xs = np.nonzero(fitted[..., 3])
        self.assertTrue(region[0] <= xs.min() and xs.max() < region[2]
                        and region[1] <= ys.min() and ys.max() < region[3],
                        (region, xs.min(), xs.max(), ys.min(), ys.max()))
        controls = {}
        if column == 5:
            def count(ax_alt, column_alt=None, cells_alt=None):
                alt = self._wide_frame(frame, base, wear, entries, region,
                                       row=row, ax=ax_alt,
                                       column=column_alt,
                                       action='ss_attack',
                                       cells=cells_alt)
                return min(int((actual != np.asarray(image)[..., :3])
                               .any(axis=2).sum())
                           for _order, image, _hero in alt)
            straight, _ = self._independent_cells(
                wear, 'ss_attack', entries, row, column)
            controls['no_mirror'] = count(40, cells_alt=straight)
            controls['wrong_support'] = count(28)
            controls['other_column'] = count(ax, (column + 1) % 12)
            # the stance left under the hero: its own frame at its own
            # support, through the same product placement helper
            stance_frames, _stance_rect = _tw.stance_cycle(
                frame['save'], frame['worn'], 3)
            rgba = np.asarray(stance_frames[0].convert('RGBA')).copy()
            rgba[..., :3] &= np.array([248, 252, 248], dtype=np.uint8)
            image = _expected_region(
                base, {'bodies': frame['bodies'], 'sprite': None,
                       'player_anchor': None, 'camera': frame['camera'],
                       'player_xy': frame['player']},
                region, None, None, None,
                player_override=(tuple(frame['player']),
                                 Image.fromarray(rgba, 'RGBA'),
                                 tuple(_tw.HAD_SUPPORT_LOCAL)),
                installed=frame['size'])
            controls['stance_under'] = int(
                (actual != np.asarray(image)[..., :3]).any(axis=2).sum())
            for key, value in controls.items():
                self.assertGreater(value, 0, key)
        name = 'attack-a%d-c%02d' % (frame['attempt'], column)
        Image.fromarray(actual, 'RGB').save(out / ('%s-actual.png' % name))
        Image.fromarray(np.asarray(expected[0][1])[..., :3], 'RGB').save(
            out / ('%s-expected.png' % name))
        diff = np.zeros_like(actual)
        where = (actual != np.asarray(expected[0][1])[..., :3]).any(axis=2)
        diff[where] = np.abs(
            actual.astype(int)
            - np.asarray(expected[0][1])[..., :3].astype(int)
        )[where].clip(0, 255).astype(np.uint8)
        Image.fromarray(diff, 'RGB').save(out / ('%s-diff.png' % name))
        return {
            'name': name, 'attempt': frame['attempt'], 'column': column,
            'photo': frame['photo'],
            'started': record['started'],
            'set_elapsed': frame['set_elapsed'],
            'vector': list(record['vector']),
            'row': row, 'mirrored': mirrored, 'anchor': [ax, ay],
            'support': list(frame['support']),
            'camera': list(frame['camera']), 'player': list(frame['player']),
            'life': frame['life'], 'ap': frame['ap'],
            'saved_cast0': list(frame['saved_cast'][0]),
            'opaque_measured': opaque,
            'compared': int(actual.shape[0] * actual.shape[1]),
            'diff_orders': diffs,
            'controls': controls,
            'ilon': ilon,
            'actual': actual, 'expected': np.asarray(expected[0][1])[..., :3],
        }

    REGION_ILON = (400, 202, 460, 284)

    def _check_ilon_region(self, frame, base, hero_cells=None, hero_ax=None,
                           hero_ay=None):
        """Ilon's own fixed-region check, independent of his product body.

        The cell is cut by the test's own CSX decoder and PAD read, the
        direction is folded from the reversed shot vector by the test's own
        five-row formula, and the whole region must match exactly - the
        hero's independently assembled cell is drawn too, so his overhang
        is never ignored.
        """
        import math
        import numpy as np
        from PIL import Image
        from combat_sim import AI_ACTOR_PERSON_LABELS
        from participant_body import person_script_resource
        from person_labels import load_person_labels
        from save_reader import load_hero_tail, load_world
        from scene_render import _appearance_paks
        _scripts, persons = _appearance_paks()
        with open(str(RL5_SAVE), 'rb') as handle:
            world = load_world(handle.read())[1]
        labels = load_person_labels()
        person_id = [c.name for c in load_hero_tail(world).children
                     if labels.get(c.name_id)
                     == AI_ACTOR_PERSON_LABELS['ilon']][0]
        family = person_script_resource(_scripts, person_id).lower()
        self.assertEqual(family, 'l0.m14_ghost_guard')
        stay = _pad_record_independent(persons, family, 'tb_stay')
        suffer = _pad_record_independent(persons, family, 'suffer')
        self.assertEqual(suffer[:4], (12, 5, 75, 97))
        self.assertEqual(suffer[4:], (38, 83))
        ilon_world = (882, 730)
        region = self.REGION_ILON
        window, size = frame['window'], frame['size']
        actual = frame['image'][region[1] - window[1]:region[3] - window[1],
                                region[0] - window[0]:region[2] - window[0],
                                :3]
        column = frame['column']
        hit = column is not None and frame['attempt'] == 3
        # exactly one participant at his point, and the right body
        bodies = [b for b in frame['bodies']
                  if tuple(round(v) for v in b['world_position'])
                  == ilon_world]
        self.assertEqual(len(bodies), 1)
        self.assertEqual(bodies[0]['action'],
                         'suffer' if hit else 'tb_stay', bodies[0])
        if hit:
            vx, vy = frame['attack']['vector']
            dx, dy = -vx, -vy
            k = int(round(math.atan2(-dx, -dy) * 8 / (2 * math.pi))) % 8
            row, mirrored = min(k, 8 - k), k > 4
            self.assertEqual((row, mirrored), (3, False))
            ax, ay = suffer[4], suffer[5]
            cell = _sheet_cell(persons, family, 'suffer', row, column,
                               suffer)
        else:
            ax, ay = stay[4], stay[5]
            cell = _sheet_cell(persons, family, 'tb_stay', 3, 0, stay)
        # the frame bounds on the ACTUAL installed size are inside the
        # fixed region
        sx, sy = size[0] / 1024.0, size[1] / 768.0
        x0 = ilon_world[0] - frame['camera'][0] - ax
        y0 = ilon_world[1] - frame['camera'][1] - ay
        self.assertGreaterEqual(int(math.floor(x0 * sx)), region[0])
        self.assertGreaterEqual(int(math.floor(y0 * sy)), region[1])
        self.assertLessEqual(int(math.ceil((x0 + cell.width) * sx)),
                             region[2])
        self.assertLessEqual(int(math.ceil((y0 + cell.height) * sy)),
                             region[3])
        snap = {'bodies': frame['bodies'], 'sprite': frame['sprite'],
                'player_anchor': frame['player_anchor'],
                'camera': frame['camera'], 'player_xy': frame['player']}
        override = None
        if hero_cells is not None:
            painted, (ox, oy) = self._paint(hero_cells,
                                           self.REACTION_ORDERS[0])
            hero_base_x = [x for kind, _c, x, _y in hero_cells
                           if kind == 'base'][0]
            hero_base_y = [y for kind, _c, _x, y in hero_cells
                           if kind == 'base'][0]
            override = (tuple(frame['player']),
                        Image.fromarray(painted, 'RGBA'),
                        (hero_ax - ox + hero_base_x,
                         hero_ay - oy + hero_base_y))

        def count(cell_alt, anchor_alt, under=None):
            image = _expected_region(
                base, snap, region, ilon_world, cell_alt, anchor_alt,
                skip_actor=ilon_world, player_override=override,
                under=under, installed=size)
            return int((actual != np.asarray(image)[..., :3])
                       .any(axis=2).sum())

        errors = count(cell, (ax, ay))
        self.assertEqual(errors, 0, (frame['attempt'], column))
        controls = {}
        if hit:
            stance_cell = _sheet_cell(persons, family, 'tb_stay', 3, 0,
                                      stay)
            stance_anchor = (stay[4], stay[5])
            controls['stance'] = count(stance_cell, stance_anchor)
            controls['wrong_support'] = count(cell, stance_anchor)
            controls['next_column'] = min(
                count(_sheet_cell(persons, family, 'suffer', row, other,
                                  suffer), (ax, ay))
                for other in range(12) if other != column)
            controls['double_body'] = count(
                cell, (ax, ay),
                under=(ilon_world, stance_cell, stance_anchor))
            if column == 0:
                # the stated exception: c0 repeats the stance's silhouette,
                # so the stance left under it is completely hidden and the
                # double body is invisible by construction - reported as 0,
                # never given a made-up gap (the stance-alone value is the
                # measured one, kept in the manifest, not asserted to 0)
                self.assertEqual(controls['double_body'], 0)
                self.assertLess(controls['stance'],
                                min(controls['next_column'],
                                    controls['wrong_support']))
            else:
                self.assertGreater(controls['double_body'], 0)
                self.assertGreater(controls['stance'], 0)
            self.assertGreater(controls['wrong_support'], 0)
            self.assertGreater(controls['next_column'], 0)
        # the hero's own region really holds part of Ilon: counted from
        # the snapshot body, never ignored
        hero_region = self._last_region
        canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
        body = bodies[0]
        bf = np.asarray(body['frame'].convert('RGBA'))
        bx = int(round(body['world_position'][0] - frame['camera'][0]
                       - body['anchor'][0]))
        by = int(round(body['world_position'][1] - frame['camera'][1]
                       - body['anchor'][1]))
        canvas[by:by + bf.shape[0], bx:bx + bf.shape[1]] = bf
        fitted = np.asarray(Image.fromarray(canvas, 'RGBA').resize(
            size, Image.NEAREST))
        overlap = (fitted[..., 3] > 0)[hero_region[1]:hero_region[3],
                                      hero_region[0]:hero_region[2]]
        hero_pixels = int(overlap.sum())
        self.assertGreaterEqual(hero_pixels, 43)
        self.assertLessEqual(hero_pixels, 61)
        return {'errors': errors, 'controls': controls,
                'opaque': int((np.asarray(cell)[..., 3] > 0).sum()),
                'hero_region_pixels': hero_pixels,
                'cell_sha256': __import__('hashlib').sha256(
                    np.asarray(cell).tobytes()).hexdigest()}

    def _wide_region(self, frames, wear, entries):
        """One fixed PhotoImage rectangle covering the stance and both
        reaction orders of every checked frame, with margin.

        Computed from the assembled frames BEFORE any comparison, never
        shrunk after a mismatch; the coverage of every mask is asserted.
        """
        import numpy as np
        import training_wear as _tw
        stance_frames, _rect = _tw.stance_cycle(
            frames[0]['save'], frames[0]['worn'], 3)
        stance_size = stance_frames[0].size
        wx0 = wy0 = None
        wx1 = wy1 = None
        for frame in frames:
            cells, (ax, ay) = self._independent_cells(
                wear, frame['action'], entries, 3, frame['column'])
            base_x = [x for kind, _c, x, _y in cells if kind == 'base'][0]
            base_y = [y for kind, _c, _x, y in cells if kind == 'base'][0]
            rects = [(frame['support'][0] - _tw.HAD_SUPPORT_LOCAL[0],
                      frame['support'][1] - _tw.HAD_SUPPORT_LOCAL[1],
                      stance_size[0], stance_size[1])]
            for order in self.REACTION_ORDERS:
                painted, (ox, oy) = self._paint(cells, order)
                x0 = frame['support'][0] - ax + ox - base_x
                y0 = frame['support'][1] - ay + oy - base_y
                rects.append((x0, y0, painted.shape[1], painted.shape[0]))
            for x, y, w, h in rects:
                wx0 = x if wx0 is None else min(wx0, x)
                wy0 = y if wy0 is None else min(wy0, y)
                wx1 = x + w if wx1 is None else max(wx1, x + w)
                wy1 = y + h if wy1 is None else max(wy1, y + h)
        margin = 8
        size = frames[0]['size']
        sx, sy = size[0] / 1024.0, size[1] / 768.0
        region = (int((wx0 - margin) * sx), int((wy0 - margin) * sy),
                  int(np.ceil((wx1 + margin) * sx)),
                  int(np.ceil((wy1 + margin) * sy)))
        self.assertTrue(0 <= region[0] and 0 <= region[1]
                        and region[2] <= size[0] and region[3] <= size[1],
                        region)
        # coverage: every stance and reaction mask of every frame lies in
        # the fixed region
        for frame in frames:
            cells, (ax, ay) = self._independent_cells(
                wear, frame['action'], entries, 3, frame['column'])
            for order in self.REACTION_ORDERS:
                fitted = self._place_candidate(
                    cells, order, frame['support'], ax, ay, size)
                ys, xs = np.nonzero(fitted[..., 3] > 0)
                self.assertTrue(
                    int(xs.min()) >= region[0] and int(ys.min()) >= region[1]
                    and int(xs.max()) < region[2]
                    and int(ys.max()) < region[3], (region, xs.min(),
                                                    xs.max(), ys.min(),
                                                    ys.max()))
        return region

    def _wide_frame(self, frame, base, wear, entries, region, row=3,
                    ax=None, ay=None, column=None, action=None, cells=None,
                    ilon=None, under=None):
        """The independent whole-region composition of one shown frame.

        Returns [(order, expected PIL image, hero rect)] - the background is
        the lightmap without the hero, the real neighbours come from the
        compose snapshot, and the independently assembled pose is inserted
        at the hero's own world Y. The default is the reaction row; the
        counter-attack passes its own row, mirrored support and column.
        """
        import numpy as np
        from PIL import Image
        if cells is None:
            cells, (ax_had, ay_had) = self._independent_cells(
                wear, action or frame['action'], entries, row,
                frame['column'] if column is None else column)
            if ay is None:
                ay = ay_had
        elif ay is None:
            ay = 98
        ax = ax if ax is not None and cells is not None else (
            ax_had if ax is None else ax)
        base_x = [x for kind, _c, x, _y in cells if kind == 'base'][0]
        base_y = [y for kind, _c, _x, y in cells if kind == 'base'][0]
        snap = {'bodies': frame['bodies'], 'sprite': None,
                'player_anchor': None,
                'camera': frame['camera'], 'player_xy': frame['player']}
        expected = []
        ilon_world, ilon_cell, ilon_anchor = ilon or (None, None, None)
        orders = (self.REACTION_ORDERS if len(cells) == 5
                  else [tuple(kind for kind, _c, _x, _y in cells)])
        for order in orders:
            painted, (ox, oy) = self._paint(cells, order)
            cell = Image.fromarray(painted, 'RGBA')
            anchor = (ax + base_x - ox, ay + base_y - oy)
            image = _expected_region(
                base, snap, region, ilon_world, ilon_cell, ilon_anchor,
                skip_actor=ilon_world,
                player_override=(tuple(frame['player']), cell, anchor),
                under=under, installed=frame['size'])
            expected.append((order, image,
                             (frame['support'][0] - anchor[0],
                              frame['support'][1] - anchor[1],
                              painted.shape[1], painted.shape[0])))
        return expected

    def _check_wide_frame(self, frame, wear, entries, region, base):
        """Exact RGB over ONE fixed region against the independent scene."""
        import numpy as np
        from PIL import Image
        window = frame['window']
        rx0, ry0 = region[0] - window[0], region[1] - window[1]
        rx1, ry1 = region[2] - window[0], region[3] - window[1]
        actual_full = frame['image'][..., :3]
        self.assertTrue(rx0 >= 0 and ry0 >= 0
                        and rx1 <= actual_full.shape[1]
                        and ry1 <= actual_full.shape[0], (region, window))
        actual = Image.fromarray(actual_full[ry0:ry1, rx0:rx1], 'RGB')
        rows = []
        for order, expected, hero_rect in self._wide_frame(
                frame, base, wear, entries, region):
            count, box, first = _compare(actual, expected)
            reason = None
            if first is not None:
                wx = first[0] + region[0]
                wy = first[1] + region[1]
                sx, sy = frame['size'][0] / 1024.0, frame['size'][1] / 768.0
                in_hero = (hero_rect[0] * sx <= wx < (hero_rect[0]
                                                     + hero_rect[2]) * sx
                           and hero_rect[1] * sy <= wy < (hero_rect[1]
                                                         + hero_rect[3]) * sy)
                owner = 'background'
                for index, body in enumerate(frame['bodies']):
                    bx = (body['world_position'][0] - body['anchor'][0]) * sx
                    by = (body['world_position'][1] - body['anchor'][1]) * sy
                    if (bx <= wx < bx + body['frame'].width * sx
                            and by <= wy < by + body['frame'].height * sy):
                        owner = 'body %d %s at %r y=%r' % (
                            index, body.get('actor'),
                            tuple(round(v) for v in body['world_position']),
                            round(body['world_position'][1]))
                reason = ('hero rect (%s; bodies %r)' % (
                    'inside' if in_hero else 'outside',
                    [round(b['world_position'][1])
                     for b in frame['bodies']]) if True else '') \
                    + ' owner %s' % owner
                actual_px = actual.getpixel(first)
                expected_px = expected.getpixel(first)
                self.fail('wide mismatch %s a%d c%d order %d first %r '
                          '(photo %r): actual %r expected %r - %s '
                          '[count %d box %r]'
                          % (frame['action'], frame['attempt'],
                             frame['column'], self.REACTION_ORDERS.index(
                                 order), first, (wx, wy), actual_px,
                             expected_px, reason, count, box))
            rows.append({'order': list(order), 'compared': (
                region[2] - region[0]) * (region[3] - region[1]),
                'diffs': count})
        return rows

    def _prove_checker_sensitivity(self, frames, wear, entries, region,
                                   base):
        """Feed corrupted samples to the shared checker; each must fail.

        Not "an artificial picture differs from the installed one": the
        corrupted sample goes through the SAME exact-region criterion as
        the real frame and the failure must name the corrupted pixel.
        """
        import numpy as np
        import training_wear as _tw
        from PIL import Image
        union = np.zeros((frames[0]['size'][1], frames[0]['size'][0]),
                         dtype=bool)
        masks = {}
        for frame in frames:
            cells, (ax, ay) = self._independent_cells(
                wear, frame['action'], entries, 3, frame['column'])
            fitted = self._place_candidate(
                cells, self.REACTION_ORDERS[0], frame['support'], ax, ay,
                frame['size'])
            masks[(frame['attempt'], frame['column'])] = fitted[..., 3] > 0
            union |= fitted[..., 3] > 0
        proofs = []
        for frame in [f for f in frames if f['column'] == 6]:
            key = (frame['attempt'], frame['column'])
            mask = masks[key]
            image = frame['image'][..., :3].copy()
            ys, xs = np.nonzero(mask)
            inside = [(int(x), int(y)) for x, y in zip(xs, ys)
                      if region[0] <= x < region[2]
                      and region[1] <= y < region[3]][0]
            self._require_failure(frame, image, inside, wear, entries,
                                  region, proofs, 'inside_silhouette',
                                  base)
            ys, xs = np.nonzero(union & ~mask)
            outside = [(int(x), int(y)) for x, y in zip(xs, ys)
                       if region[0] <= x < region[2]
                       and region[1] <= y < region[3]][0]
            self._require_failure(frame, image, outside, wear, entries,
                                  region, proofs, 'outside_mask_in_union',
                                  base)
        # a constant stance left under EVERY frame
        for frame in frames:
            stance_frames, _rect = _tw.stance_cycle(
                frame['save'], frame['worn'], 3)
            canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
            x0 = frame['support'][0] - _tw.HAD_SUPPORT_LOCAL[0]
            y0 = frame['support'][1] - _tw.HAD_SUPPORT_LOCAL[1]
            rgba = np.asarray(stance_frames[0].convert('RGBA')).copy()
            rgba[..., :3] &= np.array([248, 252, 248], dtype=np.uint8)
            canvas[y0:y0 + rgba.shape[0], x0:x0 + rgba.shape[1]] = rgba
            stance_fit = self._fit_world(canvas, frame['size'])
            cells, (ax, ay) = self._independent_cells(
                wear, frame['action'], entries, 3, frame['column'])
            reaction_fit = self._place_candidate(
                cells, self.REACTION_ORDERS[0], frame['support'], ax, ay,
                frame['size'])
            visible = (stance_fit[..., 3] > 0) & ~(reaction_fit[..., 3] > 0)
            image = frame['image'][..., :3].copy()
            window = frame['window']
            visible = visible[window[1]:window[3], window[0]:window[2]]
            stance_rgb = stance_fit[window[1]:window[3],
                                    window[0]:window[2]][..., :3]
            image[visible] = stance_rgb[visible]
            with self.assertRaises(AssertionError) as caught:
                self._check_wide_frame(dict(frame, image=image),
                                       wear, entries, region, base)
            proofs.append({'attempt': frame['attempt'],
                           'column': frame['column'],
                           'kind': 'stance_under_all_frames',
                           'visible': int(visible.sum()),
                           'caught': str(caught.exception)[:120]})
        return proofs

    def _require_failure(self, frame, image, point, wear, entries, region,
                         proofs, kind, base):
        window = frame['window']
        lx, ly = point[0] - window[0], point[1] - window[1]
        self.assertTrue(0 <= lx < image.shape[1] and 0 <= ly < image.shape[0])
        corrupted = image.copy()
        corrupted[ly, lx, 0] ^= 1
        with self.assertRaises(AssertionError) as caught:
            self._check_wide_frame(dict(frame, image=corrupted),
                                   wear, entries, region, base)
        local = (point[0] - region[0], point[1] - region[1])
        self.assertIn(str(local), str(caught.exception))
        proofs.append({'attempt': frame['attempt'],
                       'column': frame['column'], 'kind': kind,
                       'point': list(point),
                       'caught': str(caught.exception)[:120]})

    def _independent_cells(self, wear, action, entries, row, column):
        """[(kind, rgba cell, x, y)] cut from the raw records by hand.

        Uses only the low-level reads (wear_formats HAD/IAD blocks,
        csx.decode) - none of the product's descriptors, orders, support or
        assembly helpers.
        """
        from csx import decode as decode_csx
        from wear_formats import had_blocks, iad_blocks, parse_had, parse_iad
        tag = self.REACTION_TAGS[action]
        sep = '\\'  # the wear.pak member separator
        had = parse_had(wear.read(sep.join(['wear', 'xbows_guns',
                                           'xbows_guns.had'])))
        record = next(r for r in had.records if r.tag == tag)
        (h1, t1), _rest = had_blocks(record)
        base_h1 = h1
        base = decode_csx(wear.read(sep.join(
            ['wear', 'xbows_guns', 'animation', action + '.csx'])))
        items = [('base', base, h1[1], len(t1) // h1[1], h1[2], h1[3])]
        for kind, group, _tech in entries:
            member = sep.join(['wear', 'xbows_guns', kind, group.lower(),
                               group.lower() + '.iad'])
            iad = parse_iad(wear.read(member))  # a list of records
            record = next(r for r in iad if r.tag == tag)
            (h1, t1), _rest = iad_blocks(record)
            sheet = decode_csx(wear.read(sep.join(
                ['wear', 'xbows_guns', kind, group.lower(), 'animation',
                 action + '.csx'])))
            items.append((kind, sheet, h1[0], len(t1) // h1[0], h1[3],
                          h1[4]))
        cells = []
        for kind, sheet, columns, rows, x, y in items:
            self.assertEqual(sheet.width % columns, 0, kind)
            self.assertEqual(sheet.height % rows, 0, kind)
            cells.append((kind, self._raw_cell(sheet, columns, rows,
                                              row, column), x, y))
        # the action's own HAD support (h1[6], h1[7]), never the stance's
        return cells, (base_h1[6], base_h1[7])

    @staticmethod
    def _mirror_cells(cells):
        """[(kind, mirrored cell, x', y)] about the base rect's axis.

        The whole frame is reflected once (W - x - w of each cell in the
        base rect's coordinates), never each layer by a different rule.
        """
        base = [cell for kind, cell, _x, _y in cells if kind == 'base'][0]
        base_x = [x for kind, _c, x, _y in cells if kind == 'base'][0]
        return [(kind, cell[:, ::-1],
                 2 * base_x + base.shape[1] - x - cell.shape[1], y)
                for kind, cell, x, y in cells]

    @staticmethod
    def _raw_cell(sheet, columns, rows, row, column):
        """One cell read from the decoded CSX by the documented grid rule."""
        import numpy as np
        framew, frameh = sheet.width // columns, sheet.height // rows
        out = np.zeros((frameh, framew, 4), dtype=np.uint8)
        for yy in range(frameh):
            sy = row * frameh + yy
            if sy >= sheet.height:
                continue
            for xx in range(framew):
                sx = column * framew + xx
                if sx >= sheet.width:
                    continue
                if sheet.pixels[sy * sheet.width + sx] < 0:
                    continue  # the fill colour is not part of the cell
                out[yy, xx] = sheet.rgba(sx, sy)
        return out

    @staticmethod
    def _paint(cells, order):
        """Compose the cells bottom-up in ``order``; (rgba, (x0, y0)).

        The RGB565 truncation is the measured colour model, applied here
        by the test itself; alpha is binary and checked.
        """
        import numpy as np
        for _kind, cell, _x, _y in cells:
            alpha = cell[..., 3]
            assert ((alpha == 0) | (alpha == 255)).all()
        xs = [x for _k, _c, x, _y in cells] + \
             [x + c.shape[1] for _k, c, x, _y in cells]
        ys = [y for _k, _c, _x, y in cells] + \
             [y + c.shape[0] for _k, c, _x, y in cells]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        frame = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
        by_kind = {kind: (cell, x, y) for kind, cell, x, y in cells}
        for kind in order:
            cell, x, y = by_kind[kind]
            region = frame[y - y0:y - y0 + cell.shape[0],
                           x - x0:x - x0 + cell.shape[1]]
            solid = cell[..., 3] == 255
            colour = cell[solid][:, :3] & np.array([248, 252, 248],
                                                  dtype=np.uint8)
            region[solid] = np.concatenate(
                [colour, np.full((colour.shape[0], 1), 255,
                                 dtype=np.uint8)], axis=1)
        return frame, (x0, y0)
    def test_training_walk_shows_intermediate_steps_in_a_hidden_window(self):
        # The click must return before the arrival; the walk then advances
        # through the viewer's own 16 ms scheduler and the widget really
        # shows intermediate world positions and step columns.
        rows = []

        def driver(ctx):
            import hashlib
            import time
            from unittest import mock
            import replay.input_play as ip
            root, record, click = ctx['root'], ctx['record'], ctx['click']
            training, end, _attack, ground = ctx['find'](root)
            real = ip.compose_movement_view
            observed = []

            def recording(*a, **k):
                out = real(*a, **k)
                observed.append((k.get('presentation'), out))
                return out
            patcher = mock.patch.object(ip, 'compose_movement_view', recording)
            patcher.start()
            self.addCleanup(patcher.stop)
            root.update()

            clock = [time.monotonic()]

            def pump():
                # one real scheduler interval: the 16 ms tick becomes due.
                # The game clock is controlled (40 ms per pump), so a loaded
                # machine cannot collapse the whole route into one advance.
                clock[0] += 0.040
                deadline = time.perf_counter() + 0.04
                while time.perf_counter() < deadline:
                    root.update()
                    time.sleep(0.005)
                root.update()

            clk = mock.patch.object(time, 'monotonic', lambda: clock[0])
            clk.start()
            self.addCleanup(clk.stop)

            frames = []

            def shot(tag):
                from PIL import Image
                entry = sample(tag)
                ui = ctx['captured'][-1]
                presentation = observed[-1][0] if observed else None
                image = ctx['last_image']()
                widget_name = 'frame-%02d-widget.png' % len(frames)
                image.save(str(out / 'frames' / widget_name))
                composition = observed[-1][1] if observed else None
                composition_name = None
                mismatch = None
                hero_clean = None
                hero_crop_match = None
                if composition is not None:
                    import numpy
                    composition_name = 'frame-%02d-composition.png' % len(frames)
                    composition.save(str(out / 'frames' / composition_name))
                    expected = composition.resize(
                        image.size, Image.Resampling.NEAREST)
                    a = numpy.asarray(expected).astype(int)
                    b = numpy.asarray(image).astype(int)
                    diff = (a != b).any(-1)
                    ys, xs = numpy.nonzero(diff)
                    if len(ys):
                        mismatch = {'count': int(len(ys)),
                                    'bbox': [int(xs.min()), int(ys.min()),
                                             int(xs.max()), int(ys.max())]}
                    hx, hy = entry['hero_at']
                    hero_clean = bool(not diff[max(0, hy - 120):hy + 10,
                                               max(0, hx - 40):hx + 40].any())
                    hero_crop_match = (
                        expected.crop(entry['hero_box']).tobytes()
                        == image.crop(entry['hero_box']).tobytes())
                direction = (tuple(presentation.direction)
                             if hasattr(presentation, 'direction') else None)
                frames.append({
                    'tag': tag,
                    'widget': widget_name,
                    'composition': composition_name,
                    'time_ms': ui.movement.tick_clock,
                    'cell': entry['cell'],
                    'float': list(entry['float']),
                    'heading': entry['heading'],
                    'ap': entry['ap'],
                    'cast_ap': entry['cast_ap'],
                    'ticks': entry['ticks'],
                    'walk_ticks': entry['walk_ticks'],
                    'presentation': entry['presentation'],
                    'row': direction[0] if direction else None,
                    'mirror': direction[1] if direction else None,
                    'column': entry['column'],
                    'widget_sha256': entry['image_sha256'],
                    'hash_basis': 'PIL Image.tobytes() of the RGBA frame, '
                                  'not the PNG file bytes',
                    'composition_sha256': (hashlib.sha256(
                        composition.tobytes()).hexdigest()
                        if composition is not None else None),
                    'widget_vs_composition': mismatch,
                    'hero_region_widget_matches': hero_clean,
                    'hero_crop_matches_composition': hero_crop_match,
                    'hero_crop_sha256': entry['hero_crop_sha256'],
                    'label': entry['label'],
                })
                return entry

            def sample(tag):
                # let the pending idle repaint run before reading the widget
                root.update_idletasks()
                ui = ctx['captured'][-1]
                presentation = observed[-1][0] if observed else None
                sk = ui.state.get('skirmish')
                image = ctx['last_image']()
                view = widget_map_view(root, ui, ground)
                hero_world = ui.movement.controlled.world_position
                point = view.world_to_widget(hero_world)
                hx = int(point[0] - view.image_rect[0])
                hy = int(point[1] - view.image_rect[1])
                hero_box = (max(0, hx - 40), max(0, hy - 120),
                            min(image.size[0], hx + 40),
                            min(image.size[1], hy + 10))
                crop = image.crop(hero_box)
                entry = {
                    'tag': tag,
                    'cell': tuple(ui.movement.current_cell),
                    'float': tuple(ui.movement.controlled.float_world),
                    'heading': ui.movement.heading,
                    'moving': ui.movement.moving,
                    'turning': ui.movement.turning,
                    'ticks': (ui.state.get('walk_command') or {}).get('ticks'),
                    'walk_ticks': (ui.state.get('walk_command')
                                   or {}).get('walk_ticks'),
                    'presentation': type(presentation).__name__
                    if presentation is not None else None,
                    'row_mirror': list(presentation.direction)
                    if hasattr(presentation, 'direction') else None,
                    'column': getattr(presentation, 'column', None)
                    if hasattr(presentation, 'column') else None,
                    'phase_first': getattr(presentation, 'first', None),
                    'ap': sk['state']['pools']['hero'][1] if sk else None,
                    'cast_ap': ((ui.state.get('saved_cast') or [None])[0]
                                or [None, None, None])[2],
                    'pending': ui.state.get('walk_command') is not None,
                    'label': str(ui.label.cget('text')) if ui.label else None,
                    'hero_crop_sha256': hashlib.sha256(
                        crop.tobytes()).hexdigest(),
                    'hero_at': [hx, hy],
                    'hero_box': hero_box,
                    'image_sha256': hashlib.sha256(
                        image.tobytes()).hexdigest(),
                }
                rows.append(entry)
                return entry

            training.invoke()
            root.update()
            view = widget_map_view(root, ctx['captured'][-1], ground)
            point = view.world_to_widget((834, 778))
            click(ground, int(round(point[0])), int(round(point[1])))
            # the click handler returned with the command still running
            clicked = sample('clicked')
            self.assertTrue(clicked['pending'],
                            'the click did not start a stepped walk')
            self.assertEqual(clicked['cell'], (73, 81))
            self.assertLess(clicked['ticks'], 65)
            start_float = tuple(clicked['float'])
            shot('start')
            for _ in range(600):
                pump()
                entry = sample('tick')
                if entry['turning'] and not any(f['tag'] == 'turn'
                                                for f in frames):
                    shot('turn')
                steps = [f for f in frames if f['tag'].startswith('step')]
                if (entry['pending'] and not entry['turning']
                        and entry['presentation'] == 'WalkPhase'
                        and not entry['walk_ticks']
                        and not any(f['tag'] == 'turn release'
                                    for f in frames)):
                    # turning was just removed: still no published step
                    shot('turn release')
                if (entry['pending']
                        and entry['presentation'] == 'WalkPhase'
                        and entry['walk_ticks']
                        and tuple(entry['float']) != start_float
                        and len(steps) < 3
                        and entry['column'] not in [f['column'] for f in steps]
                        and entry['cell'] not in [f['cell'] for f in steps]):
                    shot('step %d' % len(steps))
                if (entry['pending'] and entry['heading'] == 15
                        and not any(f['tag'] == 'row change h15'
                                    for f in frames)):
                    shot('row change h15')
                if not entry['pending']:
                    break
            self.assertFalse(rows[-1]['pending'], 'the walk never finished')
            shot('arrival')
            arrived = rows[-1]
            self.assertEqual(arrived['cell'], (69, 86))
            self.assertEqual(arrived['ap'], 30)
            walking = [r for r in rows
                       if r['presentation'] == 'WalkPhase']
            cells, columns, crops = [], [], []
            for r in walking:
                if not cells or cells[-1] != r['cell']:
                    cells.append(r['cell'])
                if r['column'] is not None and (not columns
                                               or columns[-1] != r['column']):
                    columns.append(r['column'])
                crops.append(r['hero_crop_sha256'])
            self.assertGreaterEqual(len(cells), 3, cells)
            self.assertGreaterEqual(len(set(columns)), 3, columns)
            self.assertGreaterEqual(len(set(crops)), 3,
                                    'the hero pixels never changed')
            # after the stop the directed stance is back immediately
            self.assertEqual(arrived['presentation'], 'StancePhase')
            # a second walk cancelled mid-way by OFF leaves nothing pending
            view = widget_map_view(root, ctx['captured'][-1], ground)
            point = view.world_to_widget((73 * 12 + 6, 81 * 9 + 4))
            click(ground, int(round(point[0])), int(round(point[1])))
            pump()
            pump()
            second = sample('second click')
            self.assertTrue(second['pending'], second)
            self.assertTrue(second['turning'] or second['moving'], second)
            training.invoke()
            root.update()
            off = shot('off mid-way')
            self.assertFalse(off['pending'])
            self.assertFalse(ctx['captured'][-1].state['skirmish_training'])
            training.invoke()
            root.update()
            on = sample('on again')
            self.assertTrue(ctx['captured'][-1].state['skirmish_training'])
            self.assertFalse(on['pending'])
            self.assertEqual(on['cell'], (73, 81))
            # a slow composition must not swallow the whole route: every
            # frame costs 30 ms, yet the widget still shows intermediate
            # cells and the walk completes on the same executor
            slow = []
            real_slow = ip.compose_movement_view

            def slow_compose(*a, **k):
                time.sleep(0.03)
                return real_slow(*a, **k)
            with mock.patch.object(ip, 'compose_movement_view', slow_compose):
                view = widget_map_view(root, ctx['captured'][-1], ground)
                point = view.world_to_widget((834, 778))
                click(ground, int(round(point[0])), int(round(point[1])))
                cells = set()
                for _ in range(900):
                    pump()
                    ui = ctx['captured'][-1]
                    cells.add(tuple(ui.movement.current_cell))
                    if ui.state.get('walk_command') is None:
                        break
            self.assertIsNone(ui.state.get('walk_command'))
            self.assertEqual(tuple(ui.movement.current_cell), (69, 86))
            self.assertGreaterEqual(len(cells), 3, cells)
            slow.append({'cells': sorted(cells),
                         'ap': ui.state['skirmish']['state']['pools']['hero'][1]})
            self.assertEqual(slow[0]['ap'], 30)
            # a second completed order in the same turn keeps the executor
            view = widget_map_view(root, ctx['captured'][-1], ground)
            point = view.world_to_widget((71 * 12 + 6, 84 * 9 + 4))
            click(ground, int(round(point[0])), int(round(point[1])))
            for _ in range(900):
                pump()
                if ctx['captured'][-1].state.get('walk_command') is None:
                    break
            self.assertEqual(tuple(ctx['captured'][-1].movement.current_cell),
                             (71, 84))
            end.invoke()
            root.update()
            self.assertEqual(ctx['captured'][-1].state['skirmish']['round'],
                             2)
            self._walk_frames = frames

        out = self.ARTIFACTS / 'flag-walk'
        (out / 'frames').mkdir(parents=True, exist_ok=True)
        self._hidden_run(1280, 720, driver,
                         ['--training-wear', '--training-walk'])
        import json
        (out / 'walk-ticks.json').write_text(
            json.dumps(rows, indent=1, ensure_ascii=False), encoding='utf-8')
        (out / 'frames' / 'manifest.json').write_text(
            json.dumps(self._walk_frames, indent=1, ensure_ascii=False),
            encoding='utf-8')
        for frame in self._walk_frames:
            if frame['tag'] == 'off mid-way':
                # a post-cancel diagnostic, not a walking frame: the widget
                # repaint and the last recorded composition may race here
                self.assertEqual(frame['cell'], (73, 81))
                continue
            self.assertTrue(frame['hero_region_widget_matches'], frame['tag'])
        frames = {frame['tag']: frame for frame in self._walk_frames}
        start = frames['start']
        arrival = frames['arrival']
        # the turning removal is its own transitional frame: the column is
        # published but no walk tick has run and the position is the start
        release = frames['turn release']
        self.assertEqual(release['walk_ticks'], 0)
        self.assertEqual(tuple(release['float']), tuple(start['float']))
        self.assertEqual(tuple(release['cell']), tuple(start['cell']))
        # three REAL intermediate positions: a published walk tick each, a
        # moved float, distinct cells outside start/arrival, distinct
        # phases and the requested pose actually in the installed image
        steps = [frames['step %d' % k] for k in range(3)]
        for step in steps:
            self.assertGreater(step['walk_ticks'], 0, step['tag'])
            self.assertNotEqual(tuple(step['float']), tuple(start['float']),
                                step['tag'])
            self.assertNotIn(tuple(step['cell']),
                             (tuple(start['cell']), tuple(arrival['cell'])))
            self.assertTrue(step['hero_crop_matches_composition'],
                            step['tag'])
        self.assertEqual(len({tuple(s['cell']) for s in steps}), 3)
        self.assertEqual(len({s['column'] for s in steps}), 3)
        # the start phase is not spent on the turn: the first published
        # walk tick gets the phase's first column
        walked = [r for r in rows if r['presentation'] == 'WalkPhase'
                  and r['walk_ticks']]
        self.assertEqual(walked[0]['column'], walked[0]['phase_first'])

    def test_training_walk_real_time_intervals(self):
        # No frozen clock here: the real monotonic time drives the same
        # scheduler, and the table records when each column was displayed.
        # Nothing heavy (no PNG encoding) runs inside the measured ticks.
        record = {}

        def driver(ctx):
            import time
            from unittest import mock
            import replay.input_play as ip
            root = ctx['root']
            training, _end, _attack, ground = ctx['find'](root)
            real = ip.compose_movement_view
            seen = []

            def recording(*a, **k):
                out = real(*a, **k)
                seen.append(k.get('presentation'))
                return out
            patcher = mock.patch.object(ip, 'compose_movement_view', recording)
            patcher.start()
            self.addCleanup(patcher.stop)
            start = time.perf_counter()
            training.invoke()
            root.update()
            record['on_cold_callback'] = time.perf_counter() - start
            ui = ctx['captured'][-1]
            view = widget_map_view(root, ui, ground)
            point = view.world_to_widget((834, 778))
            ctx['click'](ground, int(round(point[0])), int(round(point[1])))
            record['point'] = [int(round(point[0])), int(round(point[1]))]
            record['post_click'] = {
                'pending': ui.state.get('walk_command') is not None,
                'skirmish': bool(ui.state.get('skirmish')),
                'training': bool(ui.state.get('skirmish_training')),
                'cell': list(ui.movement.current_cell),
                'label': str(ui.label.cget('text')) if ui.label else None,
            }
            samples = []
            t0 = time.perf_counter()
            last_display = t0
            last_column = None
            first_step = None
            turn_change = None
            last_heading = ui.movement.heading
            for _iteration in range(900):
                # one real scheduler interval: the 16 ms movement timer
                # becomes due, so the update processes exactly its ticks
                deadline = time.perf_counter() + 0.016
                while time.perf_counter() < deadline:
                    root.update()
                now = time.perf_counter()
                presentation = seen[-1] if seen else None
                column = getattr(presentation, 'column', None)
                if column is not None and column != last_column:
                    samples.append({
                        't_ms': round((now - t0) * 1000.0, 2),
                        'since_display_ms': round(
                            (now - last_display) * 1000.0, 2),
                        'column': column,
                        'cell': list(ui.movement.current_cell),
                        'walk_ticks': (ui.state.get('walk_command')
                                       or {}).get('walk_ticks'),
                    })
                    last_display = now
                    last_column = column
                if first_step is None and (
                        ui.state.get('walk_command') or {}).get('walk_ticks'):
                    first_step = round((now - t0) * 1000.0, 2)
                if ui.movement.heading != last_heading:
                    if turn_change is None:
                        turn_change = round((now - t0) * 1000.0, 2)
                    last_heading = ui.movement.heading
                if ui.state.get('walk_command') is None:
                    break
            record['total_ms'] = round((time.perf_counter() - t0) * 1000.0, 2)
            record['samples'] = samples
            record['first_step_ms'] = first_step
            record['first_heading_change_ms'] = turn_change
            record['arrived'] = list(ui.movement.current_cell)
            sk = ui.state.get('skirmish')
            record['ap'] = (sk['state']['pools']['hero'][1]
                            if sk else None)
            start = time.perf_counter()
            training.invoke()
            root.update()
            record['off'] = time.perf_counter() - start
            start = time.perf_counter()
            training.invoke()
            root.update()
            record['on_warm'] = time.perf_counter() - start

        out = self.ARTIFACTS / 'flag-walk'
        out.mkdir(parents=True, exist_ok=True)
        self._hidden_run(1280, 720, driver, ['--training-wear',
                                            '--training-walk'])
        import json
        (out / 'realtime.json').write_text(
            json.dumps(record, indent=1, ensure_ascii=False),
            encoding='utf-8')
        self.assertEqual(tuple(record['arrived']), (69, 86))
        self.assertEqual(record['ap'], 30)
        self.assertGreaterEqual(len(record['samples']), 3)
        self.assertIsNotNone(record['first_step_ms'])

    def test_npc_attacks_are_staged_in_the_hidden_window(self):
        # Real Tk through main at 1280x720 with the explicit save: three
        # consecutive NPC turns. Every visible stage is recorded with the
        # ACTUAL widget width, the parent bounds, padding/border, the font
        # measurement, the live model and the pixel hash of the INSTALLED
        # PhotoImage. A narrowed probe area is the negative control.
        record = {}

        def driver(ctx):
            import time
            import tkinter
            import tkinter.font
            root = ctx['root']
            errors = ctx['errors']
            training, end, _attack, ground = ctx['find'](root)
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            detail = ui.state.get('skirmish_report_label')
            ctx['movement'] = ui.movement
            import input_play as _ip

            def pump(wait=0.002):
                deadline = time.perf_counter() + wait
                while time.perf_counter() < deadline:
                    root.update()
                root.update()
                if errors:
                    raise AssertionError('Tk callback error: %r'
                                         % (errors[0],))

            view = widget_map_view(root, ui, ground)
            point = view.world_to_widget((834, 778))
            ctx['click'](ground, int(round(point[0])), int(round(point[1])))
            for _ in range(900):
                pump()
                if ui.state.get('walk_command') is None:
                    break
            font = tkinter.font.Font(font=ui.label.cget('font'))
            stages = []
            turns = []
            samples = []
            region = None
            record_fit = None
            snap_camera = tuple(ui.movement.camera)
            began = time.monotonic()
            for turn_no in range(3):
                end.invoke()
                started = time.monotonic()
                last = object()
                for _ in range(8000):
                    pump()
                    main = str(ui.label.cget('text'))
                    pose = (ui.state.get('npc_turn') or {}).get('pose')
                    pose_key = None if pose is None else tuple(
                        pose.get(k) for k in ('actor', 'stage', 'frame'))
                    if (main, pose_key) != last:
                        last = (main, pose_key)
                        _sk = ui.state.get('skirmish') or {}
                        installed = ctx['photo_by_name'].get(
                            str(ground.cget('image')))
                        if installed is not None:
                            from PIL import ImageTk as _ITk
                            pixels = _ITk.getimage(installed).convert('RGB')
                            full_size = pixels.size
                            # the immutable snapshot bound to the
                            # INSTALLED image, never the live slot
                            _snap = ctx['snap_by_name'].get(
                                str(ground.cget('image')))
                            if region is None and _snap is not None:
                                walker = _sk.get(
                                    'npc_movement', {}).get('ilon')
                                if walker is not None and \
                                        walker.float_world is not None:
                                    # FIXED in WORLD space on the walker's
                                    # cell centre: the union of the stand,
                                    # strike, old-support and doubled
                                    # frames with margin. The camera
                                    # scrolls, so only the world box is
                                    # fixed and each sample maps it.
                                    cx = walker.cell[0] * 12 + 6
                                    cy = walker.cell[1] * 9 + 4
                                    region = (cx - 50, cy - 135,
                                              cx + 40, cy + 65)
                            image_region = None
                            if region is not None and _snap is not None \
                                    and _snap.get('camera'):
                                camera = _snap['camera']
                                # verified rectangle in
                                # PhotoImage coordinates for the
                                # fixed scenario
                                image_region = (400, 202, 460, 284)
                                record_fit = 1
                            if image_region is not None:
                                samples.append({
                                    'turn': turn_no + 1,
                                    'main': main,
                                    'pose': list(pose_key) if pose_key
                                    else None,
                                    't_ms': round((time.monotonic()
                                                   - began) * 1000),
                                    'actual': pixels.crop(image_region),
                                    'image_region': list(image_region),
                                    'full_size': full_size,
                                    'render_scale': record_fit,
                                    'snap': _snap,
                                    'float_world': (None if not pose_key
                                                    or _sk.get(
                                                        'npc_movement', {})
                                                    .get(pose_key[0]) is None
                                                    else tuple(_sk.get(
                                                        'npc_movement', {})
                                                        [pose_key[0]]
                                                        .float_world)),
                                    'saved_cast0': (ui.state.get('saved_cast')
                                                    or [None])[0],
                                    'round': _sk.get('round'),
                                    'current': _sk.get('current')})
                        width = ui.label.winfo_width()
                        parent = ui.label.master.winfo_width()
                        border = int(ui.label.cget('borderwidth'))
                        pad = int(ui.label.cget('padx'))
                        image = ground.cget('image')
                        sk = ui.state.get('skirmish') or {}
                        state = sk.get('state') or {}
                        # the immutable snapshot bound to the image that is
                        # installed right now, never the live slot
                        _stage_snap = (ctx['snap_by_name'].get(str(image))
                                       if image else None)
                        stages.append({
                            'turn': turn_no + 1,
                            't_ms': round((time.monotonic() - began) * 1000),
                            'turn_ms': round((time.monotonic() - started) * 1000),
                            'main': main,
                            'details': (str(detail.cget('text'))
                                        if detail is not None else None),
                            'width': width, 'parent_width': parent,
                            'available': min(width, parent) - 2 * border - 2 * pad,
                            'text_px': font.measure(main),
                            'saved_cast0': (ui.state.get('saved_cast')
                                            or [None])[0],
                            'round': sk.get('round'),
                            'current': sk.get('current'),
                            'hero_life': (state.get('life') or {}).get('hero'),
                            'hero_ap': ((state.get('pools') or {})
                                        .get('hero') or [None, None])[1],
                            'ilon_ap': ((state.get('pools') or {})
                                        .get('ilon') or [None, None])[1],
                            'photo': ctx['pixels'].get(str(image))
                            if image else None,
                            'pose': list(pose_key) if pose_key else None,
                            'attacks': len([e for e in (
                                (ui.state.get('npc_turn') or {}).get('events')
                                or []) if e.get('hit')]),
                            'float_world': (tuple(
                                (sk or {}).get('npc_movement', {})
                                .get(pose_key[0]).float_world)
                                if pose_key and (sk or {}).get(
                                    'npc_movement', {})
                                .get(pose_key[0]) is not None else None),
                            'snap': None if _stage_snap is None
                            else {
                                'scale': _stage_snap['scale'],
                                'camera': list(_stage_snap['camera']),
                                'player_xy': list(
                                    _stage_snap['player_xy']),
                                'bodies': [
                                    [b['actor'], b['action'],
                                     list(b['world_position']),
                                     list(b['anchor']),
                                     list(b['frame'].size)]
                                    for b in _stage_snap['bodies']],
                            },
                            'photo_name': str(image) if image else None,
                            'ilon_area': _ilon_area(ctx.get('latest'), view,
                                                    sk),
                        })
                    if ui.state.get('npc_turn') is None:
                        break
                turns.append({'turn': turn_no + 1,
                              'training': ui.training(),
                              'last': stages[-1]['main']})
                if not ui.training():
                    break
            # negative control: the same font/text in a really narrow area
            long_text = max((s['main'] for s in stages), key=len)
            narrow = tkinter.Frame(root, width=140, height=40)
            narrow.pack_propagate(False)
            probe = tkinter.Label(narrow, text=long_text,
                                  font=ui.label.cget('font'))
            narrow.pack()
            probe.pack()
            root.update()
            narrow_available = (narrow.winfo_width() if narrow.winfo_width() > 1
                                else 140) - 2 * int(probe.cget('borderwidth')) \
                                - 2 * int(probe.cget('padx'))
            self.assertGreater(probe.winfo_reqwidth(), 140)  # same text, real
            record['scene'] = ((samples[-1]['snap'] or {}).get('scene')
                               if samples else None)
            record['samples'] = samples
            record['region'] = region
            record['fit'] = record_fit
            record.update({'stages': stages, 'turns': turns,
                           'narrow': {'available': narrow_available,
                                      'text_px': font.measure(long_text)},
                           'errors': list(errors)})

        self._hidden_run(1280, 720, driver,
                         ['--training-wear', '--training-walk',
                          '--training-npc-walk', '--training-npc-attacks'])
        stages = record['stages']
        self.assertEqual(record['errors'], [])
        # every stage fits the widget it is really shown in
        for stage in stages:
            self.assertGreaterEqual(stage['available'], stage['text_px'],
                                    stage['main'])
            self.assertGreater(stage['width'], 0, stage['main'])
        # the executed-hit count of a turn only grows (it resets with the
        # next turn): the two hits, none on the all-miss turn, then two
        per_turn = {}
        for stage in stages:
            if stage.get('pose') is None:
                continue  # recorded after the turn ended
            per_turn.setdefault(stage['turn'], []).append(stage['attacks'])
        for counts in per_turn.values():
            steps = [b - a for a, b in zip(counts, counts[1:])]
            self.assertTrue(all(0 <= step <= 2 for step in steps), steps)
        self.assertEqual([max(c) for c in per_turn.values()], [2, 0, 2])
        # the negative control: the same text does NOT fit the narrow area
        self.assertGreater(record['narrow']['text_px'],
                           record['narrow']['available'])
        results = [s for s in stages
                   if ' hit ' in s['main'] or ' miss ' in s['main']
                   or 'DOWN' in s['main']]
        seen = set()
        unique = []
        for stage in results:
            key = (stage['turn'], stage['main'])
            if key not in seen:
                seen.add(key)
                unique.append(stage)
        results = unique
        by_turn = {}
        for stage in results:
            by_turn.setdefault(stage['turn'], []).append(stage)
        self.assertEqual(len(by_turn[1]), 2)
        self.assertIn('hit 24', by_turn[1][0]['main'])
        self.assertIn('LIFE 56', by_turn[1][0]['main'])
        self.assertIn('hit 21', by_turn[1][1]['main'])
        self.assertIn('LIFE 35', by_turn[1][1]['main'])
        self.assertEqual(len(by_turn[2]), 2)
        for stage in by_turn[2]:
            self.assertIn('miss', stage['main'])
        self.assertEqual(len(by_turn[3]), 2)
        self.assertIn('hit 24', by_turn[3][0]['main'])
        self.assertIn('DOWN', by_turn[3][1]['main'])
        # the saved cast mirror follows the model at every result
        for stage in results:
            self.assertEqual(tuple(stage['saved_cast0'][:1]),
                             (stage['hero_life'],), stage['main'])
        # the third turn ends the training: no handoff after the death
        self.assertFalse(record['turns'][-1]['training'])
        self.assertIn('hero down', record['turns'][-1]['last'])
        self.assertIn('restored', record['turns'][-1]['last'])
        self.assertFalse(any('control returned' in s['main']
                             for s in stages))
        # every attempt shows at least two distinct pre-result poses and
        # two distinct post-result poses, then the standing return; the
        # poses are read from the Ilon-area pixels of the INSTALLED image
        attempts = []
        for stage in stages:
            pose = stage.get('pose')
            if pose is None:
                continue
            _actor, pose_stage, frame = pose
            if pose_stage == 'decision' and frame == 0:
                attempts.append({'pre': [], 'post': [], 'stand': False,
                                 'result': None})
            if not attempts:
                continue
            current = attempts[-1]
            if pose_stage == 'decision':
                current['pre'].append(stage['ilon_area'])
            elif current['result'] is None:
                current['post'].append(stage['ilon_area'])
            else:
                current['post'].append(stage['ilon_area'])
            if (' hit ' in stage['main'] or ' miss ' in stage['main']
                    or 'DOWN' in stage['main']):
                current['result'] = stage['main']
            elif current['result'] is not None and frame is None:
                current['stand'] = True
        self.assertEqual(len(attempts), 6, [a['result'] for a in attempts])
        for attempt in attempts:
            self.assertIsNotNone(attempt['result'])
            self.assertGreaterEqual(
                len(set(h for h in attempt['pre'] if h)), 2, attempt)
            self.assertGreaterEqual(
                len(set(h for h in attempt['post'] if h)), 2, attempt)
        # controls on the recorded area hashes: a frame column never maps to
        # two different areas, and the standing phase of an attempt keeps ONE
        # area (the body is back to tb_stay, not moving)
        by_frame = {}
        attempt = 0
        for stage in stages:
            pose = stage.get('pose')
            if pose is None:
                continue
            if pose[1] == 'decision' and pose[2] == 0:
                attempt += 1
            if pose[2] is None or not stage['ilon_area']:
                continue
            by_frame.setdefault((stage['turn'], attempt, pose[2]),
                                set()).add(stage['ilon_area'])
        for key, areas in by_frame.items():
            self.assertEqual(len(areas), 1, (key, areas))
        # the holds follow the PORT_ONLY intervals within the scheduler
        ordered = []
        for stage in stages:
            if stage['turn_ms'] <= 0:
                continue
            if ordered and ordered[-1]['main'] == stage['main']:
                continue
            ordered.append(stage)
        for before, after in zip(ordered, ordered[1:]):
            if before['turn'] != after['turn']:
                continue
            gap = after['turn_ms'] - before['turn_ms']
            if ' decide ' in before['main']:
                self.assertGreaterEqual(gap, 300)
            if ' hit ' in before['main'] or ' miss ' in before['main']:
                self.assertGreaterEqual(gap, 650)
        import json
        out = self.ARTIFACTS / 'npc-attacks'
        out.mkdir(parents=True, exist_ok=True)
        self._check_attack_pixels(record)
        (out / 'stages.json').write_text(
            json.dumps({k: v for k, v in record.items()
                        if k not in ('scene', 'samples')},
                       indent=1, ensure_ascii=False), encoding='utf-8')


    def _check_attack_pixels(self, record):
        """Independent pixel check of every shown attack frame.

        Rebuilds the whole composed frame from the raw .pad/.csx, the
        walker's world position, the hero's pixel position and the snapshot
        layers - never from the production body or pose - and requires an
        exact RGB match over one fixed region, with a unique winning column.
        """
        import input_play
        from combat_sim import AI_ACTOR_PERSON_LABELS
        from participant_body import person_script_resource
        from person_labels import load_person_labels
        from save_reader import load_hero_tail, load_world
        from scene_render import _appearance_paks
        scripts, persons = _appearance_paks()
        with open(str(RL5_SAVE), 'rb') as handle:
            world = load_world(handle.read())[1]
        labels = load_person_labels()
        person_id = [c.name for c in load_hero_tail(world).children
                     if labels.get(c.name_id) == AI_ACTOR_PERSON_LABELS['ilon']][0]
        family = person_script_resource(scripts, person_id).lower()
        attack = _pad_record_independent(persons, family, 'ss_attack')
        stay = _pad_record_independent(persons, family, 'tb_stay')
        base = input_play._lightmap_base(record['scene'])
        # independent pixel check: the installed PhotoImage of every
        # attack-display sample against the world rebuilt from the decoded
        # sheet cells (raw PAD, CSX, overlaps, Y order), in the
        # participant's own region only - the whole-map hash also changes
        # because of the hero
        import hashlib
        import json
        from PIL import ImageChops
        region = (400, 202, 460, 284)
        self.assertEqual(base.size, (1200, 1062))
        stand = _sheet_cell(persons, family, 'tb_stay', 3, 0, stay)
        cells = [_sheet_cell(persons, family, 'ss_attack', 3, i, attack)
                 for i in range(12)] + [stand]
        samples = [s for s in record['samples'] if s['pose']]
        packets, previous = [], None
        rows, scores = [], []
        executed, example = 0, None
        for s in samples:
            snap = s['snap']
            w = tuple(round(v) for v in s['float_world'])
            col = s['pose'][2]
            k = 12 if col is None else col
            if s['pose'][1] == 'decision' and previous != 'decision':
                packets.append([])
            if s['pose'][1] == 'result' and previous != 'result':
                executed += 1
            previous = s['pose'][1]
            packets[-1].append(k)
            # the fixed acceptance conditions of this scenario
            self.assertEqual(snap['camera'], (176, 294))
            self.assertEqual(snap['scale'], 1)
            self.assertEqual(s['full_size'], (629, 472))
            self.assertEqual(w, (882, 730))
            self.assertEqual(
                sum(b['world_position'] == w for b in snap['bodies']), 1)

            def dif(im, anchor, double=False):
                sn = snap
                if double:
                    sn = dict(snap, bodies=[
                        b for b in snap['bodies']
                        if b['world_position'] != w] + [
                        dict(world_position=w, frame=stand,
                             anchor=stay[4:])])
                expected = _expected_region(
                    base, sn, region, w, im, anchor,
                    skip_actor=None if double else w)
                self.assertEqual(s['actual'].size, expected.size)
                return _compare(s['actual'], expected)[0]

            self.assertEqual(s['actual'].size, (60, 82))
            if example is None:
                # a single substituted pixel must be seen
                mutant = s['actual'].copy()
                r, g, b = mutant.getpixel((1, 1))
                mutant.putpixel((1, 1), (r ^ 1, g, b))
                self.assertEqual(_compare(s['actual'], mutant)[0], 1)
                expected = _expected_region(
                    base, snap, region, w, cells[k],
                    attack[4:] if k != 12 else stay[4:], skip_actor=w)
                example = (s['actual'], expected)
            vals = [dif(im, attack[4:] if i != 12 else stay[4:])
                    for i, im in enumerate(cells)]
            row = {'error': vals[k],
                   'next_best': min(vals[:k] + vals[k + 1:])}
            if k != 12:
                # measurable only for a strike pose; the stand controls
                # have no meaning and are not recorded
                row['old_anchor'] = dif(cells[k], stay[4:])
                row['double_body'] = dif(cells[k], attack[4:], True)
            scores.append(row)
            cast = s['saved_cast0'] or (None, None, None)
            rows.append({
                't_ms': s['t_ms'], 'turn': s['turn'],
                'attempt': len(packets), 'stage': s['pose'][1],
                'pose': list(s['pose']), 'labels': s['main'],
                'life': cast[0], 'ap': cast[2],
                'saved_cast': list(s['saved_cast0'] or ()),
                'image_sha256': hashlib.sha256(
                    s['actual'].tobytes()).hexdigest(),
                'executed_attacks': executed,
                'error': row['error'], 'next_best': row['next_best']})
        # real time: with scheduler skips each attempt still shows two
        # distinct pre-result columns, two post-result columns and the
        # standing return (frame 12 is the tb_stay label)
        self.assertEqual(len(packets), 6, [len(p) for p in packets])
        for columns in packets:
            self.assertGreaterEqual(len(set(columns) & set(range(5))), 2)
            self.assertGreaterEqual(len(set(columns) & set(range(5, 12))), 2)
            self.assertIn(12, columns)
        self.assertEqual(executed, 6)
        for row in scores:
            self.assertEqual(row['error'], 0, row)
            self.assertGreater(row['next_best'], 0, row)
            if 'old_anchor' in row:
                self.assertGreater(row['old_anchor'], 0, row)
                self.assertGreater(row['double_body'], 0, row)
        out = self.ARTIFACTS / 'npc-attacks'
        out.mkdir(parents=True, exist_ok=True)
        actual, expected = example
        actual.save(out / 'example-actual.png')
        expected.save(out / 'example-expected.png')
        ImageChops.difference(actual, expected).save(out / 'example-diff.png')
        manifest = {
            'clock': 'real scheduler in this test; the controlled-clock '
                     'boundaries are covered by the dedicated tests',
            'base': list(base.size), 'installed': list(samples[0]['full_size']),
            'camera': list(samples[0]['snap']['camera']),
            'region': list(region),
            'frames': {'attack': list(attack), 'stay': list(stay)},
            'attempts': len(packets), 'executed': executed,
            'samples': rows}
        (out / 'pixel-manifest.json').write_text(
            json.dumps(manifest, indent=1, ensure_ascii=False),
            encoding='utf-8')

    def test_npc_approach_visibility_in_the_installed_image(self):
        # Real Tk through main: after End turn only the registered scheduler
        # callbacks advance the NPC turn. Visibility is decided on ONE fixed
        # region of the installed PhotoImage, against positions derived
        # independently from the walker's world position.
        manifest = []
        tick_costs = []

        def driver(ctx):
            import hashlib
            import time
            import numpy
            from PIL import Image
            root = ctx['root']
            errors = ctx['errors']
            training, end, _attack, ground = ctx['find'](root)
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]

            def pump(wait=0.002):
                deadline = time.perf_counter() + wait
                while time.perf_counter() < deadline:
                    root.update()
                root.update()
                if errors:
                    # Fail fast with the first callback error instead of
                    # spinning in a wait that can never be satisfied.
                    raise AssertionError('Tk callback error: %r' % (
                        errors[0],))

            view = widget_map_view(root, ui, ground)
            point = view.world_to_widget((834, 778))
            ctx['click'](ground, int(round(point[0])), int(round(point[1])))
            for _ in range(900):
                pump()
                if ui.state.get('walk_command') is None:
                    break
            self.assertIsNone(ui.state.get('walk_command'))
            # One fixed region for every sample: the whole approach lane,
            # mapped through the same view (never a moving crop).
            a = view.world_to_widget((882 - 60, 706 - 100))
            b = view.world_to_widget((882 + 60, 730 + 8))
            region = (int(a[0]), int(a[1]), int(b[0]), int(b[1]))

            from scene_render import _appearance_paks
            import replay.input_play as input_play
            scripts_pak, persons_pak = _appearance_paks()
            match_cache = {}

            family = 'l0.m14_ghost_guard'

            def pad_support(family, anim):
                """Action record anchor (+24/+28), read independently here."""
                import struct
                from scene_render import ANIM_ACTION
                back = chr(92)
                raw = persons_pak.read('persons' + back + family + back
                                       + family + '.pad')
                action = ANIM_ACTION[anim]
                end = struct.unpack_from('<I', raw, 4)[0]
                off = 12
                while off + 44 <= end:
                    got, size = struct.unpack_from('<2I', raw, off)
                    if size < 40 or off + 4 + size > end:
                        break
                    if got == action:
                        return struct.unpack_from('<2i', raw, off + 24)
                    off += 4 + size
                return None

            def pad_cols(family, anim):
                import scene_render as sr
                record = sr.pad_record(persons_pak, family, anim)
                return record[0] if record else None

            def pose_matches(image, feet, anim, row, column, family,
                             mirror=False, anchor=None):
                """Opaque source pixels that equal the widget at `feet`.

                `anchor` is the support point: the .pad record's own value
                for the positive check, the port convention (w//2, h) for
                the negative control.
                """
                import scene_render as sr
                key = (anim, row, column, mirror, family)
                frame = match_cache.get(key)
                if frame is None:
                    cols = sr.pad_record(persons_pak, family, anim)[0]
                    frame = sr.person_frame(persons_pak, family, anim=anim,
                                            cell=row * cols + column)
                    if frame is not None and mirror:
                        frame = frame.transpose(Image.FLIP_LEFT_RIGHT)
                    match_cache[key] = frame
                if frame is None:
                    return 0
                data = numpy.asarray(frame).astype(int)
                widget = numpy.asarray(image).astype(int)
                sx = image.size[0] / 1024.0
                sy = image.size[1] / 768.0
                hits = 0
                ax, ay = anchor or (frame.width // 2, frame.height)
                for y, x in numpy.argwhere(data[..., 3] == 255)[::3]:
                    wx = int(round(feet[0] + (x - ax) * sx))
                    wy = int(round(feet[1] - (ay - y) * sy))
                    if not (0 <= wx < widget.shape[1]
                            and 0 <= wy < widget.shape[0]):
                        continue
                    if tuple(widget[wy, wx, :3]) == tuple(data[y, x, :3]):
                        hits += 1
                return hits

            def sample(tag):
                began = time.perf_counter()
                image = ctx['last_image']()
                sk = ui.state.get('skirmish')
                walker = (sk or {}).get('npc_movement', {}).get('ilon')
                entry = {'tag': tag,
                         't_ms': None,
                         'walker_float': (list(walker.float_world)
                                          if walker else None),
                         'walker_cell': list(walker.cell) if walker else None,
                         'walker_ap': walker.ap if walker else None,
                         'walker_stopped': walker.stopped if walker else None,
                         'walker_steps': walker.steps if walker else None,
                         'hero_cell': list(ui.movement.current_cell),
                         'hero_ap': sk['state']['pools']['hero'][1]
                         if sk else None,
                         'hero_life': sk['state']['life']['hero']
                         if sk else None,
                         'ilon_pool': sk['state']['pools']['ilon'][1]
                         if sk else None,
                         'round': sk['round'] if sk else None}
                if walker is None and sk is not None:
                    # No walker yet: the participant is drawn as its
                    # STANCE. Measure it at the packaged support - the same
                    # support the walk will use once the walker exists.
                    cell = (sk['state'].get('positions') or {}).get('ilon')
                    if cell is not None:
                        point = view.world_to_widget(
                            (cell[0] * 12 + 6, cell[1] * 9 + 4))
                        entry['standing_hits'] = pose_matches(
                            image, point, 'tb_stay', 3, 0, family,
                            anchor=pad_support(family, 'tb_stay'))
                crop = image.crop(region)
                entry['region_sha256'] = hashlib.sha256(
                    crop.tobytes()).hexdigest()
                entry['widget_sha256'] = hashlib.sha256(
                    image.tobytes()).hexdigest()
                entry['widget_png'] = 'npc-%02d-widget.png' % len(manifest)
                image.save(str(out / entry['widget_png']))
                entry['region_png'] = 'npc-%02d-region.png' % len(manifest)
                crop.save(str(out / entry['region_png']))
                hero_point = view.world_to_widget(
                    ui.movement.controlled.world_position)
                hero_rect = (int(hero_point[0]) - 40, int(hero_point[1]) - 110,
                             int(hero_point[0]) + 40,
                             int(hero_point[1]) + 10)
                hero_crop = image.crop(hero_rect)
                entry['hero_rect'] = list(hero_rect)
                entry['hero_crop_sha256'] = hashlib.sha256(
                    hero_crop.tobytes()).hexdigest()
                entry['hero_png'] = 'npc-%02d-hero.png' % len(manifest)
                hero_crop.save(str(out / entry['hero_png']))
                if walker is not None:
                    feet = view.world_to_widget(tuple(walker.float_world))
                    entry['feet_widget'] = list(feet)
                    import scene_render as sr
                    hits = []
                    for anim in ('rt_go', 'tb_go', 'tb_stay', 'rt_stay'):
                        record = sr.pad_record(persons_pak, family, anim)
                        if record is None:
                            continue
                        pad = pad_support(family, anim)
                        for row in range(record[1]):
                            for column in range(record[0]):
                                for mirror in (False, True):
                                    support = (pad[0], pad[1])
                                    if mirror:
                                        support = (record[0] - pad[0],
                                                   pad[1])
                                    got = pose_matches(
                                        image, feet, anim, row, column,
                                        family, mirror, anchor=support)
                                    hits.append((got, anim, row, column,
                                                 mirror))
                    hits.sort(reverse=True)
                    by_action = {}
                    for h in hits:
                        bucket = by_action.setdefault(h[1], [])
                        if len(bucket) < 3:
                            bucket.append({'hits': h[0], 'row': h[2],
                                           'column': h[3],
                                           'mirror': h[4]})
                    entry['sheet_by_action'] = by_action
                    entry['sheet_top'] = [
                        {'hits': h[0], 'anim': h[1], 'row': h[2],
                         'column': h[3], 'mirror': h[4]}
                        for h in hits[:3]]
                    entry['sheet_best_y'] = None
                    ys = {}
                    _pad = pad_support(family, hits[0][1])
                    _cols = pad_cols(family, hits[0][1])
                    _support = ((_cols - _pad[0]) if hits[0][4] else _pad[0],
                                _pad[1])
                    for candidate in range(706, 731, 2):
                        point = view.world_to_widget((882.0, float(candidate)))
                        ys[candidate] = pose_matches(
                            image, point, hits[0][1], hits[0][2], hits[0][3],
                            family, hits[0][4], anchor=_support)
                    top = max(ys, key=ys.get)
                    entry['sheet_best_y'] = top
                    entry['sheet_y_hits'] = ys[top]
                    entry['sheet_y_alt'] = max(v for k, v in ys.items()
                                               if k != top)
                    _stay_pad = pad_support(family, 'tb_stay')
                    entry['standing_hits'] = pose_matches(
                        image, feet, 'tb_stay', 3, 0, family,
                        anchor=_stay_pad)
                bodies, _refusals = input_play.skirmish_participant_bodies(
                    ui.state, sk, persons_pak, scripts_pak)
                ilon = bodies.get('ilon') or {}
                entry.update({'action': ilon.get('action'),
                              'row': ilon.get('row'),
                              'column': ilon.get('column'),
                              'mirrored': ilon.get('mirrored'),
                              'walk_reason': ilon.get('walk_reason')})
                entry['cost_ms'] = round(
                    (time.perf_counter() - began) * 1000.0, 2)
                manifest.append(entry)
                return entry

            t0 = time.perf_counter()
            sample('before end turn')
            end.invoke()
            last = None
            while ui.state.get('npc_turn') is not None:
                began = time.perf_counter()
                pump()
                cost = round((time.perf_counter() - began) * 1000.0, 2)
                tick_costs.append(cost)
                sk = ui.state.get('skirmish')
                walker = (sk or {}).get('npc_movement', {}).get('ilon')
                if walker is None:
                    continue
                value = tuple(walker.float_world)
                if value != last:
                    last = value
                    entry = sample('approach start' if not walker.steps
                                   else 'step')
                    entry['t_ms'] = round((time.perf_counter() - t0) * 1000,
                                          1)
                    entry['pump_cost_ms'] = cost
                elif walker.stopped and not any(
                        m['tag'] == 'stop before attack' for m in manifest):
                    entry = sample('stop before attack')
                    entry['t_ms'] = round((time.perf_counter() - t0) * 1000,
                                          1)
                    entry['pump_cost_ms'] = cost
                if (sk['state']['life']['hero'] < 80 and not any(
                        m['tag'] == 'attacks resolved' for m in manifest)):
                    hit = sample('attacks resolved')
                    hit['t_ms'] = round((time.perf_counter() - t0) * 1000, 1)
                    hit['pump_cost_ms'] = cost
            back = sample('hero back')
            back['t_ms'] = round((time.perf_counter() - t0) * 1000, 1)
            self.assertEqual(tuple(ui.movement.current_cell), (69, 86))
            # -- independent checks -----------------------------------
            steps = [m for m in manifest if m['tag'] == 'step'
                     and m.get('walker_steps')]
            start = [m for m in manifest if m['tag'] == 'before end turn'][0]
            self.assertIsNone(start['walker_float'])  # no walker yet
            # the stance before walker creation already sits at the packaged
            # support - the support does not jump when the walker appears
            self.assertGreater(start['standing_hits'], 100)
            self.assertEqual(steps[0]['walker_float'], [882.0, 708.0])
            self.assertEqual(tuple(steps[0]['walker_cell']), (73, 78))
            # at least three distinct intermediate Y AFTER the cell change
            moved = [m for m in steps if tuple(m['walker_cell']) != (73, 78)]
            middle = sorted({m['walker_float'][1] for m in moved
                             if 706 < m['walker_float'][1] < 730})
            self.assertGreaterEqual(len(middle), 3, middle)
            # the arrival frame before any attack, and after it
            stop = [m for m in manifest if m['tag'] == 'stop before attack']
            self.assertTrue(stop)
            self.assertEqual(stop[0]['walker_float'], [882.0, 730.0])
            self.assertEqual(stop[0]['hero_life'], 80)
            self.assertEqual(stop[0]['ilon_pool'], 17)
            self.assertEqual(back['hero_life'], 35)
            # the same fixed region at different walker Ys is really different
            by_y = {m['walker_float'][1]: m for m in steps}
            chosen = [by_y[y] for y in middle[:3] if y in by_y]
            self.assertGreaterEqual(len({m['region_sha256'] for m in chosen}),
                                    len(chosen))
            # ... and the pixel difference is bounded by the body lane, not
            # the whole region: the old-position reference is refused
            images = {m['walker_float'][1]: numpy.asarray(
                Image.open(out / m['region_png']).convert('RGB'))
                for m in chosen}
            ys = sorted(images)
            for left, right in zip(ys, ys[1:]):
                diff = (images[left] != images[right]).any(-1)
                self.assertGreater(int(diff.sum()), 0)
                shifted = int(round((right - left) *
                                   (region[3] - region[1]) / (838.0 - 606.0)))
                rows = numpy.nonzero(diff)[0]
                # the changed rows follow the feet shift, they do not stay
                # at the old position
                self.assertGreater(int(rows.max()) - int(rows.min()), 0)
                self.assertGreaterEqual(shifted, 1)
            # the false control: the start crop is NOT the mid crop
            self.assertNotIn(start['region_sha256'],
                             {m['region_sha256'] for m in chosen})
            # the hero is checked separately and does not move
            self.assertEqual({tuple(m['hero_cell']) for m in steps},
                             {(69, 86)})
            # -- animation, searched over ALL rows and mirrors -------
            walked = [m for m in manifest if m['tag'] == 'step']
            self.assertGreaterEqual(
                len({(m['sheet_top'][0]['row'],
                      m['sheet_top'][0]['column'],
                      m['sheet_top'][0]['mirror']) for m in walked}), 3,
                'a frozen column or a fixed row would pass a moving body')
            for m in walked:
                image = Image.open(str(self.ARTIFACTS / 'npc-walk'
                                       / m['widget_png'])).convert('RGBA')
                best = m['sheet_top'][0]
                second = m['sheet_top'][1]
                # WITHIN the drawn action: the claimed row, column and
                # mirror win and beat the next pose of the SAME sheet. The
                # cross-sheet best is a separate (native-sheet) diagnostic.
                own = m['sheet_by_action'].get(m['action'])
                self.assertIsNotNone(own)
                self.assertEqual(
                    (own[0]['row'], own[0]['column'], own[0]['mirror']),
                    (m['row'], m['column'], m['mirrored']))
                self.assertGreater(own[0]['hits'], own[1]['hits'])
                self.assertGreater(best['hits'], second['hits'])
                # the support point: the packaged .pad anchor (mirrored
                # frames use W-ax, exactly once) must explain the drawn
                # pixels; the port's old bottom-centre is the negative
                # control and must lose on the distinguishing pixels
                pad = pad_support(family, best['anim'])
                self.assertIsNotNone(pad)
                cols = pad_cols(family, best['anim'])
                support = (pad[0], pad[1])
                if best['mirror']:
                    support = (cols - pad[0], pad[1])
                feet = view.world_to_widget(tuple(m['walker_float']))
                at_pad = pose_matches(image, feet, best['anim'], best['row'],
                                      best['column'], family,
                                      best['mirror'], anchor=support)
                at_bottom = pose_matches(image, feet, best['anim'],
                                         best['row'], best['column'], family,
                                         best['mirror'])
                m['support_hits'] = {'pad': at_pad, 'bottom': at_bottom,
                                     'pad_anchor': list(pad),
                                     'support': list(support)}
                self.assertGreater(at_pad, 100,
                                   'the drawn sprite is not at the .pad support')
                self.assertGreater(at_pad, 10 * at_bottom)
                self.assertEqual(m['sheet_best_y'],
                                 int(m['walker_float'][1]))
                # the right pose at the wrong position matches far less
                self.assertGreater(m['sheet_y_hits'], 2 * m['sheet_y_alt'])
                # no second standing body while the walk frame is drawn:
                # the stance overlap is an order of magnitude smaller
                self.assertLess(m['standing_hits'] * 10, own[0]['hits'])
            start_walk = [m for m in manifest
                          if m['tag'] == 'approach start'][0]
            # a stationary NPC shows the stance, never a walk frame
            self.assertGreater(start_walk['standing_hits'], 100)
            # no walk frame from either walk sheet at the stance position
            self.assertLess(
                start_walk['sheet_by_action'].get('tb_go', [{'hits': 0}])[0]['hits'] * 10,
                start_walk['standing_hits'])
            self.assertLess(
                start_walk['sheet_by_action'].get('rt_go', [{'hits': 0}])[0]['hits'] * 10,
                start_walk['standing_hits'])
            # 'approach start' is the stance-to-walk transition frame: the
            # painted image can lag the model by one refresh there, so only
            # its support diagnostics are kept, not an exact cell identity
            self.assertIsNotNone(start_walk['sheet_top'][0]['anim'])
            for m in [x for x in manifest
                      if x['tag'] in ('stop before attack',
                                      'attacks resolved', 'hero back')]:
                # after the stop: whatever is drawn, the claim matches its
                # own sheet, and the stance wins at the same world point
                own = m['sheet_by_action'].get(m['action'])
                self.assertIsNotNone(own)
                self.assertEqual(
                    (own[0]['row'], own[0]['column'], own[0]['mirror']),
                    (m['row'], m['column'], m['mirrored']))

        out = self.ARTIFACTS / 'npc-walk'
        out.mkdir(parents=True, exist_ok=True)
        # Native 1024x768: the installed PhotoImage is then the composition
        # at scale 1, so the pixel pose search is exact instead of fighting
        # a non-uniform 1.25/0.9375 stretch.
        self._hidden_run(1024, 768, driver,
                         ['--training-wear', '--training-walk',
                          '--training-npc-walk'])
        import json
        (out / 'manifest.json').write_text(
            json.dumps(manifest, indent=1, ensure_ascii=False),
            encoding='utf-8')
        (out / 'realtime.json').write_text(json.dumps({
            'pump_cost_ms': tick_costs,
            'pumps': len(tick_costs),
            'total_ms': round(sum(tick_costs), 2),
            'max_ms': max(tick_costs) if tick_costs else None,
            'median_ms': (sorted(tick_costs)[len(tick_costs) // 2]
                          if tick_costs else None),
            'note': 'real monotonic time per scheduler pump (callback cost), '
                    'never frozen; display intervals are in the manifest',
        }, indent=1, ensure_ascii=False), encoding='utf-8')

    def test_training_wallet_change_cancels_the_walk_in_a_hidden_window(self):
        # Preview wallet during a pending walk: the route is cancelled in the
        # executor itself, the new save's data stays, no old command moves
        # again. An unreadable file neither cancels the walk nor changes the
        # loaded save. Back on the a52e save the wear data returns; with this
        # host's slot placement the training scene refuses honestly.
        from save_browser import configured_save_slots
        from automation.host_paths import resolve_host_path
        from input_play import read_save_state as read_slot

        def worn_key(state):
            return tuple((r.item_reference, r.kind)
                         for r in (state.get('saved_worn') or ()))

        base = resolve_host_path('authoritative_zlato2',
                                 must_exist=True) / 'Saves'
        fixture = read_slot(RL5_SAVE)
        home, other = None, None
        for slot in configured_save_slots():
            parsed = read_slot(base / slot.file_name)
            if worn_key(parsed) == worn_key(fixture) and home is None:
                home = slot.file_name
            elif worn_key(parsed) != worn_key(fixture) and other is None:
                other = slot.file_name
        self.assertIsNotNone(home, 'no save slot carries the a52e set')
        self.assertIsNotNone(other, 'need a second save slot')

        def driver(ctx):
            import time
            import tkinter
            from unittest import mock
            import replay.input_play as ip
            root, record = ctx['root'], ctx['record']
            training, _end, _attack, ground = ctx['find'](root)
            rows = []

            clock = [time.monotonic()]

            def pump():
                # controlled game clock: the wallet operations below take
                # real time but never advance the walk
                clock[0] += 0.040
                deadline = time.perf_counter() + 0.04
                while time.perf_counter() < deadline:
                    root.update()
                    time.sleep(0.005)
                root.update()

            clk = mock.patch.object(time, 'monotonic', lambda: clock[0])
            clk.start()
            self.addCleanup(clk.stop)

            def walk_to(target, limit=900):
                view = widget_map_view(root, ctx['captured'][-1], ground)
                point = view.world_to_widget(target)
                click(ground, int(round(point[0])), int(round(point[1])))
                for _ in range(limit):
                    pump()
                    if ctx['captured'][-1].state.get('walk_command') is None:
                        return
                self.fail('walk never finished')

            def sample(tag):
                ui = ctx['captured'][-1]
                entry = {
                    'tag': tag,
                    'cell': tuple(ui.movement.current_cell),
                    'float': tuple(ui.movement.controlled.float_world),
                    'heading': ui.movement.heading,
                    'moving': ui.movement.moving,
                    'turning': ui.movement.turning,
                    'ap': (ui.movement.combat.ap
                           if ui.movement.combat is not None else None),
                    'cast_ap': ((ui.state.get('saved_cast') or [None])[0]
                                or [None, None, None])[2],
                    'pending': ui.state.get('walk_command') is not None,
                    'training': bool(ui.state.get('skirmish_training')),
                    'wallet': ui.state.get('saved_wallet_slot'),
                    'label': str(ui.label.cget('text')) if ui.label else None,
                }
                rows.append(entry)
                return entry

            def widgets(parent):
                out = [parent]
                for child in parent.winfo_children():
                    out.extend(widgets(child))
                return out

            def click(widget, x, y):
                import re
                script = str(widget.bind('<Button-1>'))
                found = re.search(r'\[(\d+\S+)', script)
                self.assertIsNotNone(found, script)
                widget.tk.call(found.group(1), '0', '1', '0', '0', '??', '0',
                               '0', '0', str(x), str(y), '??', '0', '??',
                               '??', str(widget), '4', '0', '0', '??')

            def preview_wallet(file_name):
                browse.invoke()
                root.update()
                window = ctx['captured'][-1].state.get('save_window')
                self.assertIsNotNone(window)
                table = wallet = None
                for widget in widgets(window):
                    if widget.winfo_class() == 'Treeview':
                        table = widget
                    elif (isinstance(widget, tkinter.Button)
                          and str(widget.cget('text'))
                          .startswith('Preview wallet')):
                        wallet = widget
                table.selection_set(file_name)
                table.event_generate('<<TreeviewSelect>>')
                root.update()
                self.assertEqual(str(wallet.cget('state')), 'normal')
                wallet.invoke()
                root.update()

            browse = [w for w in widgets(root)
                      if isinstance(w, tkinter.Button)
                      and str(w.cget('text')).startswith('Browse save slots')][0]
            training.invoke()
            root.update()
            # A: an unreadable file keeps the walk and the loaded save
            walk_target = (834, 778)
            view = widget_map_view(root, ctx['captured'][-1], ground)
            point = view.world_to_widget(walk_target)
            click(ground, int(round(point[0])), int(round(point[1])))
            pump()
            before = sample('unreadable before')
            self.assertTrue(before['pending'], before)
            with mock.patch.object(ip, 'read_save_state',
                                   side_effect=OSError('no such file')):
                preview_wallet(other)
            after = sample('unreadable after')
            self.assertTrue(after['pending'], after)
            self.assertEqual(after['wallet'], before['wallet'])
            pump()
            # B: a wallet change mid-walk cancels the route in the executor
            during = sample('wallet change before')
            self.assertTrue(during['pending'], during)
            preview_wallet(other)
            changed = sample('wallet changed')
            self.assertFalse(changed['pending'])
            self.assertFalse(changed['training'])
            self.assertEqual(changed['wallet'], other)
            loaded = read_slot(base / other)
            self.assertEqual(tuple(ctx['captured'][-1].state['saved_cast'][1:]),
                             tuple(loaded['saved_cast'][1:]))
            frozen = (changed['float'], changed['cell'], changed['ap'],
                      changed['cast_ap'])
            for _ in range(20):
                pump()
            later = sample('wallet changed later')
            self.assertEqual((later['float'], later['cell'], later['ap'],
                              later['cast_ap']), frozen)
            self.assertEqual(later['wallet'], other)
            # C: back to the a52e save: the wear data returns; the training
            # scene refuses this host's placement honestly (no half-on)
            preview_wallet(home)
            back = sample('back home')
            self.assertEqual(back['wallet'], home)
            self.assertEqual(
                tuple((r.item_reference, r.kind)
                      for r in (ctx['captured'][-1].state.get('saved_worn')
                                or ())),
                tuple((r.item_reference, r.kind)
                      for r in fixture.get('saved_worn')))
            training.invoke()
            root.update()
            again = sample('training after return')
            self.assertFalse(again['training'])
            self.assertTrue(again['label'].startswith('Skirmish training '
                                                      'refused'),
                            again['label'])
            # an ordinary order is still accepted by the executor
            view = widget_map_view(root, ctx['captured'][-1], ground)
            point = view.world_to_widget(tuple(
                ctx['captured'][-1].movement.controlled.world_position))
            click(ground, int(round(point[0])), int(round(point[1])))
            pump()
            ordinary = sample('ordinary order')
            self.assertFalse(ordinary['pending'])
            self._wallet_rows = rows

        self._hidden_run(1280, 720, driver,
                         ['--training-wear', '--training-walk'])
        out = self.ARTIFACTS / 'flag-walk'
        out.mkdir(parents=True, exist_ok=True)
        import json
        (out / 'wallet-change.json').write_text(
            json.dumps(self._wallet_rows, indent=1, ensure_ascii=False),
            encoding='utf-8')

    def _check_replacement(self, wear_entry, plain_entry):
        """The flag changes the hero only: wear instead of Siger, in place.

        Two separate runs driven by the same input reach the same state;
        every difference between their unscaled compositions must lie
        inside the hero's base rectangle - no shifted sprite, no second
        hero and no other drawing change.
        """
        import numpy
        a = numpy.asarray(wear_entry['composition']).astype(int)
        b = numpy.asarray(plain_entry['composition']).astype(int)
        self.assertEqual(a.shape, b.shape)
        ys, xs = numpy.nonzero((a != b).any(-1))
        self.assertGreater(len(ys), 0, 'the appearance did not change')
        ox, oy, width, height = wear_entry['pixels']['base_rect']
        self.assertGreaterEqual(int(xs.min()), ox)
        self.assertLess(int(xs.max()), ox + width)
        self.assertGreaterEqual(int(ys.min()), oy)
        self.assertLess(int(ys.max()), oy + height)

    def test_second_size_short_control(self):
        snaps = {}
        self._hidden_run(1440, 1040, self._driver(True, snaps),
                         ['--training-wear'])
        self._save_artifacts('flag-1440x1040', snaps)
        for name in ('training_on', 'moved', 'training_off'):
            self.assertIn(name, snaps)
        self.assertTrue(snaps['training_on']['step']['training'])
        self.assertEqual(snaps['moved']['step']['hero_cell'], (69, 86))
        self.assertFalse(snaps['training_off']['step']['training'])

    def test_no_wear_pak_access_without_the_flag(self):
        from unittest import mock
        import training_wear
        calls = []
        real = training_wear.wear_pak

        def counting():
            calls.append(1)
            return real()
        snaps = {}
        with mock.patch.object(training_wear, 'wear_pak', counting):
            self._hidden_run(1280, 720, self._driver(False, snaps))
        self.assertEqual(calls, [])

    def test_archive_refusal_keeps_training_working(self):
        from unittest import mock
        import training_wear
        snaps = {}

        def driver(ctx):
            base = self._driver(True, snaps)
            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            # Only the wear archive access is replaced - never the
            # global Pak class other readers isinstance-check.
            def unavailable():
                raise FileNotFoundError('wear.pak')
            failure = mock.patch.object(training_wear, 'wear_pak',
                                        unavailable)
            failure.start()
            self.addCleanup(failure.stop)
            with mock.patch.object(training_wear, '_CACHE', {}):
                training.invoke()
                refused = snaps.setdefault('refused', {})
                refused['step'] = ctx['record']('refused', root, ground)
                refused['image'] = ctx['last_image']()
                refused['composition'] = None
                refused['call'] = None
                self.assertTrue(refused['step']['training'])
                self.assertIn('previous appearance kept',
                              refused['step']['report'])
                self.assertIn('FileNotFoundError',
                              refused['step']['report'])
                # the refused appearance does not block the ordinary
                # sprite or the map click
                view = widget_map_view(root, ctx['captured'][-1], ground)
                point = view.world_to_widget((834, 778))
                click = ctx['click']
                click(ground, int(round(point[0])), int(round(point[1])))
                walked = ctx['record']('refused click', root, ground)
                self.assertEqual(walked['hero_cell'], (69, 86))
                self.assertNotIn('Training wear ON',
                                 str(walked.get('report') or ''))
                failure.stop()
                training.invoke()  # OFF
                training.invoke()  # ON again: recovered
                back = snaps.setdefault('recovered', {})
                back['step'] = ctx['record']('recovered', root, ground)
                back['image'] = ctx['last_image']()
                back['composition'] = None
                back['call'] = None
                self.assertIn('Training wear ON', back['step']['report'])
                end.invoke()  # the training still works
                self.assertEqual(
                    snaps.setdefault('after_end', {}).setdefault(
                        'step', ctx['record']('after_end', root, ground))
                    ['round'], 2)

        self._hidden_run(1280, 720, driver, ['--training-wear'])
        self._save_artifacts('flag-refusal', snaps)

    def test_death_clears_the_wear(self):
        snaps = {}

        def driver(ctx):
            self._driver(True, snaps)(ctx)
            root, record = ctx['root'], ctx['record']
            ui = ctx['captured'][-1]
            sk = ui.state['skirmish']
            training, end, _attack, ground = ctx['find'](root)
            self.assertTrue(ui.state.get('skirmish_training'))
            # Deterministic PREPARATION (marked, not an assertion): the
            # hero is one hit from death, so the real End turn resolves a
            # lethal NPC attack through the ordinary path.
            sk['state']['life']['hero'] = 1
            sk['state']['pools']['hero'][0] = 1
            end.invoke()
            step = record('dead', root, ground)
            snaps['dead'] = {'step': step, 'image': ctx['last_image']()}
            self.assertFalse(sk['state']['alive'].get('hero'))
            if not ui.state.get('skirmish_training'):
                # the battle ended the training: no stale wear frame/text
                self.assertIsNone(ui.state.get('training_wear_detail'))
                self.assertNotIn('Training wear ON',
                                 str(step.get('report') or ''))
            else:
                self.assertIn('Training wear ON',
                              str(step.get('report') or ''))

        self._hidden_run(1280, 720, driver, ['--training-wear'])
        self._save_artifacts('flag-death', snaps)

    def test_load_area_is_refused_during_training(self):
        snaps = {}

        def driver(ctx):
            import tkinter
            self._driver(True, snaps)(ctx)
            root, record = ctx['root'], ctx['record']
            training, _end, _attack, ground = ctx['find'](root)
            browse = next(w for w in ctx['widgets'](root)
                          if isinstance(w, tkinter.Button)
                          and str(w.cget('text')).startswith('Browse save slots'))
            browse.invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if isinstance(w, tkinter.Toplevel)]
            self.assertEqual(len(tops), 1)
            table = next(w for w in ctx['widgets'](tops[0])
                         if w.winfo_class() == 'Treeview')
            rows = table.get_children()
            if not rows:
                self.skipTest('no configured save slots to browse')
            table.selection_set(rows[0])
            root.update()
            load = next(w for w in ctx['widgets'](tops[0])
                        if isinstance(w, tkinter.Button)
                        and str(w.cget('text')).startswith(
                            'Load area into PORT_ONLY mover'))
            labels_before = [str(w.cget('text'))
                             for w in ctx['widgets'](tops[0])
                             if isinstance(w, tkinter.Label)]
            if str(load.cget('state')) != 'disabled':
                load.invoke()
                root.update()
            labels_after = [str(w.cget('text'))
                            for w in ctx['widgets'](tops[0])
                            if isinstance(w, tkinter.Label)]
            ui = ctx['captured'][-1]
            step = record('save attempt', root, ground)
            snaps['save_attempt'] = {'step': step,
                                     'image': ctx['last_image']()}
            # NEGATIVE CONTROL for the area load (not the hero data): in
            # this Viewer mode the PORT_ONLY scene load is refused because a
            # movement contract is active (movement is not None or
            # port_only_mode) - see load_selected_saved_area in input_play.
            # The training and its wear stay and nothing from another save
            # is shown. A successful BT_HERO replacement is the separate
            # wallet preview check.
            self.assertTrue(ui.state.get('skirmish_training'))
            self.assertIn('Training wear ON', str(step.get('report') or ''))
            from training_wear import TRAINED_SAVE_SHA256
            self.assertEqual(ui.state.get('saved_save_sha256'),
                             TRAINED_SAVE_SHA256)
            self.assertIsNotNone(ui.state.get('skirmish'))
            if str(load.cget('state')) != 'disabled':
                refusal = [t for t in labels_after
                           if t not in labels_before]
                self.assertTrue(any('unavailable' in t or 'rejected' in t
                                    or 'Close the active' in t
                                    for t in refusal), refusal)

        self._hidden_run(1280, 720, driver, ['--training-wear'])
        self._save_artifacts('flag-save-browser', snaps)

    def _wallet_scenario(self, shared):
        """One hidden run: training walk and a turn, then wallet load."""
        def driver(ctx):
            import hashlib
            import tkinter
            from unittest import mock
            import save_browser
            from automation import host_paths
            root, record, click = ctx['root'], ctx['record'], ctx['click']
            training, end, _attack, ground = ctx['find'](root)
            real_slots = save_browser.configured_save_slots
            real_resolve = host_paths.resolve_host_path

            def local_slots(*a, **k):
                return real_slots(shared['slots_dir'])

            def browser():
                browse = next(
                    w for w in ctx['widgets'](root)
                    if isinstance(w, tkinter.Button)
                    and str(w.cget('text')).startswith('Browse save slots'))
                browse.invoke()
                root.update()
                tops = [w for w in root.winfo_children()
                        if isinstance(w, tkinter.Toplevel)]
                self.assertEqual(len(tops), 1)
                return tops[0]

            def preview(top, name, verify=True):
                table = next(w for w in ctx['widgets'](top)
                             if w.winfo_class() == 'Treeview')
                # selected by name and verified content, never by row order
                self.assertIn(name, table.get_children())
                if verify:
                    self.assertEqual(
                        hashlib.sha256(
                            (shared['slots_dir'] / name).read_bytes()
                        ).hexdigest(), shared['shas'][name])
                table.selection_set(name)
                root.update()
                # selection_set does not fire the virtual event by itself
                table.event_generate('<<TreeviewSelect>>')
                root.update()
                button = next(
                    w for w in ctx['widgets'](top)
                    if isinstance(w, tkinter.Button)
                    and str(w.cget('text')).startswith('Preview wallet'))
                self.assertEqual(str(button.cget('state')), 'normal')
                # Only the save path of this callback is redirected, once:
                # the loader's first resolution is authoritative/Saves/<file>;
                # later resolutions in the same callback (pak_data_dir is
                # derived from the same root) get the real value.
                redirect = [True]

                def once(name, *a, **k):
                    if name == 'authoritative_zlato2' and redirect[0]:
                        redirect[0] = False
                        return shared['slots_root']
                    return real_resolve(name, *a, **k)
                with mock.patch.object(host_paths, 'resolve_host_path', once):
                    button.invoke()
                    root.update()

            def executor(ui):
                world = ui.movement.route_world
                return {'cell': tuple(ui.movement.current_cell),
                        'camera': tuple(ui.movement.camera),
                        'combat': ui.movement.combat,
                        'route': tuple(ui.movement.route),
                        'walking': bool(getattr(ui.movement, 'walking',
                                                None)),
                        'occupancy': dict(world.occupancy)}

            training.invoke()
            ui = ctx['captured'][-1]
            view = widget_map_view(root, ui, ground)
            point = view.world_to_widget((834, 778))
            click(ground, int(round(point[0])), int(round(point[1])))
            end.invoke()
            ui = ctx['captured'][-1]
            before = record('walked', root, ground)
            shared['walked'] = {'step': before,
                                'image': ctx['last_image'](),
                                'executor': executor(ui)}
            self.assertEqual(before['hero_cell'], (69, 86))
            self.assertTrue(ui.state['skirmish_training'])
            self.assertEqual(before['round'], 2)
            self.assertIn('Training wear ON',
                          str(ui.state.get('training_wear_detail')))
            with mock.patch.object(save_browser, 'configured_save_slots',
                                   local_slots):
                top = browser()
                preview(top, shared['other_name'])
                after = record('wallet replaced', root, ground)
                shared['replaced'] = {'step': after,
                                      'image': ctx['last_image'](),
                                      'executor': executor(ui)}
                from replay.input_play import read_save_state
                parsed = read_save_state(
                    shared['slots_dir'] / shared['other_name'])
                for key in ('saved_save_sha256', 'saved_cast', 'saved_worn',
                            'saved_wallet', 'saved_hero_root_state'):
                    self.assertEqual(ui.state.get(key), parsed.get(key), key)
                self.assertEqual(ui.state.get('saved_wallet_slot'),
                                 shared['other_name'])
                self.assertFalse(ui.state.get('skirmish_training'))
                self.assertIsNone(ui.state.get('skirmish'))
                self.assertNotIn('skirmish_training_snapshot', ui.state)
                self.assertIsNone(ui.state.get('training_wear_detail'))
                self.assertNotIn('Training wear ON', str(after.get('report')))
                if ui.state['inventory_visible']:
                    inventory = next(
                        w for w in ctx['widgets'](root)
                        if isinstance(w, tkinter.Button)
                        and 'inventory preview' in str(w.cget('text')))
                    self.assertTrue(
                        str(inventory.cget('text')).startswith('Hide'))
                    inventory.invoke()
                    root.update()
                self.assertFalse(ui.state['inventory_visible'])
                shared['closed'] = {'step': record('closed', root, ground),
                                    'image': ctx['last_image']()}
                root.update()
                shared['again'] = record('refresh again', root, ground)
                self.assertEqual(shared['again']['photo'],
                                 shared['again']['last_photo'])
                # a re-ON on the incompatible save is refused: no old frame
                training.invoke()
                root.update()
                refused = record('re-on refused', root, ground)
                shared['refused'] = {'step': refused,
                                     'image': ctx['last_image']()}
                self.assertFalse(ui.state['skirmish_training'])
                self.assertNotIn('Training wear ON',
                                 str(refused.get('report') or ''))
                self.assertIsNone(ui.state.get('training_wear_detail'))
                # the ON is refused by the skirmish inputs of this save
                # (a participant cell outside the captured occupancy
                # patch), not by the wear: no battle, no wear, the button
                # stays off
                self.assertIsNone(ui.state.get('skirmish'))
                self.assertEqual(refused.get('button'),
                                 'Training skirmish: off')
                self.assertNotIn('Training wear ON',
                                 str(refused.get('label')))
                # the real battle label keeps the refusal reason across
                # one product refresh (measured; it is not rewritten)
                label_before = str(ui.label.cget('text'))
                ui._refresh()
                root.update()
                label_after = str(ui.label.cget('text'))
                shared['refusal_label'] = {'before': label_before,
                                           'after': label_after}
                self.assertIn('Skirmish training refused', label_after)
                self.assertEqual(label_before, label_after)
                # the map widget got the freshly drawn image, not a stale one
                self.assertEqual(refused['photo'], refused['last_photo'])
                # an unreadable selected file keeps everything intact
                top = browser()
                (shared['slots_dir'] / shared['corrupt_name']).unlink()
                preview(top, shared['corrupt_name'], verify=False)
                shared['unreadable'] = {
                    'step': record('unreadable', root, ground),
                    'image': ctx['last_image']()}
                self.assertFalse(ui.state['skirmish_training'])
                texts = [str(w.cget('text')) for w in ctx['widgets'](top)
                         if isinstance(w, tkinter.Label)]
                self.assertTrue(
                    any('preview failed' in t for t in texts), texts)
                # back to the trained save through the same browser
                preview(top, shared['trained_name'])
                shared['restored'] = {
                    'step': record('restored', root, ground),
                    'image': ctx['last_image']()}
                self.assertFalse(ui.state['skirmish_training'])
            training.invoke()
            root.update()
            on_again = record('training on again', root, ground)
            shared['on_again'] = on_again
            self.assertTrue(ui.state['skirmish_training'])
            self.assertIn('Training wear ON',
                          str(ui.state.get('training_wear_detail')))
            # the reserve comes from the trained save again, not a max
            self.assertEqual(on_again['turn_ap'],
                             {'hero': ui.state['saved_cast'][0][2],
                              'ilon': 20})
        return driver

    def test_wallet_replaces_the_hero_data_during_training(self):
        import hashlib
        import shutil
        import tempfile
        from pathlib import Path
        from training_wear import TRAINED_SAVE_SHA256
        slots_root = Path(tempfile.mkdtemp(dir=str(ROOT / 'runs')))
        self.addCleanup(shutil.rmtree, slots_root, True)
        slots_dir = slots_root / 'Saves'
        slots_dir.mkdir()
        names = {}
        for name, source in (('slot10.sav', RL5_SAVE),
                             ('slot11.sav', FIXTURES / 'ilon-turn-slot1.sav'),
                             ('slot12.sav', FIXTURES / 'ilon-turn-slot1.sav')):
            shutil.copyfile(source, slots_dir / name)
            names[name] = hashlib.sha256(
                (slots_dir / name).read_bytes()).hexdigest()
        self.assertEqual(names['slot10.sav'], TRAINED_SAVE_SHA256)
        self.assertNotEqual(names['slot11.sav'], TRAINED_SAVE_SHA256)
        shared = {'slots_dir': slots_dir, 'slots_root': slots_root,
                  'shas': names,
                  'trained_name': 'slot10.sav', 'other_name': 'slot11.sav',
                  'corrupt_name': 'slot12.sav'}
        self._hidden_run(1280, 720, self._wallet_scenario(shared),
                         ['--training-wear'])
        self._save_artifacts('flag-wallet', {
            name: shared[name] for name in
            ('walked', 'replaced', 'closed', 'refused', 'unreadable',
             'restored')})
        # BT_HERO only: the position is NOT restored from the new save
        self.assertEqual(shared['replaced']['executor']['cell'], (69, 86))
        # Measured executor remainder after the discard: the movement's own
        # turn combat state survives untouched (the wallet action neither
        # leaks into nor resets it). NOT attributed to the training: the
        # ordinary path keeps its executor as well.
        self.assertIs(shared['replaced']['executor']['combat'],
                      shared['walked']['executor']['combat'])
        self.assertIn('Training wear ON',
                      str(shared['on_again'].get('report')))

    def test_training_route_overlay(self):
        import json
        import tempfile
        import time
        from unittest.mock import patch
        from automation.host_paths import assert_writable_target
        import replay.input_play as ip

        parent = assert_writable_target('runs/training-wear-hidden/move-overlay')
        parent.mkdir(parents=True, exist_ok=True)
        out = Path(tempfile.mkdtemp(dir=parent, prefix='tk-'))
        stop_root = assert_writable_target('runs/training-wear-hidden/footprint-stop')
        stop_root.mkdir(parents=True, exist_ok=True)
        flags = ('--training-wear', '--training-walk', '--training-npc-walk',
                 '--training-npc-attacks', '--training-hero-reactions',
                 '--training-hero-attacks')
        for width, height in ((1280, 720), (1440, 1040)):
            routes = []
            for enabled in (False, True):
                run = {'size': (width, height), 'enabled': enabled,
                       'orders': [], 'frames': {},
                       'stop_out': Path(tempfile.mkdtemp(
                           dir=stop_root, prefix='%d-%s-' % (
                               width, 'on' if enabled else 'off')))}
                key = '%s-%s' % (width, 'on' if enabled else 'off')

                def driver(ctx):
                    self._route_overlay_drive(ctx, run, routes, out)

                with patch.object(ip, '_overlay_static_hud',
                                  wraps=ip._overlay_static_hud) as hud:
                    def instrument(ctx):
                        ctx['hud'] = hud
                        driver(ctx)
                    self._hidden_run(width, height, instrument, flags + (
                        ('--training-route-preview',) if enabled else ()))
                (out / (key + '.json')).write_text(
                    json.dumps(run, indent=1, default=str), encoding='utf-8')
                if enabled:
                    self.assertEqual(routes, run['orders'])
                else:
                    routes = run['orders']

    def _route_overlay_drive(self, ctx, run, routes, out):
        import time
        import hashlib
        import itertools
        import numpy as np
        from unittest.mock import patch
        from PIL import Image, ImageTk, ImageChops
        import combat_sim
        import replay.input_play as ip
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)
        enabled = run['enabled']
        training.invoke()
        root.update()
        ui = ctx['captured'][-1]
        mv = ctx['movement'] = ui.movement
        state = ui.state
        # Freeze the scheduler, not the executor. Drive the same walk_tick
        # one published tick at a time, independent of host render latency.
        root.after_cancel(state['movement_after_id'])
        ui.refresh()
        self.assertFalse(root.winfo_ismapped())

        def point(cell):
            view = widget_map_view(root, ui, ground)
            return tuple(round(v) for v in view.world_to_widget(
                (cell[0] * 12 + 6, cell[1] * 9 + 4)))

        def motion(xy):
            ctx['send'](ground, '<Motion>', *xy)

        def name():
            return str(ground.cget('image'))

        def hint():
            return str(state['skirmish_lmb_hint'].cget('text'))

        def pixels(key):
            photo = ctx['photo_by_name'][key]
            self.assertEqual(str(photo), key)
            return ImageTk.getimage(photo).convert('RGB')

        def pair():
            installed = name()
            snap = ctx['snap_by_name'][installed]
            self.assertIs(snap, ctx['compose_snap'])
            clean = next(k for k, s in ctx['snap_by_name'].items() if s is snap)
            return installed, clean, snap

        def clear():
            installed, clean, _ = pair()
            self.assertEqual(installed, clean, hint())
            self.assertIsNone(ImageChops.difference(
                pixels(installed), pixels(clean)).getbbox())

        def measure(tag, target, cells, kind='goal'):
            installed, clean, snap = pair()
            self.assertNotEqual(installed, clean, (tag, hint()))
            base, actual = pixels(clean), pixels(installed)
            diff = ImageChops.difference(actual, base)
            for label, im in [('actual', actual), ('clean', base), ('diff', diff)]:
                im.save(out / ('%d-%s-%s.png' % (run['size'][0], tag, label)))
                if tag in ('order2', 'control'):
                    im.save(run['stop_out'] / ('%d-%s-%s-%s.png' % (
                        run['size'][0], 'on' if run['enabled'] else 'off',
                        tag, label)))
            changed = np.any(np.asarray(diff) != 0, axis=2)
            camera = snap['camera']
            self.assertEqual(camera, mv.camera)
            fw, fh = mv.scenario['frame_size']
            sx, sy = actual.width / fw, actual.height / fh
            # Reconstruct occlusion from the actual sprites and HUD, NOT
            # the input mask, overlay mask, or preview's coordinate mapper.
            bodies = Image.new('L', (fw, fh))
            hero = snap['sprite']
            for sprite, pos, anchor in [
                    (hero, snap['player_xy'], snap['player_anchor'] or
                     (hero.width // 2, hero.height)),
                    *((b['frame'], b['world_position'], b['anchor'])
                      for b in snap['bodies'])]:
                alpha = sprite.getchannel('A')
                at = tuple(round(v) - a - c for v, a, c in zip(pos, anchor, camera))
                bodies.paste(255, (*at, at[0]+sprite.width, at[1]+sprite.height), alpha)
            hud = ctx['hud'].call_args.args[1].convert('RGBA').getchannel('A')
            near = Image.Resampling.NEAREST
            protected = np.asarray(bodies.resize(actual.size, near)) > 0
            panel = np.asarray(hud.resize((fw, fh), near).resize(actual.size, near)) > 0
            self.assertFalse((changed & (protected | panel)).any(), tag)
            yy, xx = np.ogrid[:actual.height, :actual.width]
            area = np.zeros_like(changed)
            colors = {'dot': (100, 246, 255), 'goal': (170, 255, 96),
                      'stop': (255, 220, 66), 'short': (255, 135, 80),
                      'blocked': (255, 84, 100)}
            rgb = np.asarray(actual)
            marks = []
            for cell, shape in ([(c, 'dot') for c in cells[1:-1]] +
                                ([(cells[-1], 'stop')] if kind == 'short' else []) +
                                [(target, kind)]):
                x = round((12 * cell[0] + 6 - camera[0]) * sx)
                y = round((9 * cell[1] + 4 - camera[1]) * sy)
                r = round(3 * sy) if shape == 'dot' else max(3, round(5.4 * sy))
                if shape == 'blocked':
                    r += 2
                box = (abs(xx-x) <= r) & (abs(yy-y) <= r)
                area |= box
                colored = int(np.all(rgb[box & changed] == colors[shape], axis=1).sum())
                if not ((protected | panel) & box).any():
                    self.assertGreater(colored, 0, (tag, cell, shape))
                marks.append((cell, shape, x, y, colored))
            self.assertFalse((changed & ~area).any(), tag)
            self.assertTrue(changed.any(), tag)
            run['frames'][tag] = dict(
                target=target, actual=installed, clean=clean, hint=hint(),
                changed=int(changed.sum()), camera=camera, marks=marks,
                rect=widget_map_view(root, ui, ground).image_rect,
                body_overlap=int((area & protected).sum()),
                hud_overlap=int((area & panel).sum()))
            return changed, area

        target = (69, 86)
        x, y = point(target)

        def target_of(mx, my):
            view = widget_map_view(root, ui, ground)
            source = view.widget_to_source(mx, my)
            if source is None:
                return None
            wx, wy = mv.screen_to_world(
                int(source[0] * view.scale), int(source[1] * view.scale))
            return (wx // 12, wy // 9)

        if enabled:
            compute = type(ui)._compute_move_preview
            photos = len(ctx['photo_by_name'])
            neighbours = [dx for dx in (1, -1) if target_of(x + dx, y) == target]
            self.assertTrue(neighbours, 'no second pixel inside the cell')
            with patch.object(time, 'monotonic', return_value=time.monotonic()), \
                    patch.object(type(ui), '_compute_move_preview', autospec=True,
                                 side_effect=compute) as forecast, \
                    patch.object(ip, 'compose', wraps=ip.compose) as compose:
                start = time.perf_counter()
                for n in range(200):
                    motion((x + neighbours[0] * (n % 2), y))
                run['motion'] = dict(ms=1000 * (time.perf_counter() - start),
                                     forecasts=forecast.call_count,
                                     photos=len(ctx['photo_by_name']) - photos,
                                     compose=compose.call_count)
                self.assertEqual((forecast.call_count, compose.call_count,
                                  run['motion']['photos']), (1, 0, 1))
            self.assertEqual(hint(), 'Move (69,86) | cost 8 AP | left 30')
            cells = routes[0]['cells']
            old, _ = measure('first', target, cells)
            for bad in ((cells[0], (73, 83), target),
                        tuple((a+1, b) for a, b in cells)):
                with self.assertRaises(AssertionError):
                    measure('negative', target, bad)
            ctx['send'](ground, '<Leave>')
            clear()
            motion(point((54, 67)))
            self.assertIn('refused', hint())
            measure('blocked', (54, 67), (), 'blocked')
            motion((x, y))
            mv.pan_camera(0, -18)
            ui.refresh()
            self.assertIn('(69,84)', hint())
            new = ui.move_preview((69, 84))
            _, area = measure('pan', (69, 84), new['cells'])
            self.assertTrue((old & ~area).any())
            # Cell centre (823,632): the upper part of this cell accepts
            # clicks above y=630, but the ring crosses the HUD at y=635.
            mv.pan_camera(-165, -130)
            ui.refresh()
            hx, hy = point(target)
            motion((hx, hy - (4 if hy == 632 else 2)))
            measure('hud', target, cells)
            self.assertGreater(run['frames']['hud']['hud_overlap'], 0)
            mv.pan_camera(165, 148)
            ui.refresh()
            motion(point(target))
            debug = next(w for w in ctx['widgets'](root)
                         if w.winfo_class() == 'Button' and
                         str(w.cget('text')).startswith('Debug layer:'))
            debug.invoke()
            measure('debug', target, cells)
            debug.invoke()
            ctx['force_layout'](root, (960, 680))
            ui.refresh()
            motion(point(target))
            measure('resize', target, cells)
            ctx['force_layout'](root, run['size'])
            ui.refresh()
            motion((-1, -1))
            clear()
            motion(point(target))
            training.invoke()
            clear()
            training.invoke()
            motion(point(target))
            measure('again', target, cells)
            ctx['send'](ground, '<Leave>')
            clear()
        def order_state():
            sk = state['skirmish']
            st = sk['state']
            return dict(
                positions={k: tuple(v) for k, v in st['positions'].items()},
                cell=tuple(mv.current_cell),
                control=mv.route_world.control_cell,
                world=tuple(mv.controlled.world_position),
                fractional=tuple(mv.controlled.float_world),
                heading=mv.heading, route=tuple(mv.route),
                acc=None if mv.combat is None else mv.combat.accumulator,
                ap=None if mv.combat is None else mv.combat.ap,
                pools={k: list(v) for k, v in st['pools'].items()},
                occupancy=sorted(mv.route_world.occupancy.items()),
                cast=state['saved_cast'], life=dict(st['life']),
                ammo=repr(st.get('ammo')), rng=sk['rng'].getstate(),
                arm_rng=sk['arm_rng'].getstate(), turn=sk['current'],
                round=sk['round'], command=state.get('walk_command'))

        def walk_click(xy):
            # Monotone clock continued from the last processed tick: the
            # command starts one millisecond after it, then one tick per
            # advance. A stale or batched clock would hide steps.
            fake = [0]
            with patch.object(time, 'monotonic',
                              side_effect=lambda: fake[0] / 1000), \
                    patch.object(combat_sim, 'skirmish_move_begin',
                                 wraps=combat_sim.skirmish_move_begin) as begin:
                fake[0] = (mv.tick_clock or 1000) + 1
                ctx['click'](ground, *xy)
                command = state.get('walk_command')
                if command is not None:
                    for _ in range(500):
                        if command['finished']:
                            break
                        ui.walk_tick(mv.tick_clock + mv.tick_ms + 1)
                return begin.call_count, command

        for i, cell in enumerate((target, (66, 86), (55, 65))):
            start_cell = mv.current_cell
            xy = point(cell)
            motion(xy)
            before = order_state()
            if enabled and i < 2:
                measure('order%d' % i, cell, routes[i]['cells'], 'goal')
            elif enabled:
                self.assertIn('Move (55,65) refused', hint())
                self.assertIn('(56, 66)', hint())
                measure('order2', cell, (), 'blocked')
            else:
                clear()
            count, command = walk_click(xy)
            if i == 2:
                # The mandatory placement refusal comes before the first
                # tick, the AP spend and the turn handover: nothing changes.
                self.assertEqual(count, 0)
                self.assertIsNone(command)
                self.assertEqual(before, order_state())
                self.assertIn('refused', hint())
                run['orders'].append(dict(
                    target=cell, refused=True, before=before,
                    after=order_state(), hint=hint()))
                if enabled:
                    # The refusal mark is still the one shown after the
                    # click (same cached forecast, no new search).
                    measure('order2-after', cell, (), 'blocked')
                ctx['send'](ground, '<Leave>')
                ui.refresh()
                clear()
                continue
            self.assertEqual(count, 1)
            self.assertTrue(command['finished'])
            steps = command['steps']
            self.assertEqual(len(steps), command['ticks'])
            run['orders'].append(dict(
                target=cell,
                cells=tuple(c for c, _ in itertools.groupby(
                    [start_cell] + [s['cell'] for s in steps])),
                events=command['events'], final=command['final'],
                after=order_state()))
            ctx['send'](ground, '<Leave>')
            ui.refresh()
            clear()
        # Positive control from the same state, immediately after the
        # refusal: the forecast, the execution and the turn handover.
        control = (74, 65)
        motion(point(control))
        preview = ui.move_preview(control)
        self.assertEqual(
            (preview['stop_cell'], preview['cost'], preview['left'],
             preview['accumulator']), ((73, 66), 26, 0, 1))
        self.assertIsNone(preview['placement'])
        if enabled:
            measure('control', control, preview['cells'], 'short')
        else:
            clear()
        count, command = walk_click(point(control))
        self.assertEqual(count, 1)
        self.assertTrue(command['finished'])
        # The AP-exhausting control hands the turn to the ONE End turn
        # run, stepped: the walk ends first and the NPC stages execute on
        # this test's own clock. The final model is the synchronous one.
        turn = state.get('npc_turn')
        self.assertIsNotNone(turn)
        self.assertEqual((state['skirmish']['round'],
                          state['skirmish']['state']['positions']['ilon']),
                         (1, (73, 78)))
        now = (mv.tick_clock or 1000) + 1000
        for _ in range(30000):
            if state.get('npc_turn') is None:
                break
            ui.npc_turn_tick(now)
            now += 1
        self.assertIsNone(state.get('npc_turn'))
        sk = state['skirmish']
        st = sk['state']
        self.assertEqual(
            (tuple(mv.current_cell), st['positions']['hero'],
             mv.route_world.control_cell), ((73, 66),) * 3)
        self.assertEqual((st['positions']['ilon'], sk['round'],
                          state['saved_cast'][0]),
                         ((73, 72), 2, (56, 50, 38)))
        run['orders'].append(dict(
            target=control, preview={k: preview.get(k) for k in (
                'stop_cell', 'cost', 'left', 'accumulator', 'cells')},
            cells=tuple(c for c, _ in itertools.groupby(
                [(66, 86)] + [s['cell'] for s in command['steps']])),
            events=command['events'], final=command['final'],
            turn_events=turn['events'],
            after=order_state()))
        ctx['send'](ground, '<Leave>')
        ui.refresh()
        clear()
        import json
        (run['stop_out'] / ('%d-%s-manifest.json' % (
            run['size'][0], 'on' if run['enabled'] else 'off'))).write_text(
            json.dumps({'size': run['size'], 'enabled': run['enabled'],
                        'orders': run['orders'],
                        'frames': {k: {kk: vv for kk, vv in v.items()
                                       if kk != 'marks'}
                                   for k, v in run['frames'].items()}},
                       indent=1, default=str), encoding='utf-8')
        if enabled:
            training.invoke()
            ui.refresh()
            motion(point(target))
            self.assertEqual(*pair()[:2])  # cleared while Training is OFF
            training.invoke()
            ui.refresh()
            motion(point(target))
            self.assertTrue(pair()[0] != pair()[1],  # marks return on a repeat ON
                            (hint(), ui.state.get('skirmish_lmb_hint_cursor'),
                             ui.state.get('move_preview_cache')))
            end.invoke()
            ui.refresh()
            motion(point(target))
            self.assertEqual(*pair()[:2])  # cleared at the turn handoff
            ui.discard()
            motion(point(target))
            self.assertEqual(*pair()[:2])  # cleared on discard
            training.invoke()
            ui.refresh()
            enemy = self._lmb_visible_point(ctx, ground, ui)
            motion(enemy)
            clear()
            self.assertEqual(str(ground.cget('cursor')), 'crosshair')
            self.assertEqual(hint(), ui.attack_preview()['text'])
            ctx['click'](ground, *enemy)
            self.assertIsNotNone(state.get('hero_attack'))
            self.assertIsNone(state.get('walk_command'))
            clear()

    def test_training_route_overlay_ilon_approach(self):
        """A real click whose AP-exhausting order hands over to Ilon.

        The same full training flag set at 1280x720 and 1440x1040, with
        and without --training-route-preview: two ordinary orders, then a
        third that empties the hero's AP (the turn hands over automatically)
        and, on a re-ON state, an order that leaves AP (explicit End turn).
        Ilon's approach must end on a placeable arrangement instead of
        raising from the occupancy sync, through the registered Tcl
        bindings only. Every target is checked to land on its ground cell,
        and the standard callback must report no error.
        """
        import json
        from automation.host_paths import assert_writable_target
        out = assert_writable_target(
            'runs/training-wear-hidden/npc-footprint-stop')
        out.mkdir(parents=True, exist_ok=True)
        flags = ('--training-wear', '--training-walk', '--training-npc-walk',
                 '--training-npc-attacks', '--training-hero-reactions',
                 '--training-hero-attacks')
        for width, height in ((1280, 720), (1440, 1040)):
            for enabled in (False, True):
                key = '%dx%d-%s' % (width, height,
                                   'on' if enabled else 'off')
                run = {'size': (width, height), 'enabled': enabled,
                       'phases': []}
                self._hidden_run(
                    width, height,
                    lambda ctx, run=run: self._ilon_approach_drive(ctx, run),
                    flags + (('--training-route-preview',) if enabled else ()))
                (out / (key + '.json')).write_text(
                    json.dumps(run, indent=1, default=str),
                    encoding='utf-8')
                if enabled:
                    self.assertEqual(len(run['phases']), 2)

    def test_auto_npc_turn_is_stepped_through_the_hidden_viewer(self):
        """The NPC turn after an AP-exhausting walk is drawn step by step.

        The full training flag set at 1280x720 and 1440x1040, with and
        without --training-route-preview: two ordinary world clicks, then
        one that empties the hero's AP. The walk publishes its final
        position and the End turn run executes the NPC stages through the
        viewer's own scheduler (no End turn press and no direct
        npc_turn_tick call from the driver). Every shown frame is sampled
        by the INSTALLED PhotoImage and its bound compose snapshot: the
        drawn Ilon body sits on the live walker position, several
        distinct positions are shown, the hero's LIFE is held until the
        attack is published, the reaction follows and the control
        returns. The turn occupies the input meanwhile.
        """
        import json
        from automation.host_paths import assert_writable_target
        out = assert_writable_target(
            'runs/training-wear-hidden/auto-npc-turn')
        out.mkdir(parents=True, exist_ok=True)
        flags = ('--training-wear', '--training-walk', '--training-npc-walk',
                 '--training-npc-attacks', '--training-hero-reactions',
                 '--training-hero-attacks')
        for width, height in ((1280, 720), (1440, 1040)):
            for enabled in (False, True):
                key = '%dx%d-%s' % (width, height,
                                   'on' if enabled else 'off')
                run = {'size': (width, height), 'enabled': enabled,
                       'routes': []}
                self._hidden_run(
                    width, height,
                    lambda ctx, run=run, key=key: self._auto_npc_turn_drive(
                        ctx, run, out, key),
                    flags + (('--training-route-preview',) if enabled else ()))
                (out / (key + '.json')).write_text(
                    json.dumps(run, indent=1, default=str),
                    encoding='utf-8')
                self.assertEqual(len(run['routes']), 2)

    def _auto_npc_turn_drive(self, ctx, run, out, key):
        import time
        from PIL import ImageTk
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)

        def point(cell):
            view = widget_map_view(root, ctx['captured'][-1], ground)
            return tuple(round(v) for v in view.world_to_widget(
                (cell[0] * 12 + 6, cell[1] * 9 + 4)))

        def pump(until, seconds):
            stop = time.monotonic() + seconds
            while time.monotonic() < stop:
                root.update()
                if until():
                    return True
                time.sleep(0.002)
            return False

        training.invoke()
        root.update()
        self.assertFalse(root.winfo_ismapped())

        def sample(tag, records):
            ui = ctx['captured'][-1]
            sk = ui.state['skirmish']
            mv = ui.movement
            name = str(ground.cget('image'))
            snap = ctx['snap_by_name'][name]
            image = ImageTk.getimage(ctx['photo_by_name'][name]).convert(
                'RGBA')
            turn = ui.state.get('npc_turn') or {}
            walker = (sk.get('npc_movement') or {}).get('ilon')
            events = turn.get('events') or ()
            rec = {
                'tag': tag, 'photo': name,
                'frame': image,
                'ilon_bodies': [tuple(b['world_position'])
                                for b in snap.get('bodies') or ()
                                if b.get('actor') == 'ilon'],
                'walker': None if walker is None else {
                    'cell': tuple(walker.cell),
                    'float': tuple(walker.float_world or ()),
                    'steps': walker.steps, 'moving': walker.moving,
                    'stopped': walker.stopped, 'ap': walker.ap},
                'hero': tuple(mv.current_cell),
                'life': sk['state']['life']['hero'],
                'ap': mv.combat.ap,
                'ilon_ap': sk['state']['pools']['ilon'][1],
                'round': sk['round'], 'turn': sk.get('current'),
                'events': len(events),
                'hits': sum(1 for e in events if 'hit' in e),
                'reaction': (dict(turn['hero_reaction'])
                             if turn.get('hero_reaction') else None),
                'label': str(ui.label.cget('text')),
            }
            records.append(rec)
            return rec

        for target, hit in (((74, 65), True), ((57, 65), False)):
            ui = ctx['captured'][-1]
            sk = ui.state['skirmish']
            mv = ui.movement
            for cell in ((69, 86), (66, 86), target):
                ctx['click'](ground, *point(cell))
                self.assertTrue(pump(
                    lambda: ui.state.get('walk_command') is None, 60), cell)
            route = {'target': target, 'boundary': None, 'frames': [],
                     'positions': []}
            boundary = sample('boundary', route['frames'])
            route['boundary'] = {k: boundary[k] for k in (
                'round', 'ap', 'life', 'hero', 'walker', 'label')}
            self.assertEqual((boundary['round'], boundary['ap'],
                              boundary['life']), (1, 0, 80))
            self.assertEqual(ui.state['saved_cast'][0], (80, 50, 0))
            self.assertEqual(sk['state']['positions']['ilon'], (73, 78))
            self.assertEqual(sk['state']['pools']['hero'][1], 0)
            turn = ui.state['npc_turn']
            self.assertIsNotNone(turn)
            # The turn occupies the input: no order, attack or end turn.
            life = sk['state']['life']['hero']
            ctx['click'](ground, *point((69, 86)))
            end.invoke()
            attack.invoke()
            root.update()
            self.assertIsNone(ui.state.get('walk_command'))
            self.assertIs(ui.state['npc_turn'], turn)
            self.assertEqual(sk['state']['life']['hero'], life)
            # No stale route marks: the shown frame is the clean one.
            installed = str(ground.cget('image'))
            snap = ctx['snap_by_name'][installed]
            clean = next(k for k, s in ctx['snap_by_name'].items()
                         if s is snap)
            self.assertEqual(installed, clean)
            shown, last = [], None
            stop = time.monotonic() + 240
            while time.monotonic() < stop:
                root.update()
                if ui.state.get('npc_turn') is not turn:
                    break
                name = str(ground.cget('image'))
                if name != last:
                    last = name
                    shown.append(sample('turn', route['frames']))
                time.sleep(0.002)
            self.assertIsNone(ui.state.get('npc_turn'))
            self.assertGreater(len(shown), 5)
            for rec in shown:
                if rec['walker'] and rec['ilon_bodies']:
                    body = rec['ilon_bodies'][-1]
                    flt = rec['walker']['float'] or rec['walker']['cell']
                    self.assertLessEqual(
                        max(abs(body[0] - flt[0]), abs(body[1] - flt[1])), 1,
                        (rec['tag'], body, flt))
                if rec['ilon_bodies'] and rec['ilon_bodies'][-1] not in \
                        route['positions']:
                    route['positions'].append(rec['ilon_bodies'][-1])
                if not rec['hits']:
                    self.assertEqual(rec['life'], 80, rec['label'])
            self.assertGreaterEqual(len(route['positions']), 5)
            final = sample('final', route['frames'])
            if hit:
                self.assertEqual(final['life'], 56)
                self.assertTrue(any(r['reaction'] and
                                    r['reaction']['action'] == 'suffer'
                                    for r in shown))
                first_hit = next(r for r in shown if r['hits'])
                self.assertEqual(first_hit['life'], 56)
            else:
                self.assertEqual(final['life'], 80)
                self.assertFalse(any(r['reaction'] for r in shown))
            self.assertEqual((final['round'], final['ap']), (2, 38))
            self.assertEqual(ui.state['saved_cast'][0],
                             (final['life'], 50, 38))
            self.assertIsNone(mv.placement_problem(sk['state']['positions']))
            self.assertFalse(ui.npc_turn_pending())
            # A few frames of this route are kept as PNGs.
            keep = route['frames'][:3] + route['frames'][-3:]
            for i, rec in enumerate({id(r): r for r in keep}.values()):
                rec['frame'].save(out / ('%s-%d-%d-%s.png' % (
                    key, target[0], target[1], i)))
            for rec in route['frames']:
                rec.pop('frame', None)
            run['routes'].append(route)
            training.invoke()  # OFF restores the pre-training state
            root.update()
            training.invoke()  # ON again for the next route
            root.update()

    def test_saved_owner_items_follow_the_browser_replacement(self):
        """A different save loaded by the browser replaces the shown records.

        The save browser is pointed at a project-local Saves directory (a
        junction supplies the unchanged Data tree); slot2 is loaded through
        its own registered widget commands. The read-only view then names
        slot2 and shows ITS records, not those of the --save-file save. All
        windows stay withdrawn and no callback error is accepted.
        """
        import shutil
        from pathlib import Path
        from replay.input_play import read_save_state
        first = read_save_state(RL5_SAVE)
        other = read_save_state(OTHER_SAVE)
        self.assertNotEqual(len(first['saved_worn']),
                            len(other['saved_worn']))
        data = {}

        def driver(ctx):
            import subprocess
            import tkinter
            from unittest import mock
            import automation.host_paths as hp
            root = ctx['root']
            saves = Path('runs/night-autonomy-20261220/browser-saves')
            (saves / 'Saves').mkdir(parents=True, exist_ok=True)
            shutil.copy(RL5_SAVE, saves / 'Saves' / 'slot1.sav')
            shutil.copy(OTHER_SAVE, saves / 'Saves' / 'slot2.sav')
            if not (saves / 'Data').exists():
                subprocess.run(
                    ['cmd', '/c', 'mklink', '/J', str(saves / 'Data'),
                     str(hp.resolve_host_path('pak_data_dir',
                                              must_exist=True))],
                    check=True)
            real_resolve = hp.resolve_host_path
            hp.resolve_host_path = lambda name, **k: (
                saves if name == 'authoritative_zlato2'
                else real_resolve(name, **k))
            created = []
            real_top = tkinter.Toplevel

            class HiddenTop(real_top):
                def __init__(self, *a, **k):
                    super().__init__(*a, **k)
                    created.append(self)
                    self.withdraw()

                def deiconify(self):
                    return None

                def lift(self):
                    return None

            def alive(w):
                try:
                    return bool(w.winfo_exists())
                except tkinter.TclError:
                    return False

            def view_text(window):
                text = []
                stack = list(window.winfo_children())
                while stack:
                    w = stack.pop()
                    stack.extend(w.winfo_children())
                    if isinstance(w, tkinter.Text):
                        text.append(w.get('1.0', 'end'))
                return '\n'.join(text)

            try:
                with mock.patch.object(tkinter, 'Toplevel', HiddenTop):
                    browse = next(
                        w for w in ctx['widgets'](root)
                        if isinstance(w, tkinter.Button)
                        and str(w.cget('text')).startswith(
                            'Browse save slots'))
                    browse.invoke()
                    root.update()
                    win = created[-1]
                    stack = [win]
                    widgets = []
                    while stack:
                        w = stack.pop()
                        widgets.append(w)
                        stack.extend(w.winfo_children())
                    table = next(w for w in widgets
                                 if isinstance(w, tkinter.ttk.Treeview))
                    wallet = next(
                        w for w in widgets
                        if isinstance(w, tkinter.Button)
                        and str(w.cget('text')).startswith(
                            'Preview wallet'))
                    self.assertEqual(str(wallet.cget('state')), 'normal')
                    table.selection_set('slot2.sav')
                    script = str(table.bind('<<TreeviewSelect>>'))
                    import re
                    root.tk.call(re.search(r'\[(\d+\S+)', script).group(1))
                    root.update()
                    wallet.invoke()
                    root.update()
                    saved = next(
                        w for w in ctx['widgets'](root)
                        if isinstance(w, tkinter.Button)
                        and str(w.cget('text')).startswith(
                            'Show saved owner-item'))
                    self.assertEqual(str(saved.cget('state')), 'normal')
                    n_before = len(created)
                    saved.invoke()
                    root.update()
                    win2 = next(w for w in reversed(created[n_before:])
                                if alive(w))
                    self.assertFalse(win2.winfo_ismapped())
                    data['title'] = win2.title()
                    data['text'] = view_text(win2)
            finally:
                hp.resolve_host_path = real_resolve

        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                data.clear()
                self._hidden_run(width, height, driver)
                self.assertTrue(data['title'].endswith('slot2.sav'),
                                data['title'])
                self.assertIn('Worn equipment \u2014 %d saved records'
                              % len(other['saved_worn']), data['text'])
                self.assertIn('Backpack \u2014 %d saved records'
                              % len(other['saved_wallet'].items),
                              data['text'])

    def test_inventory_hud_hit_opens_the_saved_view(self):
        """Object 1 on the RL_5 map HUD opens the READ_ONLY saved view.

        At 1280x720 and 1440x1040, outside Training: an interior pixel of
        the source rect (12,639,63,21) computed from the displayed image
        geometry (not the dispatch predicate) opens exactly one withdrawn
        Toplevel; a repeated hit reuses it; a reached source refusal opens
        nothing and the same hit recovers; a Training ON refuses it; an
        adjacent pixel outside the rect opens nothing. The ordinary ground
        dispatch outside Training is covered by the movement tests. The
        save bytes never change.
        """
        import hashlib
        from replay.input_play import read_save_state
        parsed = read_save_state(RL5_SAVE)
        expected = {'worn': len(parsed['saved_worn']),
                    'items': len(parsed['saved_wallet'].items)}
        save_sha = hashlib.sha256(RL5_SAVE.read_bytes()).hexdigest()
        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                data = {}

                def driver(ctx):
                    import tkinter
                    from unittest import mock
                    import replay.input_play as _ip
                    from ui_panel import scaled_point_in_rect
                    from viewer_layout import displayed_image_rect
                    root = ctx['root']
                    created = []
                    real = tkinter.Toplevel

                    class HiddenToplevel(real):
                        def __init__(self, *a, **k):
                            super().__init__(*a, **k)
                            created.append(self)
                            self.withdraw()

                        def deiconify(self):
                            return None

                        def lift(self):
                            return None
                    ground = next(
                        w for w in ctx['widgets'](root)
                        if isinstance(w, tkinter.Label)
                        and 'on_image_click' in str(w.bind('<Button-1>')))
                    training = next(
                        w for w in ctx['widgets'](root)
                        if isinstance(w, tkinter.Button)
                        and str(w.cget('text')).startswith(
                            'Training skirmish'))
                    photo = ctx['photo_by_name'][str(ground.cget('image'))]
                    display = (photo.width(), photo.height())
                    rect = displayed_image_rect(
                        (max(1, ground.winfo_width()),
                         max(1, ground.winfo_height())), display)

                    def widget_point(source):
                        return (rect[0] + round(source[0] * display[0] / 1024),
                                rect[1] + round(source[1] * display[1] / 768))
                    inside = widget_point((43, 649))
                    outside = widget_point((43, 670))
                    self.assertTrue(scaled_point_in_rect(
                        (12, 639, 63, 21), inside[0] - rect[0],
                        inside[1] - rect[1], display, (1024, 768)))
                    self.assertFalse(scaled_point_in_rect(
                        (12, 639, 63, 21), outside[0] - rect[0],
                        outside[1] - rect[1], display, (1024, 768)))
                    with mock.patch.object(tkinter, 'Toplevel',
                                           HiddenToplevel):
                        ctx['click'](ground, *inside)
                        root.update()
                        self.assertEqual(len(created), 1)
                        ctx['click'](ground, *inside)  # reuse
                        root.update()
                        self.assertEqual(len(created), 1)
                        created[0].destroy()
                        root.update()
                        # a reached source refusal: no view, then recovery
                        real_source = _ip._inventory_hud_source_available
                        _ip._inventory_hud_source_available = (
                            lambda *a, **k: False)
                        try:
                            ctx['click'](ground, *inside)
                            root.update()
                            self.assertEqual(len(created), 1)
                        finally:
                            _ip._inventory_hud_source_available = (
                                real_source)
                        ctx['click'](ground, *inside)
                        root.update()
                        self.assertEqual(len(created), 2)
                        created[1].destroy()
                        # window-manager dismissal closes the same view
                        ctx['click'](ground, *inside)
                        root.update()
                        self.assertEqual(len(created), 3)
                        wm = created[2]
                        wm.tk.call(wm.tk.call(
                            'wm', 'protocol', wm, 'WM_DELETE_WINDOW'))
                        root.update()
                        self.assertFalse(wm.winfo_exists())
                        # an open view is retired when Training starts
                        ctx['click'](ground, *inside)
                        root.update()
                        self.assertEqual(len(created), 4)
                        training.invoke()
                        root.update()
                        self.assertFalse(created[3].winfo_exists())
                        # Training ON refuses the HUD hit: no view opens
                        ui = ctx['captured'][-1]
                        ctx['click'](ground, *inside)
                        root.update()
                        self.assertEqual(len(created), 4)
                        # the secondary details button is guarded too
                        saved_button = next(
                            w for w in ctx['widgets'](root)
                            if isinstance(w, tkinter.Button)
                            and str(w.cget('text')).startswith(
                                'Show saved owner-item records'))
                        saved_button.invoke()
                        root.update()
                        self.assertEqual(len(created), 4)
                        training.invoke()
                        root.update()
                        # an adjacent pixel outside the rect opens no view
                        ctx['click'](ground, *outside)
                        root.update()
                        self.assertEqual(len(created), 4)
                        # after Training OFF the HUD opens the snapshot again
                        ctx['click'](ground, *inside)
                        root.update()
                        self.assertEqual(len(created), 5)
                        created[4].destroy()
                        # a replaced owner record is read at open time, not
                        # cached (synthetic one-record removal)
                        ui.state['saved_worn'] = tuple(
                            ui.state['saved_worn'])[:-1]
                        ctx['click'](ground, *inside)
                        root.update()
                        self.assertEqual(len(created), 6)
                        texts = []
                        stack = list(created[5].winfo_children())
                        while stack:
                            w = stack.pop()
                            stack.extend(w.winfo_children())
                            if isinstance(w, tkinter.Text):
                                texts.append(w.get('1.0', 'end'))
                        self.assertIn('Worn equipment \u2014 9 saved records',
                                      ''.join(texts))
                        created[5].destroy()

                self._hidden_run(width, height, driver)
                self.assertEqual(hashlib.sha256(
                    RL5_SAVE.read_bytes()).hexdigest(), save_sha)

    def test_saved_owner_items_open_for_the_explicit_save(self):
        """The explicit --save-file enables and opens the read-only view.

        At 1280x720 and 1440x1040: the details button is available exactly
        when a saved wallet is installed, invoking it creates ONE withdrawn
        Toplevel with the save's own worn/backpack records (compared with an
        independent decode of the same file), a repeated invoke reuses it,
        and close then invoke opens a fresh one. No battle action runs and
        the save bytes do not change.
        """
        import hashlib
        from replay.input_play import read_save_state
        parsed = read_save_state(RL5_SAVE)
        expected = {'worn': len(parsed['saved_worn']),
                    'items': len(parsed['saved_wallet'].items)}
        save_sha = hashlib.sha256(RL5_SAVE.read_bytes()).hexdigest()
        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                data = {}

                def driver(ctx):
                    import tkinter
                    from unittest import mock
                    root = ctx['root']
                    buttons = [w for w in ctx['widgets'](root)
                               if isinstance(w, tkinter.Button)
                               and str(w.cget('text')).startswith(
                                   'Show saved owner-item records')]
                    self.assertEqual(len(buttons), 1)
                    button = buttons[0]
                    data['state'] = str(button.cget('state'))
                    created = []
                    real = tkinter.Toplevel

                    class HiddenToplevel(real):
                        def __init__(self, *a, **k):
                            super().__init__(*a, **k)
                            created.append(self)
                            self.withdraw()

                        def deiconify(self):
                            return None

                        def lift(self):
                            return None

                        def focus_force(self, *a, **k):
                            return None
                    with mock.patch.object(tkinter, 'Toplevel',
                                           HiddenToplevel):
                        button.invoke()
                        root.update()
                        self.assertEqual(len(created), 1)
                        win = created[0]
                        self.assertFalse(win.winfo_ismapped())
                        text, summary, closers = [], [], []
                        stack = list(win.winfo_children())
                        while stack:
                            w = stack.pop()
                            stack.extend(w.winfo_children())
                            if isinstance(w, tkinter.Text):
                                text.append(w.get('1.0', 'end'))
                                data['text_widget'] = w
                            elif isinstance(w, tkinter.Label):
                                summary.append(str(w.cget('text')))
                            elif (isinstance(w, tkinter.Button)
                                  and str(w.cget('text')).startswith(
                                      'Close saved')):
                                closers.append(w)
                        data['title'] = win.title()
                        data['text'] = '\n'.join(text)
                        data['summary'] = ' '.join(summary)
                        # one record line selected through its own binding
                        data['text_widget'].see('2.0')
                        root.update_idletasks()
                        box = data['text_widget'].bbox('2.0')
                        self.assertIsNotNone(box)
                        ctx['send'](data['text_widget'], '<Button-1>',
                                    box[0] + 2, box[1] + box[3] // 2)
                        root.update()
                        found = []
                        stack2 = list(win.winfo_children())
                        while stack2:
                            w2 = stack2.pop()
                            stack2.extend(w2.winfo_children())
                            if (isinstance(w2, tkinter.Label)
                                    and str(w2.cget('text')).startswith(
                                        'worn:')):
                                found.append(str(w2.cget('text')))
                        self.assertTrue(found)
                        data['detail'] = found[0]
                        self.assertIn('reference=', data['detail'])
                        lines = [l for l in data['text'].splitlines()
                                 if 'kind=0x' in l]
                        data['item_lines'] = len(lines)
                        data['named_lines'] = sum(
                            1 for l in lines
                            if '[unnamed template]' not in l)
                        # a repeated invoke reuses the open window
                        button.invoke()
                        root.update()
                        self.assertEqual(len(created), 1)
                        # close, then invoke: a fresh window
                        closers[0].invoke()
                        root.update()
                        self.assertFalse(win.winfo_exists())
                        button.invoke()
                        root.update()
                        self.assertEqual(len(created), 2)
                        created[1].destroy()
                    data['skirmish'] = (ctx['captured'] or [None])[-1] \
                        if ctx['captured'] else None

                self._hidden_run(width, height, driver)
                self.assertEqual(data['state'], 'normal')
                self.assertIn('Saved BT_HERO owner records', data['title'])
                self.assertIn('READ_ONLY saved snapshot', data['summary'])
                self.assertIn('Worn equipment \u2014 %d saved records'
                              % expected['worn'], data['text'])
                self.assertIn('Backpack \u2014 %d saved records'
                              % expected['items'], data['text'])
                self.assertIn('%d worn; %d backpack records'
                              % (expected['worn'], expected['items']),
                              data['summary'])
                # every backpack record is listed and the packaged names
                # resolve for the saved references
                self.assertEqual(data['item_lines'], expected['items'])
                self.assertGreater(data['named_lines'], 0)
                self.assertEqual(hashlib.sha256(
                    RL5_SAVE.read_bytes()).hexdigest(), save_sha)

    def test_saved_owner_item_transfer_persists(self):
        """One measured worn->backpack transfer is written to a working copy.

        The loaded file is a working copy under runs/: selecting a worn
        record the measured transfer accepts enables the action, invoking
        it writes only that copy, and an independent reread shows the
        moved record in the backpack with both counts changed by one. With
        a save outside runs/ the action stays disabled and the bytes are
        unchanged.
        """
        import hashlib
        import json
        import tempfile
        from pathlib import Path
        from replay.input_play import read_save_state
        from save_editor import NativeSave
        parsed = read_save_state(RL5_SAVE)
        before = {'worn': len(parsed['saved_worn']),
                  'items': len(parsed['saved_wallet'].items)}
        original = RL5_SAVE.read_bytes()
        source_sha = hashlib.sha256(original).hexdigest()
        accepted_index = None
        for index, item in enumerate(parsed['saved_worn']):
            try:
                NativeSave(original).move_item(
                    2, index, item.item_reference)
            except Exception:
                continue
            accepted_index = index
            break
        self.assertIsNotNone(accepted_index)
        moved_reference = parsed['saved_worn'][accepted_index].item_reference

        def drive(ctx, working_copy, data):
            import tkinter
            from unittest import mock
            root = ctx['root']
            button = next(w for w in ctx['widgets'](root)
                          if isinstance(w, tkinter.Button)
                          and str(w.cget('text')).startswith(
                              'Show saved owner-item records'))
            created = []
            real = tkinter.Toplevel

            class HiddenToplevel(real):
                def __init__(self, *a, **k):
                    super().__init__(*a, **k)
                    created.append(self)
                    self.withdraw()

                def deiconify(self):
                    return None

                def lift(self):
                    return None

                def focus_force(self, *a, **k):
                    return None
            with mock.patch.object(tkinter, 'Toplevel', HiddenToplevel):
                def parts(window):
                    found_text = found_transfer = None
                    stack = list(window.winfo_children())
                    while stack:
                        w = stack.pop()
                        stack.extend(w.winfo_children())
                        if isinstance(w, tkinter.Text):
                            found_text = w
                        elif (isinstance(w, tkinter.Button)
                              and (str(w.cget('text')).startswith(
                                      'Move this record')
                                   or str(w.cget('text')).startswith(
                                      'Select a record line'))):
                            found_transfer = w
                    return found_text, found_transfer

                def click_line(line_text, row):
                    line_text.see('%d.0' % row)
                    root.update()
                    tags = [tag for tag in line_text.tag_names('%d.0' % row)
                            if tag.startswith(('worn', 'bag'))]
                    if not tags:
                        # an embedded icon occupies the first index unit
                        tags = [tag for tag in line_text.tag_names(
                            '%d.0 + 1 chars' % row)
                            if tag.startswith(('worn', 'bag'))]
                    self.assertTrue(tags)
                    box = line_text.bbox(line_text.tag_ranges(tags[0])[0])
                    if box is None:
                        # the tagged text may start off the laid-out area:
                        # aim right of the icon's own box instead
                        box = line_text.bbox('%d.0' % row)
                        x = box[0] + box[2] + 2
                    else:
                        x = box[0] + 2
                    self.assertIsNotNone(box)
                    y = box[1] + box[3] // 2
                    ctx['send'](line_text, '<Button-1>', x, y)
                    root.update()
                    return {'row': row, 'x': x, 'y': y,
                            'tags': list(line_text.tag_names(
                                '@%d,%d' % (x, y))),
                            'text_size': [line_text.winfo_width(),
                                          line_text.winfo_height()],
                            'yview': list(line_text.yview()),
                            'bbox0': list(line_text.bbox('%d.0' % row))}

                def settle(window):
                    # a withdrawn Toplevel receives no Configure: force its
                    # requested geometry and re-apply the pack options
                    window.geometry('900x700')
                    window.update_idletasks()

                    def arrange(master):
                        for slave in list(master.pack_slaves()):
                            slave.pack_configure(**slave.pack_info())
                        for slave in list(master.pack_slaves()):
                            arrange(slave)
                    arrange(window)
                    window.update_idletasks()

                button.invoke()
                root.update()
                settle(created[0])
                text, transfer = parts(created[0])
                click_line(text, accepted_index + 2)
                data['action_state'] = str(transfer.cget('state'))
                data['action_text'] = str(transfer.cget('text'))
                transfer.invoke()
                root.update()
                data['windows'] = len(created)

                def window_text(window):
                    lines = []
                    stack = list(window.winfo_children())
                    while stack:
                        w = stack.pop()
                        stack.extend(w.winfo_children())
                        if isinstance(w, tkinter.Text):
                            lines.append(w.get('1.0', 'end'))
                        elif isinstance(w, tkinter.Label):
                            lines.append(str(w.cget('text')))
                    return '\n'.join(lines)

                one_way = read_save_state(working_copy)
                data['one_way'] = {
                    'text': window_text(created[-1]),
                    'worn': len(one_way['saved_worn']),
                    'items': len(one_way['saved_wallet'].items),
                    'refs': [row.item_reference
                             for row in one_way['saved_wallet'].items]}
                # a fresh process decodes the one-way split before the
                # round trip replaces the file again
                import subprocess
                import sys as _sys
                script = (
                    "import sys, json\n"
                    "sys.path[:0] = [%r, %r]\n"
                    "from pathlib import Path\n"
                    "from save_reader import load_world, load_hero_inventory\n"
                    "world = load_world(Path(%r).read_bytes())[1]\n"
                    "wallet, worn = load_hero_inventory(world)\n"
                    "print(json.dumps({'worn': len(worn),\n"
                    "                  'items': len(wallet.items),\n"
                    "                  'refs': [i.item_reference\n"
                    "                           for i in wallet.items]}))\n"
                    % (str(ROOT), str(ROOT / 'replay'), str(working_copy)))
                done = subprocess.run(
                    [_sys.executable, '-c', script],
                    capture_output=True, text=True, check=True)
                data['fresh'] = json.loads(done.stdout)
                # the round trip: the moved record goes back to the worn
                # group through the rebuilt view
                settle(created[-1])
                text, transfer = parts(created[-1])
                lines_now = text.get('1.0', 'end').splitlines()
                back_row = next(
                    number + 1 for number, line in enumerate(lines_now)
                    if 'reference=%d' % moved_reference in line)
                data['back_probe'] = click_line(text, back_row)
                data['back_line'] = text.get(
                    '%d.0' % back_row, '%d.end' % back_row)
                data['back_state'] = str(transfer.cget('state'))
                data['back_text'] = str(transfer.cget('text'))
                transfer.invoke()
                root.update()
                data['windows_after_back'] = len(created)
                # a record the measured transfer rejects: the view reports
                # the named refusal and writes nothing
                settle(created[-1])
                text, transfer = parts(created[-1])
                lines_now = text.get('1.0', 'end').splitlines()
                refuse_row = next(
                    number + 1 for number, line in enumerate(lines_now)
                    if 'reference=46' in line)
                pre_text = text.get('1.0', 'end')
                pre_sha = hashlib.sha256(
                    Path(working_copy).read_bytes()).hexdigest()
                windows_before_refusal = len(created)
                click_line(text, refuse_row)
                data['refuse_action'] = str(transfer.cget('text'))
                transfer.invoke()
                root.update()
                labels_refusal = []
                stack = list(created[-1].winfo_children())
                while stack:
                    w = stack.pop()
                    stack.extend(w.winfo_children())
                    if isinstance(w, tkinter.Label):
                        labels_refusal.append(str(w.cget('text'))[:160])
                data['refusal'] = {
                    'sha_before': pre_sha,
                    'sha_after': hashlib.sha256(
                        Path(working_copy).read_bytes()).hexdigest(),
                    'windows_before': windows_before_refusal,
                    'windows_after': len(created),
                    'text_equal': pre_text == text.get('1.0', 'end'),
                    'labels': labels_refusal}
                labels_after_back = []
                stack = list(created[-1].winfo_children())
                while stack:
                    w = stack.pop()
                    stack.extend(w.winfo_children())
                    if isinstance(w, tkinter.Label):
                        labels_after_back.append(str(w.cget('text'))[:160])
                data['labels_after_back'] = labels_after_back
                lines = []
                stack = list(created[-1].winfo_children())
                while stack:
                    w = stack.pop()
                    stack.extend(w.winfo_children())
                    if isinstance(w, tkinter.Text):
                        lines.append(w.get('1.0', 'end'))
                    elif isinstance(w, tkinter.Label):
                        lines.append(str(w.cget('text')))
                data['reopened'] = '\n'.join(lines)
                for window in created:
                    if window.winfo_exists():
                        window.destroy()

        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                with tempfile.TemporaryDirectory(
                        dir=str(ROOT / 'runs')) as tmp:
                    working = Path(tmp) / 'working-slot1.sav'
                    working.write_bytes(original)
                    data = {}
                    self._hidden_run(
                        width, height,
                        lambda ctx: drive(ctx, working, data),
                        save=working)
                    self.assertEqual(data['action_state'], 'normal')
                    self.assertIn('Move this record to the backpack',
                                  data['action_text'])
                    self.assertGreaterEqual(data['windows'], 2)
                    self.assertNotEqual(
                        hashlib.sha256(working.read_bytes()).hexdigest(),
                        source_sha)
                    self.assertEqual(data['one_way']['worn'],
                                     before['worn'] - 1)
                    self.assertEqual(data['one_way']['items'],
                                     before['items'] + 1)
                    self.assertIn(moved_reference, data['one_way']['refs'])
                    self.assertIn('Backpack \u2014 %d saved records'
                                  % (before['items'] + 1),
                                  data['one_way']['text'])
                    # the fresh process decoded the one-way split
                    self.assertEqual(data['fresh']['worn'],
                                     before['worn'] - 1)
                    self.assertEqual(data['fresh']['items'],
                                     before['items'] + 1)
                    self.assertIn(moved_reference, data['fresh']['refs'])
                    # the round trip restores the original record multiset
                    final = read_save_state(working)
                    self.assertEqual(len(final['saved_worn']),
                                     before['worn'])
                    self.assertEqual(len(final['saved_wallet'].items),
                                     before['items'])

                    def multiset(state):
                        return sorted(
                            [(2, row.item_reference, row.amount)
                             for row in state['saved_worn']]
                            + [(1, row.item_reference, row.amount)
                               for row in state['saved_wallet'].items])
                    self.assertEqual(multiset(final), multiset(parsed))
                    self.assertEqual(data['back_state'], 'normal')
                    self.assertIn('Move this record to the worn group',
                                  data['back_text'])
                    self.assertGreaterEqual(data['windows_after_back'], 3)
                    # the refused record changed nothing and no view rebuilt
                    refusal = data['refusal']
                    self.assertEqual(refusal['sha_after'],
                                     refusal['sha_before'])
                    self.assertEqual(refusal['windows_after'],
                                     refusal['windows_before'])
                    self.assertTrue(refusal['text_equal'])
                    self.assertTrue(any(
                        label.startswith('Transfer refused:')
                        for label in refusal['labels']), refusal['labels'])
                    # the round trip's per-group order is exact: the worn
                    # sequence loses the record and gets it back at the end,
                    # the backpack sequence is unchanged
                    original_worn = [(row.item_reference, row.amount)
                                     for row in parsed['saved_worn']]
                    original_bag = [(row.item_reference, row.amount)
                                    for row in parsed['saved_wallet'].items]
                    final_worn = [(row.item_reference, row.amount)
                                  for row in final['saved_worn']]
                    final_bag = [(row.item_reference, row.amount)
                                 for row in final['saved_wallet'].items]
                    moved = original_worn[accepted_index]
                    self.assertEqual(
                        final_worn,
                        original_worn[:accepted_index]
                        + original_worn[accepted_index + 1:] + [moved])
                    self.assertEqual(final_bag, original_bag)
                data = {}
                self._hidden_run(width, height,
                                 lambda ctx: drive(ctx, RL5_SAVE, data))
                # the fixture is not a working copy: the action is refused
                self.assertEqual(data['action_state'], 'disabled')
                self.assertEqual(hashlib.sha256(
                    RL5_SAVE.read_bytes()).hexdigest(), source_sha)

    def test_saved_owner_item_pair_swap(self):
        """A worn accessory's paired side is shown and swapped on a copy.

        The detail line names the occupied paired cell; invoking the swap
        exchanges the two rings' side flags without reordering records, the
        working copy is rewritten, the view rebuilt from the reread names
        the exchanged side, and a fresh process decodes the same flags.
        With a save outside runs/ the action is disabled and bytes stay.
        """
        import hashlib
        import json
        import tempfile
        from pathlib import Path
        from replay.input_play import read_save_state
        parsed = read_save_state(RL5_SAVE)
        original = RL5_SAVE.read_bytes()
        source_sha = hashlib.sha256(original).hexdigest()
        rings = [item for item in parsed['saved_worn'] if item.kind == 17]
        self.assertEqual(len(rings), 2)

        def drive(ctx, working, data):
            import tkinter
            from unittest import mock
            root = ctx['root']
            button = next(w for w in ctx['widgets'](root)
                          if isinstance(w, tkinter.Button)
                          and str(w.cget('text')).startswith(
                              'Show saved owner-item records'))
            created = []
            real = tkinter.Toplevel

            class HiddenToplevel(real):
                def __init__(self, *a, **k):
                    super().__init__(*a, **k)
                    created.append(self)
                    self.withdraw()

                def deiconify(self):
                    return None

                def lift(self):
                    return None

                def focus_force(self, *a, **k):
                    return None

            def settle(window):
                window.geometry('900x700')
                window.update_idletasks()

                def arrange(master):
                    for slave in list(master.pack_slaves()):
                        slave.pack_configure(**slave.pack_info())
                    for slave in list(master.pack_slaves()):
                        arrange(slave)
                arrange(window)
                window.update_idletasks()

            def parts(window):
                found_text = found_swap = None
                stack = list(window.winfo_children())
                while stack:
                    w = stack.pop()
                    stack.extend(w.winfo_children())
                    if isinstance(w, tkinter.Text):
                        found_text = w
                    elif (isinstance(w, tkinter.Button)
                          and (str(w.cget('text')).startswith('Swap ')
                               or str(w.cget('text')).startswith(
                                   'Select a worn accessory'))):
                        found_swap = w
                return found_text, found_swap

            def labels(window):
                out = []
                stack = list(window.winfo_children())
                while stack:
                    w = stack.pop()
                    stack.extend(w.winfo_children())
                    if isinstance(w, tkinter.Label):
                        out.append(str(w.cget('text')))
                return out

            def click_line(line_text, row):
                line_text.see('%d.0' % row)
                root.update()
                box = line_text.bbox('%d.0' % row)
                self.assertIsNotNone(box)
                ctx['send'](line_text, '<Button-1>',
                            box[0] + 2, box[1] + box[3] // 2)
                root.update()

            with mock.patch.object(tkinter, 'Toplevel', HiddenToplevel):
                button.invoke()
                root.update()
                settle(created[0])
                text, swap = parts(created[0])
                lines_now = text.get('1.0', 'end').splitlines()
                row = next(number + 1 for number, line in
                           enumerate(lines_now)
                           if 'reference=%d' % rings[0].item_reference
                           in line)
                click_line(text, row)
                data['detail_before'] = next(
                    label for label in labels(created[0])
                    if label.startswith('worn:'))
                data['swap_state'] = str(swap.cget('state'))
                data['swap_text'] = str(swap.cget('text'))
                data['sha_before'] = hashlib.sha256(
                    Path(working).read_bytes()).hexdigest()
                swap.invoke()
                root.update()
                data['sha_after'] = hashlib.sha256(
                    Path(working).read_bytes()).hexdigest()
                data['windows'] = len(created)
                settle(created[-1])
                text, swap = parts(created[-1])
                lines_now = text.get('1.0', 'end').splitlines()
                row = next(number + 1 for number, line in
                           enumerate(lines_now)
                           if 'reference=%d' % rings[0].item_reference
                           in line)
                click_line(text, row)
                data['detail_after'] = next(
                    label for label in labels(created[-1])
                    if label.startswith('worn:'))
                for window in created:
                    if window.winfo_exists():
                        window.destroy()

        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                with tempfile.TemporaryDirectory(
                        dir=str(ROOT / 'runs')) as tmp:
                    working = Path(tmp) / 'working-slot1.sav'
                    working.write_bytes(original)
                    data = {}
                    self._hidden_run(
                        width, height,
                        lambda ctx, working=working: drive(
                            ctx, working, data),
                        save=working)
                    self.assertEqual(data['swap_state'], 'normal')
                    self.assertEqual(data['swap_text'], 'Swap rings sides')
                    self.assertIn('paired cell: rings right',
                                  data['detail_before'])
                    self.assertIn('paired cell: rings left',
                                  data['detail_after'])
                    self.assertNotEqual(data['sha_after'],
                                        data['sha_before'])
                    self.assertGreaterEqual(data['windows'], 2)
                    reread = read_save_state(working)
                    after_rings = [item for item in reread['saved_worn']
                                   if item.kind == 17]
                    self.assertEqual(
                        [(item.item_reference) for item in after_rings],
                        [item.item_reference for item in rings])
                    self.assertEqual(
                        [(item.flags >> 16) & 3 for item in rings],
                        [2, 1])
                    self.assertEqual(
                        [(item.flags >> 16) & 3 for item in after_rings],
                        [1, 2])
                    self.assertEqual(len(reread['saved_worn']),
                                     len(parsed['saved_worn']))
                data = {}
                self._hidden_run(width, height,
                                 lambda ctx: drive(ctx, RL5_SAVE, data))
                self.assertEqual(data['swap_state'], 'disabled')
                self.assertEqual(hashlib.sha256(
                    RL5_SAVE.read_bytes()).hexdigest(), source_sha)

    def test_worn_effect_detail_in_the_saved_view(self):
        """The saved view names a worn record's modifiers and worn totals.

        At 1280x720 and 1440x1040 on a working copy under runs/: worn record
        0's detail carries exactly its effective rows, a record without rows
        says so, the summary carries the worn set's totals from one
        aggregation equal to an independent direct call (and to the ungated
        call - worn-only rows are not clock-gated), the container ordinal
        binding is asserted by an independent decode, and the working copy's
        sha256 is unchanged.
        """
        import hashlib
        import tempfile
        from pathlib import Path
        from replay.input_play import read_save_state
        from replay.save_reader import load_hero_worn_mods, load_world
        from hero_card import (_BONUS_FIELDS, _effective_rows,
                               _template_rows, effect_totals)
        parsed = read_save_state(RL5_SAVE)
        original = RL5_SAVE.read_bytes()
        worn_mods = load_hero_worn_mods(load_world(original)[1])
        self.assertEqual(len(worn_mods), len(parsed['saved_worn']))
        for index, (item, mods) in enumerate(zip(parsed['saved_worn'],
                                                worn_mods)):
            self.assertEqual((item.kind, item.item_reference),
                             (mods[0], mods[1]), index)
        clock = parsed['saved_effect_clock']
        level = int((parsed.get('saved_hero_sheet') or {}).get('level') or 0)
        expected_totals = effect_totals(
            worn_mods, phase=clock[0], level=level, sublevel=0)
        # worn-only rows are not level-gated on this fixture
        self.assertEqual(effect_totals(worn_mods), expected_totals)
        empty_index = next(
            index for index, mods in enumerate(worn_mods)
            if not list(_effective_rows([mods], _template_rows)))
        expected_rows = list(_effective_rows([worn_mods[0]],
                                             _template_rows))
        self.assertTrue(expected_rows)

        def label(effect):
            return _BONUS_FIELDS.get(effect) or ('effect 0x%02x' % effect)

        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                with tempfile.TemporaryDirectory(
                        dir=str(ROOT / 'runs')) as tmp:
                    working = Path(tmp) / 'working-slot1.sav'
                    working.write_bytes(original)
                    data = {}

                    def driver(ctx, data=data):
                        import tkinter
                        from unittest import mock
                        root = ctx['root']
                        button = next(
                            w for w in ctx['widgets'](root)
                            if isinstance(w, tkinter.Button)
                            and str(w.cget('text')).startswith(
                                'Show saved owner-item records'))
                        created = []
                        real = tkinter.Toplevel

                        class HiddenToplevel(real):
                            def __init__(self, *a, **k):
                                super().__init__(*a, **k)
                                created.append(self)
                                self.withdraw()

                            def deiconify(self):
                                return None

                            def lift(self):
                                return None

                            def focus_force(self, *a, **k):
                                return None
                        with mock.patch.object(tkinter, 'Toplevel',
                                               HiddenToplevel):
                            button.invoke()
                            root.update()
                            win = created[0]
                            win.geometry('900x700')
                            win.update_idletasks()

                            def arrange(master):
                                for slave in list(master.pack_slaves()):
                                    slave.pack_configure(
                                        **slave.pack_info())
                                for slave in list(master.pack_slaves()):
                                    arrange(slave)
                            arrange(win)
                            win.update_idletasks()
                            text = detail = None
                            summary = ''
                            stack = list(win.winfo_children())
                            while stack:
                                w = stack.pop()
                                stack.extend(w.winfo_children())
                                if isinstance(w, tkinter.Text):
                                    text = w
                                elif isinstance(w, tkinter.Label):
                                    text_now = str(w.cget('text'))
                                    if text_now.startswith(
                                            'worn effect totals'):
                                        summary = text_now
                                    elif text_now.startswith(
                                            'Select a record line'):
                                        detail = w
                            data['summary'] = summary

                            def click(row):
                                text.see('%d.0' % row)
                                root.update()
                                box = text.bbox('%d.0' % row)
                                self.assertIsNotNone(box)
                                ctx['send'](text, '<Button-1>', box[0] + 2,
                                            box[1] + box[3] // 2)
                                root.update()
                                return str(detail.cget('text'))
                            data['detail_first'] = click(2)
                            data['detail_empty'] = click(empty_index + 2)
                            if win.winfo_exists():
                                win.destroy()

                    self._hidden_run(width, height, driver,
                                     save=working)
                    self.assertEqual(
                        hashlib.sha256(working.read_bytes()).hexdigest(),
                        hashlib.sha256(original).hexdigest())
                    for effect, amount in expected_totals.items():
                        self.assertIn(
                            '%d %s %d' % (effect, label(effect), amount),
                            data['summary'])
                    for effect, amount in expected_rows:
                        self.assertIn(
                            '%d %s %+d' % (effect, label(effect), amount),
                            data['detail_first'])
                    self.assertIn('mods: none', data['detail_empty'])

    def test_saved_sheet_summary_in_the_owner_view(self):
        """The view reports the sheet the save would load from one card read.

        At 1280x720 and 1440x1040 on a working copy under runs/: the sheet
        summary equals an independent hero_card call field by field, the
        worn totals equal the gated aggregation, the admitted save drops no
        record (recorded), and the working copy's sha256 is unchanged.
        """
        import hashlib
        import tempfile
        from pathlib import Path
        from replay.input_play import read_save_state
        from replay.save_reader import load_world
        from hero_card import _BONUS_FIELDS, effect_totals, hero_card
        parsed = read_save_state(RL5_SAVE)
        original = RL5_SAVE.read_bytes()
        card = hero_card(load_world(original)[1])
        sheet = parsed['saved_hero_sheet']
        # the fixture's worn set passes the load-time gate: nothing dropped
        self.assertEqual(sheet['dropped'], [])
        self.assertEqual(sheet['life_max'],
                         card['derived_stats']['life_max'])
        self.assertEqual(sheet['armor_class'],
                         card['derived_stats']['armor_class'])
        self.assertEqual(sheet['totals'], card['effect_totals'])
        self.assertEqual(sheet['bonuses'], card['worn_bonuses'])
        clock = parsed['saved_effect_clock']
        level = int((parsed.get('saved_hero_sheet') or {}).get('level') or 0)
        expected_totals = effect_totals(
            parsed['saved_worn_mods'], phase=clock[0], level=level,
            sublevel=0)
        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                with tempfile.TemporaryDirectory(
                        dir=str(ROOT / 'runs')) as tmp:
                    working = Path(tmp) / 'working-slot1.sav'
                    working.write_bytes(original)
                    data = {}

                    def driver(ctx, data=data):
                        import tkinter
                        from unittest import mock
                        root = ctx['root']
                        button = next(
                            w for w in ctx['widgets'](root)
                            if isinstance(w, tkinter.Button)
                            and str(w.cget('text')).startswith(
                                'Show saved owner-item records'))
                        created = []
                        real = tkinter.Toplevel

                        class HiddenToplevel(real):
                            def __init__(self, *a, **k):
                                super().__init__(*a, **k)
                                created.append(self)
                                self.withdraw()

                            def deiconify(self):
                                return None

                            def lift(self):
                                return None

                            def focus_force(self, *a, **k):
                                return None
                        with mock.patch.object(tkinter, 'Toplevel',
                                               HiddenToplevel):
                            button.invoke()
                            root.update()
                            labels = []
                            stack = list(created[0].winfo_children())
                            while stack:
                                w = stack.pop()
                                stack.extend(w.winfo_children())
                                if isinstance(w, tkinter.Label):
                                    labels.append(str(w.cget('text')))
                            data['labels'] = labels
                            if created[0].winfo_exists():
                                created[0].destroy()

                    self._hidden_run(width, height, driver, save=working)
                    self.assertEqual(
                        hashlib.sha256(working.read_bytes()).hexdigest(),
                        hashlib.sha256(original).hexdigest())
                    summary = next(label for label in data['labels']
                                   if label.startswith('loaded hero sheet'))
                    totals = next(label for label in data['labels']
                                  if label.startswith('worn effect totals'))
                    derived = card['derived_stats']
                    for needle in ('LIFE %s' % derived['life_max'],
                                   'ENERGY %s' % derived['energy_max'],
                                   'AP %s' % derived['action_points_max'],
                                   'cur %s' % derived['action_points'],
                                   'AC %s' % derived['armor_class'],
                                   'capacity %s' % derived['capacity_max']):
                        self.assertIn(needle, summary)
                    for key, value in derived['immunities'].items():
                        self.assertIn('%s %s' % (key, value), summary)
                    for key, value in card['worn_bonuses'].items():
                        self.assertIn('%s %s' % (key, value), summary)
                    for effect, amount in expected_totals.items():
                        name = (_BONUS_FIELDS.get(effect)
                                or ('effect 0x%02x' % effect))
                        self.assertIn('%d %s %d' % (effect, name, amount),
                                      totals)
                    self.assertNotIn('gated records excluded', totals)

    def test_saved_gate_exclusion_in_the_owner_view(self):
        """A crafted low-constitution copy is excluded end to end.

        One sheet dword is lowered on a working copy under runs/: the view
        marks the gated record, counts the exclusion, aggregates the gated
        set (differing from the raw one), the sheet summary still equals an
        independent hero_card call on the modified world, the priority
        input uses the same gated set, and the copy's sha256 is unchanged.
        """
        import hashlib
        import tempfile
        from pathlib import Path
        from replay.input_play import read_save_state
        from replay.save_reader import load_hero_worn_mods, load_world
        from replay.hero_core import parse_hero_core
        from hero_card import (_BONUS_FIELDS, _gated_worn_mods,
                               effect_totals, hero_card)
        from save_editor import NativeSave
        original = RL5_SAVE.read_bytes()
        stats = parse_hero_core(load_world(original)[1])['stats']
        chosen = None
        for value in range(stats[1], -21, -1):
            editor = NativeSave(original)
            editor.set_sheet_dword(1, value)
            rebuilt = editor.rebuild()
            self.assertEqual(editor.rebuild(), rebuilt)
            world2 = load_world(rebuilt)[1]
            kept, dropped = _gated_worn_mods(
                load_hero_worn_mods(world2),
                parse_hero_core(world2)['stats'],
                hero_card(world2)['level'])
            if dropped:
                chosen = (value, rebuilt, kept, sorted(dropped), world2)
                break
        self.assertIsNotNone(chosen)
        value, crafted, gated_mods, dropped_refs, world2 = chosen
        card2 = hero_card(world2)
        admitted = read_save_state(RL5_SAVE)
        clock = admitted['saved_effect_clock']
        level = int((admitted.get('saved_hero_sheet') or {}).get('level') or 0)
        gated_totals = effect_totals(
            gated_mods, phase=clock[0], level=level, sublevel=0)
        raw_totals = effect_totals(
            load_hero_worn_mods(world2), phase=clock[0], level=level,
            sublevel=0)
        self.assertNotEqual(gated_totals, raw_totals)
        for width, height in ((1280, 720), (1440, 1040)):
            with self.subTest(size=(width, height)):
                with tempfile.TemporaryDirectory(
                        dir=str(ROOT / 'runs')) as tmp:
                    working = Path(tmp) / 'crafted-slot1.sav'
                    working.write_bytes(crafted)
                    crafted_sha = hashlib.sha256(crafted).hexdigest()
                    data = {}

                    def driver(ctx, data=data):
                        import tkinter
                        from unittest import mock
                        root = ctx['root']
                        button = next(
                            w for w in ctx['widgets'](root)
                            if isinstance(w, tkinter.Button)
                            and str(w.cget('text')).startswith(
                                'Show saved owner-item records'))
                        created = []
                        real = tkinter.Toplevel

                        class HiddenToplevel(real):
                            def __init__(self, *a, **k):
                                super().__init__(*a, **k)
                                created.append(self)
                                self.withdraw()

                            def deiconify(self):
                                return None

                            def lift(self):
                                return None

                            def focus_force(self, *a, **k):
                                return None
                        with mock.patch.object(tkinter, 'Toplevel',
                                               HiddenToplevel):
                            button.invoke()
                            root.update()
                            win = created[0]
                            win.geometry('900x700')
                            win.update_idletasks()

                            def arrange(master):
                                for slave in list(master.pack_slaves()):
                                    slave.pack_configure(
                                        **slave.pack_info())
                                for slave in list(master.pack_slaves()):
                                    arrange(slave)
                            arrange(win)
                            win.update_idletasks()
                            text = detail = None
                            labels = []
                            stack = list(win.winfo_children())
                            while stack:
                                w = stack.pop()
                                stack.extend(w.winfo_children())
                                if isinstance(w, tkinter.Text):
                                    text = w
                                elif isinstance(w, tkinter.Label):
                                    now = str(w.cget('text'))
                                    labels.append(now)
                                    if now.startswith(
                                            'Select a record line'):
                                        detail = w
                            data['labels'] = labels
                            lines_now = text.get('1.0', 'end').splitlines()
                            row = next(
                                number + 1 for number, line
                                in enumerate(lines_now)
                                if 'reference=%d' % dropped_refs[0] in line)
                            text.see('%d.0' % row)
                            root.update()
                            tags = [tag for tag
                                    in text.tag_names('%d.0' % row)
                                    if tag.startswith(('worn', 'bag'))]
                            if not tags:
                                # a backpack line starts with its icon
                                tags = [tag for tag in text.tag_names(
                                    '%d.0 + 1 chars' % row)
                                    if tag.startswith(('worn', 'bag'))]
                            self.assertTrue(tags)
                            box = text.bbox(text.tag_ranges(tags[0])[0])
                            if box is None:
                                box = text.bbox('%d.0' % row)
                            self.assertIsNotNone(box)
                            ctx['send'](text, '<Button-1>', box[0] + 2,
                                        box[1] + box[3] // 2)
                            root.update()
                            data['detail'] = str(detail.cget('text'))
                            if win.winfo_exists():
                                win.destroy()

                    self._hidden_run(width, height, driver, save=working)
                    self.assertEqual(
                        hashlib.sha256(working.read_bytes()).hexdigest(),
                        crafted_sha)
                    # two native checks: the group gate relocates by the
                    # explicit constitution requirement (297), while this
                    # record stays in the worn group with its effect rows
                    # excluded by the sheet gate
                    self.assertIn('worn:', data['detail'])
                    self.assertIn('reference=%d' % dropped_refs[0],
                                  data['detail'])
                    self.assertIn('effect rows excluded at load',
                                  data['detail'])
                    totals = next(
                        label for label in data['labels']
                        if label.startswith('worn effect totals'))
                    self.assertIn('gated records excluded: %d'
                                  % len(dropped_refs), totals)
                    for effect, amount in gated_totals.items():
                        name = (_BONUS_FIELDS.get(effect)
                                or ('effect 0x%02x' % effect))
                        self.assertIn('%d %s %d' % (effect, name, amount),
                                      totals)
                    summary = next(
                        label for label in data['labels']
                        if label.startswith('loaded hero sheet'))
                    derived = card2['derived_stats']
                    for needle in ('LIFE %s' % derived['life_max'],
                                   'AC %s' % derived['armor_class']):
                        self.assertIn(needle, summary)
                    for key, amount in card2['worn_bonuses'].items():
                        self.assertIn('%s %s' % (key, amount), summary)
                    # the priority input aggregates the same gated set
                    parsed2 = read_save_state(working)
                    self.assertEqual(parsed2['saved_effect_totals'],
                                     gated_totals)
                    self.assertEqual(parsed2['saved_hero_sheet']['dropped'],
                                     dropped_refs)
                    # the modified-world summary is exact both ways: every
                    # card value present, no stale raw value left
                    raw_card = hero_card(load_world(original)[1])
                    raw_derived = raw_card['derived_stats']
                    for field, text_label in (
                            ('life_max', 'LIFE'),
                            ('energy_max', 'ENERGY'),
                            ('action_points_max', 'AP'),
                            ('armor_class', 'AC'),
                            ('capacity_max', 'capacity')):
                        self.assertIn('%s %s'
                                      % (text_label, derived[field]), summary)
                        if raw_derived[field] != derived[field]:
                            self.assertNotIn(
                                '%s %s' % (text_label, raw_derived[field]),
                                summary)
                    for key, amount in derived['immunities'].items():
                        self.assertIn('%s %s' % (key, amount), summary)
                    for key, amount in card2['worn_bonuses'].items():
                        self.assertIn('%s %s' % (key, amount), summary)
                    # the worn totals line is the card's aggregation
                    for effect, amount in card2['effect_totals'].items():
                        name = (_BONUS_FIELDS.get(effect)
                                or ('effect 0x%02x' % effect))
                        self.assertIn('%d %s %d' % (effect, name, amount),
                                      totals)
                    # the turn-order consumer agrees with an independent
                    # native_priority over the root block + card totals
                    from replay.combat_sim import (block_attributes,
                                                   native_priority)
                    from replay.input_play import skirmish_priorities
                    block = parsed2['saved_hero_attrs']
                    attributes = {
                        stat: value + card2['effect_totals'].get(stat, 0)
                        for stat, value in block_attributes(block).items()}
                    expected_priority = native_priority(
                        attributes,
                        modifiers=(card2['effect_totals'].get(24, 0),),
                        double=block[35] >= 10)
                    self.assertEqual(
                        skirmish_priorities(parsed2).get('hero'),
                        expected_priority)
                    self.assertEqual(expected_priority, 62)
                    # the admitted control in the same pass
                    control = read_save_state(RL5_SAVE)
                    self.assertEqual(
                        control['saved_hero_sheet']['dropped'], [])
                    self.assertEqual(
                        control['saved_effect_totals'],
                        effect_totals(admitted['saved_worn_mods'],
                                      phase=clock[0], level=level,
                                      sublevel=0))
                    self.assertEqual(
                        skirmish_priorities(control).get('hero'), 63)

    def test_last_ap_shot_through_the_hidden_viewer(self):
        """The last-AP shot hands over to the drawn NPC turn.

        Full training flags at 1280x720 and 1440x1040: three real world
        clicks leave exactly the shot cost (12 AP); the shot is fired by
        the Attack button (route preview on) and by LMB on the visible
        Ilon body (route preview off). The zero-AP state, the shot and the
        target reaction are published first, the turn is occupied, and the
        End turn run then draws Ilon's approach step by step - sampled by
        the INSTALLED PhotoImage and its bound compose snapshot - before
        the hero turn returns and a next order is accepted. One shot, one
        ammo spend, no walk fallback, no callback error.
        """
        import json
        from automation.host_paths import assert_writable_target
        out = assert_writable_target('runs/night-autonomy-20261220/shot-tk')
        out.mkdir(parents=True, exist_ok=True)
        flags = ('--training-wear', '--training-walk', '--training-npc-walk',
                 '--training-npc-attacks', '--training-hero-reactions',
                 '--training-hero-attacks')
        for width, height in ((1280, 720), (1440, 1040)):
            for enabled in (False, True):
                key = '%dx%d-%s' % (width, height,
                                   'lmb' if enabled else 'button')
                run = {'size': (width, height), 'preview': not enabled,
                       'input': 'lmb' if enabled else 'button',
                       'frames': [], 'positions': []}
                self._hidden_run(
                    width, height,
                    lambda ctx, run=run: self._last_ap_shot_drive(ctx, run),
                    flags + (() if enabled else ('--training-route-preview',)))
                (out / (key + '.json')).write_text(
                    json.dumps(run, indent=1, default=str), encoding='utf-8')

    def test_training_mode_full_preset_through_the_hidden_viewer(self):
        """--training-mode full is the verified flag chain, nothing else.

        One hidden run at 1280x720 with only the shorthand: every staged
        training flag is on (the route preview stays off), one ground order
        walks, and the stepped End turn draws the NPC turn.
        """
        import json
        import time
        from automation.host_paths import assert_writable_target
        out = assert_writable_target('runs/night-autonomy-20261220/preset')
        out.mkdir(parents=True, exist_ok=True)
        run = {}

        def driver(ctx):
            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            mv = ui.movement
            ctx['movement'] = mv
            names = ('training_walk', 'training_npc_walk',
                     'training_npc_attacks', 'training_hero_reactions',
                     'training_hero_attacks', 'training_route_preview')
            run['flags'] = {n: bool(ui.state.get(n)) for n in names}
            # --training-wear has no state key of its own: its effect is the
            # wear presentation detail of the drawn hero.
            run['wear_detail'] = ui.state.get('training_wear_detail')
            self.assertTrue(ui.training())
            self.assertTrue(run['wear_detail'])
            view = widget_map_view(root, ui, ground)
            xy = tuple(round(v) for v in view.world_to_widget(
                (69 * 12 + 6, 86 * 9 + 4)))
            ctx['click'](ground, *xy)
            self.assertIsNotNone(ui.state.get('walk_command'))
            stop = time.monotonic() + 120
            while time.monotonic() < stop:
                root.update()
                if ui.state.get('walk_command') is None:
                    break
                time.sleep(0.002)
            self.assertIsNone(ui.state.get('walk_command'))
            end.invoke()
            root.update()
            self.assertIsNotNone(ui.state.get('npc_turn'))
            stop = time.monotonic() + 240
            while time.monotonic() < stop:
                root.update()
                if ui.state.get('npc_turn') is None:
                    break
                time.sleep(0.002)
            self.assertIsNone(ui.state.get('npc_turn'))
            run['after'] = {'round': ui.state['skirmish']['round'],
                            'ap': mv.combat.ap}

        self._hidden_run(1280, 720, driver, ('--training-mode', 'full'))
        self.assertEqual(run['flags'], {
            'training_walk': True, 'training_npc_walk': True,
            'training_npc_attacks': True, 'training_hero_reactions': True,
            'training_hero_attacks': True, 'training_route_preview': False})
        self.assertEqual(run['after']['round'], 2)
        (out / 'preset.json').write_text(
            json.dumps(run, indent=1, default=str), encoding='utf-8')

    def test_turn_feedback_keeps_the_shot_result(self):
        """Two full turns at both sizes and both input routes: a refused
        action keeps the result readable and the advertised next action
        really works."""
        import json
        out = os.path.join(ROOT, 'runs', 're-c600-2734')
        os.makedirs(out, exist_ok=True)
        flags = ('--training-wear', '--training-walk', '--training-npc-walk',
                 '--training-npc-attacks', '--training-hero-reactions',
                 '--training-hero-attacks')
        # The Attack-button/preview-on route at both sizes. The visible-body
        # left-click/preview-off shot is already the joined subject of
        # test_last_ap_shot_through_the_hidden_viewer at both sizes; in this
        # longer sequence its body point has no settled camera snapshot
        # (_lmb_available asserts camera None), so it is not duplicated.
        for width, height in ((1280, 720), (1440, 1040)):
            # Both routes at both sizes, busy and quiet: the Attack button
            # with --training-route-preview, the visible-body left click
            # without it (the dedicated last-AP test's flag mapping).
            cases = [('button', True), ('button', False),
                     ('lmb', True), ('lmb', False)]
            runs = {}
            for route, busy in cases:
                run = {'size': [width, height], 'busy': busy,
                       'route': route, 'labels': []}
                launch = flags + (('--training-route-preview',)
                                  if route == 'button' else ())
                self._hidden_run(
                    width, height,
                    lambda ctx, run=run, busy=busy, route=route:
                        self._feedback_drive(ctx, run, busy, route), launch)
                with open(os.path.join(
                        out, 'feedback-%dx%d-%s-%s.json'
                        % (width, height, route,
                           'busy' if busy else 'quiet')),
                        'w', encoding='utf-8') as stream:
                    json.dump(run, stream, indent=1, default=str)
                runs[(route, busy)] = run
            self._feedback_checks(runs[('button', True)])
            # the refusals changed only the feedback and the input route
            # changed nothing in the model: RNG state, NPC events and the
            # transition counts match the quiet button run
            reference = runs[('button', True)]
            for key in (('button', False), ('lmb', True), ('lmb', False)):
                other = runs.get(key)
                if other is None:
                    continue
                self.assertEqual(other['final_model'],
                                 reference['final_model'], key)
                self.assertEqual(other['npc_events'],
                                 reference['npc_events'], key)
                self.assertEqual(other['summary'],
                                 reference['summary'], key)

    @staticmethod
    def _one_run(sequence):
        """Exactly one contiguous True run, from the first sample."""
        if not sequence or not sequence[0] or sequence[-1]:
            return False
        runs = sum(1 for index, value in enumerate(sequence)
                   if value and (index == 0 or not sequence[index - 1]))
        return runs == 1

    @staticmethod
    def _is_monotone_once(sequence):
        """Every value sits in one contiguous run and nothing rewinds."""
        if not sequence:
            return False
        settled = set()
        for index, value in enumerate(sequence):
            if index and value < sequence[index - 1]:
                return False
            if index and value != sequence[index - 1]:
                settled.add(sequence[index - 1])
            if value in settled:
                return False
        return True

    def _feedback_checks(self, run):
        where = run['size']
        rows = {row['tag']: row for row in run['labels']}
        shot = rows['shot']
        self.assertIn('turn=hero', shot['label'], where)
        self.assertIn('AP 0', shot['label'], where)
        self.assertIn('Ilon LIFE', shot['label'], where)
        line = 'hero attack vs ilon:'
        self.assertIn(line, shot['report'], where)
        outcome = shot['report'].split(line)[1].split('(')[0].strip()
        shot_line = next(entry for entry in shot['report'].splitlines()
                         if entry.startswith('hero attack vs ilon:'))
        # the last shot text stays in the details through every NPC stage
        # and the finish; the compact line names the current stage
        self.assertTrue(run['npc_stages'], where)
        for stage_label, stage_report in run['npc_stages']:
            self.assertIn(shot_line, stage_report or '',
                          (where, stage_label))
            # the compact line stays the stage's own line, never the shot
            self.assertTrue(stage_label, where)
            self.assertNotIn('hero attack vs', stage_label,
                             (where, stage_label))
        # the last recorded stage is the finish status of the response
        self.assertIn('Skirmish r', run['npc_stages'][-1][0], where)
        # a refused attack, End turn or order explains the wait WITHOUT
        # erasing the shot result or the round/turn/LIFE/AP line
        for action in ('attack', 'end', 'move'):
            row = rows['shot-refused-' + action]
            for needle in ('turn=hero', 'Ilon LIFE', 'AP 0'):
                self.assertIn(needle, row['label'], (where, action))
            self.assertIn(outcome, row['report'], (where, action))
            self.assertIn('wait', row['label'].lower(), (where, action))
            self.assertEqual((row['round'], row['current']),
                             (1, 'hero'), (where, action))
        # during the NPC response the same refusals keep the result and
        # name the side that acts
        for action in ('attack', 'end'):
            row = rows['npc-refused-' + action]
            self.assertIn('wait', row['label'].lower(), where)
            self.assertIn('NPC', row['label'], where)
            self.assertTrue(row['npc_turn'], where)
            # the pending response may end the battle: no unconditional
            # promise of a return
            self.assertIn('may end the battle', row['label'],
                          (where, action))
        first = rows['returned']
        self.assertEqual((first['round'], first['current']),
                         (2, 'hero'), where)
        self.assertIn('control returned', first['report'], where)
        self.assertIn(shot_line, first['report'], where)
        # the advertised next action really works (a shot with AP left)
        self.assertTrue(run['preview']['allowed'], where)
        again = rows['next-shot']
        self.assertIn('hero attack vs ilon:', again['report'], where)
        self.assertLess(again['ap'], first['ap'], where)
        self.assertEqual(again['ammo'], first['ammo'] - 1, where)
        # an explicit End turn through the next response and return
        # the End turn was invoked with AP left and settled, and the new
        # response is attributable to it (a different turn object)
        before_end = rows['before-end']
        self.assertGreater(before_end['ap'], 0, where)
        self.assertFalse(before_end['npc_turn'], where)
        self.assertNotIn('handover pending', before_end['label'], where)
        # the response is attributable to that command: a new turn object
        self.assertNotEqual(rows['second-response']['turn_id'],
                            rows['npc-start']['turn_id'], where)
        self.assertIsNotNone(rows['second-response']['turn_id'], where)
        second = rows['second-returned']
        if second['current'] == 'hero':
            self.assertEqual((second['round'], second['current']),
                             (3, 'hero'), where)
            self.assertIn('control returned', second['report'], where)
            # the next named order there is accepted and executed
            order = rows['next-order']
            self.assertTrue(order['accepted'], where)
            # the cell is read after the walk completed, not at the click
            self.assertNotEqual(run['order_cell'], second['cell'], where)
        else:
            # the second response was lethal: the held result names the
            # down side, exactly one automatic restore follows and a fresh
            # Training accepts an order - never a stale turn
            self.assertIn('hero down', second['label'], where)
            self.assertIn('pre-training state restored', second['label'],
                          where)
            restored = rows['restored']
            self.assertFalse(restored['training'], where)
            order = rows['next-order']
            self.assertTrue(order['accepted'], where)
        # exactly once at the frame level: the shot's presented columns and
        # the NPC walker's steps only move forward, each value in one run
        self.assertTrue(self._is_monotone_once(run['shot_columns']), where)
        self.assertTrue(self._is_monotone_once(run['npc_steps']), where)
        if second['current'] == 'hero':
            # the single order after the return ran once
            self.assertTrue(self._one_run(run['order_starts']), where)
        # an AP-zero hero awaiting the handover is not a playable turn; the
        # returned round-2 turn and the shot with AP left are
        self.assertIn('handover pending', shot['label'], where)
        self.assertNotIn('handover pending', first['label'], where)
        self.assertNotIn('handover pending', again['label'], where)

    def test_saved_spell_selector(self):
        import tkinter
        from replay.spells import load_spells
        ids = [2, 5, 9, 10, 13, 14, 21, 24, 25, 37, 38, 39, 44, 46, 48,
               50, 52, 56, 58, 59, 63, 64, 65, 67, 73]
        spells = load_spells()
        expected = [spells[i]['tech'] for i in ids]

        def drive(ctx):
            root = ctx['root']
            ctx['find'](root)[0].invoke()
            root.update()
            ui = ctx['captured'][-1]
            self.assertEqual(ui.state['saved_cast'][4], expected)
            stack = [root]
            selectors = []
            while stack:
                widget = stack.pop()
                stack.extend(widget.winfo_children())
                if (isinstance(widget, tkinter.Listbox)
                        and list(widget.get(0, 'end')) == expected):
                    selectors.append(widget)
            selector, = selectors
            self.assertEqual(selector.curselection(), (0,))
            self.assertEqual(selector.get(0), 'dark_death_mirror')
            self.assertNotIn('dark_boiling_blood', expected)

        for size in ((1280, 720), (1440, 1040)):
            self._hidden_run(*size, drive, ('--training-mode', 'full'))

    def _cast_scenario(self, width, height, driver, launch):
        """Exercise the historical three-entry mechanics on an explicit
        synthetic book, never misrepresent these as the saved hero's spells."""
        import tempfile
        from replay.save_editor import NativeSave
        save = NativeSave(RL5_SAVE.read_bytes())
        save.set_sheet_dword(44, 0)
        save.set_sheet_dword(45, 1 << 16)  # ELEMENTALS: wall
        save.set_sheet_dword(46, (1 << 23) | (1 << 28))  # DARK: blood, control
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as tmp:
            path = Path(tmp) / 'cast.sav'
            path.write_bytes(save.rebuild())
            self._hidden_run(width, height, driver, launch, save=path)

    def test_training_self_cast_then_move(self):
        """One known self-spell in Training: cost and effect from the
        projection, exactly one debit, then a legal move with the AP left."""
        import json
        out = os.path.join(ROOT, 'runs', 're-c600-2734')
        os.makedirs(out, exist_ok=True)
        for width, height in ((1280, 720), (1440, 1040)):
            where = (width, height)
            run = {'size': [width, height]}
            self._cast_scenario(
                width, height, lambda ctx, run=run: self._cast_drive(ctx, run),
                ('--training-mode', 'full'))
            with open(os.path.join(out, 'cast-%dx%d.json' % (width, height)),
                      'w', encoding='utf-8') as stream:
                json.dump(run, stream, indent=1, default=str)
            expected = run['expected']
            before, after = run['before'], run['after']
            self.assertTrue(expected['cast'], (width, height, expected))
            # the preferred self-spell is the first known entry
            self.assertEqual(run['before']['techs'][0], 'dark_boiling_blood')
            self.assertEqual(before['tech'], 'dark_boiling_blood')
            # exactly one EP/AP debit and the LIFE effect of the entry
            self.assertEqual(before['ep'] - after['ep'],
                             expected['ep_cost'], (width, height))
            self.assertEqual(before['ap'] - after['ap'],
                             expected['ap_cost'], (width, height))
            self.assertEqual(after['ep'], expected['caster_ep'])
            self.assertEqual(after['ap'], expected['caster_ap'])
            self.assertEqual(after['life'], max(0, expected['target_life']))
            self.assertLess(after['life'], before['life'])
            self.assertEqual(after['alive'], after['life'] > 0)
            # display, battle, movement AP and the saved mirror agree
            self.assertEqual(tuple(after['mirror']),
                             (after['life'], after['ep'], after['ap']))
            # the movement combat object is not bound before the first
            # order (recorded as None); during the walk both AP sources agree
            self.assertIsNone(after['move_ap'])
            self.assertIn('dark_boiling_blood', after['label'])
            self.assertIn('LIFE->%d' % after['life'], after['label'])
            # a ground order with the AP actually left: accepted, settled,
            # never credited more than the reduced pool
            move = run['move']
            self.assertTrue(move['accepted'], (width, height, move))
            self.assertNotEqual(tuple(move['settled']),
                                tuple(move['start']), (width, height))
            self.assertTrue(move['ap_samples'])
            self.assertTrue(all(left == pool for left, pool
                                in move['ap_samples']))
            self.assertLessEqual(max(left for left, _pool
                                     in move['ap_samples']), after['ap'])
            # exact settlement: the product's own forecast, then the real run
            forecast = move['forecast']
            self.assertTrue(forecast['accepted'])
            self.assertTrue(forecast['target_reached'])
            self.assertFalse(forecast['bounded'])
            self.assertEqual(tuple(forecast['target']),
                             tuple(move['requested']))
            self.assertEqual(tuple(move['settled']),
                             tuple(move['requested']))
            self.assertEqual(tuple(move['settled']), tuple(forecast['cell']))
            self.assertEqual(move['ap_after'], forecast['ap_after'])
            self.assertEqual(move['ap_samples'][0][0], forecast['ap_before'])
            self.assertEqual(forecast['cost'],
                             forecast['ap_before'] - forecast['ap_after'])
            self.assertGreater(forecast['cost'], 0)
            # single-order completion: one contiguous running order from the
            # click to settlement, the total debit equal to the forecast,
            # and nothing runs or debits afterwards
            self.assertTrue(self._one_run(move['walk_states']), where)
            debits = [before - after for (before, _pool), (after, _pool2)
                      in zip(move['ap_samples'], move['ap_samples'][1:])
                      if before != after]
            self.assertTrue(all(debit > 0 for debit in debits))
            self.assertEqual(sum(debits), forecast['cost'], where)
            self.assertTrue(all(not running and ap == move['ap_after']
                                for running, ap in move['after_updates']),
                            where)

    def test_training_cast_refusal_and_restore(self):
        """A cast during the NPC turn is refused and changes nothing; leaving
        Training restores the snapshot and a re-entered cast is fresh."""
        import json
        out = os.path.join(ROOT, 'runs', 're-c600-2734')
        os.makedirs(out, exist_ok=True)
        for width, height in ((1280, 720), (1440, 1040)):
            where = (width, height)
            runs = {}
            for attempt in (True, False):
                run = {'size': [width, height], 'attempt': attempt}
                self._cast_scenario(
                    width, height,
                    lambda ctx, run=run, attempt=attempt:
                        self._cast_refusal_drive(ctx, run, attempt),
                    ('--training-mode', 'full'))
                with open(os.path.join(
                        out, 'cast-refusal-%dx%d-%s.json'
                        % (width, height, 'busy' if attempt else 'quiet')),
                        'w', encoding='utf-8') as stream:
                    json.dump(run, stream, indent=1, default=str)
                runs[attempt] = run
            run = runs[True]
            busy = run['busy']
            quiet = runs[False]
            # the installed reason, immediately, with no debit, effect,
            # consumed choice, RNG advance or changed turn
            self.assertIn('refused', busy['label'].lower(), (width, height))
            # the continuation is the same as without the refused attempt
            self.assertEqual(busy['returned'], quiet['busy']['returned'])
            self.assertEqual(busy['events'], quiet['busy']['events'])
            self.assertEqual(run['return'], quiet['return'])
            # the same live turn object survived the refusal and finished
            # normally once: same token and run, not cancelled, slot empty
            self.assertTrue(busy['token_same'], where)
            self.assertTrue(busy['run_same'], where)
            self.assertFalse(busy['cancelled'], where)
            self.assertTrue(busy['run_closed'], where)
            self.assertTrue(busy['slot_empty'], where)
            # the idle second cast is refused as unaffordable: no state
            # change (including both RNG states) and the same in both runs
            nxt = run['next_action']
            self.assertIn('refused', nxt['label'].lower(), where)
            self.assertEqual({k: v for k, v in nxt['before'].items()
                              if k != 'turn'},
                             {k: v for k, v in nxt['after'].items()
                              if k != 'turn'}, where)
            self.assertEqual(
                {k: v for k, v in nxt['before'].items() if k != 'turn'},
                {k: v for k, v in quiet['next_action']['before'].items()
                 if k != 'turn'}, where)
            self.assertEqual(nxt['label'], quiet['next_action']['label'])
            # the next legal action, a ground order, is followed to
            # settlement and matches the quiet branch on every sampled
            # field: owner, round, positions, pending work, choice,
            # LIFE/EP/AP, alive, mirror, both RNG states and cell
            move = run['next_move']
            move_q = quiet['next_move']
            self.assertTrue(move['accepted'], where)
            self.assertTrue(move['settled'], where)
            self.assertTrue(move['moved'], where)
            self.assertEqual(
                {k: v for k, v in move['before'].items() if k != 'turn'},
                {k: v for k, v in move_q['before'].items()
                 if k != 'turn'}, where)
            self.assertEqual(
                {k: v for k, v in move['after'].items() if k != 'turn'},
                {k: v for k, v in move_q['after'].items()
                 if k != 'turn'}, where)
            self.assertFalse(move['after']['pending']['walk_command'])
            self.assertFalse(move['after']['pending']['npc_turn'])
            self.assertFalse(move['after']['pending']['hero_attack'])
            self.assertEqual(busy['before']['pools'], busy['after']['pools'])
            self.assertEqual(busy['before']['life'], busy['after']['life'])
            self.assertEqual(busy['before']['mirror'], busy['after']['mirror'])
            self.assertEqual(busy['before']['cast_index'],
                             busy['after']['cast_index'])
            self.assertEqual(busy['before']['rng'], busy['after']['rng'])
            self.assertEqual(busy['before']['turn'], busy['after']['turn'])
            # the NPC turn completed after the refusal: no interrupted
            # action and control returned to the hero
            self.assertTrue(busy['turn_completed'], (width, height))
            self.assertGreater(busy['events_after'], 0)
            self.assertEqual(busy['returned']['current'], 'hero')
            # Training off restores the pre-Training snapshot field by field
            post = run['post']
            self.assertFalse(post['training'], (width, height))
            self.assertEqual(post['mirror'], run['pre']['mirror'])
            self.assertEqual(post['cell'], run['pre']['cell'])
            self.assertEqual(post['cast_index'], run['pre']['cast_index'])
            # the mirror while Training was on differed: the restore is real
            self.assertNotEqual(post['mirror'], post['mirror_before_off'])
            self.assertEqual(post['mirror'],
                             post['snapshot_values']['saved_cast'])
            self.assertEqual(post['cast_index'],
                             post['snapshot_values']['cast_index'])
            self.assertEqual(post['cell'],
                             post['snapshot_values']['control_cell'])
            self.assertTrue(post['skirmish_after_is_snapshot'])
            self.assertTrue(post['combat_after_is_snapshot'])
            # structural rollback: every movement field, the float, the
            # occupancy, the control cell and every combat field
            self.assertEqual(post['restored']['movement_diff'], [], where)
            # the clock phase is restored then advanced by the running
            # viewer's own tick: it never rewinds below the snapshot
            clock = post['restored']['clock']
            self.assertGreaterEqual(clock['after_off'], clock['snapshot'],
                                    where)
            self.assertGreaterEqual(clock['after_update'], clock['after_off'],
                                    where)
            self.assertTrue(post['restored']['float_equal'], where)
            self.assertTrue(post['restored']['occupancy_equal'], where)
            self.assertTrue(post['restored']['control_cell_equal'], where)
            self.assertTrue(post['restored']['combat_identity'], where)
            self.assertEqual(post['restored']['combat_diff'], [], where)
            # no stale walk, NPC turn or hero attack after the restore
            self.assertFalse(post['stale']['walk_command'], where)
            self.assertFalse(post['stale']['npc_turn'], where)
            self.assertFalse(post['stale']['hero_attack'], where)
            # a re-entered cast is fresh: the restored pools equal the
            # pre-Training values, and the cast matches an independent
            # projection of those inputs (not its own delta)
            fresh = run['fresh']
            self.assertEqual(fresh['pools_before'], run['pre']['pools'], where)
            expected = fresh['expected']
            self.assertTrue(expected['cast'], (width, height, expected))
            self.assertEqual(fresh['pools_before'][1] - fresh['ep'],
                             expected['ep_cost'], where)
            self.assertEqual(fresh['pools_before'][2] - fresh['ap'],
                             expected['ap_cost'], where)
            self.assertEqual(fresh['ep'], expected['caster_ep'])
            self.assertEqual(fresh['ap'], expected['caster_ap'])
            self.assertEqual(fresh['life'], max(0, expected['target_life']))
            self.assertEqual(fresh['alive'], fresh['life'] > 0)
            self.assertEqual(tuple(fresh['mirror']),
                             (fresh['life'], fresh['ep'], fresh['ap']))
            self.assertEqual(fresh['index_after'],
                             fresh['index_before']
                             % fresh['tech_count'] + 1)
            self.assertIn(fresh['tech'], fresh['label'])
            self.assertIn('LIFE->%d' % fresh['life'], fresh['label'])

    def test_training_unaffordable_cast(self):
        """An unaffordable cast on an idle hero turn is refused; the matched
        quiet run through the next legal action is equal."""
        import json
        out = os.path.join(ROOT, 'runs', 're-c600-2734')
        os.makedirs(out, exist_ok=True)
        for width, height in ((1280, 720), (1440, 1040)):
            busy = {'size': [width, height], 'casts': 0}
            self._cast_scenario(
                width, height,
                lambda ctx, run=busy: self._unaffordable_drive(ctx, run,
                                                              None),
                ('--training-mode', 'full'))
            quiet = {'size': [width, height], 'casts': 0}
            self._cast_scenario(
                width, height,
                lambda ctx, run=quiet:
                    self._unaffordable_drive(ctx, run, busy['casts']),
                ('--training-mode', 'full'))
            with open(os.path.join(out, 'unaffordable-%dx%d.json'
                                   % (width, height)), 'w',
                      encoding='utf-8') as stream:
                json.dump({'busy': {k: v for k, v in busy.items()
                                    if k != 'labels'},
                           'quiet': {k: v for k, v in quiet.items()
                                     if k != 'labels'}},
                          stream, indent=1, default=str)
            refusal = busy['refusal']
            # the installed reason is a cast refusal, not a busy wait
            self.assertIn('refused', refusal['label'].lower(), (width, height))
            # nothing debited, no choice consumed, no RNG advance
            self.assertEqual(refusal['before'], refusal['after'],
                             (width, height))
            # the matched quiet run equals the state just before the refusal
            self.assertEqual(quiet['before_next'], refusal['before'],
                             (width, height))
            # and the next legal action settles identically
            self.assertEqual(quiet['final'], busy['final'], (width, height))
            self.assertEqual(quiet['final']['rng'], busy['final']['rng'])
            self.assertTrue(busy['final']['moved'])

    def test_training_per_entry_cast_chain(self):
        """The selector chooses every spellbook entry: each is cast as
        itself against its own projection, a refusal keeps the selection
        and changes nothing, and a later entry still executes."""
        import json
        out = os.path.join(ROOT, 'runs', 're-c602-2759')
        os.makedirs(out, exist_ok=True)
        from hero_card import effect_totals as combined_call
        from save_reader import load_info_clock, load_world
        from date_epoch import day_night
        _world = load_world(RL5_SAVE.read_bytes())[1]
        _clock = load_info_clock(_world)
        expected_clock = (day_night(_clock[4], _clock[5], _clock[6]),
                          _clock[4], _clock[5])
        from hero_card import hero_card as _hero_card
        expected_level = _hero_card(_world)['level']
        for width, height in ((1280, 720), (1440, 1040)):
            where = (width, height)
            run = {'size': [width, height]}
            self._cast_scenario(
                width, height,
                lambda ctx, run=run: self._entry_chain_drive(ctx, run),
                ('--training-mode', 'full'))
            with open(os.path.join(
                    out, 'entry-chain-%dx%d.json' % (width, height)), 'w',
                    encoding='utf-8') as stream:
                json.dump(run, stream, indent=1, default=str)
            # the selector is a real control listing the ordered entries
            self.assertEqual(run['selector_count'], 1, where)
            self.assertEqual(run['selector_values'], run['entries'], where)
            self.assertEqual(run['selection_initial'], [0], where)
            entries = run['entries']
            self.assertGreaterEqual(len(entries), 2, where)
            casts = run['casts']
            self.assertEqual(len(casts), len(entries), where)
            first = casts[0]
            expected = first['expected']
            self.assertEqual(first['entry'], entries[0], where)
            self.assertEqual(first['selected'], [0], where)
            self.assertTrue(expected['cast'], (where, expected))
            self.assertEqual(
                first['before_pools'][1] - first['after']['pools'][0],
                expected['ep_cost'], where)
            self.assertEqual(
                first['before_pools'][2] - first['after']['pools'][1],
                expected['ap_cost'], where)
            self.assertEqual(first['after']['life'],
                             max(0, expected['target_life']), where)
            self.assertTrue(first['after']['alive']['hero'], where)
            self.assertEqual(
                tuple(first['after']['mirror']),
                (first['after']['life'], first['after']['pools'][0],
                 first['after']['pools'][1]), where)
            self.assertEqual(first['after']['cast_index'],
                             first['before']['cast_index'] + 1, where)
            self.assertIn(first['entry'], first['label'], where)
            # the next entry is either executed by its own projection or
            # refused explicitly without changing any sampled state
            second = casts[1]
            self.assertEqual(second['entry'], entries[1], where)
            expected = second['expected']
            if expected['cast']:
                self.assertEqual(second['after']['pools'][0],
                                 expected['caster_ep'], where)
                self.assertEqual(second['after']['pools'][1],
                                 expected['caster_ap'], where)
                self.assertEqual(second['after']['life'],
                                 max(0, expected['target_life']), where)
                self.assertEqual(second['after']['cast_index'],
                                 second['before']['cast_index'] + 1, where)
            else:
                self.assertTrue(expected.get('reason'),
                                (where, expected))
                self.assertIn('refused', second['label'].lower(), where)
                self.assertIn(second['entry'], second['label'], where)
                self.assertEqual(second['before'], second['after'], where)
                # a refused cast does not move the selection
                self.assertEqual(second['selection_after'], [1], where)
            # the third entry, selected directly, executes its own
            # projection even though the second was refused
            third = casts[2]
            self.assertEqual(third['entry'], entries[2], where)
            self.assertEqual(third['selected'], [2], where)
            expected = third['expected']
            self.assertTrue(expected['cast'], (where, expected))
            self.assertEqual(
                third['before_pools'][1] - third['after']['pools'][0],
                expected['ep_cost'], where)
            self.assertEqual(
                third['before_pools'][2] - third['after']['pools'][1],
                expected['ap_cost'], where)
            self.assertEqual(third['after']['life'],
                             max(0, expected['target_life']), where)
            self.assertEqual(third['after']['cast_index'],
                             third['before']['cast_index'] + 1, where)
            self.assertIn(third['entry'], third['label'], where)
            # a fresh Training session starts again at the first entry
            self.assertEqual(run['fresh']['off_selection'], [0], where)
            self.assertEqual(run['fresh']['on_selection'], [0], where)
            # the executed cast's declared effect reaches the consumer as
            # a ledger record, checked against the entry's own declaration
            from magic_entries import load_magic_entries
            declared_entries = load_magic_entries()
            applied = third['effects_after'] or []
            self.assertEqual(len(applied), 1, (where, applied))
            record = applied[0]
            # the native five-dword shape, never a bespoke dict
            self.assertEqual(len(record), 5, where)
            declared = next(
                special for special in
                declared_entries[third['entry']]['specials']
                if special['idspec_id'] == record[0])
            self.assertEqual(record[0], declared['idspec_id'], where)
            self.assertEqual(record[2], declared['flags'] | 0x400, where)
            self.assertGreater(record[1], 0, where)
            self.assertEqual(record[3], 0x200, where)
            self.assertEqual(record[4], -1, where)
            source = (third['effect_sources_after'] or [])[0]
            self.assertEqual(source['entry'], third['entry'], where)
            self.assertEqual(source['source'], 'demo-cast', where)
            # the earlier casts declared no appended row
            self.assertIsNone(casts[0]['effects_after'], where)
            self.assertIsNone(casts[1]['effects_after'], where)
            # a busy attempt after the effect keeps the one record,
            # the selection and completes the NPC turn
            busy_after = run['busy_after_effect']
            self.assertEqual(busy_after['ledger_before'],
                             busy_after['ledger_after'], where)
            self.assertEqual(len(busy_after['ledger_after'] or []), 1, where)
            self.assertEqual(busy_after['selection_before'],
                             busy_after['selection_after'], where)
            self.assertIn('refused', busy_after['label'].lower(), where)
            self.assertTrue(busy_after['npc_completed'], where)
            # the refused cast leaves the combined total exactly as the
            # kept records define it
            self.assertEqual(
                busy_after['combined_after_turn'],
                combined_call(
                    run['worn_mods'],
                    status_records=busy_after['records_after_turn']),
                where)
            # one round later the record survives, repacked whole
            after_turn = busy_after['records_after_turn']
            self.assertEqual(len(after_turn), 1, (where, after_turn))
            self.assertEqual(after_turn[0][:3], record[:3], where)
            self.assertEqual(after_turn[0][3], 0x100, where)
            # the 0x10 duration boundary on the ported model with the
            # real record: below two minutes it stays repacked, at or
            # above it is removed (the second live round downs the hero
            # and Training restores the snapshot first)
            from effect_rows import tick_timed_durations
            self.assertEqual(tick_timed_durations([record], 1)[0][3],
                             0x100, where)
            self.assertEqual(tick_timed_durations([record], 2), [], where)
            # the live record feeds the ported stat reader: the named
            # bonus exists while alive, survives the repack and reverts
            from hero_card import effect_totals
            self.assertEqual(third['effect_totals_after'], {19: 16}, where)
            # the combined total is the ONE native call over the real worn
            # rows and the live record, not the sum of the two partials
            self.assertEqual(tuple(run['effect_clock']), expected_clock,
                             where)
            self.assertEqual(
                third['combined_after'],
                combined_call(run['worn_mods'], status_records=[record],
                              phase=expected_clock[0],
                              level=expected_level,
                              sublevel=0), where)
            self.assertEqual(busy_after['totals_after_turn'], {19: 16},
                             where)
            self.assertEqual(
                effect_totals([], status_records=after_turn), {19: 16},
                where)
            self.assertEqual(
                effect_totals([], status_records=tick_timed_durations(
                    [record], 2)), {}, where)
            # the retreat route really executes, and the removal is then
            # observed live in the consumer - a no-op retreat fails here
            self.assertTrue(run['retreat_attempts'], where)
            self.assertTrue(run['retreat']['accepted'], where)
            self.assertTrue(run['retreat'].get('settled'), where)
            # the executed cell is distance-maximizing, or a farther
            # admitted cell is recorded as a clicked no-op
            if (run['retreat'].get('distance_sq')
                    != run['retreat'].get('max_admitted_sq')):
                self.assertTrue(run['retreat'].get('skipped'), where)
            live = run['live_expiry']
            self.assertIsNotNone(live, where)
            self.assertTrue(live['training'], where)
            self.assertTrue(live['hero_alive'], where)
            self.assertEqual(live['round'], 3, where)
            self.assertEqual(live['records'], [], where)
            self.assertEqual(live['sources'], [], where)
            self.assertEqual(live['totals'], {}, where)
            self.assertEqual(
                live['combined'],
                combined_call(
                    run['worn_mods'], status_records=[],
                    phase=expected_clock[0], level=expected_level,
                    sublevel=0), where)
            # a second effect-declaring cast after the return, if admitted
            second_effect = run['second_effect']
            if second_effect.get('admitted'):
                self.assertEqual(len(second_effect['records']), 1, where)
                self.assertEqual(second_effect['sources'][0]['entry'],
                                 entries[2], where)
                self.assertEqual(second_effect['round'], 3, where)
            # the next round ages the live record; a death is asserted as
            # the held result, a survived tick without aging fails
            round4 = run.get('round4')
            if round4 is not None:
                if round4['hero_alive'] and round4['training']:
                    self.assertEqual(round4['round'], 4, where)
                    self.assertEqual(len(round4['records']), 1, where)
                    self.assertEqual(round4['records'][0][3], 0x100, where)
                    self.assertEqual(round4['sources'][0]['entry'],
                                     entries[2], where)
                    self.assertEqual(
                        round4['combined'],
                        combined_call(
                            run['worn_mods'],
                            status_records=round4['records'],
                            phase=expected_clock[0],
                            level=expected_level,
                            sublevel=0), where)
                    again = round4['second_cast']
                    if again['admitted']:
                        self.assertEqual(len(again['records']), 2, where)
                        self.assertEqual(
                            len({row['round'] for row in again['sources']}),
                            2, where)
                        self.assertEqual(
                            sorted(row[3] for row in again['records']),
                            [0x100, 0x200], where)
                        self.assertEqual(
                            again['combined'],
                            combined_call(
                                run['worn_mods'],
                                status_records=again['records'],
                                phase=expected_clock[0],
                                level=expected_level,
                                sublevel=0), where)
                        self.assertTrue(again['retreat']['accepted'], where)
                        self.assertIsNotNone(again['retreat']['settled'],
                                             where)
                        round5 = run.get('round5')
                        self.assertIsNotNone(round5, where)
                        if round5['hero_alive'] and round5['training']:
                            self.assertEqual(round5['round'], 5, where)
                            self.assertEqual(len(round5['records']), 1,
                                             where)
                            self.assertEqual(round5['records'][0][3],
                                             0x100, where)
                            self.assertEqual(round5['sources'][0]['round'],
                                             4, where)
                        else:
                            # the observed death is asserted, not absorbed
                            self.assertFalse(round5['hero_alive'], where)
                            self.assertFalse(round5['training'], where)
                            self.assertEqual(round5['hero_life'], 0, where)
                            self.assertIn('hero down',
                                          round5['label'].lower(), where)
                            self.assertFalse(round5['snapshot'], where)
                            self.assertEqual(round5['saved_cast'],
                                             casts[0]['before']['mirror'],
                                             where)
                            self.assertLessEqual(round5['round'],
                                                 round5['last_live_round'],
                                                 where)
                else:
                    self.assertFalse(round4['hero_alive'], where)
                    self.assertFalse(round4['training'], where)
                    self.assertIn('hero down', round4['label'].lower(),
                                  where)
                    self.assertFalse(round4['snapshot'], where)
                    self.assertEqual(round4['saved_cast'],
                                     casts[0]['before']['mirror'], where)
            # Training off restores the pre-ON ledger and on starts empty
            self.assertIsNone(run['fresh']['effects_off'], where)
            self.assertIsNone(run['fresh']['effects_on'], where)
            self.assertIsNone(run['fresh']['totals_off'], where)
            self.assertIsNone(run['fresh']['totals_on'], where)

    def _try_retreat(self, ctx, root, ground, ui, mv, sk, st):
        """One deterministic retreat search; every attempt is recorded."""
        import time
        attempts = []
        result = {'requested': None, 'accepted': False}
        hero_now = tuple(mv.current_cell)
        candidates = []
        for radius in range(14, 2, -1):
            ring = []
            for dx in range(-radius, radius + 1):
                ring += [(hero_now[0] + dx, hero_now[1] - radius),
                         (hero_now[0] + dx, hero_now[1] + radius)]
            for dy in range(-radius + 1, radius):
                ring += [(hero_now[0] - radius, hero_now[1] + dy),
                         (hero_now[0] + radius, hero_now[1] + dy)]
            candidates += ring
        admitted = []
        for cell in candidates:
            guess = mv.preview_command(cell, mv.tick_clock or 0,
                                       ap=st['pools']['hero'][1])
            row = {'cell': list(cell),
                   'preview': bool(guess.get('accepted')),
                   'refusal': guess.get('refusal'),
                   'cost': guess.get('cost')}
            attempts.append(row)
            if row['preview']:
                admitted.append(row)
        ilon = tuple((sk['state'].get('positions') or {}).get('ilon') or ())
        admitted.sort(key=lambda row: (
            -((row['cell'][0] - ilon[0]) ** 2
              + (row['cell'][1] - ilon[1]) ** 2), row['cost'] or 0))
        max_admitted_sq = (max((row['cell'][0] - ilon[0]) ** 2
                               + (row['cell'][1] - ilon[1]) ** 2
                               for row in admitted) if admitted else None)
        skipped = []
        for row in admitted:
            view = widget_map_view(root, ctx['captured'][-1], ground)
            x, y = (round(v) for v in view.world_to_widget(
                (row['cell'][0] * 12 + 6, row['cell'][1] * 9 + 4)))
            row['widget'] = [x, y]
            source = view.widget_to_source(x, y)
            row['source'] = None if source is None else list(source)
            before = (tuple(mv.current_cell), st['pools']['hero'][1])
            ctx['click'](ground, x, y)
            root.update()
            row['clicked'] = True
            row['moved'] = tuple(mv.current_cell) != before[0]
            row['walk'] = ui.state.get('walk_command') is not None
            row['ap_before'] = before[1]
            row['ap_after'] = st['pools']['hero'][1]
            if row['moved'] or row['walk']:
                result = {'requested': list(row['cell']), 'accepted': True,
                          'ilon': list(ilon),
                          'hero_before': list(hero_now),
                          'distance_sq': ((row['cell'][0] - ilon[0]) ** 2
                                          + (row['cell'][1] - ilon[1]) ** 2),
                          'max_admitted_sq': max_admitted_sq,
                          'skipped': [{'cell': skip['cell'],
                                       'cost': skip['cost']}
                                      for skip in skipped]}
                break
            row['click_error'] = getattr(mv, 'route_error', None)
            row['click_label'] = str(ui.label.cget('text'))[:120]
            skipped.append(row)
        if result['accepted']:
            stop = time.monotonic() + 60
            while time.monotonic() < stop and (
                    ui.state.get('walk_command') is not None
                    or ui.state.get('hero_attack') is not None):
                root.update()
                time.sleep(0.002)
            result['settled'] = list(mv.current_cell)
            result['ap_after'] = st['pools']['hero'][1]
        result['attempts'] = attempts
        return result

    def _entry_chain_drive(self, ctx, run):
        import time
        import tkinter
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)

        def widgets(parent):
            out = [parent]
            for child in parent.winfo_children():
                out.extend(widgets(child))
            return out

        cast = next(w for w in widgets(root)
                    if isinstance(w, tkinter.Button)
                    and str(w.cget('text')).startswith('Cast demo spell'))
        training.invoke()
        root.update()
        ui = ctx['captured'][-1]
        mv = ui.movement
        sk = ui.state['skirmish']
        st = sk['state']
        from scenario_demo import spell_cast_projection
        inputs = ui.state['saved_cast']
        entries = list(inputs[4])
        run['entries'] = entries
        run['worn_mods'] = ui.state.get('saved_worn_mods')
        run['effect_clock'] = ui.state.get('saved_effect_clock')
        # discriminating control: the 0x08 gate's container words are
        # explicit unknowns, so the demo publish must not forward the
        # hero level. A crafted range [0..0] applies at level 0 and is
        # refused at any nonzero level: the published totals must equal
        # the level-0 convention and differ from the level-L one.
        from effect_rows import active_totals, combined_totals
        clock = ui.state.get('saved_effect_clock') or (0.0, 0, 0)
        hero_level = int((ui.state.get('saved_hero_sheet') or {})
                         .get('level') or 0)
        saved = {key: ui.state.get(key) for key in
                 ('demo_cast_effects', 'demo_cast_effect_sources',
                  'demo_cast_effect_totals', 'combined_effect_totals')}
        try:
            crafted = (19, 5, 0x48, 0, 0)
            ui.state['demo_cast_effects'] = [crafted]
            ui.state['demo_cast_effect_sources'] = []
            ui._tick_demo_effects(sk)
            unknown_totals = active_totals(
                [crafted], phase=clock[0], level=0, sublevel=0)
            hero_totals = active_totals(
                [crafted], phase=clock[0], level=hero_level, sublevel=0)
            run['unknown_field_control'] = {
                'hero_level': hero_level,
                'published': ui.state.get('demo_cast_effect_totals'),
                'published_combined':
                    ui.state.get('combined_effect_totals'),
                'unknown': unknown_totals,
                'hero': hero_totals,
                'unknown_combined': combined_totals(
                    ui.state.get('saved_worn_mods'), [crafted],
                    phase=clock[0], level=0, sublevel=0)}
        finally:
            for key, value in saved.items():
                ui.state[key] = value
        control = run['unknown_field_control']
        self.assertGreater(control['hero_level'], 0)
        self.assertNotEqual(control['unknown'], control['hero'])
        self.assertEqual(control['published'], control['unknown'])
        self.assertEqual(control['published_combined'],
                         control['unknown_combined'])
        # the spellbook selector is a real control listing the entries
        selectors = [widget for widget in widgets(cast.master)
                     if isinstance(widget, tkinter.Listbox)
                     and list(widget.get(0, 'end')) == entries]
        run['selector_count'] = len(selectors)
        selector = selectors[0] if selectors else None
        run['selector_values'] = (None if selector is None
                                  else list(selector.get(0, 'end')))
        run['selection_initial'] = (None if selector is None
                                    else list(selector.curselection()))

        def select(index):
            selector.selection_clear(0, 'end')
            selector.selection_set(index)
            selector.event_generate('<<ListboxSelect>>')
            root.update()
            return list(selector.curselection())

        def sample():
            return {'pools': list(st['pools']['hero']),
                    'life': st['life']['hero'],
                    'alive': dict(st['alive']),
                    'mirror': list((ui.state.get('saved_cast')
                                    or ((None,),))[0]),
                    'cast_index': ui.state.get('cast_index'),
                    'rng': sk['rng'].getstate(),
                    'arm_rng': sk['arm_rng'].getstate()}

        def expected_for(entry, pools_now):
            return spell_cast_projection(pools_now, inputs[1], inputs[2],
                                         inputs[3], entry)

        pools = (st['life']['hero'], st['pools']['hero'][0],
                 st['pools']['hero'][1])
        run['initial_pools'] = list(pools)
        run['projections'] = {entry: expected_for(entry, pools)
                              for entry in entries}
        run['casts'] = []
        for index, entry in enumerate(entries):
            selected = select(index) if selector is not None else None
            before = sample()
            pool_before = (before['life'], before['pools'][0],
                           before['pools'][1])
            expected = expected_for(entry, pool_before)
            cast.invoke()
            root.update()
            after = sample()
            run['casts'].append({
                'entry': entry, 'selected': selected,
                'selection_after': (None if selector is None
                                    else list(selector.curselection())),
                'expected': expected, 'before': before, 'after': after,
                'before_pools': list(pool_before),
                'effects_after': ui.state.get('demo_cast_effects'),
                'effect_sources_after':
                    ui.state.get('demo_cast_effect_sources'),
                'effect_totals_after':
                    ui.state.get('demo_cast_effect_totals'),
                'combined_after':
                    ui.state.get('combined_effect_totals'),
                'worn_totals': ui.state.get('saved_effect_totals'),
                'label': str(ui.label.cget('text'))})
        # a busy attempt after the applied effect: no duplicate or loss
        end.invoke()
        ledger_before_busy = ui.state.get('demo_cast_effects')
        selection_before_busy = (None if selector is None
                                 else list(selector.curselection()))
        cast.invoke()
        busy_label = str(ui.label.cget('text'))
        ledger_after_busy = ui.state.get('demo_cast_effects')
        selection_after_busy = (None if selector is None
                                else list(selector.curselection()))
        stop = time.monotonic() + 240
        while (time.monotonic() < stop
               and ui.state.get('npc_turn') is not None):
            root.update()
            time.sleep(0.002)
        run['busy_after_effect'] = {
            'ledger_before': ledger_before_busy,
            'ledger_after': ledger_after_busy,
            'records_after_turn': ui.state.get('demo_cast_effects'),
            'sources_after_turn': ui.state.get('demo_cast_effect_sources'),
            'totals_after_turn': ui.state.get('demo_cast_effect_totals'),
            'combined_after_turn':
                ui.state.get('combined_effect_totals'),
            'selection_before': selection_before_busy,
            'selection_after': selection_after_busy,
            'label': busy_label,
            'npc_completed': ui.state.get('npc_turn') is None}
        retreat = self._try_retreat(ctx, root, ground, ui, mv, sk, st)
        run['retreat_attempts'] = retreat.pop('attempts')
        run['retreat'] = retreat
        if retreat['accepted'] and sk['state']['alive'].get('hero'):
            end.invoke()
            stop = time.monotonic() + 240
            while (time.monotonic() < stop
                   and ui.state.get('npc_turn') is not None):
                root.update()
                time.sleep(0.002)
            run['live_expiry'] = {
                'round': sk['round'],
                'training': bool(ui.state.get('skirmish_training')),
                'hero_alive': bool(sk['state']['alive'].get('hero')),
                'records': ui.state.get('demo_cast_effects'),
                'sources': ui.state.get('demo_cast_effect_sources'),
                'totals': ui.state.get('demo_cast_effect_totals'),
                'combined': ui.state.get('combined_effect_totals')}
        # a second effect-declaring cast after the return, if admitted
        second_effect = {'attempted': False}
        if (run.get('live_expiry') and run['live_expiry']['hero_alive']
                and ui.training()):
            select(2)
            before = sample()
            cast.invoke()
            root.update()
            after = sample()
            second_effect = {
                'attempted': True, 'round': sk['round'],
                'admitted': after['cast_index'] > before['cast_index'],
                'before_index': before['cast_index'],
                'after_index': after['cast_index'],
                'records': ui.state.get('demo_cast_effects'),
                'sources': ui.state.get('demo_cast_effect_sources'),
                'totals': ui.state.get('demo_cast_effect_totals'),
                'combined': ui.state.get('combined_effect_totals'),
                'label': str(ui.label.cget('text'))}
        run['second_effect'] = second_effect
        # one more round: the earlier record repacks live, then a second
        # record joins; a death is recorded with its held result
        if second_effect.get('admitted') and sk['state']['alive'].get('hero'):
            end.invoke()
            stop = time.monotonic() + 240
            while (time.monotonic() < stop
                   and ui.state.get('npc_turn') is not None):
                root.update()
                time.sleep(0.002)
            round4 = {
                'round': sk['round'],
                'training': bool(ui.state.get('skirmish_training')),
                'hero_alive': bool(sk['state']['alive'].get('hero')),
                'hero_life': sk['state']['life']['hero'],
                'label': str(ui.label.cget('text')),
                'saved_cast': (None if ui.state.get('saved_cast') is None
                               else list(ui.state['saved_cast'][0])),
                'snapshot': ui.state.get(
                    'skirmish_training_snapshot') is not None,
                'records': ui.state.get('demo_cast_effects'),
                'sources': ui.state.get('demo_cast_effect_sources'),
                'totals': ui.state.get('demo_cast_effect_totals'),
                'combined': ui.state.get('combined_effect_totals')}
            run['round4'] = round4
            if round4['hero_alive'] and round4['training']:
                select(2)
                before = sample()
                cast.invoke()
                root.update()
                after = sample()
                round4['second_cast'] = {
                    'admitted': after['cast_index'] > before['cast_index'],
                    'before_index': before['cast_index'],
                    'after_index': after['cast_index'],
                    'records': ui.state.get('demo_cast_effects'),
                    'sources': ui.state.get('demo_cast_effect_sources'),
                    'totals': ui.state.get('demo_cast_effect_totals'),
                    'combined': ui.state.get('combined_effect_totals')}
                if round4['second_cast']['admitted']:
                    # retreat again so the next response can be survived
                    again_retreat = self._try_retreat(
                        ctx, root, ground, ui, mv, sk, st)
                    round4['second_cast']['retreat'] = {
                        'attempts': len(again_retreat.pop('attempts')),
                        'requested': again_retreat.get('requested'),
                        'accepted': again_retreat['accepted'],
                        'settled': again_retreat.get('settled'),
                        'distance_sq': again_retreat.get('distance_sq'),
                        'max_admitted_sq':
                            again_retreat.get('max_admitted_sq'),
                        'skipped': again_retreat.get('skipped')}
                    end.invoke()
                    stop = time.monotonic() + 240
                    while (time.monotonic() < stop
                           and ui.state.get('npc_turn') is not None):
                        root.update()
                        time.sleep(0.002)
                    run['round5'] = {
                        'round': sk['round'],
                        'last_live_round': round4['round'],
                        'training': bool(ui.state.get('skirmish_training')),
                        'hero_alive': bool(sk['state']['alive'].get('hero')),
                        'hero_life': sk['state']['life']['hero'],
                        'label': str(ui.label.cget('text')),
                        'saved_cast': (None if ui.state.get('saved_cast') is None
                                       else list(ui.state['saved_cast'][0])),
                        'snapshot': ui.state.get(
                            'skirmish_training_snapshot') is not None,
                        'records': ui.state.get('demo_cast_effects'),
                        'sources': ui.state.get('demo_cast_effect_sources'),
                        'totals': ui.state.get('demo_cast_effect_totals'),
                        'combined': ui.state.get('combined_effect_totals')}
        # a fresh Training session starts again at the first entry
        was_training = ui.training()
        if was_training:
            training.invoke()
            root.update()
        off_selection = (None if selector is None
                         else list(selector.curselection()))
        effects_off = ui.state.get('demo_cast_effects')
        totals_off = ui.state.get('demo_cast_effect_totals')
        training.invoke()
        root.update()
        run['fresh'] = {
            'off_selection': off_selection,
            'on_selection': (None if selector is None
                             else list(selector.curselection())),
            'effects_off': effects_off,
            'effects_on': ui.state.get('demo_cast_effects'),
            'totals_off': totals_off,
            'totals_on': ui.state.get('demo_cast_effect_totals'),
            'cast_index': ui.state.get('cast_index')}

    def test_training_entry_cast_isolation(self):
        """The executed first entry changes only its projected pools, LIFE,
        mirror and choice index; idle ticks change nothing; a busy attempt
        on the ADMITTED first entry during the NPC turn keeps everything and
        the response completes exactly like the quiet branch."""
        import json
        out = os.path.join(ROOT, 'runs', 're-c602-2758')
        os.makedirs(out, exist_ok=True)
        for width, height in ((1280, 720), (1440, 1040)):
            where = (width, height)
            runs = {}
            for attempt in (True, False):
                run = {'size': [width, height], 'attempt': attempt}
                self._cast_scenario(
                    width, height,
                    lambda ctx, run=run, attempt=attempt:
                        self._entry_isolation_drive(ctx, run, attempt),
                    ('--training-mode', 'full'))
                with open(os.path.join(
                        out, 'isolation-%dx%d-%s.json'
                        % (width, height, 'busy' if attempt else 'quiet')),
                        'w', encoding='utf-8') as stream:
                    json.dump(run, stream, indent=1, default=str)
                runs[attempt] = run
            run = runs[True]
            # idle ticks without input change nothing
            self.assertEqual(run['idle'], run['baseline'], where)
            # the executed cast changes exactly pools, LIFE, mirror, index
            before, after = run['cast']['before'], run['cast']['after']
            expected = run['cast']['projection']
            self.assertTrue(expected['cast'], (where, expected))
            changed = {key for key in before
                       if before[key] != after[key]}
            self.assertEqual(changed,
                             {'pools', 'life', 'mirror', 'cast_index'},
                             where)
            self.assertEqual(after['pools'],
                             [expected['caster_ep'],
                              expected['caster_ap']], where)
            self.assertEqual(after['life'],
                             max(0, expected['target_life']), where)
            self.assertEqual(after['cast_index'],
                             before['cast_index'] + 1, where)
            self.assertEqual(after['mirror'],
                             [after['life'], after['pools'][0],
                              after['pools'][1]], where)
            # busy attempt on the admitted first entry: refused, nothing
            # changes, and its own projection admits a cast
            busy = run['busy']
            self.assertEqual(busy['selected'], [2], where)
            self.assertEqual(busy['before']['cast_index'], 2, where)
            self.assertEqual(busy['selection_after'], [2], where)
            self.assertTrue(busy['projection']['cast'], (where, busy))
            self.assertIn('refused', busy['label'].lower(), where)
            self.assertIn('choice is kept', busy['label'], where)
            self.assertEqual(busy['before'], busy['after'], where)
            self.assertTrue(run['npc_completed'], where)
            self.assertFalse(run['turn_status']['cancelled'], where)
            self.assertGreater(run['turn_status']['events'], 0, where)
            # the matched quiet branch ends equal
            quiet = runs[False]
            self.assertEqual(run['npc_events'], quiet['npc_events'], where)
            self.assertEqual(run['turns'], quiet['turns'], where)
            self.assertEqual(run['returned'], quiet['returned'], where)

    def _entry_isolation_drive(self, ctx, run, attempt=True):
        import time
        import tkinter
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)

        def widgets(parent):
            out = [parent]
            for child in parent.winfo_children():
                out.extend(widgets(child))
            return out

        cast = next(w for w in widgets(root)
                    if isinstance(w, tkinter.Button)
                    and str(w.cget('text')).startswith('Cast demo spell'))

        def pump(until, seconds):
            stop = time.monotonic() + seconds
            while time.monotonic() < stop:
                root.update()
                if until():
                    return True
                time.sleep(0.002)
            return False

        training.invoke()
        root.update()
        ui = ctx['captured'][-1]
        mv = ui.movement
        sk = ui.state['skirmish']
        st = sk['state']
        from scenario_demo import spell_cast_projection
        inputs = ui.state['saved_cast']
        entries = list(inputs[4])
        selectors = [widget for widget in widgets(cast.master)
                     if isinstance(widget, tkinter.Listbox)
                     and list(widget.get(0, 'end')) == entries]
        run['selector_count'] = len(selectors)
        selector = selectors[0] if selectors else None
        run['selector_values'] = (None if selector is None
                                  else list(selector.get(0, 'end')))

        def select(index):
            selector.selection_clear(0, 'end')
            selector.selection_set(index)
            selector.event_generate('<<ListboxSelect>>')
            root.update()
            return list(selector.curselection())

        def sample():
            positions = st.get('positions') or {}
            return {'pools': list(st['pools']['hero']),
                    'life': st['life']['hero'],
                    'alive': dict(st['alive']),
                    'mirror': list((ui.state.get('saved_cast')
                                    or ((None,),))[0]),
                    'cast_index': ui.state.get('cast_index'),
                    'round': sk['round'], 'current': sk.get('current'),
                    'positions': {name: list(cell)
                                  if isinstance(cell, (list, tuple))
                                  else cell
                                  for name, cell in positions.items()},
                    'cell': list(mv.current_cell),
                    'pending': {
                        'walk': ui.state.get('walk_command') is not None,
                        'npc': ui.state.get('npc_turn') is not None,
                        'attack': ui.state.get('hero_attack') is not None},
                    'rng': sk['rng'].getstate(),
                    'arm_rng': sk['arm_rng'].getstate()}

        baseline = sample()
        run['baseline'] = baseline
        for _ in range(10):
            root.update()
        run['idle'] = sample()
        # the NPC turn first, while the first entry is still admitted
        end.invoke()
        run['npc_started'] = pump(
            lambda: ui.state.get('npc_turn') is not None, 10)
        turn = ui.state.get('npc_turn')
        # the selected entry is admitted; the busy refusal must keep it
        busy_index = 2 % len(entries)
        selected = select(busy_index)
        busy_before = sample()
        busy_projection = spell_cast_projection(
            (busy_before['life'], busy_before['pools'][0],
             busy_before['pools'][1]),
            inputs[1], inputs[2], inputs[3], entries[busy_index])
        busy_label = None
        if attempt:
            cast.invoke()
            # the callback's own label, before the running NPC tick repaints
            busy_label = str(ui.label.cget('text'))
        busy_after = sample()
        run['busy'] = {'attempt': attempt, 'entry': entries[busy_index],
                       'selected': selected,
                       'selection_after': list(selector.curselection()),
                       'projection': busy_projection,
                       'before': busy_before, 'after': busy_after,
                       'label': busy_label}
        root.update()
        run['busy']['label_after_tick'] = str(ui.label.cget('text'))
        run['npc_completed'] = pump(
            lambda: ui.state.get('npc_turn') is None, 240)
        run['returned'] = sample()
        run['npc_events'] = [dict(event) for event
                             in (turn['events'] if turn else [])]
        run['turn_status'] = {
            'cancelled': bool(turn.get('cancelled')) if turn else None,
            'events': len(turn['events']) if turn else 0}
        run['turns'] = {'round_after': sk['round'],
                        'current_after': sk.get('current')}
        # then the executed entry: only its projected fields may change
        select(0)
        before_cast = sample()
        entry = entries[0]
        projection = spell_cast_projection(
            (before_cast['life'], before_cast['pools'][0],
             before_cast['pools'][1]),
            inputs[1], inputs[2], inputs[3], entry)
        cast.invoke()
        root.update()
        run['cast'] = {'entry': entry, 'projection': projection,
                       'before': before_cast, 'after': sample(),
                       'label': str(ui.label.cget('text'))}

    def _unaffordable_drive(self, ctx, run, stop_after):
        """Cast until a refusal (stop_after None) or exactly stop_after
        successful casts, then one legal move; sample the model."""
        import time
        import tkinter
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)

        def widgets(parent):
            out = [parent]
            for child in parent.winfo_children():
                out.extend(widgets(child))
            return out

        cast = next(w for w in widgets(root)
                    if isinstance(w, tkinter.Button)
                    and str(w.cget('text')).startswith('Cast demo spell'))
        training.invoke()
        root.update()
        ui = ctx['captured'][-1]
        mv = ui.movement
        sk = ui.state['skirmish']
        st = sk['state']

        def sample():
            return {'pools': list(st['pools']['hero']),
                    'life': st['life']['hero'],
                    'alive': st['alive']['hero'],
                    'mirror': list((ui.state.get('saved_cast')
                                    or ((None,),))[0]),
                    'cast_index': ui.state.get('cast_index'),
                    'rng': sk['rng'].getstate()}

        done = 0
        while (stop_after is None or done < stop_after) and done < 8:
            before = sample()
            if not before['alive']:
                break
            cast.invoke()
            root.update()
            after = sample()
            if after == before:
                # a refusal: record it with its installed reason
                run['refusal'] = {'before': before, 'after': after,
                                  'label': str(ui.label.cget('text'))}
                break
            done += 1
        else:
            before = sample()
            run['refusal'] = {'before': before, 'after': before,
                              'label': 'no refusal after %d casts' % done}
        run['casts'] = done
        run['before_next'] = before
        # the next legal action: a ground order that settles
        start = tuple(mv.current_cell)
        accepted = False
        for delta in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cell = (start[0] + delta[0], start[1] + delta[1])
            view = widget_map_view(root, ctx['captured'][-1], ground)
            x, y = (round(v) for v in view.world_to_widget(
                (cell[0] * 12 + 6, cell[1] * 9 + 4)))
            ctx['click'](ground, x, y)
            if ui.state.get('walk_command') is not None:
                accepted = True
                break
        if accepted:
            stop = time.monotonic() + 60
            while time.monotonic() < stop:
                root.update()
                if ui.state.get('walk_command') is None:
                    break
                time.sleep(0.002)
        final = sample()
        final['moved'] = accepted and tuple(mv.current_cell) != start
        run['final'] = final

    def _cast_refusal_drive(self, ctx, run, attempt=True):
        import time
        import tkinter
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)

        def widgets(parent):
            out = [parent]
            for child in parent.winfo_children():
                out.extend(widgets(child))
            return out

        cast = next(w for w in widgets(root)
                    if isinstance(w, tkinter.Button)
                    and str(w.cget('text')).startswith('Cast demo spell'))

        def pump(until, seconds):
            stop = time.monotonic() + seconds
            while time.monotonic() < stop:
                root.update()
                if until():
                    return True
                time.sleep(0.002)
            return False

        training.invoke()
        root.update()
        ui = ctx['captured'][-1]
        mv = ui.movement
        sk = ui.state['skirmish']
        st = sk['state']
        # the state right after entering Training: the pre-Training snapshot
        # is what Training off restores to, and no cast happened yet
        run['pre'] = {'cast_index': ui.state.get('cast_index'),
                      'mirror': list(ui.state['saved_cast'][0]),
                      'cell': list(mv.current_cell),
                      'pools': [st['life']['hero'], st['pools']['hero'][0],
                                st['pools']['hero'][1]]}
        # one successful cast, then the NPC owns the turn
        cast.invoke()
        root.update()
        end.invoke()
        self.assertTrue(pump(lambda: ui.state.get('npc_turn') is not None,
                             10))
        turn = ui.state['npc_turn']
        token = turn.get('token')

        def sample():
            positions = st.get('positions') or {}
            return {'pools': list(st['pools']['hero']),
                    'life': st['life']['hero'],
                    'alive': dict(st['alive']),
                    'mirror': list((ui.state.get('saved_cast')
                                    or ((None,),))[0]),
                    'cast_index': ui.state.get('cast_index'),
                    'round': sk['round'],
                    'current': sk.get('current'),
                    'positions': {name: list(cell)
                                  if isinstance(cell, (list, tuple))
                                  else cell
                                  for name, cell in positions.items()},
                    'cell': list(mv.current_cell),
                    'pending': {'walk_command':
                                ui.state.get('walk_command') is not None,
                                'npc_turn':
                                ui.state.get('npc_turn') is not None,
                                'hero_attack':
                                ui.state.get('hero_attack') is not None},
                    'rng': sk['rng'].getstate(),
                    'arm_rng': sk['arm_rng'].getstate(),
                    'turn': id(turn)}
        before = sample()
        if attempt:
            cast.invoke()
            root.update()
        after = sample()
        run['busy'] = {'before': before, 'after': after,
                       'label': str(ui.label.cget('text'))}
        # let the NPC turn settle: the refused cast interrupted nothing
        completed = pump(lambda: ui.state.get('npc_turn') is None, 240)
        run['busy']['turn_completed'] = completed
        run['busy']['events_after'] = len(turn['events'])
        # the same live turn object survived the refusal and finished
        # normally once: same token, same run, not cancelled
        run_obj = turn.get('run')
        run['busy']['token_same'] = turn.get('token') is token
        run['busy']['run_same'] = turn.get('run') is run_obj
        run['busy']['cancelled'] = bool(turn.get('cancelled'))
        run['busy']['run_closed'] = (run_obj is None
                                     or getattr(run_obj, 'gi_frame',
                                                None) is None)
        run['busy']['slot_empty'] = ui.state.get('npc_turn') is None
        run['busy']['returned'] = {'round': sk['round'],
                                   'current': sk.get('current')}
        run['busy']['events'] = [dict(event) for event in turn['events']]
        # the next legal action in the same battle, no reset or re-entry
        next_before = sample()
        cast.invoke()
        root.update()
        next_after = sample()
        run['next_action'] = {'before': next_before, 'after': next_after,
                              'label': str(ui.label.cget('text'))}
        run['return'] = {'round': sk['round'], 'current': sk.get('current'),
                         'ap': st['pools']['hero'][1],
                         'life': st['life']['hero']}
        # the next legal hero action: a ground order followed to settlement
        start = tuple(mv.current_cell)
        move_before = sample()
        accepted = False
        for delta in ((1, 0), (-1, 0), (0, 1), (0, -1),
                      (2, 0), (-2, 0), (0, 2), (0, -2)):
            cell = (start[0] + delta[0], start[1] + delta[1])
            view = widget_map_view(root, ctx['captured'][-1], ground)
            x, y = (round(v) for v in view.world_to_widget(
                (cell[0] * 12 + 6, cell[1] * 9 + 4)))
            ctx['click'](ground, x, y)
            if ui.state.get('walk_command') is not None:
                accepted = True
                break
        settled = False
        if accepted:
            stop = time.monotonic() + 60
            while time.monotonic() < stop:
                root.update()
                if (ui.state.get('walk_command') is None
                        and ui.state.get('npc_turn') is None):
                    settled = True
                    break
                time.sleep(0.002)
        move_after = sample()
        run['next_move'] = {
            'start': list(start), 'accepted': accepted, 'settled': settled,
            'moved': accepted and tuple(mv.current_cell) != start,
            'before': move_before, 'after': move_after}
        snapshot = ui.state.get('skirmish_training_snapshot')
        snap_values = None
        if snapshot is not None:
            snap_values = {
                'cast_index': snapshot.get('cast_index'),
                'saved_cast': (None if snapshot.get('saved_cast') is None
                               else list(snapshot['saved_cast'][0])),
                'control_cell': (None if snapshot.get('control_cell') is None
                                 else list(snapshot['control_cell'])),
                'has_skirmish': snapshot.get('skirmish') is not None,
                'has_combat': snapshot.get('combat') is not None}
        mirror_before_off = (list(ui.state['saved_cast'][0])
                             if ui.state.get('saved_cast') else None)
        training.invoke()
        # read the restored fields before any further tick can advance them
        restored = None if snapshot is None else {
            'movement_diff': [
                name for name in snapshot.get('movement') or {}
                if name != '_last_tick'
                and getattr(mv, name, None) != snapshot['movement'][name]],
            # _last_tick is the mover's processed clock phase: the restore
            # writes it, then the running viewer's next tick advances it
            'clock': {'snapshot': (snapshot.get('movement') or {})
                      .get('_last_tick'),
                      'after_off': getattr(mv, '_last_tick', None),
                      'after_update': None},
            'float_equal': (tuple(mv.controlled.float_world)
                            == tuple(snapshot.get('float_world') or ())),
            'occupancy_equal': (dict(mv.route_world.occupancy)
                                == snapshot.get('occupancy')),
            'control_cell_equal': (
                getattr(mv.route_world, 'control_cell', None)
                == snapshot.get('control_cell')),
            'combat_identity': mv.combat is snapshot.get('combat'),
            'combat_diff': ([] if snapshot.get('combat') is None else [
                name for name in snapshot.get('combat_fields') or {}
                if getattr(mv.combat, name, None)
                != snapshot['combat_fields'][name]])}
        root.update()
        if restored is not None:
            restored['clock']['after_update'] = getattr(mv, '_last_tick', None)
        # nothing stale runs after the restore refresh
        stale = {
            'walk_command': ui.state.get('walk_command'),
            'npc_turn': ui.state.get('npc_turn'),
            'hero_attack': ui.state.get('hero_attack'),
            'walking': ui.state.get('walking')}
        sk_after = ui.state.get('skirmish')
        run['post'] = {
            'stale': stale,
            'training': bool(ui.state.get('skirmish_training')),
            'cast_index': ui.state.get('cast_index'),
            'mirror': (list(ui.state['saved_cast'][0])
                       if ui.state.get('saved_cast') else None),
            'mirror_before_off': mirror_before_off,
            'cell': list(mv.current_cell),
            'pools': None,
            'snapshot_keys': (sorted(snapshot) if snapshot is not None
                              and hasattr(snapshot, 'keys') else None),
            'snapshot_values': snap_values,
            'skirmish_after_is_snapshot': (
                (sk_after is None) == (not snap_values['has_skirmish'])
                if snap_values is not None else None),
            'combat_after_is_snapshot': (
                mv.combat is snapshot.get('combat')
                if snapshot is not None else None),
            'restored': restored,
            'skirmish_after': None if sk_after is None else {
                'round': sk_after['round'],
                'current': sk_after.get('current'),
                'life': sk_after['state']['life']['hero'],
                'pools': list(sk_after['state']['pools']['hero']),
                'rng': sk_after['rng'].getstate()}}
        # back in Training: the restored pools, then a fresh cast checked
        # against an independent projection of those same inputs
        training.invoke()
        root.update()
        sk = ui.state['skirmish']
        st = sk['state']
        cast_inputs = ui.state['saved_cast']
        pools_restored = (st['life']['hero'], st['pools']['hero'][0],
                          st['pools']['hero'][1])
        run['post']['pools'] = list(pools_restored)
        index_before = ui.state.get('cast_index')
        tech = cast_inputs[4][index_before % len(cast_inputs[4])]
        from scenario_demo import spell_cast_projection
        expected = spell_cast_projection(
            pools_restored, cast_inputs[1], cast_inputs[2],
            cast_inputs[3], tech)
        cast.invoke()
        root.update()
        run['fresh'] = {
            'pools_before': list(pools_restored), 'tech': tech,
            'tech_count': len(cast_inputs[4]),
            'index_before': index_before,
            'index_after': ui.state.get('cast_index'),
            'expected': expected,
            'life': st['life']['hero'],
            'ep': st['pools']['hero'][0],
            'ap': st['pools']['hero'][1],
            'alive': st['alive']['hero'],
            'mirror': list(ui.state['saved_cast'][0]),
            'label': str(ui.label.cget('text'))}

    def _cast_drive(self, ctx, run):
        import time
        import tkinter
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)

        def widgets(parent):
            out = [parent]
            for child in parent.winfo_children():
                out.extend(widgets(child))
            return out

        cast = next(w for w in widgets(root)
                    if isinstance(w, tkinter.Button)
                    and str(w.cget('text')).startswith('Cast demo spell'))
        self.assertTrue(cast.winfo_manager(), 'cast control not laid out')
        training.invoke()
        root.update()
        ui = ctx['captured'][-1]
        mv = ui.movement
        sk = ui.state['skirmish']
        st = sk['state']
        inputs = ui.state['saved_cast']
        self.assertIsNotNone(inputs)
        self.assertTrue(inputs[4])
        from scenario_demo import spell_cast_projection
        index = ui.state.get('cast_index', 0) % len(inputs[4])
        tech = inputs[4][index]
        pools = (st['life']['hero'], st['pools']['hero'][0],
                 st['pools']['hero'][1])
        expected = spell_cast_projection(pools, inputs[1], inputs[2],
                                         inputs[3], tech)
        run['before'] = {'life': pools[0], 'ep': pools[1], 'ap': pools[2],
                         'move_ap': mv.combat.ap if mv.combat else None,
                         'mirror': list(inputs[0]), 'tech': tech,
                         'techs': list(inputs[4]),
                         'alive': st['alive']['hero']}
        cast.invoke()
        root.update()
        inputs = ui.state['saved_cast']
        run['expected'] = expected
        run['after'] = {'life': st['life']['hero'],
                        'ep': st['pools']['hero'][0],
                        'ap': st['pools']['hero'][1],
                        'move_ap': mv.combat.ap if mv.combat else None,
                        'mirror': list(inputs[0]),
                        'alive': st['alive']['hero'],
                        'label': str(ui.label.cget('text'))}
        # a nearby ground order with the AP left, forecast on the
        # product's own isolated copy before the real click
        start = tuple(mv.current_cell)
        ap_samples = []
        accepted = False
        forecast = requested = None
        for delta in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            cell = (start[0] + delta[0], start[1] + delta[1])
            view = widget_map_view(root, ctx['captured'][-1], ground)
            x, y = (round(v) for v in view.world_to_widget(
                (cell[0] * 12 + 6, cell[1] * 9 + 4)))
            guess = mv.preview_command(cell, mv.tick_clock or 0,
                                       ap=st['pools']['hero'][1])
            if not guess['accepted']:
                continue
            ctx['click'](ground, x, y)
            if ui.state.get('walk_command') is not None:
                accepted = True
                forecast = guess
                requested = cell
                break
        walk_states = []
        after_updates = []
        if accepted:
            stop = time.monotonic() + 60
            while time.monotonic() < stop:
                root.update()
                walk_states.append(ui.state.get('walk_command') is not None)
                if mv.combat:
                    # movement AP beside the battle pool at every sample
                    ap_samples.append([mv.combat.ap,
                                       st['pools']['hero'][1]])
                if ui.state.get('walk_command') is None:
                    break
                time.sleep(0.002)
            # nothing runs afterwards and no AP moves without the walk
            for _ in range(20):
                root.update()
                after_updates.append((ui.state.get('walk_command') is not None,
                                      mv.combat.ap if mv.combat else None))
        run['move'] = {
            'accepted': accepted, 'start': list(start),
            'requested': None if requested is None else list(requested),
            'settled': list(mv.current_cell),
            'ap_samples': ap_samples,
            'walk_states': walk_states,
            'after_updates': after_updates,
            'ap_after': mv.combat.ap if mv.combat else None,
            'forecast': None if forecast is None else {
                key: forecast[key] for key in
                ('target', 'accepted', 'route', 'cell', 'target_reached',
                 'ap_before', 'ap_after', 'cost', 'stopped', 'ticks',
                 'bounded')}}

    def _feedback_drive(self, ctx, run, busy=True, route='button'):
        import time
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)

        def point(cell):
            view = widget_map_view(root, ctx['captured'][-1], ground)
            return tuple(round(v) for v in view.world_to_widget(
                (cell[0] * 12 + 6, cell[1] * 9 + 4)))

        def pump(until, seconds):
            stop = time.monotonic() + seconds
            while time.monotonic() < stop:
                root.update()
                if until():
                    return True
                time.sleep(0.002)
            return False

        training.invoke()
        root.update()
        ui = ctx['captured'][-1]
        mv = ui.movement
        sk = ui.state['skirmish']
        # the compose snapshot records the camera only for a known movement
        ctx['movement'] = mv

        def journal(done, read, seconds):
            """Every value read after each update until done() or timeout."""
            seen = []
            stop = time.monotonic() + seconds
            while time.monotonic() < stop:
                root.update()
                value = read()
                if value is not None:
                    seen.append(value)
                if done():
                    break
                time.sleep(0.002)
            return seen

        def capture(tag, **extra):
            report = ui.state.get('skirmish_report_label')
            rec = {'tag': tag,
                   'label': str(ui.label.cget('text')),
                   'report': (None if report is None
                              else str(report.cget('text'))),
                   'round': sk['round'], 'current': sk.get('current'),
                   'ap': mv.combat.ap if mv.combat else None,
                   'hero_attack': ui.state.get('hero_attack') is not None,
                   'npc_turn': ui.state.get('npc_turn') is not None,
                   'cell': tuple(mv.current_cell),
                   'training': bool(ui.state.get('skirmish_training')),
                   'ammo': sum(left for _uid, left in
                               sk['state']['ammo']['hero'])}
            rec.update(extra)
            run['labels'].append(rec)
            return rec

        def shoot():
            if route == 'button':
                attack.invoke()
                return
            # the visible-body left click of the dedicated last-AP test
            xy = self._lmb_visible_point(ctx, ground, ui)
            ctx['click'](ground, *xy)
            run['lmb_used'] = True

        for cell in ((69, 86), (66, 86), (77, 85)):
            ctx['click'](ground, *point(cell))
            self.assertTrue(pump(
                lambda: ui.state.get('walk_command') is None, 60), cell)
        self.assertEqual(mv.combat.ap, 12)
        capture('ready')
        shoot()
        root.update()
        capture('shot')
        if busy:
            for action, call in (
                    ('attack', attack.invoke), ('end', end.invoke),
                    ('move',
                     lambda: ctx['click'](ground, *point((69, 86))))):
                call()
                capture('shot-refused-' + action)
                root.update()
        else:
            root.update()
        run['shot_columns'] = journal(
            lambda: ui.state.get('hero_attack') is None,
            lambda: (ui.state.get('hero_attack') or {}).get('column'), 60)
        self.assertTrue(pump(lambda: ui.state.get('npc_turn') is not None,
                             10))
        turn = ui.state['npc_turn']
        capture('npc-start', turn_id=id(turn))
        if busy:
            for action, call in (
                    ('attack', attack.invoke), ('end', end.invoke)):
                call()
                capture('npc-refused-' + action)
                root.update()
        stages = []

        def npc_read():
            report = ui.state.get('skirmish_report_label')
            row = (str(ui.label.cget('text')),
                   None if report is None else str(report.cget('text')))
            if not stages or stages[-1] != row:
                stages.append(row)
            return getattr((sk.get('npc_movement') or {}).get('ilon'),
                           'steps', None)

        run['npc_steps'] = journal(
            lambda: ui.state.get('npc_turn') is None, npc_read, 240)
        run['npc_stages'] = stages
        capture('returned')
        preview = ui.attack_preview()
        run['preview'] = {'allowed': preview['allowed']}
        if preview['allowed']:
            # the second shot reacquires Ilon from the settled installed
            # image; a missing camera is recorded, never silently replaced
            if route == 'lmb':
                for _ in range(40):
                    root.update()
                    time.sleep(0.005)
                try:
                    xy = self._lmb_visible_point(ctx, ground, ui)
                except AssertionError as exc:
                    run['second_shot'] = {'route': 'lmb',
                                          'gap': str(exc)[:200]}
                    attack.invoke()
                else:
                    run['second_shot'] = {'route': 'lmb', 'gap': None}
                    ctx['click'](ground, *xy)
            else:
                run['second_shot'] = {'route': 'button', 'gap': None}
                attack.invoke()
            root.update()
            capture('next-shot')
            self.assertTrue(pump(
                lambda: ui.state.get('hero_attack') is None, 60))
        # a short legal step away: AP must stay positive for an admitted
        # End turn; the long cells are only a recorded fallback
        retreat = None
        hero = tuple(mv.current_cell)
        # toward the stop observed in the long retreat ((60,75) from the
        # shot position), far enough that the NPC spends its AP approaching
        # while the hero still has AP left
        candidates = [(64, 78), (62, 76), (66, 79), (68, 80),
                       (hero[0] - 2, hero[1] - 1)]
        candidates += [(55, 95), (90, 70), (55, 70)]
        for index, cell in enumerate(candidates):
            before_ap = mv.combat.ap if mv.combat else None
            ctx['click'](ground, *point(cell))
            if ui.state.get('walk_command') is not None:
                pump(lambda: ui.state.get('walk_command') is None, 60)
                retreat = {'requested': list(cell),
                           'settled': list(mv.current_cell),
                           'short': index < 6,
                           'ap_before': before_ap,
                           'ap_after': mv.combat.ap if mv.combat else None}
                break
        run['retreat'] = retreat
        self.assertIsNotNone(retreat)
        self.assertTrue(retreat['short'], retreat)
        # settled: a living active hero with AP left, nothing running
        self.assertTrue(sk['state']['alive'].get('hero'))
        self.assertGreater(mv.combat.ap, 0)
        self.assertIsNone(ui.state.get('hero_attack'))
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertIsNone(ui.state.get('walk_command'))
        capture('before-end', turn_id=None)
        end.invoke()
        # immediately, before the next tick
        capture('end-invoked',
                turn_id=(None if ui.state.get('npc_turn') is None
                         else id(ui.state['npc_turn'])))
        self.assertTrue(pump(lambda: ui.state.get('npc_turn') is not None,
                             10))
        second_turn = ui.state['npc_turn']
        capture('second-response', turn_id=id(second_turn))
        self.assertIsNot(second_turn, turn)
        self.assertTrue(pump(lambda: ui.state.get('npc_turn') is None, 240))
        capture('second-returned')
        run['npc_events'] = [dict(event) for event in turn['events']]
        run['final_model'] = {
            'round': sk['round'], 'current': sk.get('current'),
            'ap': mv.combat.ap if mv.combat else None,
            'hero_life': sk['state']['life']['hero'],
            'ilon_life': sk['state']['life']['ilon'],
            'ammo': sum(left for _uid, left in sk['state']['ammo']['hero']),
            'positions': {key: tuple(value) for key, value
                          in sk['state']['positions'].items()},
            'rng': sk['rng'].getstate(),
            'arm_rng': sk['arm_rng'].getstate()}
        starts = {'npc_turn': 0, 'hero_attack': 0}
        previous = {'npc_turn': False, 'hero_attack': False}
        for row in run['labels']:
            for key in starts:
                if row[key] and not previous[key]:
                    starts[key] += 1
                previous[key] = row[key]
        run['summary'] = starts
        if not sk['state']['alive'].get('hero'):
            # the second response was lethal: the held result, one
            # automatic restore, then a fresh Training accepts an order
            self.assertTrue(pump(
                lambda: not ui.state.get('skirmish_training'), 120))
            root.update()
            capture('restored',
                    training=bool(ui.state.get('skirmish_training')))
            training.invoke()
            root.update()
            accepted = False
            for cell in ((69, 86), (77, 85), (66, 86)):
                ctx['click'](ground, *point(cell))
                if ui.state.get('walk_command') is not None:
                    accepted = True
                    break
            capture('next-order', accepted=accepted)
            if accepted:
                pump(lambda: ui.state.get('walk_command') is None, 60)
            return
        accepted = False
        for cell in ((69, 86), (77, 85), (66, 86)):
            ctx['click'](ground, *point(cell))
            if ui.state.get('walk_command') is not None:
                accepted = True
                break
        capture('next-order', accepted=accepted)
        if accepted:
            # exactly one running order from that one click: one True run
            run['order_starts'] = journal(
                lambda: ui.state.get('walk_command') is None,
                lambda: ui.state.get('walk_command') is not None, 60)
            run['order_cell'] = tuple(mv.current_cell)

    def _last_ap_shot_drive(self, ctx, run):
        import time
        from PIL import ImageTk
        root = ctx['root']
        training, end, attack, ground = ctx['find'](root)

        def point(cell):
            view = widget_map_view(root, ctx['captured'][-1], ground)
            return tuple(round(v) for v in view.world_to_widget(
                (cell[0] * 12 + 6, cell[1] * 9 + 4)))

        def pump(until, seconds):
            stop = time.monotonic() + seconds
            while time.monotonic() < stop:
                root.update()
                if until():
                    return True
                time.sleep(0.002)
            return False

        training.invoke()
        root.update()
        self.assertFalse(root.winfo_ismapped())
        ui = ctx['captured'][-1]
        mv = ui.movement
        ctx['movement'] = mv
        sk = ui.state['skirmish']

        def sample(tag):
            name = str(ground.cget('image'))
            snap = ctx['snap_by_name'][name]
            image = ImageTk.getimage(ctx['photo_by_name'][name]).convert(
                'RGBA')
            turn = ui.state.get('npc_turn') or {}
            walker = (sk.get('npc_movement') or {}).get('ilon')
            events = turn.get('events') or ()
            rec = {
                'tag': tag, 'photo': name,
                'ilon_bodies': [tuple(b['world_position'])
                                for b in snap.get('bodies') or ()
                                if b.get('actor') == 'ilon'],
                'walker': None if walker is None else {
                    'cell': tuple(walker.cell),
                    'float': tuple(walker.float_world or ()),
                    'steps': walker.steps, 'moving': walker.moving},
                'hero': tuple(mv.current_cell), 'ap': mv.combat.ap,
                'life': sk['state']['life']['hero'],
                'ilon_life': sk['state']['life']['ilon'],
                'ammo': sum(left for _u, left in sk['state']['ammo']['hero']),
                'round': sk['round'], 'turn': sk.get('current'),
                'npc': ui.state.get('npc_turn') is not None,
                'hero_attack': ui.state.get('hero_attack') is not None,
                'column': (ui.state.get('hero_attack') or {}).get('column'),
                'target_column': (ui.state.get('hero_attack')
                                  or {}).get('target_column'),
                'reaction': ((ui.state.get('hero_attack') or {})
                             .get('reaction_target')),
                'walk': ui.state.get('walk_command') is not None,
                'hits': sum(1 for e in events
                            if e.get('tgt') == 'hero' and 'hit' in e),
                'cast': ui.state['saved_cast'][0],
                'label': str(ui.label.cget('text')),
                'image': image,
            }
            run['frames'].append({k: v for k, v in rec.items()
                                  if k != 'image'})
            if rec['ilon_bodies'] and rec['ilon_bodies'][-1] not in \
                    run['positions']:
                run['positions'].append(rec['ilon_bodies'][-1])
            return rec

        for cell in ((69, 86), (66, 86), (77, 85)):
            ctx['click'](ground, *point(cell))
            self.assertTrue(pump(
                lambda: ui.state.get('walk_command') is None, 60), cell)
        preview = ui.attack_preview()
        self.assertEqual((mv.combat.ap, preview['allowed']), (12, True))
        ammo_before = sum(left for _u, left in sk['state']['ammo']['hero'])
        boundary = sample('before-shot')
        self.assertEqual((boundary['round'], boundary['ap']), (1, 12))
        if run['input'] == 'button':
            attack.invoke()
        else:
            xy = self._lmb_visible_point(ctx, ground, ui)
            ctx['click'](ground, *xy)
        shot = sample('shot')
        self.assertFalse(shot['walk'])
        self.assertEqual((shot['round'], shot['ap'], shot['cast']),
                         (1, 0, (80, 50, 0)))
        self.assertEqual(shot['ammo'], ammo_before - 1)  # one shot only
        self.assertEqual(sk['state']['positions']['ilon'], (73, 78))
        self.assertIsNone(ui.state.get('npc_turn'))
        turn = ui.state.get('npc_turn')
        # occupied: no end turn, no new order, no second attack
        end.invoke()
        ctx['click'](ground, *point((69, 86)))
        attack.invoke()
        root.update()
        self.assertIsNone(ui.state.get('walk_command'))
        self.assertEqual(sum(left for _u, left in sk['state']['ammo']['hero']),
                         ammo_before - 1)
        shown, last, seen_turn = [], None, False
        stop = time.monotonic() + 240
        while time.monotonic() < stop:
            root.update()
            if ui.state.get('npc_turn') is not None:
                seen_turn = True
            elif seen_turn:
                break
            name = str(ground.cget('image'))
            if name != last:
                last = name
                shown.append(sample('turn'))
            time.sleep(0.002)
        self.assertTrue(seen_turn)
        self.assertIsNone(ui.state.get('npc_turn'))
        for rec in shown:
            if rec['walker'] and rec['ilon_bodies']:
                body = rec['ilon_bodies'][-1]
                flt = rec['walker']['float'] or rec['walker']['cell']
                self.assertLessEqual(
                    max(abs(body[0] - flt[0]), abs(body[1] - flt[1])), 1)
        # The shot's own presentation was drawn before any NPC execution:
        # several columns of the shooter, the reaction columns of the
        # target when the shot hit, and the NPC run only afterwards.
        columns = {r['column'] for r in shown if r['column'] is not None}
        self.assertGreaterEqual(len(columns), 3)
        if any(r['reaction'] for r in shown):
            reacts = {r['target_column'] for r in shown
                      if r['target_column'] is not None}
            self.assertGreaterEqual(len(reacts), 2)
        first_npc = next((i for i, r in enumerate(shown) if r['npc']), None)
        self.assertIsNotNone(first_npc)
        self.assertTrue(any(r['hero_attack'] for r in shown[:first_npc]))
        self.assertTrue(all(not r['hero_attack']
                            for r in shown[first_npc:]))
        hits = [r for r in shown if r['hits']]
        if hits:
            self.assertTrue(all(r['life'] == 80 for r in shown
                                if r['hits'] == 0))
        final = sample('final')
        self.assertEqual((final['round'], final['ap']), (2, 38))
        self.assertFalse(final['npc'])
        self.assertIn('turn=hero', final['label'])
        # the acting side of every executed hit is named, and the handback
        # leaves a readable result plus the next legal action
        self.assertTrue(all(r['label'].startswith('Ilon -> Hero')
                            for r in shown if ' hit ' in r['label']))
        self.assertIn('control returned',
                      str(ui.state['skirmish_report_label'].cget('text')))
        self.assertTrue(ui.attack_preview()['allowed'])
        ctx['send'](ground, '<Motion>',
                    *self._lmb_visible_point(ctx, ground, ui))
        root.update()
        self.assertIn('LMB Ilon',
                      str(ui.state['skirmish_lmb_hint'].cget('text')))
        # next order on the same battle: accepted and executed
        ctx['click'](ground, *point((75, 85)))
        self.assertTrue(pump(
            lambda: tuple(mv.current_cell) == (75, 85)
            and ui.state.get('walk_command') is None, 60))
        self.assertLess(mv.combat.ap, final['ap'])
        self.assertEqual(sk['state']['pools']['hero'][1], mv.combat.ap)
        # The hover target is not stale: the old Ilon cell no longer offers
        # an attack (she moved during the turn).
        old_point = point((73, 78))
        ctx['send'](ground, '<Motion>', *old_point)
        root.update()
        stale_hint = str(ui.state['skirmish_lmb_hint'].cget('text'))
        self.assertNotIn('LMB Ilon', stale_hint)
        # An ordinary shot with AP left keeps the hero turn: two shots in
        # a row, no npc turn started, no walk fallback, then OFF.
        shots = []
        for _n in range(2):
            ap = mv.combat.ap
            ammo = sum(left for _u, left in sk['state']['ammo']['hero'])
            attack.invoke()
            root.update()
            # the shot's presentation owns the input until it ends
            self.assertTrue(pump(
                lambda: ui.state.get('hero_attack') is None, 10))
            shots.append({'ap': (ap, mv.combat.ap),
                          'ammo': (ammo, sum(left for _u, left in
                                            sk['state']['ammo']['hero'])),
                          'round': sk['round'], 'turn': sk['current'],
                          'npc': ui.state.get('npc_turn') is not None,
                          'walk': ui.state.get('walk_command') is not None})
        for shot in shots:
            self.assertEqual(shot['ap'][1], shot['ap'][0] - 12)
            self.assertEqual(shot['ammo'][1], shot['ammo'][0] - 1)
            self.assertEqual((shot['round'], shot['turn']), (2, 'hero'))
            self.assertFalse(shot['npc'])
            self.assertFalse(shot['walk'])
        run['shots'] = shots
        run['stale_hint'] = stale_hint
        # OFF/ON restart: the restored session accepts a new order again
        training.invoke()
        root.update()
        self.assertFalse(ui.training())
        training.invoke()
        root.update()
        self.assertTrue(ui.training())
        ctx['click'](ground, *point((75, 85)))
        self.assertTrue(pump(
            lambda: ui.state.get('walk_command') is None
            and tuple(mv.current_cell) == (75, 85), 60))
        run['restart'] = {'cell': tuple(mv.current_cell),
                          'ap': mv.combat.ap, 'round': sk['round']}
        run['final'] = {k: v for k, v in final.items() if k != 'image'}

    def _ilon_approach_drive(self, ctx, run):
        import time
        from unittest import mock
        root = ctx['root']
        training, end, _attack, ground = ctx['find'](root)

        def point(cell):
            view = widget_map_view(root, ctx['captured'][-1], ground)
            return tuple(round(v) for v in view.world_to_widget(
                (cell[0] * 12 + 6, cell[1] * 9 + 4)))

        def on():
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            mv = ui.movement
            root.after_cancel(ui.state['movement_after_id'])
            ui.refresh()
            return ui, mv

        def off():
            training.invoke()
            root.update()

        def order_state(ui, mv):
            sk = ui.state['skirmish']
            st = sk['state']
            walker = (sk.get('npc_movement') or {}).get('ilon')
            return dict(
                positions={k: tuple(v) for k, v in st['positions'].items()},
                cell=tuple(mv.current_cell),
                control=mv.route_world.control_cell,
                ap=None if mv.combat is None else mv.combat.ap,
                round=sk['round'], turn=sk['current'],
                cast=ui.state['saved_cast'],
                occupancy=sorted(mv.route_world.occupancy.items()),
                ilon=None if walker is None else tuple(walker.cell),
                ilon_ap=None if walker is None else walker.ap,
                moving=None if walker is None else walker.moving)

        def drive_npc(ui, mv):
            # The walker clock is the explicit monotone now: the fake clock
            # of the click already moved it past the host's real time.
            turn = ui.state.get('npc_turn')
            now = (mv.tick_clock or 1000) + 1
            for _ in range(4000):
                if ui.state.get('npc_turn') is None:
                    break
                now += mv.tick_ms + 1
                ui.npc_turn_tick(now)
            self.assertIsNone(ui.state.get('npc_turn'))
            # The turn run is the journal of the cycle now: its events
            # (approach, attacks) are the ones the synchronous pass had.
            return list(turn['events']) if turn is not None else []

        def click_cell(ui, mv, cell):
            xy = point(cell)
            view = widget_map_view(root, ui, ground)
            source = view.widget_to_source(*xy)
            self.assertIsNotNone(source, cell)
            wx, wy = mv.screen_to_world(int(source[0] * view.scale),
                                       int(source[1] * view.scale))
            self.assertEqual((wx // 12, wy // 9), cell)  # the ground target
            fake = [0]
            with mock.patch.object(time, 'monotonic',
                                  side_effect=lambda: fake[0] / 1000):
                fake[0] = (mv.tick_clock or 1000) + 1
                ctx['click'](ground, *xy)
                command = ui.state.get('walk_command')
                if command is not None:
                    for _ in range(600):
                        if command['finished']:
                            break
                        ui.walk_tick(mv.tick_clock + mv.tick_ms + 1)
            self.assertIsNone(ui.state.get('walk_command'))
            turn_events = drive_npc(ui, mv)
            return command, turn_events

        def record(ui, mv, tag, target, command, turn_events):
            sk = ui.state['skirmish']
            events = list((command or {}).get('final') or ()) + turn_events
            approaches = [e for e in events if e.get('via') == 'approach']
            run['phases'].append(dict(
                tag=tag, target=target,
                approaches=approaches,
                state=order_state(ui, mv),
                placeable=None if sk is None else
                mv.placement_problem(sk['state']['positions'])))

        for tag, target, explicit in (('auto', (57, 65), False),
                                      ('explicit', (58, 66), True)):
            ui, mv = on()
            for cell in ((69, 86), (66, 86)):
                click_cell(ui, mv, cell)
            self.assertEqual((mv.combat.ap, ui.state['skirmish']['round']),
                             (26, 1))
            command, turn_events = click_cell(ui, mv, target)
            if explicit:
                self.assertGreater(mv.combat.ap, 0)
                end.invoke()  # the explicit handover runs the same cycle
                root.update()
                turn_events = drive_npc(ui, mv)
            sk = ui.state['skirmish']
            record(ui, mv, tag, target, command, turn_events)
            self.assertEqual(sk['round'], 2)
            self.assertIsNone(
                mv.placement_problem(sk['state']['positions']))
            walker = sk['npc_movement']['ilon']
            self.assertEqual(sk['state']['positions']['ilon'],
                             tuple(walker.cell))
            self.assertFalse(walker.moving)
            off()

    def test_move_preview_in_the_hidden_window(self):
        """Ground hover forecasts the hero move from the executor's state.

        At 1280x720 and 1440x1040, through the real Motion/Leave Tcl
        bindings: the actual hint text, its font width and the installed
        PhotoImage name. The forecast before the first click is compared
        with the executed walk (cell, fractional position, AP and the
        carried accumulator); a second target is chosen where a naive
        model (zero remainder, cell-centre start) would be wrong; a
        blocked target, a panorama, the Ilon target, Leave, OFF/ON and a
        direct attack each keep their own answer. The preview creates no
        image and recomposes nothing; 200 Motion events in one cell cost
        one calculation.
        """
        import json
        data = {}
        for width, height in ((1280, 720), (1440, 1040)):
            run = {}
            data['%dx%d' % (width, height)] = run
            self._hidden_run(width, height,
                             self._move_preview_driver(run),
                             ('--training-wear', '--training-walk',
                              '--training-npc-walk', '--training-npc-attacks',
                              '--training-hero-reactions',
                              '--training-hero-attacks'))
            self._check_move_preview(run)
        out = os.path.join('runs', 'training-wear-hidden', 'move-preview')
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'hidden-move-preview.json'), 'w',
                  encoding='utf-8') as handle:
            json.dump(data, handle, ensure_ascii=False, indent=1,
                      default=str)

    def _move_preview_driver(self, run):
        def driver(ctx):
            import time as _time
            import tkinter.font as tkfont
            from unittest import mock
            import replay.input_play as _ip
            root = ctx['root']
            training, end, attack, ground = ctx['find'](root)
            root.update()
            training.invoke()
            root.update()
            ui = ctx['captured'][-1]
            ctx['movement'] = ui.movement
            mv = ui.movement
            hint = ui.state['skirmish_lmb_hint']
            view = widget_map_view(root, ui, ground)
            calls = []
            # Every hint update builds its own SkirmishUI instance over the
            # same state dict: the forecast counter patches the CLASS, and
            # the one-entry cache it shares lives in the state.
            import skirmish_ui as _skirmish_module
            real_compute = _skirmish_module.SkirmishUI._compute_move_preview

            def counting(instance, target):
                calls.append(tuple(target))
                return real_compute(instance, target)
            counter = mock.patch.object(
                _skirmish_module.SkirmishUI, '_compute_move_preview',
                counting)
            counter.start()
            self.addCleanup(counter.stop)

            def motion(x, y):
                ctx['send'](ground, '<Motion>', x=x, y=y)
                root.update()

            def leave():
                ctx['send'](ground, '<Leave>')
                root.update()

            def click(x, y):
                ctx['click'](ground, x, y)
                root.update()

            def settle(limit=120):
                stop = _time.monotonic() + limit
                while _time.monotonic() < stop:
                    root.update()
                    if ui.state.get('walk_command') is None:
                        return True
                    _time.sleep(0.002)
                return False

            def widget_point(cell):
                point = view.world_to_widget(
                    (cell[0] * 12 + 6, cell[1] * 9 + 4))
                return int(round(point[0])), int(round(point[1]))

            def row(tag, extra=None):
                text = str(hint.cget('text'))
                font = tkfont.Font(font=hint.cget('font'))
                cache = ui.state.get('move_preview_cache') or {}
                sk = ui.state.get('skirmish') or {}
                out = {
                    'tag': tag, 'text': text, 'width': font.measure(text),
                    'cursor': str(ground.cget('cursor')),
                    'photo': str(ground.cget('image')),
                    'hover': None if ui.state.get('lmb_hover_point') is None
                    else list(ui.state['lmb_hover_point']),
                    'target': (None if cache.get('target') is None
                               else list(cache.get('target'))),
                    'preview': cache.get('result'),
                    'computations': len(calls),
                    'hero_cell': list(mv.current_cell),
                    'hero_float': list(mv.controlled.float_world),
                    'combat_ap': mv.combat.ap if mv.combat else None,
                    'combat_acc': (mv.combat.accumulator
                                   if mv.combat else None),
                    'pool_ap': [v for v in (((sk.get('state') or {}).get(
                        'pools') or {}).get('hero') or ())],
                    'round': sk.get('round'), 'current': sk.get('current'),
                    'camera': list(mv.camera),
                    'label': str(ui.label.cget('text')),
                    'report': (str(ui.state['skirmish_report_label']
                                   .cget('text'))
                               if ui.state.get('skirmish_report_label')
                               is not None else None),
                }
                out.update(extra or {})
                return out

            # -- the forecast before the first click ------------------
            point = view.world_to_widget((834, 778))
            px, py = int(round(point[0])), int(round(point[1]))
            motion(px, py)
            run['first_hover'] = row('hover before the first click')
            # red control: with the forecast switched off the same hover
            # shows the generic line - the test detects its absence
            with mock.patch.object(_skirmish_module.SkirmishUI,
                                   'move_preview', lambda self, target: None):
                ui.refresh()
                root.update()
                run['red_control'] = row('red control without the preview')
            ui.refresh()
            root.update()
            click(px, py)
            # while the walk is pending the order cannot be given: the
            # stale forecast is dropped, not promised
            motion(px + 1, py)
            run['busy_hover'] = row('hover during the walk')
            run['first_settled'] = settle()
            run['first_fact'] = row('after the first walk')

            # -- a next target where a naive model is wrong ----------
            hero = tuple(mv.current_cell)
            pool_ap = ((ui.state['skirmish']['state'].get('pools') or {})
                       .get('hero') or [None, None])[1]
            chosen = None
            for cell in sorted(mv.supported_cells):
                if cell == hero:
                    continue
                if abs(cell[0] - hero[0]) + abs(cell[1] - hero[1]) > 3:
                    continue
                preview = ui.move_preview(cell)
                if (preview is None or not preview['ok']
                        or not preview['reached']):
                    continue
                naive = mv._isolated_copy()
                naive.controlled.float_world = (
                    hero[0] * 12 + 6, hero[1] * 9 + 4)
                if naive.combat is not None:
                    naive.combat.accumulator = 0
                nf = naive.preview_command(
                    cell, int(_time.monotonic() * 1000), ap=pool_ap,
                    max_ap=pool_ap)
                if (not nf['accepted'] or not nf['target_reached']
                        or nf['cost'] != preview['cost']
                        or nf['ap_after'] != preview['left']):
                    chosen = {
                        'cell': list(cell), 'preview': preview,
                        'naive': {'cost': nf['cost'],
                                  'left': nf['ap_after'],
                                  'cell': list(nf['cell']),
                                  'reached': nf['target_reached']}}
                    break
            run['second_target'] = chosen
            self.assertIsNotNone(
                chosen, 'no reachable next target where a zero-remainder '
                'cell-centre start would be wrong')
            sx, sy = widget_point(tuple(chosen['cell']))
            motion(sx, sy)
            run['second_hover'] = row('hover second target')
            click(sx, sy)
            run['second_settled'] = settle()
            run['second_fact'] = row('after the second walk')

            # -- refusals: blocked route and AP shortage --------------
            def visible(cell):
                wx, wy = widget_point(cell)
                return (0 <= wx < ground.winfo_width() and wy < 630)

            blocked = None
            for cell in sorted(mv.route_world.terrain):
                if not visible(cell):
                    continue
                preview = ui.move_preview(cell)
                if preview is not None and not preview['ok']:
                    blocked = {'cell': list(cell), 'preview': preview}
                    motion(*widget_point(cell))
                    blocked['hint'] = row('hover blocked target')
                    break
            run['blocked'] = blocked
            shortage = None
            for cell in sorted(mv.supported_cells):
                if not visible(cell):
                    continue
                preview = ui.move_preview(cell)
                if (preview is not None and preview['ok']
                        and not preview['reached']
                        and preview.get('stop_reason') == 'AP exhausted'):
                    shortage = {'cell': list(cell), 'preview': preview}
                    motion(*widget_point(cell))
                    shortage['hint'] = row('hover AP shortage')
                    break
            run['shortage'] = shortage

            # -- panorama under a stationary pointer -----------------
            motion(px, py)
            before_pan = row('hover before the pan')
            mv.pan_camera(0, -16)
            ui.refresh()
            root.update()
            after_pan = row('hover after the pan')
            mv.pan_camera(0, 16)
            ui.refresh()
            root.update()
            run['pan'] = {'before': before_pan, 'after': after_pan}

            # -- Ilon target, Leave, OFF/ON ---------------------------
            ilon_point = self._lmb_visible_point(ctx, ground, ui)
            motion(*ilon_point)
            run['on_ilon'] = row('hover Ilon')
            leave()
            run['after_leave'] = row('after Leave')
            training.invoke()
            root.update()
            motion(px, py)
            run['off_hover'] = row('hover with training OFF')
            training.invoke()
            root.update()
            motion(px, py)
            run['on_hover'] = row('hover after ON again')

            # -- measurements (no state change) ----------------------
            def target_of(mx, my):
                source = view.widget_to_source(mx, my)
                sx = int(source[0] * view.scale)
                sy = int(source[1] * view.scale)
                wx, wy = mv.screen_to_world(sx, sy)
                return (wx // 12, wy // 9)

            cell = next(cell for cell in sorted(mv.supported_cells)
                        if cell != tuple(mv.current_cell))
            cx, cy = widget_point(cell)
            pair = [cx]
            for dx in (1, -1):
                if target_of(cx + dx, cy) == cell:
                    pair.append(cx + dx)
                    break
            self.assertEqual(len(pair), 2,
                             'no second widget pixel inside one cell')
            calls.clear()
            start = _time.perf_counter()
            for n in range(200):
                motion(pair[n % 2], cy)
            same_cell = {
                'elapsed_ms': (_time.perf_counter() - start) * 1000,
                'computations': len(calls), 'intended': list(cell),
                'points': pair,
                'target': row('200 motions in one cell')['target']}
            crossing = []
            for cell in sorted(mv.supported_cells)[:24]:
                mx, my = widget_point(cell)
                if my >= 630:
                    continue
                crossing.append((mx, my))
            expected = 0
            previous = tuple(same_cell['target'])
            for mx, my in crossing:
                here = target_of(mx, my)
                if here != previous:
                    expected += 1
                previous = here
            calls.clear()
            start = _time.perf_counter()
            for mx, my in crossing:
                motion(mx, my)
            across = {
                'elapsed_ms': (_time.perf_counter() - start) * 1000,
                'computations': len(calls), 'cells': len(crossing),
                'expected': expected}
            # a hint update alone creates no image and composes nothing:
            # the real binding runs with a compose counter and no pump
            import replay.input_play as _ipm
            real_compose = _ipm.compose
            composed = []

            def counting_compose(*a, **k):
                composed.append(1)
                return real_compose(*a, **k)

            fresh = next(c for c in sorted(mv.supported_cells)
                         if c not in [target_of(mx, my)
                                      for mx, my in crossing]
                         and c != tuple(mv.current_cell))
            fx, fy = widget_point(fresh)
            image_before = str(ground.cget('image'))
            photos_before = len(ctx['photo_by_name'])
            label_before = str(ui.label.cget('text'))
            report_before = (str(ui.state['skirmish_report_label']
                                 .cget('text'))
                             if ui.state.get('skirmish_report_label')
                             is not None else None)
            camera_before = tuple(mv.camera)
            with mock.patch.object(_ipm, 'compose', counting_compose):
                ctx['send'](ground, '<Motion>', x=fx, y=fy)
            purity = {
                'image_before': image_before,
                'image_after': str(ground.cget('image')),
                'photos_before': photos_before,
                'photos_after': len(ctx['photo_by_name']),
                'label_before': label_before,
                'label_after': str(ui.label.cget('text')),
                'report_before': report_before,
                'report_after': (str(ui.state['skirmish_report_label']
                                     .cget('text'))
                                 if ui.state.get('skirmish_report_label')
                                 is not None else None),
                'camera_before': list(camera_before),
                'camera_after': list(mv.camera),
                'compositions': len(composed)}
            run['measure'] = {
                'same_cell': same_cell, 'crossing': across,
                'purity': purity}
            # -- a direct attack is never turned into a walk ---------
            hero_before = tuple(mv.current_cell)
            ammo_before = sum(n for _uid, n in
                              ui.state['skirmish']['state']['ammo']['hero'])
            p = self._lmb_visible_point(ctx, ground, ui)
            motion(*p)
            run['attack_hover'] = row('hover Ilon for the attack')
            click(*p)
            run['attack_after'] = row(
                'after the attack click',
                {'hero_cell_before': list(hero_before),
                 'ammo_before': ammo_before,
                 'walk': ui.state.get('walk_command') is not None,
                 'attack_record': ui.state.get('hero_attack') is not None,
                 'ammo_after': sum(
                     n for _uid, n in
                     ui.state['skirmish']['state']['ammo']['hero'])})
        return driver

    def _check_move_preview(self, run):
        first = run['first_hover']
        preview = first['preview']
        self.assertTrue(preview and preview['ok'], first)
        self.assertEqual(preview['target'], (69, 86), first)
        self.assertTrue(preview['reached'], first)
        self.assertEqual(
            first['text'], 'Move (69,86) | cost %d AP | left %d'
            % (preview['cost'], preview['left']), first)
        self.assertNotEqual(first['cursor'], 'crosshair', first)
        # the red control: the generic line instead of the forecast
        red = run['red_control']
        self.assertNotIn('Move (', red['text'])
        self.assertNotEqual(red['text'], first['text'])
        # the executed walk agrees with the forecast exactly
        self.assertTrue(run['first_settled'])
        fact = run['first_fact']
        self.assertEqual(tuple(fact['hero_cell']), tuple(preview['stop_cell']),
                         (preview, fact))
        self.assertEqual(tuple(fact['hero_float']), tuple(preview['float']),
                         (preview, fact))
        self.assertEqual(fact['combat_ap'], preview['left'], (preview, fact))
        self.assertEqual(fact['combat_acc'], preview['accumulator'],
                         (preview, fact))
        self.assertEqual(fact['pool_ap'][1], preview['left'],
                         (preview, {k: fact[k] for k in ('tag','hero_cell','hero_float','combat_ap','combat_acc','pool_ap','text')}))
        # the second target: the forecast differs from the naive model
        second = run['second_target']
        naive, predicted = second['naive'], second['preview']
        self.assertTrue(
            naive['cost'] != predicted['cost']
            or naive['left'] != predicted['left']
            or naive['cell'] != predicted['stop_cell']
            or not naive['reached'], second)
        hover = run['second_hover']
        self.assertEqual(
            hover['text'], 'Move (%d,%d) | cost %d AP | left %d'
            % (second['cell'][0], second['cell'][1],
               predicted['cost'], predicted['left']), hover)
        self.assertTrue(run['second_settled'])
        fact = run['second_fact']
        self.assertEqual(tuple(fact['hero_cell']), tuple(predicted['stop_cell']))
        self.assertEqual(tuple(fact['hero_float']), tuple(predicted['float']))
        self.assertEqual(fact['combat_ap'], predicted['left'])
        self.assertEqual(fact['combat_acc'], predicted['accumulator'])
        # a blocked target is refused with its reason
        blocked = run.get('blocked')
        if blocked is not None:
            self.assertFalse(blocked['preview']['ok'])
            if 'hint' in blocked:
                self.assertIn('refused', blocked['hint']['text'])
                self.assertIn(blocked['preview']['reason'],
                              blocked['hint']['text'])
        shortage = run.get('shortage')
        if shortage is not None:
            self.assertEqual(shortage['preview']['stop_reason'],
                             'AP exhausted')
            if 'hint' in shortage:
                self.assertIn('| stop (', shortage['hint']['text'])
                self.assertIn('AP exhausted', shortage['hint']['text'])
        # the panorama invalidates the cached forecast under the same point
        pan = run['pan']
        self.assertEqual(pan['before']['hover'], pan['after']['hover'])
        self.assertGreater(pan['after']['computations'],
                           pan['before']['computations'])
        self.assertNotEqual(pan['before']['target'], pan['after']['target'])
        # Ilon keeps the shot preview, never a move
        on_ilon = run['on_ilon']
        self.assertTrue(on_ilon['text'].startswith('LMB Ilon'), on_ilon)
        self.assertNotIn('Move (', on_ilon['text'])
        left = run['after_leave']
        self.assertIsNone(left['hover'])
        self.assertNotIn('Move (', left['text'])
        self.assertNotIn('Move (', run['off_hover']['text'])
        self.assertIn('Move (', run['on_hover']['text'])
        # no image is created or recomposed for a preview
        purity = run['measure']['purity']
        self.assertEqual(purity['image_after'], purity['image_before'])
        self.assertEqual(purity['photos_after'], purity['photos_before'])
        self.assertEqual(purity['compositions'], 0)
        self.assertEqual(purity['label_after'], purity['label_before'])
        self.assertEqual(purity['report_after'], purity['report_before'])
        self.assertEqual(purity['camera_after'], purity['camera_before'])
        self.assertNotIn('Move (', run['busy_hover']['text'])
        # 200 Motion events in one cell cost exactly one calculation
        self.assertEqual(run['measure']['same_cell']['computations'], 1,
                         run['measure'])
        self.assertEqual(run['measure']['same_cell']['target'],
                         run['measure']['same_cell']['intended'])
        self.assertEqual(run['measure']['crossing']['computations'],
                         run['measure']['crossing']['expected'],
                         run['measure'])
        # the direct attack stays an attack: no walk, no hero step
        attack = run['attack_after']
        self.assertFalse(attack['walk'], attack)
        self.assertEqual(attack['hero_cell'], attack['hero_cell_before'])
        self.assertTrue(attack['attack_record']
                        or attack['ammo_after'] < attack['ammo_before'],
                        attack)

    def _check_composition(self, entry):
        """The real unscaled composition around the controlled hero."""
        import numpy
        from PIL import Image
        args, kwargs = list(entry['call'][0]), dict(entry['call'][1])
        real = entry['call'][2]
        composition = entry['composition']
        # the frame and the wear presentation's own HAD support point as
        # captured AT the recorded call (the probe below has none and keeps
        # the measured feet convention) - never re-read later from a
        # presentation that may have advanced since
        frame, wear_anchor = entry['wear']
        wear = numpy.asarray(frame)
        kwargs['presentation'] = None
        # The same product composition with a controlled sprite input: a
        # fully transparent sprite gives the background, a 9x9 opaque
        # probe gives the exact feet anchor the renderer uses.
        background = real(
            *args[:2], Image.new('RGBA', (54, 102), (0, 0, 0, 0)), **kwargs)
        probe = real(
            *args[:2], Image.new('RGBA', (9, 9), (255, 0, 255, 255)),
            **kwargs)
        comp = numpy.asarray(composition).astype(int)
        bg = numpy.asarray(background).astype(int)
        pr = numpy.asarray(probe).astype(int)
        ys, xs = numpy.nonzero((pr != bg).any(-1))
        self.assertEqual(len(ys), 81, 'the 9x9 probe must be fully drawn')
        feet_x = int(round((xs.min() + xs.max() + 1) / 2.0))
        feet_y = int(ys.max()) + 1
        height, width = wear.shape[:2]
        oy, ox = feet_y - wear_anchor[1], feet_x - wear_anchor[0]
        alpha = wear[:, :, 3]
        expected = numpy.zeros(comp.shape[:2], bool)
        expected[oy:oy + height, ox:ox + width] = alpha > 0
        drawn = (comp != bg).any(-1)
        # exactly one hero, at the base-rect anchor, never outside it
        self.assertFalse((drawn & ~expected).any(),
                         'drawn outside the wear silhouette')
        exact = alpha == 255
        region = comp[oy:oy + height, ox:ox + width]
        self.assertFalse(((region != wear[:, :, :3].astype(int)).any(-1)
                          & exact).any(), 'wear colour/position mismatch')
        # Every wear-transparent pixel shows the plain background: no old
        # silhouette and no second hero under or beside the wear pose.
        outside = ~expected
        self.assertFalse((comp[outside] != bg[outside]).any(),
                         'a pixel outside the wear silhouette changed')
        entry['pixels'] = {'drawn': int(drawn.sum()),
                           'expected': int(expected.sum()),
                           'feet': [feet_x, feet_y],
                           'base_rect': [ox, oy, width, height]}

    def _check_installed(self, entry):
        """The widget image against the real fit of the composition."""
        import numpy
        from PIL import Image
        image = entry['image']
        expected = entry['composition'].resize(
            image.size, Image.Resampling.NEAREST)
        diff = (numpy.asarray(expected).astype(int)
                != numpy.asarray(image).astype(int)).any(-1)
        view = entry['view']
        point = view.world_to_widget(
            (entry['step']['hero_cell'][0] * 12 + 6,
             entry['step']['hero_cell'][1] * 9 + 4))
        hx = point[0] - view.image_rect[0]
        hy = point[1] - view.image_rect[1]
        box = (int(hx) - 60, int(hy) - 140, int(hx) + 60, int(hy) + 10)
        inside = diff[max(0, box[1]):box[3], max(0, box[0]):box[2]]
        self.assertFalse(inside.any(),
                         'the map around the hero differs from the '
                         'fitted composition')
        entry['fitted'] = {'size': list(image.size),
                           'diff_pixels': int(diff.sum())}


class ViewerLayoutTest(unittest.TestCase):
    """The pure map/panel geometry shared by drawing, markers and clicks."""

    FRAME = (1024, 768)

    def test_plan_layout_side_stacked_and_fit(self):
        from viewer_layout import SIDE_PANEL_WIDTH, plan_layout
        from ui_panel import fit_render_size
        side = plan_layout((1366, 700), self.FRAME)
        self.assertEqual(side['mode'], 'side')
        self.assertEqual(side['panel'], (SIDE_PANEL_WIDTH, 700))
        self.assertEqual(side['map_area'],
                         (1366 - SIDE_PANEL_WIDTH, 700))
        narrow = plan_layout((700, 700), self.FRAME)
        self.assertEqual(narrow['mode'], 'stacked')
        self.assertEqual(narrow['panel'][0], 700)
        self.assertLess(narrow['map_area'][1], 700)
        for plan in (side, narrow):
            # fitted into its area: never upscaled, aspect kept
            self.assertEqual(plan['display_size'],
                             fit_render_size(self.FRAME, plan['map_area']))
            width, height = plan['display_size']
            self.assertAlmostEqual(width / height, 1024 / 768, delta=0.01)
        huge = plan_layout((100000, 100000), self.FRAME)
        self.assertEqual(huge['display_size'], self.FRAME)
        tiny = plan_layout((200, 120), self.FRAME)
        self.assertGreaterEqual(tiny['display_size'][0], 1)
        self.assertGreaterEqual(tiny['display_size'][1], 1)
        with self.assertRaises(ValueError):
            plan_layout((0, 100), self.FRAME)

    def test_displayed_image_rect(self):
        from viewer_layout import displayed_image_rect
        self.assertEqual(displayed_image_rect((100, 80), (60, 40)),
                         (20, 20, 60, 40))
        self.assertEqual(displayed_image_rect((100, 80), (60, 40),
                                              anchor='nw'), (0, 0, 60, 40))
        # a smaller widget clips: the offsets go negative
        self.assertEqual(displayed_image_rect((50, 30), (60, 40)),
                         (-5, -5, 60, 40))
        with self.assertRaises(ValueError):
            displayed_image_rect((10, 10), (5, 5), anchor='se')
        with self.assertRaises(ValueError):
            displayed_image_rect((10, 10), (0, 5))

    def test_map_view_roundtrip_padding_and_scale(self):
        from viewer_layout import MapView
        view = MapView(camera=(176, 294), scale=1,
                       image_rect=(20, 10, 600, 450),
                       fit_scale=(600 / 1024, 450 / 768))
        point = view.world_to_widget((834, 778))
        x, y = view.widget_to_world(int(round(point[0])),
                                   int(round(point[1])))
        self.assertLessEqual(abs(x - 834), 2)
        self.assertLessEqual(abs(y - 778), 2)
        # padding around the image maps to no world point at all
        self.assertIsNone(view.widget_to_world(5, 10))
        self.assertIsNone(view.widget_to_world(30, 5))
        self.assertIsNone(view.widget_to_world(700, 100))
        # render scale keeps the source convention (widget * scale)
        scaled = MapView(camera=(0, 0), scale=2,
                         image_rect=(0, 0, 512, 384))
        self.assertEqual(scaled.widget_to_world(256, 192), (512, 384))
        self.assertIsNone(scaled.widget_to_world(513, 10))
        with self.assertRaises(ValueError):
            MapView(camera=(0, 0), scale=0, image_rect=(0, 0, 1, 1))


class PersonVisibilityMaskTest(unittest.TestCase):
    """The mask is the drawn pixels, by the same order and anchors."""

    def _body(self, actor, frame, world, anchor):
        return {'_sprite': frame, '_pixel_space': True,
                'x': int(world[0]), 'y': int(world[1]),
                '_anchor': tuple(anchor), 'actor': actor}

    def test_order_anchors_and_mirror(self):
        import types
        import numpy as np
        from PIL import Image
        from scene_render import person_visibility_mask
        scene = types.SimpleNamespace(persons=[])
        solid = Image.new('RGBA', (8, 8), (200, 0, 0, 255))
        half = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
        for yy in range(8):
            for xx in range(4):
                half.putpixel((xx, yy), (0, 200, 0, 255))
        # alone: every opaque pixel, placed by the anchor
        mask = person_visibility_mask(
            (100, 100), scene,
            extra_persons=[self._body('t', solid, (50, 50), (7, 7))],
            target_actor='t')
        self.assertEqual(mask.getbbox(), (43, 43, 51, 51))
        # a later body at the SAME y covers it: stable ties
        mask = person_visibility_mask(
            (100, 100), scene,
            extra_persons=[self._body('t', solid, (50, 50), (7, 7)),
                           self._body('f', solid, (50, 50), (7, 7))],
            target_actor='t')
        self.assertEqual(mask.getbbox(), None)
        # the hero enters the list before the extras, so it is BEHIND on a tie
        hero = {'_sprite': solid, 'x': 50, 'y': 50, '_is_player': True,
                '_anchor': (7, 7)}
        mask = person_visibility_mask(
            (100, 100), scene, player=hero,
            extra_persons=[self._body('t', solid, (50, 50), (7, 7))],
            target_actor='t')
        self.assertEqual(mask.getbbox(), (43, 43, 51, 51))
        # a non-central support and an asymmetric (mirrored) cell
        mask = person_visibility_mask(
            (100, 100), scene,
            extra_persons=[self._body('t', half, (50, 50), (0, 0))],
            target_actor='t')
        self.assertEqual(mask.getbbox(), (50, 50, 54, 58))
        # a front body removes exactly its intersection
        cover = Image.new('RGBA', (4, 4), (0, 0, 255, 255))
        mask = person_visibility_mask(
            (100, 100), scene,
            extra_persons=[self._body('t', solid, (50, 50), (7, 7)),
                           self._body('f', cover, (50, 50), (2, 2))],
            target_actor='t')
        target = np.zeros((100, 100), dtype=bool)
        target[43:51, 43:51] = True
        front = np.zeros((100, 100), dtype=bool)
        front[48:52, 48:52] = True
        self.assertEqual(int((np.asarray(mask) > 0).sum()),
                         int((target & ~front).sum()))

if __name__ == '__main__':
    unittest.main()
