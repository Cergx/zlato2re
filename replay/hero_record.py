"""The saved Hero's own attribute record, read from the authoritative save.

WHAT THIS IS
------------
The native client keeps the Hero's own sheet record in a 71-dword block and
writes exactly those bytes to ``Saves\\<user>.hero``. The client's own
script reader ``FUN_1209D794`` fills that block from a packaged
``scripts\\hero.scr`` block in this order (PROVEN_STATIC, the client's
read-only project):

    +0x04 strength      +0x08 constitution  +0x0c dexterity
    +0x10 perception    +0x14 intelligence  +0x18 wisdom
    +0x1c luck          +0x20 reputation    +0x24 experience
    +0x28 skill_points  +0x2c person_points

The saved BT_HERO root object holds the same 71-dword block, byte for byte
(only dword 43 differs between the save and the ``.hero`` file of the same
user), so the SAVE carries the Hero's own record, not a server template.
This module therefore reads the attributes from the save's own bytes
through that layout instead of from the packaged template.

IDENTITY
--------
The record belongs to the save's own Hero. It is admitted for a session
only when the save's BT_INFO user name equals the admitted hero-name
capture of that same area and slot, so a foreign or ambiguous save can
never contribute another character's values.

The values are the Hero's own sheet values as the native stores them.
They are not the native's EFFECTIVE strength/agility: the client applies a
modifier lookup and a bonus field to the copied per-actor record before
the maximum-carry formula reads it, and the save carries no modifier rows
for that actor. This module therefore publishes the stored values and
computes no denominator.
"""
from __future__ import annotations

import struct

from automation.host_paths import resolve_host_path

#: The number of dwords the native Hero record holds (0x47).
HERO_RECORD_DWORDS = 0x47

#: The Hero record's own field order, in the client's own writing order.
#: The index is the dword index inside the record: the client's sheet
#: reader writes the fields at the object offsets +0x04..+0x2c, so the
#: record's dword 0 is the strength field.
ATTRIBUTE_DWORDS = {
    'strength': 0,
    'constitution': 1,
    'dexterity': 2,
    'perception': 3,
    'intelligence': 4,
    'wisdom': 5,
    'luck': 6,
    'reputation': 7,
    'experience': 8,
    'skill_points': 9,
    'person_points': 10,
}

#: The two record fields the native's maximum-carry formula consumes: its
#: Strength reader reads the record's FIRST field and the second native
#: reader the SECOND one.
#:
#: NAMING BOUND (PROVEN_STATIC, three independent native anchors): the
#: second field is the constitution slot, not an "agility" slot.
#:   - the client's own sheet reader FUN_1209D794 writes the fields in the
#:     order strength, constitution, dexterity, perception, intelligence,
#:     wisdom, luck, reputation, experience, skill points, person points;
#:   - the server's own person-script loader FUN_1401D99C resolves the tags
#:     strength:, constitution:, dexterity:, perception:, intelligence:,
#:     wisdom:, luck:, reputation: to the CONSECUTIVE dwords
#:     +0x0FF0, +0x0FF4, +0x0FF8, +0x0FFC, +0x1000, +0x1004, +0x1008,
#:     +0x100C of the actor record, whose first dword the client copies to
#:     its proxy at +0x50;
#:   - the native's own Russian character-sheet labels list the attributes
#:     as Сила, Телосложение, Ловкость, Внимание, Мудрость, Интеллект,
#:     Удача, so Ловкость (the game's "agility") is the THIRD attribute.
#: The retained anchor that named the second native accessor the "Agility"
#: accessor is superseded by this bound.
BOUND_ATTRIBUTES = ('strength', 'constitution')

#: The record field the game's own Russian panel calls Ловкость, i.e. the
#: game's "agility": the THIRD field of the record.
AGILITY_FIELD = 'dexterity'


def describe_session_hero_record(values, provenance):
    """One read-only line for the live session presentation.

    The line names every field by the PROVEN record name, names the two
    fields the native's maximum-carry formula consumes, and names the
    game's own "agility" (Ловкость) as the third field. It states plainly
    that the modifier-adjusted effective values and the denominator are not
    modelled.
    """
    return (
        'Session Hero attributes (read-only, the saved Hero record of %s): '
        'strength %d, constitution %d, dexterity %d, perception %d, '
        'intelligence %d, wisdom %d, luck %d, reputation %d, experience %d, '
        'skill points %d, person points %d. The native maximum-carry '
        'formula consumes the strength (%d) and the constitution (%d) of '
        'this record through modifier rows and a bonus field this save does '
        "not carry; the game's own 'agility' (Ловкость) is the third field, "
        'dexterity (%d). No effective value and no maximum are shown.'
        % ((provenance,)
           + tuple(values[name] for name in ATTRIBUTE_DWORDS)
           + (values['strength'], values['constitution'],
              values[AGILITY_FIELD])))


def publish_session_hero_record(area_key='RL_5'):
    """The session Hero's saved record, with its refusal reason.

    Returns ``(values, provenance, error)``. ``values`` is None and
    ``error`` is the refusal reason whenever the source is missing,
    ambiguous, foreign or unreadable, so no plausible default can ever be
    presented instead of the real record.
    """
    try:
        values, provenance = configured_area_hero_record(area_key)
    except HeroRecordError as exc:
        return None, None, str(exc)
    return values, provenance, None


