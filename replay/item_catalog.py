"""Bounded resource identity for the currently supported Hero-owned item slice.

Tag-4 records provide a safe exact-template icon join. For owner identities
(kind 0x12, reference 812) and (kind 0x19, reference 1019), lit_names.sdb also
contains exact keyed CP1251 records whose XOR-AA candidates are localized names.
That name association is resource-derived and its UI presentation is PORT_ONLY;
native name lookup/use remains unproven. Other owner identities fail closed.

The tag-4 tail is NOT opaque: its fourth dword is the item's weight in the
native 0.1 kg unit (the native hero panel's own producer recovers that unit -
the panel row `Вес 0.1/20.1` is `20*Strength + 20*Agility + base` scaled, and
the carried value is the actor's own virtual +0x3C total). The weight line
itself is packaged data: `sdb\\items\\itemdescparts.sdb` key 41 is
`Вес: %g кг`, and that member is PLAIN CP1251 (unlike its XOR-AA siblings).
The remaining tail fields stay opaque.
"""
from dataclasses import dataclass
import hashlib
import struct


WEIGHT_UNITS_PER_KILOGRAM = 10
WEIGHT_UNIT = '0.1 kg'
WEIGHT_TEMPLATE_MEMBER = r'sdb\items\itemdescparts.sdb'
WEIGHT_TEMPLATE_KEY = 41
WEIGHT_TEMPLATE_TEXT = 'Вес: %g кг'

# The supported slice's packaged weight sources, pinned by the exact member
# bytes - the same fail-closed convention the packaged description uses. A
# corrupted member must leave the weight UNSUPPORTED, never render a
# different number.
_SUPPORTED_WEIGHT_SOURCE_SHA256 = {
    1019: ('5b36d7723207ffc12f0d5604a59263a74575e69f09e606024a4a60372f7efc43'),
    812: ('d831bb249685653622299c29e2a99acdc6db3453e70fbc5716c2a645dbd1e091'),
    # The commander's authored reward: reference 532 / SWR_1_02_1, earned by the
    # ordinary 7629 reply at l10_1. Its packaged stat tail carries 20 native
    # units, so the live carried total after that reward is 20 units (2.0 kg).
    532: ('f8820f88db3a99923003c2079f3e9787f21e5bfacced1ab8e8a6466c4e1edf25'),
}


class ItemTemplateError(ValueError):
    """The requested item template is malformed or outside the recovered slice."""


@dataclass(frozen=True)
class ItemIcon:
    template_id: int
    source_record: str
    tag: int
    unresolved_header: tuple
    puppet_path: str
    icon_path: str
    resource_member: str
    image_bytes: bytes

    @property
    def image_sha256(self):
        return hashlib.sha256(self.image_bytes).hexdigest()


@dataclass(frozen=True)
class ItemDisplayName:
    template_id: int
    source_record: str
    record_key: int
    raw_cp1251: bytes
    text: str
    evidence_level: str

@dataclass(frozen=True)
class ItemInspectionDetail:
    template_id: int
    name: ItemDisplayName
    source_record: str
    record_key: int
    raw_cp1251: bytes
    description: str
    evidence_level: str


@dataclass(frozen=True)
class ItemWeight:
    """The item's packaged weight, in the native 0.1 kg unit."""

    template_id: int
    source_record: str
    raw_units: int
    unit: str
    kilograms: float
    evidence_level: str


