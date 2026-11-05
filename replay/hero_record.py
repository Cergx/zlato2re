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

The saved BT_HERO root object holds the same 71-dword block: in the slot
that owns the ``.hero`` file of the same user - slot0, the Вертас save -
the root block is byte for byte the ``Вертас.hero`` file except dword 43
(38 in the save, 77 in the file), 70 of 71 dwords identical. The SAVE
therefore carries the Hero's own record, not a server template, and this
module reads the attributes from the save's own bytes through that layout
instead of from the packaged template.

WHICH 71-DWORD RECORD IS THE HERO'S (PROVEN_STATIC, iteration 1099
arbitration)
------------------------------------------------------------------------
A BT_HERO chunk can hold MORE than one 71-dword record. The RL_5 save
(slot1) holds three: the ROOT block at body offset 3*4, and two more at
body offsets 29529 and 32095, each anchored by a 13-dword 0xFFFFFFFF run.
The arbiter is the client's own ``.hero`` file and the record's own field
population:

* the ROOT record of all ten slots populates the CLIENT's sheet fields -
  dwords 0..10 (the seven attributes, reputation, experience, skill points,
  person points), 17, 20, 26..37, 42 (the client's perk bitmask at object
  +0xac), 43..46 and 60..69 - and its d39/d40 are 0 in every slot;
* the two other records of slot1 populate a DIFFERENT set (dwords 38, 39,
  40 and no 42, no 44..46, no 60..69) and carry 50/40 at d39/d40, which is
  the SERVER actor layout's radius_see/radius_hear (the server's own
  person-script loader resolves radius_see to dword 39 and radius_hear to
  dword 40 of the actor record). They are the SERVER's records of the two
  other actors of that session, not the Hero's sheet;
* the ROOT records of the four Cergx saves form one character progression
  (dexterity 15, 18, 19, 20 and constitution 7, 8, 8, 11 with experience
  740, 2889, 9315, 19389), while the two other records have unrelated
  heads.

The 13-dword 0xFFFFFFFF run is therefore NOT a signature of the Hero's
sheet: it marks an EMPTY optional table. A developed Hero has that table
filled - the RL_5 root record carries 44 at d47 and 2 at d56 and 3 at d57 - so the
root record of that save carries no run at all. The record is located by
its position in the BT_HERO ROOT object and by the client's own field
order, never by the first 0xFFFFFFFF run; this module validates the
located record and refuses on ambiguity.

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

#: The native's own attribute range: the base producer FUN_1201FBD4 clamps
#: its input to [0, 500000] and derives a value in 1..99, and the native's
#: strength accessor FUN_12020620 clamps its result to [1, DAT_12106AC0+0x8C].
ATTRIBUTE_MIN = 1
ATTRIBUTE_MAX = 99

#: The dwords of the client sheet's own optional table. An EMPTY table is
#: written as a run of 0xFFFFFFFF; a developed Hero fills some of it, so
#: the run marks an empty table and never the record's identity.
OPTIONAL_TABLE = tuple(range(47, 60))

#: The dword index at which that run starts inside the record, so the
#: record begins OPTIONAL_TABLE_START_DWORD dwords before the run.
OPTIONAL_TABLE_START_DWORD = OPTIONAL_TABLE[0]

#: The offset of the Hero record inside the BT_HERO root body: the body
#: starts with three dwords and the record follows them.
HERO_RECORD_BODY_OFFSET = 3 * 4


def validate_hero_sheet(dwords):
    """Check that one located record has the client's sheet shape.

    The client's own sheet reader writes the seven attributes first, and
    the native's own attribute range is 1..99, so a record whose attribute
    dwords fall outside that range is not a client sheet. The four
    counters that follow the attributes - reputation, experience, skill
    points and person points - cannot be negative in a saved sheet.

    Raises ``HeroRecordError`` when the record is not a client sheet.
    """
    values = dict(ATTRIBUTE_DWORDS)
    for name in ('strength', 'constitution', 'dexterity', 'perception',
                 'intelligence', 'wisdom', 'luck'):
        value = dwords[values[name]]
        if not ATTRIBUTE_MIN <= value <= ATTRIBUTE_MAX:
            raise HeroRecordError(
                'the located record is not a client sheet: %s is %d, outside '
                'the native range %d..%d'
                % (name, value, ATTRIBUTE_MIN, ATTRIBUTE_MAX))
    for name in ('reputation', 'experience', 'skill_points', 'person_points'):
        value = dwords[values[name]]
        if value < 0:
            raise HeroRecordError(
                'the located record is not a client sheet: %s is %d'
                % (name, value))
    return True


def hero_sheet_candidates(body):
    """Every 71-dword record the BT_HERO body holds.

    The root object of the chunk holds the Hero's own record; a chunk can
    also hold the SERVER's records of the other actors of the session,
    each anchored by a 13-dword 0xFFFFFFFF run of an EMPTY optional
    table. Returns ``[(offset, dwords), ...]``, the root record first.
    """
    records = []
    root = body[HERO_RECORD_BODY_OFFSET:
                HERO_RECORD_BODY_OFFSET + HERO_RECORD_DWORDS * 4]
    if len(root) == HERO_RECORD_DWORDS * 4:
        records.append((HERO_RECORD_BODY_OFFSET,
                        struct.unpack('<%di' % HERO_RECORD_DWORDS, root)))
    run = struct.pack('<13i', *([-1] * 13))
    position = 0
    seen = {offset for offset, _dwords in records}
    while True:
        position = body.find(run, position)
        if position < 0:
            break
        start = position - OPTIONAL_TABLE_START_DWORD * 4
        if (start >= 0 and start + HERO_RECORD_DWORDS * 4 <= len(body)
                and start not in seen):
            seen.add(start)
            records.append((start,
                            struct.unpack('<%di' % HERO_RECORD_DWORDS,
                                          body[start:start
                                               + HERO_RECORD_DWORDS * 4])))
        position += 1
    return records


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


