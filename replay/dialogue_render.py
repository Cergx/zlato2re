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

# Node tags that carry a literal string, from the tag map decoded this session.
TEXT_TAGS = (23, 24)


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
    with_nodes = 0
    with_text = 0
    for k in keys:
        r = load_dialogue(pak, k)
        # Tier A closes exactly. Tier B returns end=None with an empty node
        # list by design (the reader is gated there), so it has no closure to
        # check and is counted separately rather than asserted.
        if r['tier'] == 'A':
            assert r['end'] == r['size'], 'stream does not close for %s' % k
            assert r['end'] is not None, 'Tier A missing closure for %s' % k
        parsed += 1
        if r['nodes']:
            with_nodes += 1
        if r['nodes'] and render_lines(r):
            with_text += 1

    assert parsed == 555, 'not every .cs parsed: %d' % parsed
    assert with_nodes > 500, 'too few files produced nodes: %d' % with_nodes
    assert with_text > 500, 'too few files produced text: %d' % with_text

    demo = load_dialogue(pak, 'scripts\\dialogs\\demon.d1.age.cs')
    body = render_text(demo)
    assert 'demon_univ' in body, 'expected CP1251 content to survive'
    print(demo and body[:600])
    print('\ndialogue self-check passed: %d parsed, %d with nodes, %d with text'
          % (parsed, with_nodes, with_text))


if __name__ == '__main__':
    self_check()