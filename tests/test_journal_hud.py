"""Consumer-visible contract for source-pinned GPanel HUD actions."""
import os
import struct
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
from input_play import (_inventory_hud_action_allowed,
                        _inventory_hud_source_available,
                        _journal_hud_action_allowed,
                        _journal_keyboard_action_allowed)  # noqa: E402
from pak_reader import Pak  # noqa: E402
from ui_panel import (fit_render_size, gpanel_inventory_control,
                      gpanel_journal_control, gpanel_journal_hint_text,
                      image_point_to_frame, rect_of, scaled_point_in_rect)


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

    def test_inventory_control_is_source_pinned_and_maps_at_both_scales(self):
        control = gpanel_inventory_control(
            Pak(os.path.join(BASE, 'scripts.pak')))
        self.assertIsNotNone(control)
        self.assertEqual(control['OBJECT_ID'], '1')
        self.assertEqual(control['OBJECT_TYPE'], 'GUI_SIMPLE_BUTTON')
        self.assertEqual(control['OBJECT_VISIBLE'], 'TRUE')
        self.assertEqual(control['OBJECT_ENABLED'], 'TRUE')
        rect = rect_of(control)
        self.assertEqual(rect, (12, 639, 63, 21))
        self.assertEqual(control['IMAGE_PRESSED'],
                         'engineres\\gpanel\\but1')
        self.assertEqual(control['PLAY_ON_CLICK'],
                         'sounds\\ui\\panel\\inventory')

        scale1 = fit_render_size((4176, 3132), (1024, 768), render_scale=1)
        scale2 = fit_render_size((2088, 1566), (1024, 768), render_scale=2)
        self.assertEqual(scale1, (1024, 768))
        self.assertEqual(scale2, (512, 384))
        self.assertTrue(scaled_point_in_rect(rect, 43, 649, scale1))
        self.assertTrue(scaled_point_in_rect(rect, 21, 324, scale2))
        image_rect = (13, 17, *scale2)
        point = image_point_to_frame(image_rect, 34, 341)
        self.assertEqual(point, (21, 324))
        self.assertTrue(scaled_point_in_rect(
            rect, point[0], point[1], scale2))
        self.assertFalse(scaled_point_in_rect(rect, 0, 0, scale2))

    def test_inventory_action_requires_source_owner_and_live_scene(self):
        base = {
            'done': False,
            'scene_changed': False,
            'walking': False,
            'current_person_owner': object(),
        }
        self.assertTrue(_inventory_hud_action_allowed('l1_3', base, True))
        # The same hit must remain able to close the visible consumer.
        self.assertTrue(_inventory_hud_action_allowed(
            'l1_3', dict(base, inventory_visible=True), True))
        self.assertFalse(_inventory_hud_action_allowed('l1_3', base, False))
        self.assertFalse(_inventory_hud_action_allowed('l3_1', base, True))
        for state in (
                dict(base, done=True),
                dict(base, scene_changed=True),
                dict(base, walking=True),
                dict(base, current_person_owner=None)):
            with self.subTest(state=state):
                self.assertFalse(
                    _inventory_hud_action_allowed('l1_3', state, True))

    def test_inventory_control_fails_closed_on_resource_drift_and_duplicates(
            self):
        def record(left=12):
            return (
                b'OBJECT_START\n'
                b'OBJECT_ID 1\n'
                b'OBJECT_TYPE GUI_SIMPLE_BUTTON\n'
                b'OBJECT_VISIBLE TRUE\n'
                b'OBJECT_ENABLED TRUE\n'
                + ('OBJECT_LEFT %d\n' % left).encode('ascii')
                + b'OBJECT_TOP 639\n'
                + b'OBJECT_WIDTH 63\n'
                + b'OBJECT_HEIGHT 21\n'
                + b'OBJECT_END\n')

        class Scripts:
            def __init__(self, payload):
                self.payload = payload

            def read(self, member):
                if member != 'scripts\\ui\\gpanel_new.scr':
                    raise KeyError(member)
                return self.payload

        self.assertIsNone(gpanel_inventory_control(Scripts(record(left=13))))
        self.assertIsNone(gpanel_inventory_control(
            Scripts(record() + record())))


    def test_inventory_source_refusal_is_refreshed_and_same_path_recovers(self):
        source = Pak(os.path.join(BASE, 'scripts.pak'))
        original_read = Pak.read
        member = r'scripts\ui\gpanel_new.scr'
        readers = []
        refusal = {'active': True}

        def controlled_read(instance, name):
            if name == member:
                readers.append(instance)
                if refusal['active']:
                    raise KeyError(name)
            return original_read(instance, name)

        Pak.read = controlled_read
        try:
            expected_rect = (12, 639, 63, 21)
            self.assertFalse(
                _inventory_hud_source_available(source, expected_rect))
            self.assertEqual(len(readers), 1)
            refusal['active'] = False
            self.assertTrue(
                _inventory_hud_source_available(source, expected_rect))
            self.assertEqual(len(readers), 2)
            for reader in readers:
                self.assertIsNot(reader, source)
                self.assertEqual(
                    os.path.abspath(reader.path),
                    os.path.abspath(source.path))
        finally:
            Pak.read = original_read
        self.assertIs(Pak.read, original_read)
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

    def test_journal_hint_requires_one_exact_native_sdb_record(self):
        class HintSource:
            def __init__(self, payload):
                self.payload = payload
                self.members = []

            def read(self, member):
                self.members.append(member)
                return self.payload

        def sdb_payload(*records):
            result = bytearray(b'SDB ')
            for key, text in records:
                encoded = text.encode('cp1251')
                result.extend(struct.pack('<II', key, len(encoded)))
                result.extend(encoded)
            return bytes(result)

        source = HintSource(sdb_payload((0x0d, 'Журнал [J]')))
        self.assertEqual(gpanel_journal_hint_text(source), 'Журнал [J]')
        self.assertEqual(source.members, ['sdb\\hints.sdb'])
        self.assertIsNone(gpanel_journal_hint_text(
            HintSource(sdb_payload((0x0c, 'Журнал [J]')))))
        self.assertIsNone(gpanel_journal_hint_text(
            HintSource(sdb_payload(
                (0x0d, 'Журнал [J]'), (0x0d, 'Другой текст')))))
        self.assertIsNone(gpanel_journal_hint_text(
            HintSource(b'SDB \\x0d\\x00')))

        class MissingSource:
            def read(self, _member):
                raise KeyError('sdb\\hints.sdb')

        self.assertIsNone(gpanel_journal_hint_text(MissingSource()))
        archive = Pak(os.path.join(BASE, 'sdb.pak'))
        self.assertEqual(gpanel_journal_hint_text(archive), 'Журнал [J]')



    def test_journal_hit_uses_fitted_photo_rect_at_both_display_scales(self):
        rect = (869, 637, 66, 23)
        scale1_size = fit_render_size(
            (4176, 3132), (1024, 768), render_scale=1)
        scale2_size = fit_render_size(
            (2088, 1566), (1024, 768), render_scale=2)
        self.assertEqual(scale1_size, (1024, 768))
        self.assertEqual(scale2_size, (512, 384))
        self.assertTrue(scaled_point_in_rect(
            rect, 902, 648, scale1_size))
        self.assertTrue(scaled_point_in_rect(
            rect, 451, 324, scale2_size))

        # The hit map uses the actual photo rectangle inside the widget.
        image_rect = (13, 17, *scale2_size)
        point = image_point_to_frame(image_rect, 464, 341)
        self.assertEqual(point, (451, 324))
        self.assertTrue(scaled_point_in_rect(
            rect, point[0], point[1], scale2_size))
        self.assertFalse(scaled_point_in_rect(
            rect, 434, 324, scale2_size))
        self.assertIsNone(image_point_to_frame(image_rect, 12, 341))
        self.assertIsNone(image_point_to_frame(image_rect, 464, 16))

        self.assertEqual(
            fit_render_size((4176, 3132), (800, 600)), (800, 600))
        with self.assertRaises(ValueError):
            fit_render_size((4176, 3132), (0, 0))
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


    def test_journal_keyboard_requires_unmodified_primary_focus(self):
        class FocusWidget:
            def __init__(self, top, widget_class):
                self.top = top
                self.widget_class = widget_class

            def winfo_toplevel(self):
                return self.top

            def winfo_class(self):
                return self.widget_class

        class KeyEvent:
            def __init__(self, keysym, state, widget):
                self.keysym = keysym
                self.state = state
                self.widget = widget

        root = object()
        primary_focus = FocusWidget(root, 'Frame')
        for keysym, state in (
                ('j', 0), ('J', 0), ('J', 0x02),
                ('j', 0x08), ('j', 0x20), ('j', 0x0A), ('j', 0x28)):
            with self.subTest(keysym=keysym, state=state):
                self.assertTrue(_journal_keyboard_action_allowed(
                    KeyEvent(keysym, state, primary_focus), root, True))

        self.assertFalse(_journal_keyboard_action_allowed(
            KeyEvent('j', 0, primary_focus), root, False))

        for keysym, state in (
                (None, 0), ('', 0), ('k', 0), ('j', 1), ('J', 1),
                ('j', 4), ('j', 0x10), ('j', 0x40), ('j', 0x80),
                ('j', 0x100), ('j', None)):
            with self.subTest(keysym=keysym, state=state):
                self.assertFalse(_journal_keyboard_action_allowed(
                    KeyEvent(keysym, state, primary_focus), root, True))

        refused_focuses = (
            FocusWidget(root, 'Entry'),
            FocusWidget(root, 'TEntry'),
            FocusWidget(object(), 'Frame'),
            None,
        )
        for widget in refused_focuses:
            with self.subTest(widget=widget):
                self.assertFalse(_journal_keyboard_action_allowed(
                    KeyEvent('j', 0, widget), root, True))

if __name__ == '__main__':
    unittest.main(verbosity=2)