def read_hero_sheet(world):
    """The located client's sheet dwords of one save's BT_HERO chunk.

    The record is located in the chunk's ROOT object - the three leading
    dwords are followed by the 71-dword record the client wrote to its
    ``.hero`` file - and never by the first 0xFFFFFFFF run of the chunk,
    because that run only marks an EMPTY optional table and a developed
    Hero's own record carries no run at all.

    The located record must have the client's sheet shape, and no other
    record of the chunk may share its attribute head, so an ambiguous
    save fails closed instead of publishing another actor's values.

    Raises ``HeroRecordError`` when the record is missing, truncated,
    malformed or ambiguous.
    """
    from save_reader import SavError, load_hero
    try:
        _length, body = load_hero(world)
    except SavError as exc:
        raise HeroRecordError('the saved Hero record is unreadable: %s'
                              % exc) from exc
    candidates = hero_sheet_candidates(body)
    root = None
    for offset, dwords in candidates:
        if offset == HERO_RECORD_BODY_OFFSET:
            root = dwords
            break
    if root is None:
        raise HeroRecordError(
            'the saved Hero record is missing from the BT_HERO root object')
    validate_hero_sheet(root)
    head = tuple(root[index] for index in sorted(ATTRIBUTE_DWORDS.values()))
    twins = [offset for offset, dwords in candidates
             if offset != HERO_RECORD_BODY_OFFSET
             and tuple(dwords[index]
                       for index in sorted(ATTRIBUTE_DWORDS.values())) == head]
    if twins:
        raise HeroRecordError(
            'the saved Hero record is ambiguous: %d other record(s) of the '
            'same chunk share its attribute head' % len(twins))
    return root


def read_hero_record(world):
    """The saved Hero record of one save's BT_HERO root object.

    A missing, truncated, malformed or ambiguous record fails closed.
    """
    dwords = read_hero_sheet(world)
    return decode_hero_record(struct.pack('<%di' % HERO_RECORD_DWORDS,
                                          *dwords))


def check_against_hero_file(dwords, hero_path):
    """Cross-check the located sheet against the client's own .hero file.

    The client's own ``Saves\\<user>.hero`` file is the sheet the client
    wrote for that user, so when the file exists it is an INDEPENDENT
    arbiter of the record the save holds: the fields the client's writer
    owns - the eleven named dwords and the skills region up to dword 42 -
    must be identical. Dword 43 is excluded because the save and the
    file are proven to differ there (38 against 77 in the slot0 save).

    Raises ``HeroRecordError`` when the file is unusable or disagrees.
    """
    try:
        raw = hero_path.read_bytes()
    except OSError as exc:
        raise HeroRecordError('the client sheet file is unreadable: %s'
                              % exc) from exc
    if len(raw) != HERO_RECORD_DWORDS * 4:
        raise HeroRecordError(
            'the client sheet file is %d bytes, not the native %d'
            % (len(raw), HERO_RECORD_DWORDS * 4))
    file_dwords = struct.unpack('<%di' % HERO_RECORD_DWORDS, raw)
    for index in range(43):
        if dwords[index] != file_dwords[index]:
            raise HeroRecordError(
                'the saved Hero record disagrees with the client sheet '
                'file %s at dword %d (%d against %d)'
                % (hero_path.name, index, dwords[index], file_dwords[index]))
    return True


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
        user_name, _caption, saved_area = load_info_fields(world)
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
        sheet = read_hero_sheet(world)
    except HeroRecordError as exc:
        raise HeroRecordError('the configured save has no usable Hero '
                              'record: %s' % exc) from exc
    values = decode_hero_record(struct.pack('<%di' % HERO_RECORD_DWORDS,
                                            *sheet))
    # The client's own sheet file for that user, when the tree holds one,
    # is an INDEPENDENT arbiter of the record the save carries. It exists
    # only for the users the client wrote it for - the configured tree
    # holds it for the Вертас slot0 save - so its absence is not a fault
    # and only a disagreement is a refusal.
    checks = []
    hero_file = path.parent / ('%s.hero' % saved_name)
    if hero_file.is_file():
        try:
            check_against_hero_file(sheet, hero_file)
        except HeroRecordError as exc:
            raise HeroRecordError('the configured save has no usable Hero '
                                  'record: %s' % exc) from exc
        checks.append('cross-checked against the client sheet file %s'
                      % hero_file.name)
    provenance = (
        '%s (BT_INFO user name %r == the admitted %s slot %d hero name%s)'
        % (slot.file_name, saved_name, saved_area_key, slot.number,
           ''.join('; %s' % check for check in checks)))
    return values, provenance
