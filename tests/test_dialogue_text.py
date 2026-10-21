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

from dialogue_text import (ADMITTED_RL5_HERO_NAME,  # noqa: E402
                           UnsupportedDialogueToken, expand_native_lines,
                           expand_native_tokens, token_names)


class TokenContractTests(unittest.TestCase):
    def test_the_hero_name_token_becomes_the_admitted_value(self):
        self.assertEqual(
            expand_native_tokens('Как скажешь, %%HeroName . Только возвращайся, ладно?'),
            'Как скажешь, %s . Только возвращайся, ладно?' % ADMITTED_RL5_HERO_NAME)

    def test_the_name_ends_at_the_first_whitespace(self):
        # The name runs over every character that is not whitespace, so the
        # space and the period after the token stay in the text.
        self.assertEqual(expand_native_tokens('a%%HeroName b'), 'a%s b' % ADMITTED_RL5_HERO_NAME)
        self.assertEqual(expand_native_tokens('a%%HeroName\tb'), 'a%s\tb' % ADMITTED_RL5_HERO_NAME)
        self.assertEqual(expand_native_tokens('a%%HeroName\nb'), 'a%s\nb' % ADMITTED_RL5_HERO_NAME)

    def test_the_comparison_is_case_insensitive(self):
        self.assertEqual(expand_native_tokens('%%HERONAME x'), '%s x' % ADMITTED_RL5_HERO_NAME)
        self.assertEqual(expand_native_tokens('%%heroname x'), '%s x' % ADMITTED_RL5_HERO_NAME)

    def test_a_punctuation_suffix_is_part_of_the_name(self):
        # The native name ends at the first WHITESPACE, so a trailing
        # punctuation mark belongs to the name and the token does not match.
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('%%HeroName!')

    def test_a_value_token_fails_closed(self):
        for text in ('%%money', '%%price', '%%race_race'):
            with self.assertRaises(UnsupportedDialogueToken):
                expand_native_tokens(text)

    def test_a_missing_value_fails_closed(self):
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('%%HeroName', '')
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('%%HeroName', None)

    def test_a_token_without_a_name_fails_closed(self):
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_tokens('%% and more')

    def test_the_token_names_are_readable(self):
        self.assertEqual(token_names('a %%HeroName b %%money'), ['HeroName', 'money'])

    def test_lines_expand_together(self):
        self.assertEqual(
            expand_native_lines(['%%HeroName', 'plain']),
            [ADMITTED_RL5_HERO_NAME, 'plain'])
        with self.assertRaises(UnsupportedDialogueToken):
            expand_native_lines(['%%HeroName', '%%money'])


if __name__ == '__main__':
    unittest.main()
