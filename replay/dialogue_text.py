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

# The admitted capture of the session's hero name. The VALUE is not a
# constant here: it is read from the capture, together with its session
# scope, so a missing, ambiguous or wrong-context capture fails closed.
ADMITTED_CAPTURE_PATH = 'evidence/rl5-hero-name-capture.json'
ADMITTED_CAPTURE_FIELD = 'admitted_capture'


class UnsupportedDialogueToken(ValueError):
    """A packaged token this port cannot expand is not expanded at all."""


def token_names(text):
    """The token names in one packaged text, in order."""
    return _TOKEN_RE.findall(text)


#: Value tokens whose runtime value the admitted save DOES carry, keyed by the
#: save's own variable name. Measured on the configured slot1 save: BT_VARS
#: holds `money` (62333.0), `price` (0.0) and `race_race` (0.0), and the phrase
#: table uses exactly those three names after the '%%' marker.
SAVE_VALUE_TOKENS = ('money', 'price', 'race_race')

#: The native's numeric formatting for a value token was not recovered, so a
#: value is rendered only when it is an exact integer. Anything else fails
#: closed rather than inventing a decimal representation.
def format_value_token(value):
    """Render one stored variable as token text, or raise.

    PORT_ONLY: the native formats these tokens itself and its formatting is
    UNKNOWN here, so only integral values are rendered and they are rendered
    without a decimal point.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise UnsupportedDialogueToken('value token is not a number')
    if isinstance(value, float):
        if value != int(value):
            raise UnsupportedDialogueToken(
                'value token is not integral; native formatting is unknown')
        value = int(value)
    return str(value)


def expand_native_tokens(text, hero_name, values=None):
    """Expand the packaged '%%' tokens the way the native dialogue server does.

    The 'HeroName' token becomes the admitted session value. A value token is
    expanded only when the caller supplies its value from the admitted save
    (`values`, keyed case-insensitively). Any other token fails closed instead
    of being replaced by a guess.
    """
    if not isinstance(text, str):
        raise UnsupportedDialogueToken('the packaged text is not a string')
    if not isinstance(hero_name, str) or not hero_name:
        raise UnsupportedDialogueToken('the admitted hero name is missing')
    lookup = {}
    for name, value in (values or {}).items():
        lookup[str(name).casefold()] = format_value_token(value)
    for name in token_names(text):
        if name.casefold() == HERO_NAME_TOKEN.casefold():
            continue
        if name.casefold() not in lookup:
            raise UnsupportedDialogueToken(
                'unsupported packaged token %r' % (TOKEN_MARKER + name,))

    def _replace(match):
        name = match.group(1)
        if name.casefold() == HERO_NAME_TOKEN.casefold():
            return hero_name
        return lookup[name.casefold()]

    expanded = _TOKEN_RE.sub(_replace, text)
    if TOKEN_MARKER in expanded:
        raise UnsupportedDialogueToken('an unexpanded token marker remains')
    return expanded


def expand_native_lines(lines, hero_name, values=None):
    """Expand every packaged line, or fail closed on the first unsupported one."""
    return [expand_native_tokens(line, hero_name, values) for line in lines]


class AdmittedCaptureError(ValueError):
    """The admitted capture is missing, ambiguous or of another context."""


def load_admitted_hero_name(area_key, slot=1, repo_root=None):
    """The admitted hero name of one session, with its provenance and scope.

    The capture is read from the repository's evidence file, so the value is
    never a hardcoded default. A missing file, a missing field, an ambiguous
    value or a capture of another area or slot fails closed.

    The capture's location is resolved through the host path resolver, so
    the acceptance can point it at a doctored tree with a WRONG capture file
    and still read it through this real loader.
    """
    import json
    from pathlib import Path

    if repo_root is not None:
        root = Path(repo_root)
    else:
        from automation.host_paths import resolve_host_path
        root = Path(resolve_host_path('project_root', must_exist=True))
    path = root / ADMITTED_CAPTURE_PATH
    try:
        payload = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise AdmittedCaptureError(
            'the admitted hero name capture is unreadable: %s' % error) from error
    capture = payload.get(ADMITTED_CAPTURE_FIELD)
    if not isinstance(capture, dict):
        raise AdmittedCaptureError('the admitted capture has no capture record')
    value = capture.get('hero_name')
    if not isinstance(value, str) or not value:
        raise AdmittedCaptureError('the admitted capture has no hero name')
    captured_area = capture.get('area_key') or payload.get('area_key')
    if captured_area is not None and captured_area != area_key:
        raise AdmittedCaptureError(
            'the admitted capture is for area %r, not %r'
            % (captured_area, area_key))
    captured_slot = capture.get('slot')
    if captured_slot is not None and captured_slot != slot:
        raise AdmittedCaptureError(
            'the admitted capture is for slot %r, not %r'
            % (captured_slot, slot))
    session = payload.get('session') or {}
    captured_session_area = session.get('area_key')
    if (captured_session_area is not None
            and captured_session_area != area_key):
        raise AdmittedCaptureError(
            'the admitted capture session is for area %r, not %r'
            % (captured_session_area, area_key))
    captured_session_slot = session.get('slot')
    if (captured_session_slot is not None
            and captured_session_slot != slot):
        raise AdmittedCaptureError(
            'the admitted capture session is for slot %r, not %r'
            % (captured_session_slot, slot))
    return {
        'hero_name': value,
        'area_key': area_key,
        'slot': slot,
        'source': '%s#%s' % (ADMITTED_CAPTURE_PATH, ADMITTED_CAPTURE_FIELD),
    }
