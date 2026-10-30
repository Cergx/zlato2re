"""Contracts for bounded Kotar and calculated RL_5 dialogue-keyboard choices."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]
from input_play import (  # noqa: E402
    _calculated_kotar_choice_index_allowed,
    _dialogue_choice_for_digit,
    _dialogue_choice_keyboard_index_allowed,
    _dialogue_digit_key_allowed,
)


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


class DialogueKeyboardChoices(unittest.TestCase):
    def test_digits_select_current_display_rows_without_compressing_unselectable_rows(self):
        page = {
            'display_keys': [0x100, 0x201, 0x202, 0x203],
            'selectable_keys': [0x201, 0x202, 0x203],
        }
        self.assertEqual(_dialogue_choice_for_digit(page, 1), 0x201)
        self.assertEqual(_dialogue_choice_for_digit(page, 2), 0x202)
        self.assertIsNone(_dialogue_choice_for_digit(page, 3))

        page['selectable_keys'] = [0x202, 0x203]
        self.assertIsNone(_dialogue_choice_for_digit(page, 1))
        self.assertEqual(_dialogue_choice_for_digit(page, 2), 0x202)

    def test_digits_fail_closed_for_missing_or_malformed_current_rows(self):
        self.assertIsNone(_dialogue_choice_for_digit(None, 1))
        self.assertIsNone(_dialogue_choice_for_digit({}, 1))
        self.assertIsNone(_dialogue_choice_for_digit(
            {'display_keys': [0x100, 0x201], 'selectable_keys': None}, 1))
        self.assertIsNone(_dialogue_choice_for_digit(
            {'display_keys': [0x100], 'selectable_keys': [0x201]}, 1))
        self.assertIsNone(_dialogue_choice_for_digit(
            {'display_keys': [0x100, 0x201], 'selectable_keys': [0x201]}, True))

    def test_digit_key_requires_unmodified_primary_noneditable_focus(self):
        root = object()
        primary = FocusWidget(root, 'Button')
        for keysym in ('1', '2'):
            for state in (0, 0x02, 0x08, 0x20, 0x0A, 0x28):
                with self.subTest(keysym=keysym, state=state):
                    self.assertTrue(_dialogue_digit_key_allowed(
                        KeyEvent(keysym, state, primary), root))

        for keysym, state in (
                (None, 0), ('', 0), ('3', 0), ('KP_1', 0), ('!', 1),
                ('1', 1), ('2', 4), ('1', 0x10), ('2', 0x40),
                ('1', None)):
            with self.subTest(keysym=keysym, state=state):
                self.assertFalse(_dialogue_digit_key_allowed(
                    KeyEvent(keysym, state, primary), root))

        for widget in (
                FocusWidget(root, 'Entry'), FocusWidget(root, 'TEntry'),
                FocusWidget(root, 'Text'), FocusWidget(object(), 'Button'),
                None,
        ):
            with self.subTest(widget=widget):
                self.assertFalse(_dialogue_digit_key_allowed(
                    KeyEvent('1', 0, widget), root))

    def test_calculated_kotar_choice_indexes_match_existing_callback_contract(self):
        for index in (0, 1, 2, 3, 4, 5):
            self.assertTrue(_calculated_kotar_choice_index_allowed(
                index, 'initial'))
        self.assertTrue(_calculated_kotar_choice_index_allowed(
            'retained_repeat', 'retained_repeat'))
        self.assertTrue(_calculated_kotar_choice_index_allowed(
            'calculated_farewell', 'initial'))
        self.assertFalse(_calculated_kotar_choice_index_allowed(
            'retained_repeat', 'initial'))
        self.assertFalse(_calculated_kotar_choice_index_allowed(
            'calculated_farewell', 'retained_repeat'))
        self.assertFalse(_calculated_kotar_choice_index_allowed(
            'zemfira_initial', 'initial'))

    def test_keyboard_index_admits_only_the_current_rl5_page(self):
        self.assertTrue(_dialogue_choice_keyboard_index_allowed(
            'RL_5', 'zemfira_initial', None))
        self.assertFalse(_dialogue_choice_keyboard_index_allowed(
            'RL_5', 0, 'initial'))
        self.assertFalse(_dialogue_choice_keyboard_index_allowed(
            'RL_5', 'retained_repeat', 'retained_repeat'))
        self.assertFalse(_dialogue_choice_keyboard_index_allowed(
            'L1_3', 'zemfira_initial', 'initial'))
        self.assertFalse(_dialogue_choice_keyboard_index_allowed(
            'l2_1', 'zemfira_initial', None))
        self.assertFalse(_dialogue_choice_keyboard_index_allowed(
            None, 'zemfira_initial', None))


if __name__ == '__main__':
    unittest.main(verbosity=2)
