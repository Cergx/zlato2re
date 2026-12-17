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
        self.assertFalse(self.state['skirmish_training'])
        self.assertIsNone(self.state['skirmish'])
        self.assertEqual(self.button.text, 'Training skirmish: off')
        self.assertIn('load a save slot first', self.label.text)

    def test_training_on_refuses_the_incompatible_save_and_map(self):
        ui = self._ui(VERIFIED_SAVE)  # 52ab: participants outside the patch
        self.assertFalse(ui.toggle_training())
        self.assertFalse(self.state['skirmish_training'])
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
