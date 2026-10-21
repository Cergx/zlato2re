"""The current Hero's source-backed template attributes.

The native client reads ``scripts\\hero.scr`` when it needs the Hero's
attribute sheet: ``FUN_1209d794`` opens that packaged script, walks its
``name:`` blocks, compares the block name with the name it was asked for
and, on a match, reads ``strength:``, ``constitution:``, ``dexterity:``,
``perception:``, ``intelligence:``, ``wisdom:``, ``luck:``,
``reputation:`` and ``experience:`` out of the block (PROVEN_STATIC, the
client's read-only project). The block the client asks for is the literal
``Default``; the client pushes that literal at four call sites.

This module reads the same packaged file and the same block, so the values
the port shows are the native's own packaged numbers, not constants typed
into the port.

WHAT THIS IS NOT
----------------
The maximum carry stays unsupported. The native's maximum also uses the
actor's derived base and its modifier rows, and neither is recovered, so
this module publishes the raw attribute values only and computes no
denominator. The values of a SAVED actor come from the save's own
per-actor property stream, which the port does not parse, so a resumed
session's actor may differ from this template.
"""
from __future__ import annotations

import re

HERO_SCRIPT = r'scripts\hero.scr'
HERO_BLOCK = 'Default'

#: The attribute tags the native's Hero reader consumes, in the native's
#: own order.
ATTRIBUTE_TAGS = ('strength', 'constitution', 'dexterity', 'perception',
                  'intelligence', 'wisdom', 'luck')
EXTRA_TAGS = ('reputation', 'experience')
POINT_TAGS = ('skill_points', 'person_points')

_NAME_RE = re.compile(r'name:\s*"([^"]*)"')
_KEY_RE = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*):\s*(-?\d+)\s*$')


class HeroAttributesError(Exception):
    """A required part of the packaged Hero template is missing."""


def _blocks(text):
    """[(name, body)] for every ``name: "X" { ... }`` block."""
    out = []
    for match in _NAME_RE.finditer(text):
        name = match.group(1)
        start = text.find('{', match.end())
        if start < 0:
            continue
        depth = 0
        end = None
        for index in range(start, len(text)):
            char = text[index]
            if char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0:
                    end = index
                    break
        if end is None:
            continue
        out.append((name, text[start + 1:end]))
    return out


def _scalars(body):
    """Top-level ``key: value`` pairs of one block body."""
    values = {}
    depth = 0
    for line in body.splitlines():
        stripped = line.strip()
        if depth == 0:
            match = _KEY_RE.match(line)
            if match:
                values[match.group(1)] = int(match.group(2))
        depth += line.count('{') - line.count('}')
    return values


def read_hero_attributes(scripts_pak, block=HERO_BLOCK):
    """The Hero's attribute values from the packaged hero script.

    Fails closed: a missing script, a missing block or a missing attribute
    raises, so a partial sheet can never be shown as a complete one.
    """
    if scripts_pak is None:
        raise HeroAttributesError('no scripts archive')
    if HERO_SCRIPT not in scripts_pak.by_name:
        raise HeroAttributesError('packaged hero script is missing')
    raw = scripts_pak.read(HERO_SCRIPT)
    text = raw.decode('cp1251', 'replace')
    bodies = dict(_blocks(text))
    if block not in bodies:
        raise HeroAttributesError('packaged hero script has no %r block' % block)
    scalars = _scalars(bodies[block])
    missing = [tag for tag in ATTRIBUTE_TAGS + EXTRA_TAGS
               if tag not in scalars]
    if missing:
        raise HeroAttributesError(
            'hero template block %r lacks %s' % (block, ', '.join(missing)))
    values = {tag: scalars[tag] for tag in ATTRIBUTE_TAGS + EXTRA_TAGS}
    values['block'] = block
    values['script'] = HERO_SCRIPT
    for tag in POINT_TAGS:
        if tag in scalars:
            values[tag] = scalars[tag]
    return values


def describe(values):
    """One read-only line for the live presentation."""
    return ('Hero template attributes (read-only, packaged %s block %r): '
            % (HERO_SCRIPT, values['block'])
            + ', '.join('%s %d' % (tag, values[tag])
                        for tag in ATTRIBUTE_TAGS)
            + '.')


def sheet_for_owner(scripts_pak, owner_name):
    """The attribute sheet of the bound owner, or a refusal.

    The native's own Hero sheet is the packaged ``scripts\\hero.scr`` block
    the client asks for by name, and the port's fresh-Hero owner is bound
    to the same literal ``Hero`` name the native's ``FUN_14018990`` writes
    into the actor name. So the sheet is admitted for that owner only: a
    different owner is a refusal, not a substituted value.

    Returns ``(values, None)`` or ``(None, reason)``. The reason is a
    refusal - a missing or corrupt packaged source, or an owner that is
    not the Hero - and the caller must show it instead of a partial sheet.
    """
    if owner_name != 'Hero':
        return None, ('the bound owner is %r, not the native Hero name, so '
                      'no Hero attribute sheet is admitted' % (owner_name,))
    try:
        return read_hero_attributes(scripts_pak), None
    except HeroAttributesError as exc:
        return None, str(exc)
