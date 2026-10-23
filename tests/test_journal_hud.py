"""Consumer-visible contract for the one runtime-confirmed HUD Journal action."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPLAY = os.path.join(ROOT, 'replay')
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if REPLAY not in sys.path:
    sys.path.insert(0, REPLAY)

from automation.host_paths import resolve_host_path  # noqa: E402
from input_play import _journal_hud_action_allowed  # noqa: E402
from pak_reader import Pak  # noqa: E402
from ui_panel import (gpanel_journal_control, rect_of,
                      scaled_point_in_rect)


BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))


class JournalHudContract(unittest.TestCase):
    def test_runtime_confirmed_control_uses_exact_live_gpanel_object(self):
        control = gpanel_journal_control(Pak(os.path.join(BASE, 'scripts.pak')))
        self.assertIsNotNone(control)
        self.assertEqual(control['OBJECT_ID'], '5')
        self.assertEqual(control['OBJECT_TYPE'], 'GUI_SIMPLE_BUTTON')
        self.assertEqual(control['OBJECT_VISIBLE'], 'TRUE')
        self.assertEqual(control['OBJECT_ENABLED'], 'TRUE')
        self.assertEqual(rect_of(control), (869, 637, 66, 23))
        self.assertEqual(control['IMAGE_PRESSED'], 'engineres\\gpanel\\newbut1')
        self.assertEqual(control['PLAY_ON_CLICK'], 'sounds\\ui\\panel\\journal')

    def test_resource_drift_fails_closed(self):
        class DriftedScripts:
            def read(self, member):
                if member != 'scripts\\ui\\gpanel_new.scr':
                    raise KeyError(member)
                return (
                    b'OBJECT_START\n'
                    b'OBJECT_ID 5\n'
                    b'OBJECT_TYPE GUI_SIMPLE_BUTTON\n'
                    b'OBJECT_VISIBLE TRUE\n'
                    b'OBJECT_ENABLED TRUE\n'
                    b'OBJECT_LEFT 870\n'
                    b'OBJECT_TOP 637\n'
                    b'OBJECT_WIDTH 66\n'
                    b'OBJECT_HEIGHT 23\n'
                    b'IMAGE_PRESSED "engineres\\\\gpanel\\\\newbut1"\n'
                    b'PLAY_ON_CLICK "sounds\\\\ui\\\\panel\\\\journal"\n'
                    b'OBJECT_END\n')

        self.assertIsNone(gpanel_journal_control(DriftedScripts()))


    def test_pointer_hit_maps_rendered_frame_at_both_display_scales(self):
        rect = (869, 637, 66, 23)
        self.assertTrue(scaled_point_in_rect(
            rect, 902, 648, (1024, 768)))
        self.assertFalse(scaled_point_in_rect(
            rect, 868, 648, (1024, 768)))
        self.assertFalse(scaled_point_in_rect(
            rect, 935, 648, (1024, 768)))
        # The actual L1_3 render is 1924x910 before display scaling.
        self.assertTrue(scaled_point_in_rect(
            rect, 1694, 768, (1924, 910)))
        self.assertFalse(scaled_point_in_rect(
            rect, 1630, 768, (1924, 910)))
        self.assertFalse(scaled_point_in_rect(
            rect, 1757, 768, (1924, 910)))
        # Scale 2 displays the same frame as 962x455.
        self.assertTrue(scaled_point_in_rect(
            rect, 847, 384, (962, 455)))
        with self.assertRaises(ValueError):
            scaled_point_in_rect(rect, 451, 324, (0, 0))



    def test_journal_action_requires_supported_live_closed_session(self):
        base = {
            'current_quests': object(),
            'current_diary': object(),
            'done': False,
            'scene_changed': False,
            'walking': False,
            'inventory_visible': False,
            'dialogue_page': None,
            'dialogue_page_kind': None,
            'dialogue_index': None,
        }
        self.assertTrue(_journal_hud_action_allowed('l1_3', base, True, False))
        # Raising the already-open journal is allowed; it is not a competing window.
        reopened = dict(base, quest_window=object())
        self.assertTrue(_journal_hud_action_allowed('l1_3', reopened, True, False))

        blocked_states = (
            dict(base, current_quests=None),
            dict(base, current_diary=None),
            dict(base, done=True),
            dict(base, scene_changed=True),
            dict(base, walking=True),
            dict(base, inventory_visible=True),
            dict(base, dialogue_page=object()),
            dict(base, dialogue_page_kind='calculated'),
            dict(base, dialogue_index=0),
        )
        for state in blocked_states:
            with self.subTest(state=state):
                self.assertFalse(
                    _journal_hud_action_allowed('l1_3', state, True, False))
        self.assertFalse(_journal_hud_action_allowed('l3_1', base, True, False))
        self.assertFalse(_journal_hud_action_allowed('l1_3', base, False, False))
        self.assertFalse(_journal_hud_action_allowed('l1_3', base, True, True))


if __name__ == '__main__':
    unittest.main(verbosity=2)
