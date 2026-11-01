"""The native '%%' token expansion and its fail-closed boundaries.

The contract is the Server.dll dialogue server's own: a token starts at the
marker '%%', its name ends at the first whitespace, the 'HeroName' token
becomes the admitted session value, and every other packaged token is a
native value token this port cannot expand, so it fails closed.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [ROOT, os.path.join(ROOT, 'replay')]

from dialogue_text import (AdmittedCaptureError,  # noqa: E402
                           UnsupportedDialogueToken, expand_native_lines,
                           expand_native_tokens, load_admitted_hero_name,
                           token_names)

ADMITTED = load_admitted_hero_name('RL_5')['hero_name']


class TokenContractTests(unittest.TestCase):
    def test_the_hero_name_token_becomes_the_admitted_value(self):
        self.assertEqual(
            expand_native_tokens('Как скажешь, %%HeroName . Только возвращайся, ладно?', ADMITTED),
            'Как скажешь, %s . Только возвращайся, ладно?' % ADMITTED)

    def test_the_name_ends_at_the_first_whitespace(self):
        # The name runs over every character that is not whitespace, so the
        # space and the period after the token stay in the text.
        self.assertEqual(expand_native_tokens('a%%HeroName b', ADMITTED), 'a%s b' % ADMITTED)
        self.assertEqual(expand_native_tokens('a%%HeroName\tb', ADMITTED), 'a%s\tb' % ADMITTED)
        self.assertEqual(expand_native_tokens('a%%HeroName\nb', ADMITTED), 'a%s\nb' % ADMITTED)

    def test_the_comparison_is_case_insensitive(self):
        self.assertEqual(expand_native_tokens('%%HERONAME x', ADMITTED), '%s x' % ADMITTED)
        self.assertEqual(expand_native_tokens('%%heroname x', ADMITTED), '%s x' % ADMITTED)

    def test_a_punctuation_suffix_is_part_of_the_name(self):
        # The native name ends at the first WHITESPACE, so a trailing
        # punctuation mark belongs to the name and the token does not match.
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('%%HeroName!', ADMITTED)

    def test_a_value_token_fails_closed(self):
        for text in ('%%money', '%%price', '%%race_race'):
            with self.assertRaises(UnsupportedDialogueToken):
                expand_native_tokens(text, ADMITTED)

    def test_a_missing_value_fails_closed(self):
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('%%HeroName', '')
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('%%HeroName', None)

    def test_a_token_without_a_name_fails_closed(self):
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('%% and more', ADMITTED)

    def test_the_admitted_capture_carries_its_session_scope(self):
        admitted = load_admitted_hero_name('RL_5')
        self.assertEqual(admitted['area_key'], 'RL_5')
        self.assertEqual(admitted['slot'], 1)
        self.assertIn('evidence/rl5-hero-name-capture.json', admitted['source'])

    def test_a_wrong_context_capture_fails_closed(self):
        with self.assertRaises(AdmittedCaptureError):
            load_admitted_hero_name('L1_3')
        with self.assertRaises(AdmittedCaptureError):
            load_admitted_hero_name('RL_5', slot=2)

    def test_a_missing_capture_fails_closed(self):
        with self.assertRaises(AdmittedCaptureError):
            load_admitted_hero_name('RL_5', repo_root='/nonexistent-root')

    def test_the_token_names_are_readable(self):
        self.assertEqual(token_names('a %%HeroName b %%money'), ['HeroName', 'money'])

    def test_lines_expand_together(self):
        self.assertEqual(
            expand_native_lines(['%%HeroName', 'plain'], ADMITTED),
            [ADMITTED, 'plain'])
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_lines(['%%HeroName', '%%money'], ADMITTED)

    def test_value_tokens_expand_from_admitted_save_values(self):
        """A value token expands only with a supplied save value."""
        from dialogue_text import expand_native_tokens
        text = 'Конечно. Вот ваши дивиденды. %%money  монет.'
        self.assertEqual(
            expand_native_tokens(text, 'Cergx', {'money': 62333.0}),
            'Конечно. Вот ваши дивиденды. 62333  монет.')
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens(text, 'Cergx')

    def test_non_integral_value_token_fails_closed(self):
        """The native numeric format is unknown, so only integers render."""
        from dialogue_text import expand_native_tokens
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('Цена %%price', 'Cergx', {'price': 1.5})
        self.assertEqual(
            expand_native_tokens('Цена %%price', 'Cergx', {'price': 0.0}),
            'Цена 0')


if __name__ == '__main__':
    unittest.main()