def parse_tag4_item_record(data):
    """Parse the recovered tag-4 prefix and both length-prefixed CP1251 paths.

    Header dwords at offsets 8, 12 and 16 are returned without assigning
    semantics. After the paths the record carries a stat tail whose FOURTH
    dword is the item's weight in the native 0.1 kg unit; every other tail
    byte is returned without assigning semantics. A record too short to carry
    that dword reports `weight_units` as None and the weight resolver fails
    closed on it. Length fields count raw path bytes, not decoded characters.
    """
    data = bytes(data)
    if len(data) < 24:
        raise ItemTemplateError('truncated tag-4 item header')
    tag, template_id, h0, h1, h2 = struct.unpack_from('<IIIII', data)
    if tag != 4:
        raise ItemTemplateError('unsupported item record tag %d' % tag)
    offset = 20

    def read_path(label):
        nonlocal offset
        if len(data) - offset < 4:
            raise ItemTemplateError('truncated %s length field' % label)
        size, = struct.unpack_from('<I', data, offset)
        offset += 4
        if size > len(data) - offset:
            raise ItemTemplateError('truncated %s payload' % label)
        raw = data[offset:offset + size]
        offset += size
        try:
            return raw.decode('cp1251')
        except UnicodeDecodeError as exc:
            raise ItemTemplateError('invalid CP1251 %s' % label) from exc

    puppet_path = read_path('puppet path')
    icon_path = read_path('inventory icon path')
    tail = data[offset:]
    weight_units = None
    if len(tail) >= 16:
        weight_units, = struct.unpack_from('<I', tail, 12)
    return {
        'tag': tag,
        'template_id': template_id,
        'unresolved_header': (h0, h1, h2),
        'puppet_path': puppet_path,
        'icon_path': icon_path,
        'weight_units': weight_units,
        'opaque_tail': tail,
        'tail_offset': offset,
    }


# --- Native FUN_0041e450 record layout (EXE .itm loader, axegen5-8) ---
#
# Sequence after the 8-byte tag/uid header (seek past uid): type, flags,
# one header dword, three length-prefixed CP1251 strings (puppet path,
# tech path, a_-prefixed path in file order), one tag dword, an optional
# version-gated string, seven block dwords, two version-gated dwords,
# an optional flags-gated string, seven group dwords, a type-switch
# damage tail, then the embedded specials rows (count, then 20-byte
# rows {id, amount, flags, reserved, extra}; the extra dword is stored
# only when row flags carry 0x200, else -1). EOF-exactness is the
# acceptance test: 1618.itm (Ilon's axe) and every sampled packaged
# record parse to exact EOF.
#
# Gates are empirical against the packaged files (version is the
# leading tag dword, 4 in every observed file): the +0x60 string is
# read only for version > 4, +0x28 for version > 2, +0x2c for
# version > 3, and the flags-gated string whenever flags & 0x10.
# The decompiled gate constants read one lower; the packaged bytes
# are the authority (see evidence ilon-template-boundary-20261215).
# Third-string length includes one unstored trailing byte (see the
# parser body); with these gates 120/120 sampled records parse
# EOF-exact (axegen9).

_DAMAGE_TAIL_COUNTS = {
    0: 6, 1: 6, 2: 6, 3: 6, 4: 6, 5: 6, 7: 6, 0xB: 6, 0xC: 6, 0xD: 6,
    0xE: 6, 0x1C: 6, 6: 9, 8: 1, 9: 1, 10: 1,
    0xF: 0, 0x10: 0, 0x11: 0, 0x12: 0, 0x17: 0, 0x18: 0, 0x19: 0, 0x1B: 0,
    0x13: 2, 0x14: 2, 0x15: 1, 0x16: 2, 0x1A: 3,
}