class HeroRecordError(ValueError):
    """A required part of the saved Hero record is missing or unusable."""


def decode_hero_record(block):
    """The named attribute values of one 71-dword Hero record block.

    ``block`` is the raw record bytes. The record is decoded with the
    client's own field order. A short or over-long block fails closed: a
    partial record must never be shown as a complete one.
    """
    if not isinstance(block, (bytes, bytearray)):
        raise HeroRecordError('the Hero record is not a byte block')
    if len(block) != HERO_RECORD_DWORDS * 4:
        raise HeroRecordError(
            'the Hero record is %d bytes, not the native %d'
            % (len(block), HERO_RECORD_DWORDS * 4))
    dwords = struct.unpack('<%di' % HERO_RECORD_DWORDS, bytes(block))
    return {name: dwords[index] for name, index in ATTRIBUTE_DWORDS.items()}


def read_hero_record(world):
    """The saved Hero record of one save's BT_HERO root object.

    The BT_HERO root body begins with three dwords and is followed by the
    71-dword Hero record; those are the bytes the client wrote to its
    ``.hero`` file. A missing or truncated BT_HERO chunk fails closed.
    """
    from save_reader import SavError, load_hero
    try:
        _length, body = load_hero(world)
    except SavError as exc:
        raise HeroRecordError('the saved Hero record is unreadable: %s'
                              % exc) from exc
    offset = 3 * 4
    block = body[offset:offset + HERO_RECORD_DWORDS * 4]
    if len(block) != HERO_RECORD_DWORDS * 4:
        raise HeroRecordError(
            'the saved Hero record is truncated: %d of %d bytes'
            % (len(block), HERO_RECORD_DWORDS * 4))
    return decode_hero_record(block)


def describe(values, provenance):
    """One read-only line for the live presentation."""
    return (
        'Hero attributes (read-only, the saved Hero record of %s): %s. '
        'The native maximum-carry formula consumes the Strength and the '
        'second core attribute through modifier rows and a bonus field the '
        'save does not carry, so no maximum and no denominator are shown.'
        % (provenance,
           ', '.join('%s %d' % (name, values[name])
                     for name in ATTRIBUTE_DWORDS)))


def configured_area_hero_record(area_key='RL_5'):
    """The saved Hero record of the one configured save of an area.

    The save is resolved the same way the RL_5 dialogue entry resolves its
    persisted rows: the unique configured save whose BT_INFO area key is
    the area. An absent or ambiguous area fails closed.

    The record is admitted for the session only when that save's own
    BT_INFO user name equals the admitted hero-name capture of the SAME
    area and slot. A foreign save, or a capture of another session, is a
    refusal and never contributes another character's values.

    Returns ``(values, provenance)`` or raises ``HeroRecordError``.
    """
    from dialogue_text import AdmittedCaptureError, load_admitted_hero_name
    from save_browser import configured_save_slots
    from save_reader import SavError, load_info_fields, load_world

    # A corrupt save must fail CLOSED with a refusal, never raise: the
    # enumeration reads every configured save, so one unreadable file must
    # not take the session down.
    try:
        slots = configured_save_slots()
    except (OSError, SavError) as exc:
        raise HeroRecordError('the configured saves are unreadable: %s'
                              % exc) from exc
    matches = [slot for slot in slots
               if slot.saved_area_key.casefold() == area_key.casefold()]
    if len(matches) != 1:
        raise HeroRecordError(
            'expected one configured %s save, found %d' % (area_key,
                                                            len(matches)))
    slot = matches[0]
    # The save's OWN spelling of the area key is the canonical one: it is
    # what the admitted capture names, so the capture lookup uses it.
    saved_area_key = slot.saved_area_key
    path = (resolve_host_path('authoritative_zlato2', must_exist=True)
            / 'Saves' / slot.file_name)
    try:
        _tag, world = load_world(path.read_bytes())
    except (OSError, SavError) as exc:
        raise HeroRecordError('the configured save is unreadable: %s'
                              % exc) from exc
    try:
        user_name, saved_area = load_info_fields(world)
    except SavError as exc:
        raise HeroRecordError('the configured save has no usable BT_INFO: %s'
                              % exc) from exc
    if saved_area != saved_area_key:
        raise HeroRecordError(
            'the configured save declares area %r, not %r'
            % (saved_area, saved_area_key))
    try:
        capture = load_admitted_hero_name(saved_area_key, slot.number)
    except AdmittedCaptureError as exc:
        raise HeroRecordError(
            'no admitted hero name for %s slot %d: %s'
            % (area_key, slot.number, exc)) from exc
    saved_name = user_name.decode('cp1251', 'replace')
    if saved_name != capture['hero_name']:
        raise HeroRecordError(
            'the configured save holds %r, not the admitted hero %r'
            % (saved_name, capture['hero_name']))
    try:
        values = read_hero_record(world)
    except HeroRecordError as exc:
        raise HeroRecordError('the configured save has no usable Hero '
                              'record: %s' % exc) from exc
    provenance = (
        '%s (BT_INFO user name %r == the admitted %s slot %d hero name)'
        % (slot.file_name, saved_name, saved_area_key, slot.number))
    return values, provenance
