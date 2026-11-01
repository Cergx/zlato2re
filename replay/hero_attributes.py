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
The maximum carry stays unsupported, and the reason is now precise. The
native's EFFECTIVE Strength and Agility are per-actor, server-owned values,
not the client's template sheet: the client copies 71 dwords of the
received per-actor record into its actor proxy at ``+0x50`` and then
computes

* the effective Strength from the copied ``+0x50`` value through the
  modifier lookup of type 6, rounded, plus a bonus field at ``+0x16C``
  when the proxy flag at ``+0x0C`` is set, clamped to
  ``[1, DAT_12106AC0+0x8C]`` (the client's ``FUN_12020620``);
* the effective second core attribute - the CONSTITUTION slot of the
  record, not an "agility" slot - the same way from the copied ``+0x54``
  value through the modifier lookup of type 7, with the bonus at
  ``+0x170`` (the client's ``FUN_120205B8``);
* the derived base from the copied ``+0x70`` value, clamped to
  ``[0, 500000]`` and reduced to ``1..99`` (the client's ``FUN_1201FB10``).

The modifier lookup returns its input unchanged when the actor carries no
modifier row of that type, so the effective value equals the received
per-actor value in the common case. The received per-actor values are
server-owned, and this port's session owner is a calculated fresh-Hero
bootstrap, so it has no such record: this module therefore publishes the
raw template values only and computes no denominator.

The sheet itself is the client's own default hero template block - the
block the client's reader asks for by name - and not a claim about the
values of one particular saved actor.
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


def describe(values, labels=None):
    """One read-only line for the live presentation.

    ``labels`` optionally maps a tag to the game's own interface text (see
    ``ui_panel.gpanel_character_labels``); a tag missing from it keeps its
    ASCII name, so an unresolved label is never guessed.
    """
    labels = labels or {}
    return ('Hero template attributes (read-only, packaged %s block %r): '
            % (HERO_SCRIPT, values['block'])
            + ', '.join('%s %d' % (labels.get(tag, tag), values[tag])
                        for tag in ATTRIBUTE_TAGS)
            + '. The effective values the native maximum uses (Strength x 20 '
            '+ the second core attribute x 20 + the derived base) are '
            'server-owned per-actor values the port does not read, so no '
            'denominator is shown.')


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