def parse_native_item_record(data):
    """Parse one .itm record in native FUN_0041e450 order (fail-closed).

    Returns a dict with version/tag, uid, type, flags, the three
    file-order strings, tag dword, block/group dword lists, the
    type-switch damage tail, and embedded specials rows as
    (id, amount, flags, reserved, extra) tuples. Raises
    ItemTemplateError on truncation, unknown type, or EOF mismatch.
    """
    data = bytes(data)
    pos = 0

    def need(n):
        if pos + n > len(data):
            raise ItemTemplateError('truncated native item record')

    def rd():
        nonlocal pos
        need(4)
        value, = struct.unpack_from('<I', data, pos)
        pos += 4
        return value

    def rstr(label):
        nonlocal pos
        size = rd()
        need(size)
        raw = data[pos:pos + size]
        pos += size
        try:
            return raw.decode('cp1251')
        except UnicodeDecodeError as exc:
            raise ItemTemplateError(
                'invalid CP1251 in %s' % label) from exc

    if len(data) < 8:
        raise ItemTemplateError('truncated native item header')
    version, uid = struct.unpack_from('<2I', data, 0)
    pos = 8
    record_type = rd()
    record_flags = rd()
    header30 = rd()
    names = [rstr('native item string 1'),
             rstr('native item string 2')]
    # Third string: its length INCLUDES one trailing byte that is not
    # stored (len 0 = absent; len 1 = empty in every sampled file), so
    # only len-1 content bytes follow the length dword. Pinned
    # EOF-exact on 120/120 random packaged records (axegen9).
    third_size = rd()
    third_take = third_size - 1 if third_size else 0
    need(third_take)
    third_raw = data[pos:pos + third_take]
    pos += third_take
    try:
        names.append(third_raw.decode('cp1251'))
    except UnicodeDecodeError as exc:
        raise ItemTemplateError(
            'invalid CP1251 in native item string 3') from exc
    tag_dword = rd()
    extra_string = rstr('version-gated string') if version > 4 else None
    block = tuple(rd() for _ in range(7))
    v28 = rd() if version > 2 else 0
    v2c = rd() if version > 3 else -1
    flag_string = None
    if record_flags & 0x10:
        flag_string = rstr('flags-gated string')
    group = tuple(rd() for _ in range(7))
    if record_type == 0x13 or record_type == 0x14:
        # Native: version < 2 zeroes the two tail dwords without reading.
        damage_tail = tuple(rd() for _ in range(2)) if version >= 2 else ()
    elif record_type in _DAMAGE_TAIL_COUNTS:
        damage_tail = tuple(rd() for _ in range(
            _DAMAGE_TAIL_COUNTS[record_type]))
    else:
        raise ItemTemplateError(
            'unknown native item type %d' % record_type)
    spec_count = rd()
    if spec_count > 4096:
        raise ItemTemplateError('implausible specials count %d' % spec_count)
    spec_rows = []
    for _ in range(spec_count):
        spec_id = rd()
        amount = rd()
        row_flags = rd()
        reserved = rd()
        extra = rd() if row_flags & 0x200 else -1
        spec_rows.append((spec_id, amount, row_flags, reserved, extra))
    if pos != len(data):
        raise ItemTemplateError(
            'native item record does not end at EOF (%d != %d)'
            % (pos, len(data)))
    return {
        'version': version,
        'uid': uid,
        'type': record_type,
        'flags': record_flags,
        'header30': header30,
        'puppet_path': names[0],
        'tech_path': names[1],
        'a_path': names[2],
        'tag_dword': tag_dword,
        'extra_string': extra_string,
        'block': block,
        'v28': v28,
        'v2c': v2c,
        'flag_string': flag_string,
        'group': group,
        'damage_tail': damage_tail,
        'spec_rows': tuple(spec_rows),
    }


def damage_pairs(parsed):
    """(melee, ranged, special) damage pairs from the damage tail.

    FUN_140557d0 reads melee at record +0x7c/+0x80, ranged at
    +0x84/+0x88, special at +0x8c/+0x90 (EXE offsets; the Server copy
    shifts by +4). Types with fewer than six tail dwords yield None
    for the missing pairs.
    """
    tail = parsed['damage_tail'] + (0,) * (6 - len(parsed['damage_tail']))
    return ((tail[0], tail[1]), (tail[2], tail[3]), (tail[4], tail[5]))


