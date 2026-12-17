"""The Viewer skirmish controller through its registered callbacks.

The Viewer buttons and the Canvas ground click invoke exactly these
SkirmishUI methods (replay/skirmish_ui.py). The tests use a recording test
UI instead of Tk: a label and the training button that record every
configure() text, so the assertions read the same readout a player would.
The real Tk window is not opened (attended gate).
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
RL5_SAVE = FIXTURES / 'rl5-viewer-slot1.sav'
VERIFIED_SAVE = FIXTURES / 'ilon-turn-slot1.sav'
OTHER_SAVE = FIXTURES / 'door-l1_3-slot.sav'


class _Label:
    def __init__(self):
        self.texts = []

    def configure(self, **kwargs):
        self.texts.append(kwargs.get('text'))

    @property
    def text(self):
        return self.texts[-1] if self.texts else ''


class _Button(_Label):
    pass


class SkirmishUIControllerTest(unittest.TestCase):
    def _ui(self, save=RL5_SAVE, movement=None):
        from replay.ground_movement import GroundMovement
        from replay.input_play import read_save_state
        from replay.skirmish_ui import SkirmishUI
        self.state = read_save_state(save)
        self.movement = movement or GroundMovement(use_native_occupancy=True)
        self.label = _Label()
        self.button = _Button()
        self.refreshes = []
        return SkirmishUI(self.state, self.movement, label=self.label,
                          training_button=self.button,
                          refresh=lambda: self.refreshes.append(1))

    def _screen_of(self, cell):
        world = (cell[0] * 12 + 6, cell[1] * 9 + 4)
        return (world[0] - self.movement.camera[0],
                world[1] - self.movement.camera[1])

    def test_training_on_binds_the_battle_before_the_first_click(self):
        from replay.input_play import skirmish_owns_ground
        ui = self._ui()
        self.assertTrue(ui.toggle_training())
        self.assertEqual(self.button.text, 'Training skirmish: ON (PORT_ONLY)')
        sk = self.state['skirmish']
        self.assertIsNotNone(sk)
        # the same object the markers and the ground routing read
        self.assertEqual([m['label'] for m in ui.markers()],
                         ['ilon marker (PORT_ONLY)',
                          'zem marker (PORT_ONLY)'])
        self.assertTrue(skirmish_owns_ground(self.state, self.movement))
        self.assertIn('ilon (73, 78)', self.label.text)
        self.assertTrue(self.refreshes)

    def test_training_on_refusal_keeps_flag_and_button_off(self):
        from replay.ground_movement import GroundMovement
        from replay.skirmish_ui import SkirmishUI
        self.state = {}
        self.button = _Button()
        self.label = _Label()
        ui = SkirmishUI(self.state, GroundMovement(use_native_occupancy=True),
                        label=self.label, training_button=self.button)
        self.assertFalse(ui.toggle_training())
        self.assertFalse(self.state.get('skirmish_training'))
        self.assertIsNone(self.state['skirmish'])
        self.assertEqual(self.button.text, 'Training skirmish: off')
        self.assertIn('load a save slot first', self.label.text)

    def test_training_on_refuses_the_incompatible_save_and_map(self):
        ui = self._ui(VERIFIED_SAVE)  # 52ab: participants outside the patch
        self.assertFalse(ui.toggle_training())
        self.assertFalse(self.state.get('skirmish_training'))
        self.assertIsNone(self.state['skirmish'])
        self.assertIn('outside the captured occupancy patch', self.label.text)
        ui = self._ui(OTHER_SAVE)  # L1_3: no ranged weapon
        self.assertFalse(ui.toggle_training())
        self.assertIn('no ranged weapon', self.label.text)

    def test_training_off_drops_markers_and_bindings(self):
        from replay.input_play import skirmish_owns_ground
        ui = self._ui()
        ui.toggle_training()
        ui.toggle_training()  # OFF
        self.assertIsNone(self.state['skirmish'])
        self.assertFalse(self.state['skirmish_training'])
        self.assertEqual(ui.markers(), ())
        self.assertFalse(skirmish_owns_ground(self.state, self.movement))
        self.assertEqual(self.button.text, 'Training skirmish: off')

    def test_on_again_and_reload_build_fresh_state(self):
        ui = self._ui()
        ui.toggle_training()
        first = self.state['skirmish']
        ui.move(*self._screen_of((69, 86)), now_ms=0)
        ui.end_turn()
        self.assertIn('npc_movement', first)
        ui.toggle_training()  # OFF
        ui.toggle_training()  # ON again
        second = self.state['skirmish']
        self.assertIsNot(second, first)
        self.assertNotIn('npc_movement', second)
        self.assertEqual(second['state']['pools']['ilon'], [0, 20])
        self.assertEqual(second['state']['positions']['ilon'], (73, 78))
        # reload: the load callback assigns a parsed save and drops the battle
        from replay.input_play import read_save_state
        self.state.update(read_save_state(RL5_SAVE))
        self.state['skirmish'] = None
        ui.ensure()
        third = self.state['skirmish']
        self.assertEqual(third['state']['positions']['ilon'], (73, 78))
        self.assertEqual(third['state']['pools']['ilon'], [0, 20])

    def test_ground_click_and_end_turn_share_the_displayed_battle_and_redraw(self):
        ui = self._ui()
        ui.toggle_training()
        sk = self.state['skirmish']
        self.refreshes.clear()
        ui.move(*self._screen_of((69, 86)), now_ms=0)
        self.assertIs(self.state['skirmish'], sk)
        self.assertEqual(sk['state']['positions']['hero'], (69, 86))
        self.assertTrue(self.refreshes)  # a redraw after the click
        self.refreshes.clear()
        ui.end_turn()
        self.assertIs(self.state['skirmish'], sk)
        self.assertTrue(self.refreshes)  # a redraw after End turn, no extra input
        self.assertIn('ilon approached hero', self.label.text)
        self.assertIn('stopped=in-range', self.label.text)
        self.assertEqual(sk['state']['positions']['ilon'], (73, 81))
        # the shared arrangement shows the NPC's executed cell
        self.assertEqual({cell for cell, occupant
                          in self.movement.route_world.occupancy.items()
                          if occupant == 3},
                         {(73 + dx, 81 + dy)
                          for dx in (-1, 0, 1) for dy in (-1, 0, 1)})

    def test_second_turn_restores_ap_without_a_repeat_approach(self):
        ui = self._ui()
        ui.toggle_training()
        ui.move(*self._screen_of((69, 86)), now_ms=0)
        ui.end_turn()
        ui.end_turn()
        self.assertNotIn('ilon approached', self.label.text)
        self.assertIn('Skirmish r3 turn=hero', self.label.text)

    def test_marker_labels_do_not_cover_other_participants(self):
        # Rendered from the real drawing: each marker's label ink (outside
        # its crosshair) must not sit on another participant's centre.
        from PIL import Image, ImageDraw
        from replay.input_play import draw_target_markers
        ui = self._ui()
        ui.toggle_training()
        for stage in ('initial', 'after approach'):
            if stage != 'initial':
                ui.move(*self._screen_of((69, 86)), now_ms=0)
                ui.end_turn()
            markers = ui.markers()
            centres = [m['world_position'] for m in markers]
            centres.append(self.movement.controlled.world_position)
            for marker in markers:
                x, y = marker['world_position']
                radius = marker['hit_radius']
                size = (x + 220, y + 40)
                img = Image.new('RGB', size)
                draw_target_markers(ImageDraw.Draw(img), [dict(marker)])
                ink = [(px, py)
                       for px in range(size[0]) for py in range(size[1])
                       if img.getpixel((px, py)) != (0, 0, 0)
                       and not (x - radius <= px <= x + radius
                                and y - radius <= py <= y + radius)]
                self.assertTrue(ink, stage)  # the label really drew
                for other in centres:
                    if other == (x, y):
                        continue
                    self.assertNotIn(other, ink,
                                     (stage, marker['label'], other))

    # -- AP agreement and training isolation (red first) -------------
    def _label_field(self, pattern):
        import re
        found = re.search(pattern, self.label.text)
        self.assertIsNotNone(found, self.label.text)
        return int(found.group(1))

    def _ap_sources(self):
        sk = self.state['skirmish']
        st = sk['state']
        combat = self.movement.combat
        cast = self.state['saved_cast']
        return {'model': st['pools']['hero'][1],
                'executor_ap': combat.ap if combat else None,
                'executor_max': combat.max_ap if combat else None,
                'saved_cast': cast[0][2] if cast else None,
                'label': self._label_field(r'AP (-?\d+)')}

    def test_turn_ap_covers_the_hero_and_every_ap_source_agrees(self):
        ui = self._ui()
        ui.toggle_training()
        sk = self.state['skirmish']
        loaded_ap = self.state['saved_cast'][0][2]
        # a partial turn_ap silently skipped the hero's turn begin
        self.assertEqual(sk['state']['turn_ap'],
                         {'hero': loaded_ap, 'ilon': 20})
        ui.move(*self._screen_of((69, 86)), now_ms=0)
        sources = self._ap_sources()
        ap = {key: value for key, value in sources.items()
              if key != 'executor_max'}
        self.assertEqual(len(set(ap.values())), 1, sources)
        ui.end_turn()
        self.assertEqual(sk['round'], 2)
        sources = self._ap_sources()
        self.assertEqual(sources['model'], sk['state']['turn_ap']['hero'])
        ap = {key: value for key, value in sources.items()
              if key != 'executor_max'}
        self.assertEqual(len(set(ap.values())), 1, sources)
        self.assertEqual(sources['executor_max'], sk['state']['turn_ap']['hero'])
        # the next command spends from the agreed reserve, once
        before = sources['model']
        ui.move(*self._screen_of((73, 86)), now_ms=1000)
        after = self._ap_sources()
        self.assertLess(after['model'], before)
        ap = {key: value for key, value in after.items()
              if key != 'executor_max'}
        self.assertEqual(len(set(ap.values())), 1, after)

    def _bound_ap(self):
        # current reserve from every source that is bound; the executor
        # has no AP state before its first movement command
        return {k: v for k, v in self._ap_sources().items()
                if k != 'executor_max' and v is not None}

    def test_attack_and_move_share_one_reserve_in_any_order(self):
        ui = self._ui()
        ui.toggle_training()
        ui.attack()
        after_attack = self._bound_ap()
        self.assertEqual(len(set(after_attack.values())), 1, after_attack)
        ui.move(*self._screen_of((73, 86)), now_ms=0)
        after_move = self._bound_ap()
        self.assertEqual(len(set(after_move.values())), 1, after_move)
        self.assertLess(after_move['model'], after_attack['model'])
        ui.attack()  # attack after the move: the executor follows too
        after_second = self._bound_ap()
        self.assertEqual(len(set(after_second.values())), 1, after_second)
        self.assertLess(after_second['model'], after_move['model'])

    def test_off_restores_the_pre_training_state_exactly(self):
        ui = self._ui()
        hero = self.movement.controlled
        before = {'cast': self.state['saved_cast'],
                  'world': hero.world_position,
                  'float': hero.float_world,
                  'cell': self.movement.current_cell,
                  'heading': self.movement.heading,
                  'route': self.movement.route,
                  'combat': self.movement.combat}
        self.assertIsNone(before['combat'])
        ui.toggle_training()
        ui.move(*self._screen_of((69, 86)), now_ms=0)
        ui.end_turn()
        self.assertNotEqual(self.state['saved_cast'], before['cast'])
        ui.toggle_training()  # OFF
        self.assertFalse(self.state['skirmish_training'])
        self.assertIsNone(self.state['skirmish'])
        self.assertEqual(self.state['saved_cast'], before['cast'])
        self.assertEqual(hero.world_position, before['world'])
        self.assertEqual(hero.float_world, before['float'])
        self.assertEqual(self.movement.current_cell, before['cell'])
        self.assertEqual(self.movement.heading, before['heading'])
        self.assertEqual(self.movement.route, before['route'])
        self.assertIs(self.movement.combat, before['combat'])
        self.assertEqual(tuple(ui.markers()), ())
        self.assertEqual(self.button.text, 'Training skirmish: off')
        # ON again builds from the restored save, not from the training's end
        ui.toggle_training()
        sk = self.state['skirmish']
        self.assertEqual(sk['round'], 1)
        self.assertEqual(sk['state']['positions']['ilon'], (73, 78))
        self.assertEqual(sk['state']['life']['hero'],
                         self.state['saved_cast'][0][0])

    def test_peaceful_movement_before_training_is_kept(self):
        ui = self._ui()
        here = self.movement.current_cell
        target = next(cell for cell in sorted(self.movement.supported_cells)
                      if cell != here
                      and self.movement.command_cell(cell, 0))
        now = 0
        while self.movement.moving or self.movement.turning:
            now += 16
            self.movement.advance(now)
        peaceful = {'world': self.movement.controlled.world_position,
                    'float': self.movement.controlled.float_world,
                    'cell': self.movement.current_cell,
                    'route': self.movement.route,
                    'combat': self.movement.combat}
        self.assertNotEqual(peaceful['cell'], here)
        ui.toggle_training()
        ui.move(*self._screen_of((69, 86)), now_ms=now + 1000)
        ui.end_turn()
        ui.toggle_training()
        self.assertEqual(self.movement.controlled.world_position,
                         peaceful['world'])
        self.assertEqual(self.movement.controlled.float_world,
                         peaceful['float'])
        self.assertEqual(self.movement.current_cell, peaceful['cell'])
        self.assertEqual(self.movement.route, peaceful['route'])
        self.assertIs(self.movement.combat, peaceful['combat'])

    def test_new_save_discards_the_snapshot_without_restoring_it(self):
        ui = self._ui()
        self.assertEqual(self.state['saved_cast'][0][2], 38)
        ui.toggle_training()
        ui.move(*self._screen_of((69, 86)), now_ms=0)
        # the load callback replaces the save's entries first
        new_cast = ((77, 40, 25),) + tuple(self.state['saved_cast'][1:])
        self.state['saved_cast'] = new_cast
        ui.discard('Save loaded: training discarded')
        self.assertFalse(self.state['skirmish_training'])
        self.assertIsNone(self.state.get('skirmish_training_snapshot'))
        self.assertIsNone(self.state['skirmish'])
        self.assertEqual(self.state['saved_cast'], new_cast)
        self.assertEqual(self.button.text, 'Training skirmish: off')

    def test_ordinary_battle_blocks_training_without_state_loss(self):
        ui = self._ui()
        sk = ui.ensure()
        self.assertIsNotNone(sk)
        cast = self.state['saved_cast']
        self.assertFalse(ui.toggle_training())
        self.assertFalse(self.state.get('skirmish_training'))
        self.assertIs(self.state['skirmish'], sk)
        self.assertEqual(self.state['saved_cast'], cast)
        self.assertIn('ordinary battle', self.label.text)

    def test_hero_death_during_training_restores_and_turns_off(self):
        from replay.combat_sim import set_life
        ui = self._ui()
        cast = self.state['saved_cast']
        ui.toggle_training()
        sk = self.state['skirmish']
        set_life(sk['state'], 'hero', 0)
        ui.finish(sk, [])
        self.assertFalse(self.state['skirmish_training'])
        self.assertIsNone(self.state['skirmish'])
        self.assertEqual(self.state['saved_cast'], cast)
        self.assertEqual(self.button.text, 'Training skirmish: off')
        self.assertIn('hero down', self.label.text)

    def test_off_restores_an_active_route_and_the_occupancy(self):
        ui = self._ui()
        here = self.movement.current_cell
        target = next(cell for cell in sorted(self.movement.supported_cells)
                      if cell != here
                      and self.movement.command_cell(cell, 0))
        now = 0
        while not self.movement.route:
            now += 16
            self.movement.advance(now)
            if now > 5000:
                self.fail('the peaceful route never started')
        self.movement.advance(now + 16)  # one tick in: route active
        peaceful = {'route': self.movement.route,
                    'index': self.movement.route_index,
                    'moving': self.moving_or_turning(),
                    'float': self.movement.controlled.float_world,
                    'occupancy': dict(self.movement.route_world.occupancy)}
        ui.toggle_training()
        ui.move(*self._screen_of((69, 86)), now_ms=now + 1000)
        ui.end_turn()
        ui.toggle_training()
        self.assertEqual(self.movement.route, peaceful['route'])
        self.assertEqual(self.movement.route_index, peaceful['index'])
        self.assertEqual(self.moving_or_turning(), peaceful['moving'])
        self.assertEqual(self.movement.controlled.float_world,
                         peaceful['float'])
        self.assertEqual(dict(self.movement.route_world.occupancy),
                         peaceful['occupancy'])

    def moving_or_turning(self):
        return (self.movement.moving, self.movement.turning,
                self.movement.destination)

    def test_off_keeps_the_wallet_and_worn_records(self):
        ui = self._ui()
        wallet = self.state['saved_wallet']
        worn = self.state['saved_worn']
        ui.toggle_training()
        ui.move(*self._screen_of((69, 86)), now_ms=0)
        ui.end_turn()
        ui.toggle_training()
        self.assertIs(self.state['saved_wallet'], wallet)
        self.assertIs(self.state['saved_worn'], worn)

    def test_callback_error_is_shown_and_raised(self):
        ui = self._ui()
        ui.toggle_training()
        # a participant cell outside the patch makes the occupancy sync fail
        self.state['skirmish']['state']['positions']['ilon'] = (60, 60)
        with self.assertRaises(Exception):
            ui.end_turn()
        self.assertIn('Skirmish end_turn error', self.label.text)


if __name__ == '__main__':
    unittest.main()
