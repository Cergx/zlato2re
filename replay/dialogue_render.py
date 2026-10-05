"""Render a GoldenLand 2 dialogue (.cs) to readable text.

Proves the interaction half of the vertical slice end to end: a real Tier A
file from scripts.pak -> cs_reader -> CP1251 text on screen. No new format
decoding; attaching this to a BLK_DOOR trigger is a separate, later step.

Stdlib only.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cs_reader import read_cs
from pak_reader import Pak

# Tag 22 carries SPOKEN TEXT; tags 23/24 carry link/script NAMES
# (LastPhrase, LastAnswer, result, demon_univ). Reading only 23/24 printed
# control-flow identifiers rather than dialogue - measured and wrong.
TEXT_TAGS = (22, 23, 24)


def decode(raw):
    """Bytes to text, CP1251 as the game stores it."""
    if isinstance(raw, str):
        return raw
    try:
        return raw.decode('cp1251')
    except UnicodeDecodeError:
        return raw.decode('cp1251', 'replace')


def load_dialogue(pak_scripts, key):
    """Read one .cs and return the parsed record."""
    return read_cs(pak_scripts.read(key))


def render_lines(result):
    """Flatten a parsed .cs into ordered display lines."""
    out = []
    for node in result['nodes']:
        raw = getattr(node, 's', None)
        if not raw:
            continue
        text = decode(raw).strip()
        if not text:
            continue
        out.append((node.tag, text))
    return out


def is_prose(text):
    """True when the string is real Cyrillic text, not a link name.

    A run of 'я' characters comes from 0xff filler and must not count.
    """
    import re
    letters = [c for c in text if 'А' <= c <= 'я' or c in 'Ёё']
    if len(letters) < 3:
        return False
    return not re.match(r'^[яЯ]+$', text.strip())


def render_text(result, width=72):
    """Human-readable transcript."""
    lines = []
    for tag, text in render_lines(result):
        lines.append('[%02d] %s' % (tag, text))
    wrapped = []
    for line in lines:
        while len(line) > width:
            wrapped.append(line[:width])
            line = '     ' + line[width:]
        wrapped.append(line)
    return '\n'.join(wrapped)


def self_check():
    """Assert the chain end to end on a real file from the real archive."""
    base = os.path.join(os.path.dirname(__file__), '..', 'runtime',
                        'original-game', 'Data')
    pak = Pak(os.path.join(base, 'scripts.pak'))
    keys = [e.name for e in pak.entries if e.name.lower().endswith('.cs')]
    assert len(keys) == 555, 'expected 555 .cs entries, got %d' % len(keys)

    parsed = 0
    tier_a = 0
    tier_b = 0
    with_nodes = 0
    with_prose = 0
    for k in keys:
        r = load_dialogue(pak, k)
        # Tier A closes exactly. Tier B returns end=None with an empty node
        # list by design (the reader is gated there), so it has no closure to
        # check and is counted separately rather than asserted.
        if r['tier'] == 'A':
            assert r['end'] == r['size'], 'stream does not close for %s' % k
            tier_a += 1
        else:
            tier_b += 1
        parsed += 1
        if r['nodes']:
            with_nodes += 1
        # Falsifiable: count files with actual Cyrillic PROSE (tag 22),
        # not merely non-empty output, which link names also satisfy.
        if any(is_prose(t) for _, t in render_lines(r)):
            with_prose += 1

    assert parsed == 555, 'not every .cs parsed: %d' % parsed
    assert tier_a == 549 and tier_b == 6, 'tier split %d/%d' % (tier_a, tier_b)
    assert with_nodes == 549, 'files with nodes: %d' % with_nodes
    assert with_prose > 0, 'no file produced Cyrillic prose'

    soul_key = next(e.name for e in pak.entries
                    if e.name.endswith('l37_1_soul_1.age.cs'))
    soul = load_dialogue(pak, soul_key)
    body = render_text(soul)
    assert 'Великий Гродвал' in body, 'expected real dialogue prose to render'
    print(body[:500])
    print('\ndialogue self-check passed: %d parsed (%d Tier A + %d Tier B), '
          '%d with nodes, %d with Cyrillic prose'
          % (parsed, tier_a, tier_b, with_nodes, with_prose))


if __name__ == '__main__':
    self_check()