def parse_sdb_string_table(data):
    """Decode one FUN_00408a00 string table (sdb\\items\\tech_names.sdb).

    Format: optional b'SDB ' magic, then repeated records of a skipped
    index dword, a length dword, and that many string bytes (XOR-0xAA
    when the magic is absent). Returns the strings in index order.
    """
    data = bytes(data)
    plain = data[:4] == b'SDB '
    body = data[4:] if plain else data
    out = []
    pos = 0
    while pos + 8 <= len(body):
        _index, size = struct.unpack_from('<2I', body, pos)
        pos += 8
        if size > 0x2000 or pos + size > len(body):
            raise ItemTemplateError('malformed sdb string table')
        seg = body[pos:pos + size]
        pos += size
        if not plain:
            seg = bytes(b ^ 0xAA for b in seg)
        out.append(seg.decode('cp1251'))
    if pos != len(body):
        raise ItemTemplateError('sdb string table does not end at EOF')
    return out


def resolve_item_weight(items_pak, template_id):
    """Return the item's packaged weight in the native 0.1 kg unit.

    The weight is the tag-4 stat tail's fourth dword. The unit is the
    game's own: the native hero panel's producer computes the maximum carry
    as ``20*Strength + 20*Agility + base`` and renders the carried total
    with ``%g/%g``, and the retained native panel reads ``Вес 0.1/20.1`` for
    a hero with Strength 5 and Agility 5 - so one unit is 0.1 kg and the
    carried 0.1 kg is exactly the one-unit bracelet plus the zero-unit
    money. A zero-unit item is weightless and contributes nothing.
    """
    if (not isinstance(template_id, int) or isinstance(template_id, bool)
            or template_id < 0 or template_id > 0xffffffff):
        raise ValueError('template_id must be an unsigned 32-bit integer')
    if items_pak is None:
        raise ItemTemplateError('packaged item resource pack unavailable')
    source = 'items\\data\\%d.itm' % template_id
    if source not in items_pak.by_name:
        raise KeyError(source)
    member = items_pak.read(source)
    expected_sha256 = _SUPPORTED_WEIGHT_SOURCE_SHA256.get(template_id)
    if expected_sha256 is not None:
        if hashlib.sha256(member).hexdigest() != expected_sha256:
            raise ItemTemplateError(
                '%s raw record differs from the supported weight source' % source)
    parsed = parse_tag4_item_record(member)
    if parsed['template_id'] != template_id:
        raise ItemTemplateError('%s embeds template ID %d, requested %d'
                                % (source, parsed['template_id'], template_id))
    units = parsed['weight_units']
    if units is None:
        raise ItemTemplateError('%s has no stat tail to carry a weight' % source)
    return ItemWeight(
        template_id=template_id,
        source_record=source,
        raw_units=units,
        unit=WEIGHT_UNIT,
        kilograms=units / float(WEIGHT_UNITS_PER_KILOGRAM),
        evidence_level=(
            'PROVEN_STATIC packaged stat tail in the native 0.1 kg unit; the '
            'unit and the rendering are the native panel producer\'s own'),
    )


def resolve_item_weight_line(sdb_pak, weight):
    """Return the packaged weight line for a resolved weight.

    The template is packaged data - `sdb\\items\\itemdescparts.sdb` key 41,
    `Вес: %g кг` - and that member is PLAIN CP1251, unlike the XOR-AA
    encoded item description and name members. The value is formatted with
    the template's own `%g`, so the precision is the game's.
    """
    if not isinstance(weight, ItemWeight):
        raise ItemTemplateError('weight must be a resolved ItemWeight')
    if sdb_pak is None:
        raise ItemTemplateError('packaged item-part resource pack unavailable')
    from sdb_text import walk_sdb

    entries = walk_sdb(sdb_pak.read(WEIGHT_TEMPLATE_MEMBER))
    matches = [text for key, text in entries if key == WEIGHT_TEMPLATE_KEY]
    if len(matches) != 1:
        raise ItemTemplateError(
            '%s has %d records for key %d'
            % (WEIGHT_TEMPLATE_MEMBER, len(matches), WEIGHT_TEMPLATE_KEY))
    template = matches[0]
    if template != WEIGHT_TEMPLATE_TEXT:
        raise ItemTemplateError(
            '%s key %d is not the supported weight template'
            % (WEIGHT_TEMPLATE_MEMBER, WEIGHT_TEMPLATE_KEY))
    if '%g' not in template:
        raise ItemTemplateError('weight template has no %g conversion')
    return template % weight.kilograms


