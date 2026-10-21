"""The native '%%' token expansion of the packaged dialogue text.

Server.dll FUN_14043638 is the dialogue server's text builder. It copies the
phrase text and scans it character by character. A token starts when the
current character is '%' and the next one is also '%'. The token's name is the
run of characters after that marker, and it ends at the first whitespace:
FUN_14043614 stops the name at a space (0x20), a carriage return (0x0D), a tab
(0x09) or a line feed (0x0A) and continues over every other character. The
name is then compared case-insensitively with the literal 'HeroName'
(FUN_14074260 is a case-insensitive string comparison, not a variable lookup),
and the matched token's value - the bytes at DAT_1407fcc8+4 - is written into
the output. Everything outside the token, including the whitespace that ended
the name, is preserved.

The other packaged tokens ('%%money', '%%price', '%%race_race') are value
tokens: the native formats them from runtime values this port does not have,
so they stay UNSUPPORTED here and fail closed instead of being guessed away.

The admitted value of the configured slot1 RL_5 session is 'Cergx': the
read-only native capture recorded the Server's runtime default table at
0x39b1800 with the bytes 'Cergx' at +4, and the client hero entity's own
name region at pointer+0x44 holds the same value. The Server ACTOR name
record at actor+0x48 holds 'Hero', which is a different field - the
Iteration921 initializer's literal default - and is NOT the token's value.
"""
import re

TOKEN_MARKER = '%%'
HERO_NAME_TOKEN = 'HeroName'
# FUN_14043614: the token name ends at the first whitespace.
NAME_STOP = ' \r\t\n'
_TOKEN_RE = re.compile(re.escape(TOKEN_MARKER) + r'([^ \r\t\n]*)')

# The admitted value of the configured slot1 RL_5 session.
ADMITTED_RL5_HERO_NAME = 'Cergx'
ADMITTED_RL5_HERO_NAME_SOURCE = (
    'evidence/rl5-hero-name-capture.json#admitted_capture')


class UnsupportedDialogueToken(ValueError):
    """A packaged token this port cannot expand is not expanded at all."""


def token_names(text):
    """The token names in one packaged text, in order."""
    return _TOKEN_RE.findall(text)


def expand_native_tokens(text, hero_name=ADMITTED_RL5_HERO_NAME):
    """Expand the packaged '%%' tokens the way the native dialogue server does.

    The 'HeroName' token becomes the admitted session value. Any other token
    is a value token whose runtime value this port does not have, so it fails
    closed instead of being replaced by a guess.
    """
    if not isinstance(text, str):
        raise UnsupportedDialogueToken('the packaged text is not a string')
    if not isinstance(hero_name, str) or not hero_name:
        raise UnsupportedDialogueToken('the admitted hero name is missing')
    for name in token_names(text):
        if name.casefold() != HERO_NAME_TOKEN.casefold():
            raise UnsupportedDialogueToken(
                'unsupported packaged token %r' % (TOKEN_MARKER + name,))
    expanded = _TOKEN_RE.sub(lambda match: hero_name, text)
    if TOKEN_MARKER in expanded:
        raise UnsupportedDialogueToken('an unexpanded token marker remains')
    return expanded


def expand_native_lines(lines, hero_name=ADMITTED_RL5_HERO_NAME):
    """Expand every packaged line, or fail closed on the first unsupported one."""
    return [expand_native_tokens(line, hero_name) for line in lines]