def _resource_member(icon_path):
    normalized = icon_path.replace('/', '\\')
    parts = normalized.split('\\')
    if (not normalized or normalized.startswith('\\') or ':' in normalized
            or any(part in ('', '.', '..') for part in parts)):
        raise ItemTemplateError('unsafe or empty inventory icon path')
    return 'items\\res\\' + normalized.lower()


def resolve_item_icon(items_pak, template_id):
    """Resolve an actual template record to its existing ``items.pak`` image.

    The ID is data, not evidence that the player owns an instance. Callers
    must gate any inventory presentation on a recovered ownership/object
    state; native slot placement is intentionally not done here.
    """
    if (not isinstance(template_id, int) or isinstance(template_id, bool)
            or template_id < 0 or template_id > 0xffffffff):
        raise ValueError('template_id must be an unsigned 32-bit integer')
    source = 'items\\data\\%d.itm' % template_id
    if source not in items_pak.by_name:
        raise KeyError(source)
    parsed = parse_tag4_item_record(items_pak.read(source))
    if parsed['template_id'] != template_id:
        raise ItemTemplateError('%s embeds template ID %d, requested %d'
                                % (source, parsed['template_id'], template_id))
    member = _resource_member(parsed['icon_path'])
    if member not in items_pak.by_name:
        raise KeyError(member)
    return ItemIcon(
        template_id=template_id,
        source_record=source,
        tag=parsed['tag'],
        unresolved_header=parsed['unresolved_header'],
        puppet_path=parsed['puppet_path'],
        icon_path=parsed['icon_path'],
        resource_member=member,
        image_bytes=items_pak.read(member),
    )


_SUPPORTED_LOCALIZED_NAMES = {
    (0x12, 812): (bytes.fromhex('6e4f47564942'), 'Деньги'),
    (0x19, 1019): (
        bytes.fromhex('6b5a4a5b414f588a6a414e4a474a'),
        'Браслет Алдана'),
}


def packaged_item_name(sdb_pak, item_reference):
    """The packaged localised name for ANY item UID, or None.

    Reads ``sdb\\items\\lit_names.sdb`` through the shared decoder (that member's
    text is XOR-0xAA) and returns the single record with this key. Unlike
    ``resolve_item_display_name`` this makes NO native-confirmed claim: it is the
    packaged table's own text keyed by UID, so callers must present it as
    packaged provenance. A missing, duplicated or blank record returns None
    rather than a guess.
    """
    if not isinstance(item_reference, int) or isinstance(item_reference, bool):
        raise ValueError('item_reference must be an integer')
    if item_reference < 0 or item_reference > 0xffffffff:
        raise ValueError('item_reference must be an unsigned 32-bit integer')
    if sdb_pak is None:
        raise ItemTemplateError('localized item-name resource pack unavailable')
    from sdb_text import walk_sdb_auto

    records, _key = walk_sdb_auto(sdb_pak.read(r'sdb\items\lit_names.sdb'))
    matches = [text.strip() for key, text in records if key == item_reference]
    if len(matches) != 1 or not matches[0]:
        return None
    return matches[0]


def packaged_item_description(sdb_pak, item_reference):
    """The packaged description for ANY item UID, or None.

    Reads ``sdb\\items\\descriptions.sdb`` through the shared decoder (that
    member's text is XOR-0xAA) and returns the single record for this key with
    its trailing line breaks removed. As with ``packaged_item_name`` this is the
    packaged table's own text, not a native-confirmed description, so callers
    present it as packaged provenance. Missing, duplicated or blank records
    return None.
    """
    if not isinstance(item_reference, int) or isinstance(item_reference, bool):
        raise ValueError('item_reference must be an integer')
    if item_reference < 0 or item_reference > 0xffffffff:
        raise ValueError('item_reference must be an unsigned 32-bit integer')
    if sdb_pak is None:
        raise ItemTemplateError('item-description resource pack unavailable')
    from sdb_text import walk_sdb_auto

    records, _key = walk_sdb_auto(sdb_pak.read(r'sdb\items\descriptions.sdb'))
    matches = [text.rstrip('\r\n') for key, text in records
               if key == item_reference]
    if len(matches) != 1 or not matches[0].strip():
        return None
    return matches[0]


def resolve_item_display_name(sdb_pak, item_kind, item_reference):
    """Return a guarded, resource-derived name for two supported tuples.

    The exact ``lit_names.sdb`` key is the same numeric template ID already
    associated with each current-owner reference. Text is XOR-AA decoded from
    CP1251 bytes. This is a PORT_ONLY resource join, not proof of native UI use.
    """
    if (not isinstance(item_kind, int) or isinstance(item_kind, bool)
            or item_kind < 0 or item_kind > 0xffffffff):
        raise ValueError('item_kind must be an unsigned 32-bit integer')
    if (not isinstance(item_reference, int)
            or isinstance(item_reference, bool)
            or item_reference < 0 or item_reference > 0xffffffff):
        raise ValueError('item_reference must be an unsigned 32-bit integer')
    expected = _SUPPORTED_LOCALIZED_NAMES.get(
        (item_kind, item_reference))
    if expected is None:
        raise ItemTemplateError(
            'localized name is unsupported for owner kind/reference')
    if sdb_pak is None:
        raise ItemTemplateError('localized item-name resource pack unavailable')

    from sdb_text import is_cyrillic, walk_sdb

    member = r'sdb\items\lit_names.sdb'
    entries = walk_sdb(sdb_pak.read(member))
    matches = [text for key, text in entries if key == item_reference]
    if len(matches) != 1:
        raise ItemTemplateError(
            '%s has %d records for key %d'
            % (member, len(matches), item_reference))
    try:
        raw_cp1251 = matches[0].encode('cp1251')
    except UnicodeEncodeError as exc:
        raise ItemTemplateError('localized record is not CP1251') from exc
    expected_bytes, expected_text = expected
    if raw_cp1251 != expected_bytes:
        raise ItemTemplateError(
            '%s raw text for key %d does not match the supported record'
            % (member, item_reference))
    text = bytes(byte ^ 0xAA for byte in raw_cp1251).decode('cp1251')
    if text != expected_text or is_cyrillic(text) < len(text.replace(' ', '')):
        raise ItemTemplateError(
            '%s XOR-AA text for key %d failed the supported-text check'
            % (member, item_reference))
    return ItemDisplayName(
        template_id=item_reference,
        source_record=member,
        record_key=item_reference,
        raw_cp1251=raw_cp1251,
        text=text,
        evidence_level='STRONG_INFERENCE; native lookup unproven',
    )


_SUPPORTED_INSPECTION_DESCRIPTION_SHA256 = {
    (0x19, 1019): (
        '391d1b900c9b2d9997c934851cb37626'
        'dff448a1fbeff1669c32723c605ed94a'),
}


def resolve_item_inspection_detail(sdb_pak, item_kind, item_reference):
    """Resolve the one native-observed current-owner detail record.

    This bounded PORT_ONLY join admits only owner tuple (0x19, 1019), requires
    the unique exact integer key in descriptions.sdb and pins its raw CP1251
    bytes. The decoded text matched one native hover screenshot; the native
    selector/caller and any general item-detail contract remain unknown.
    """
    if (not isinstance(item_kind, int) or isinstance(item_kind, bool)
            or not isinstance(item_reference, int)
            or isinstance(item_reference, bool)
            or not 0 <= item_kind <= 0xff
            or not 0 <= item_reference <= 0xffffffff):
        raise ItemTemplateError(
            'inspection description requires integer owner kind/reference')
    expected_sha256 = _SUPPORTED_INSPECTION_DESCRIPTION_SHA256.get(
        (item_kind, item_reference))
    if expected_sha256 is None:
        raise ItemTemplateError(
            'inspection description is unsupported for owner kind/reference')
    name = resolve_item_display_name(sdb_pak, item_kind, item_reference)

    from sdb_text import walk_sdb

    member = r'sdb\items\descriptions.sdb'
    entries = walk_sdb(sdb_pak.read(member))
    matches = [text for key, text in entries if key == item_reference]
    if len(matches) != 1:
        raise ItemTemplateError(
            '%s has %d records for key %d'
            % (member, len(matches), item_reference))
    try:
        raw_cp1251 = matches[0].encode('cp1251')
        description = bytes(value ^ 0xaa for value in raw_cp1251).decode(
            'cp1251').rstrip('\r\n')
    except UnicodeError as exc:
        raise ItemTemplateError(
            '%s record for key %d is not supported CP1251'
            % (member, item_reference)) from exc
    if hashlib.sha256(raw_cp1251).hexdigest() != expected_sha256:
        raise ItemTemplateError(
            '%s raw record for key %d differs from the observed item'
            % (member, item_reference))
    if not description or '\x00' in description:
        raise ItemTemplateError(
            '%s record for key %d has no usable detail text'
            % (member, item_reference))
    return ItemInspectionDetail(
        template_id=item_reference,
        name=name,
        source_record=member,
        record_key=item_reference,
        raw_cp1251=raw_cp1251,
        description=description,
        evidence_level=(
            'PROVEN_STATIC exact-key resource decode; text matches one '
            'PROVEN_RUNTIME native hover; native selector remains unknown'),
    )


def _self_check():
    import io
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from host_data import pak_data_dir
    from pak_reader import Pak
    from PIL import Image

    items = Pak(os.path.join(pak_data_dir(), 'items.pak'))
    icon = resolve_item_icon(items, 1019)
    assert icon.source_record == 'items\\data\\1019.itm'
    assert icon.template_id == 1019 and icon.tag == 4
    assert icon.unresolved_header == (25, 40, 1)
    assert icon.puppet_path == ''
    assert icon.icon_path == 'T_QUEST_ITEM\\QST_1_0_51.bmp'
    assert icon.resource_member == 'items\\res\\t_quest_item\\qst_1_0_51.bmp'
    assert len(icon.image_bytes) == 2012
    assert icon.image_sha256 == '726e7f5e77f3b83f2c3fabd038e8075bfa24a5b43c4d9151462442dd64ef76ce'
    image = Image.open(io.BytesIO(icon.image_bytes))
    assert image.size == (30, 30) and image.mode == 'P'

    record = items.read(icon.source_record)
    for cut in (0, 3, 20, 23, 24, 27, 54):
        try:
            parse_tag4_item_record(record[:cut])
            raise AssertionError('truncated item prefix accepted at %d' % cut)
        except ItemTemplateError:
            pass
    bad_tag = bytearray(record)
    struct.pack_into('<I', bad_tag, 0, 5)
    try:
        parse_tag4_item_record(bad_tag)
        raise AssertionError('unsupported record tag accepted')
    except ItemTemplateError:
        pass
    bad_length = bytearray(record)
    struct.pack_into('<I', bad_length, 24, 0xffffffff)
    try:
        parse_tag4_item_record(bad_length)
        raise AssertionError('truncated icon path accepted')
    except ItemTemplateError:
        pass
    try:
        resolve_item_icon(items, True)
        raise AssertionError('boolean template ID accepted')
    except ValueError:
        pass
    print('item_catalog self-check passed: resource technical-name/template/icon '
          'join for ID 1019; resolver does not model ownership or native slot layout')


if __name__ == '__main__':
    _self_check()
