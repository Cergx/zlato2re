"""Reader for GoldenLand 2 save files (.sav).

Native contract (PROVEN_STATIC evidence/save-record-stream-20261003.json):
104-byte header ("Goldenland II save"), then the BT_SCRN world record
([u32 declen][u32 clen] at 0x68, zlib stream at 0x70), then u32 count and
per-level records: [u32 namelen][name][u32 A][u32 declen][u32 clen][zlib],
each decompressing to a BT_PNAME payload. slot1 walks 114 records with
zero residue.
"""
import struct
import zlib
from typing import NamedTuple

from replay.bt_vars import load_vars_full

HEADER_LEN = 104
WORLD_OFF = 0x68
STREAM_OFF = 0x70


class SavError(ValueError):
    pass


def _decompress(buf, off, dl, cl, what):
    if off + cl > len(buf):
        raise SavError('%s overruns file' % what)
    try:
        out = zlib.decompress(buf[off:off + cl])
    except Exception as e:
        raise SavError('%s zlib failed: %s' % (what, e))
    if len(out) != dl:
        raise SavError('%s length %d != %d' % (what, len(out), dl))
    return out

class SaveHeader(NamedTuple):
    year: int
    month: int
    day_of_week: int
    day: int
    hour: int
    minute: int
    second: int
    millis: int
    row_tag: bytes

    @property
    def weekday_zero(self):
        """Native post-close quick-save variant: day-of-week is absent (0)."""
        return self.day_of_week == 0


def load_header(buf):
    """Return the 104-byte file header's row-display fields.

    Layout (pinned across all 10 configured saves, Iteration1273): 19-byte
    magic, 1 variant byte at 19, u16 version 17 at 20, u16 zero at 22, u16
    year at 24, calendar u16s at 26..40 (month, day-of-week Monday=1,
    day, hour, minute, second, millis), a 10-byte ASCII row tag at
    40..50 ('Quick save' or zeros), zeros to 104. The native load menu shows
    the tag (when non-empty) plus the STORED time (which differs from file
    mtime, e.g. slot0 stored :37 vs mtime :38).
    """
    if len(buf) < HEADER_LEN:
        raise SavError('short header')
    if buf[:19] != b'Goldenland II save ':
        raise SavError('bad save magic')
    (version, _pad, year, month, dow, day, hour, minute, second,
     millis) = struct.unpack_from('<10H', buf, 20)
    if version != 17 or _pad != 0:
        raise SavError('header version/pad mismatch')
    if not (1 <= month <= 12 and dow <= 7 and 1 <= day <= 31
            and hour < 24 and minute < 60 and second < 62):
        raise SavError('header timestamp is outside calendar range')
    tag = bytes(buf[40:50])
    if any(byte > 0x7e or (byte < 0x20 and byte != 0) for byte in tag):
        raise SavError('header row tag is not ASCII/zeros')
    if tag.strip(b'\0') and tag.strip(b'\0') != b'Quick save':
        raise SavError('header row tag is not Quick save or empty')
    return SaveHeader(year, month, dow, day, hour, minute, second, millis,
                      tag)


def load_world(buf):
    """(magic, decompressed world bytes)."""
    if len(buf) < HEADER_LEN:
        raise SavError('short header')
    dl, cl = struct.unpack_from('<2I', buf, WORLD_OFF)
    out = _decompress(buf, STREAM_OFF, dl, cl, 'world')
    return out[:7], out


def _read_length_prefixed_bytes(data, off, end, field, max_length=None):
    if off + 4 > end:
        raise SavError('%s length prefix is truncated' % field)
    (length,) = struct.unpack_from('<I', data, off)
    off += 4
    if ((max_length is not None and length > max_length)
            or off + length > end):
        raise SavError('%s length exceeds its bound or BT_INFO payload'
                       % field)
    return data[off:off + length], off + length


def load_info_fields(world):
    """Return (user-name bytes, caption bytes, area key) from the unique BT_INFO.

    Server's save reader skips each top-level [8-byte tag][u32 size][payload]
    until BT_INFO, then passes its area-key string to the per-level loader.
    The user name is the first length-prefixed field of the same chunk.
    """
    off = 0
    matches = []
    while off < len(world):
        if off + 12 > len(world):
            raise SavError('truncated top-level save chunk header at %d' % off)
        tag = world[off:off + 8]
        (length,) = struct.unpack_from('<I', world, off + 8)
        body_start = off + 12
        body_end = body_start + length
        if body_end > len(world):
            raise SavError('%r chunk overruns world' % tag)
        if tag == b'BT_INFO ':
            matches.append(world[body_start:body_end])
        off = body_end

    if len(matches) != 1:
        raise SavError('expected one top-level BT_INFO chunk, found %d'
                       % len(matches))

    body = matches[0]
    end = len(body)
    off = 0
    user_name, off = _read_length_prefixed_bytes(
        body, off, end, 'BT_INFO user name')
    if off + 36 > end:
        raise SavError('BT_INFO fixed fields are truncated')
    off += 4 + 32
    caption, off = _read_length_prefixed_bytes(
        body, off, end, 'BT_INFO caption')
    area_key, off = _read_length_prefixed_bytes(
        body, off, end, 'BT_INFO area key', max_length=0x104)
    if off + 12 != end:
        raise SavError('BT_INFO trailing fixed fields do not close payload')
    try:
        return user_name, caption, area_key.decode('ascii')
    except UnicodeDecodeError as exc:
        raise SavError('BT_INFO area key is not ASCII') from exc


def load_info_clock(world):
    """Game-clock words from the BT_INFO fixed block.

    After the length-prefixed user name: one flag dword, then eight
    calendar dwords (year, month, day, day-of-week, hour, minute,
    second, millis) as stored by the native clock snapshot. These are
    GAME dates (1124..), unlike the file header timestamp.
    """
    tag = world.find(b'BT_INFO ')
    if tag < 0:
        raise SavError('BT_INFO marker absent')
    (length,) = struct.unpack_from('<I', world, tag + 8)
    body = world[tag + 12:tag + 12 + length]
    _name, off = _read_length_prefixed_bytes(
        body, 0, len(body), 'BT_INFO user name')
    if off + 36 > len(body):
        raise SavError('BT_INFO clock fields are truncated')
    _flag, year, month, day, dow, hour, minute, second, millis = \
        struct.unpack_from('<9I', body, off)
    if not (1000 <= year <= 3000 and 1 <= month <= 12 and 1 <= day <= 31
            and dow <= 7 and hour < 24 and minute < 60 and second < 62
            and millis < 1000):
        raise SavError('BT_INFO clock fields are outside calendar range')
    return (year, month, day, dow, hour, minute, second, millis)


def load_info_area_key(world):
    """Return the area key from the unique, exactly framed top-level BT_INFO."""
    return load_info_fields(world)[2]


def load_hero(world):
    """(declared_len, body) for the BT_HERO chunk of world bytes.
    Layout: b'BT_HERO ' + [u32 len] + [body len bytes], ending exactly at
    world end (final chunk) in all 10 configured slots. The root object's saved
    current LIFE is decoded separately from the root wallet.
    """
    tag = world.find(b'BT_HERO ')
    if tag < 0:
        raise SavError('BT_HERO marker absent')
    (length,) = struct.unpack_from('<I', world, tag + 8)
    body = world[tag + 12:tag + 12 + length]
    if len(body) != length or tag + 12 + length != len(world):
        raise SavError('BT_HERO span is not exact: len %d world %d tag %d'
                       % (length, len(world), tag))
    return length, body


HERO_ROOT_LIFE_OFFSET = 3 * 4 + 0x11c


def load_hero_root_attrs(world):
    """The root object's 71-dword block (same shape as child blocks).

    The calculator copies 0x47 dwords of this block (0x14007e20) and
    reads the seven attributes at slots 0..6, so the hero's priority
    inputs come from here.
    """
    try:
        _length, body = load_hero(world)
    except struct.error as exc:
        raise SavError('BT_HERO header is truncated') from exc
    if HERO_ROOT_LIFE_OFFSET > len(body):
        raise SavError('BT_HERO root block is truncated')
    return struct.unpack_from('<71i', body, 12)


class SavedHeroRootState(NamedTuple):
    current_life: int


def load_hero_root_state(world):
    """Decode only current LIFE from the serialized BT_HERO root object.

    The native type-2 root restore reads three dwords followed by a 0x11c-byte
    block; the next signed dword is actor+0x14fc current LIFE. This identifies
    the serialized root object's field, not its relationship to a visible
    player or any per-level actor.
    """
    try:
        _length, body = load_hero(world)
    except struct.error as exc:
        raise SavError('BT_HERO header is truncated') from exc
    if HERO_ROOT_LIFE_OFFSET + 4 > len(body):
        raise SavError('BT_HERO root current-LIFE field is truncated')
    return SavedHeroRootState(
        struct.unpack_from('<i', body, HERO_ROOT_LIFE_OFFSET)[0])


def load_hero_root_position(world):
    """The root object's leading dword pair: the hero's saved cell.

    The native type-2 root restore reads three dwords before the
    0x11c-byte block (the layout save_editor anchors HERO_ROOT_LIFE_OFFSET
    on); the first two are the FUN_140011ac position pair the placed
    children also carry, the third is the heading. Numeric corroboration:
    for runtime/disposable/base slot1 the pair is (73, 81), exactly the
    cell of the live RL_5 capture of the same hero (initial world 882,733
    in evidence/scenarios/slot1-rl5-movement.json). Returns (x, y).
    """
    try:
        _length, body = load_hero(world)
    except struct.error as exc:
        raise SavError('BT_HERO header is truncated') from exc
    if 8 > len(body):
        raise SavError('BT_HERO root position is truncated')
    return struct.unpack_from('<2i', body, 0)


def load_hero_root_pools(world):
    """Hero root LIFE/EP/AP pool dwords (actor+0x14fc/+0x1500/+0x1504).

    The three dwords follow the 0x11c block consecutively, exactly
    as in placed-actor child records (SavedChildActor). Verified on
    slot0 (21/21/12), slot1 (80/50/38: ENERGY 50 and AP 38 match
    live HUD/drain observations) and slot8 (21/21/12).
    """
    try:
        _length, body = load_hero(world)
    except struct.error as exc:
        raise SavError('BT_HERO header is truncated') from exc
    if HERO_ROOT_LIFE_OFFSET + 12 > len(body):
        raise SavError('BT_HERO root pool fields are truncated')
    return struct.unpack_from('<3i', body, HERO_ROOT_LIFE_OFFSET)


class SavedWalletItem(NamedTuple):
    kind: int
    item_reference: int
    amount: int
    condition: int = 100
    flags: int = 0


class SavedWallet(NamedTuple):
    items: tuple[SavedWalletItem, ...]

    @property
    def money(self):
        """Native kind-0x12 total, distinct from a reference-key query."""
        total = sum(item.amount for item in self.items
                    if item.kind == 0x12) & 0xffffffff
        return total - 0x100000000 if total & 0x80000000 else total

    def count_reference(self, reference):
        """Native RS_GetItemCountI primitive: sum owned items by +0xa8 key."""
        total = sum(item.amount for item in self.items
                    if item.item_reference == reference) & 0xffffffff
        return total - 0x100000000 if total & 0x80000000 else total


def load_hero_wallet(world):
    """Decode the BT_HERO root actor's +0x10 owned-item wallet."""
    wallet, _worn = load_hero_inventory(world)
    return wallet


def load_hero_worn(world):
    """Return item records from the BT_HERO root actor's +0x109c worn owner.

    Order is the saved container order (after the load-time wear gate),
    not a mapping to body or hand slots.
    """
    _wallet, worn = load_hero_inventory(world)
    return worn


def _load_hero_group_mods(world, selected):
    """(kind, reference, ((effect, amount), ...)) for one inline owner group."""
    try:
        _length, body = load_hero(world)
    except struct.error as exc:
        raise SavError('BT_HERO header is truncated') from exc
    records = []
    for group, _, off, extras, count in _owner_records(body):
        if group != selected:
            continue
        records.append((
            struct.unpack_from('<I', body, off + 8)[0],
            struct.unpack_from('<I', body, off + 0xa8)[0],
            tuple(struct.unpack_from('<Ii', body, extras + row * 0x14)
                  for row in range(count))))
    return tuple(records)


def load_hero_worn_mods(world):
    """Worn (kind, reference, ((effect, amount), ...)) in saved container order."""
    return _load_hero_group_mods(world, 2)


def load_hero_effect_mods(world):
    """The sheet-effect input: worn mods plus failing backpack records.

    One set for every consumer (hero card, saved view, turn priorities).
    Measured: a clothing record sitting in the backpack still contributes
    its saved effects when it fails its group requirement (297 in the
    backpack by file edit alone: sheet intelligence 11,
    runs/re-2797-probe-sheetA.png), while aggregating the whole backpack is
    refuted by the retained base frames - the narrow rule reproduces every
    retained and new native point
    (evidence/rl5-c618-effect-source-census-and-probe-20261221.json).
    """
    try:
        from replay.hero_card import effect_source_mods
        from replay.hero_core import parse_hero_core
        from replay.xp_level import xp_to_level
        core = parse_hero_core(world)
    except Exception:
        return load_hero_worn_mods(world)
    return effect_source_mods(load_hero_worn_mods(world),
                              _load_hero_group_mods(world, 1), core['stats'],
                              xp_to_level(core['xp']))


def _relocate_wear_gate(world, wallet, worn):
    """(wallet, worn) after the native load-time wear gate.

    A clothing record failing its explicit constitution requirement, or a
    class-15 accessory whose minimum-level word exceeds the hero level, is
    returned to the backpack at load, appended in worn order
    (native menu-saves: tests/fixtures/slot1_equipment_destination.json
    plus runs/re-2783/resave-dword8.sav; class-15 level rule: RE-C643 r2
    Iteration2952 native F5 readouts, runs/re-2952/resave-V*.sav).
    This is the native GROUP check; the sheet-effect check is separate
    (hero_card._gated_worn_mods). In memory only - the save file is never
    rewritten.
    """
    try:
        from replay.hero_card import _group_gated_worn_mods
        from replay.hero_core import parse_hero_core
        from replay.xp_level import xp_to_level
        core = parse_hero_core(world)
        dropped = _group_gated_worn_mods(
            load_hero_worn_mods(world), core['stats'],
            xp_to_level(core['xp']))
    except Exception:
        return wallet, worn
    if not dropped:
        return wallet, worn
    moved = tuple(item for item in worn
                  if item.item_reference in dropped)
    stayed = tuple(item for item in worn
                   if item.item_reference not in dropped)
    return tuple(wallet) + moved, stayed


def load_hero_inventory(world):
    """Return (wallet, worn records) after the load-time wear gate."""
    wallet, worn = _load_hero_owner_items(world, (1, 2))
    wallet, worn = _relocate_wear_gate(world, wallet, worn)
    return SavedWallet(wallet), worn


def _load_hero_owner_items(world, selected_groups):
    """Decode selected owners while validating all three inline groups.

    Iteration864 pins the native writer/reader pair: three dwords, 0x11c
    bytes, three dwords, 0x600 bytes, then three inline owner groups for
    actor+0x0c, +0x10 and +0x109c. A nonzero presence word precedes a count;
    each item is 0xc0 bytes followed by a count of 0x14-byte extra records.
    Saved kind +0x08, native-count reference +0xa8, and signed amount +0xb0
    are retained. Serialized pointers, runtime item/owner IDs, other
    properties, additional actors and the remainder of the root actor are
    not restored.
    """
    try:
        _length, body = load_hero(world)
    except struct.error as exc:
        raise SavError('BT_HERO header is truncated') from exc
    owners = {i: [] for i in selected_groups}
    for group, _, off, _, _ in _owner_records(body):
        items = owners.get(group)
        if items is not None:
            items.append(SavedWalletItem(
                struct.unpack_from('<I', body, off + 8)[0],
                struct.unpack_from('<I', body, off + 0xa8)[0],
                struct.unpack_from('<i', body, off + 0xb0)[0],
                struct.unpack_from('<i', body, off + 0xb4)[0],
                struct.unpack_from('<I', body, off + 0xc)[0]))
    return tuple(tuple(items) for items in owners.values())


def _walk_owner_groups(body):
    """Walk the three inline owner groups; return (records, end_offset).

    Records are (group, ordinal, item offset, extras offset, count).
    Raises SavError with the same messages _owner_records always did.
    """
    off = 3 * 4 + 0x11c + 3 * 4 + 0x600
    records = []

    def word():
        nonlocal off
        if off + 4 > len(body):
            raise SavError('BT_HERO inventory word is truncated')
        value = struct.unpack_from('<I', body, off)[0]
        off += 4
        return value

    for group in range(3):
        if not word():
            continue
        count = word()
        if count > (len(body) - off) // (0xc0 + 4):
            raise SavError('BT_HERO inventory item count exceeds payload')
        for ordinal in range(count):
            if off + 0xc0 > len(body):
                raise SavError('BT_HERO item record is truncated')
            item = off
            off += 0xc0
            extra_count = word()
            if extra_count > (len(body) - off) // 0x14:
                raise SavError('BT_HERO item extras exceed payload')
            records.append((group, ordinal, item, off, extra_count))
            off += extra_count * 0x14
    return records, off


def _owner_records(body):
    """Yield group, ordinal, item offset, extras offset and count within BT_HERO."""
    records, _end = _walk_owner_groups(body)
    yield from records


class SavedChildActor(NamedTuple):
    """One placed-actor container child (native FUN_1401e758 record).

    name: placement tech name (e.g. 'L2_1.P143_Zemfira').
    position_pair: the FUN_140011ac dword pair.
    life/ep/ap: pool dwords at actor+0x14fc/+0x1500/+0x1504.
    name_id: first preamble dword = dynamic lit-name id
    (sdb/persons/dynamiclitnames.sdb key; slot1: Zemfira 46,
    Evil_Ghost/Ilon 49 — evidence/dur168-kind-field-20261215).
    attrs: the 71-dword attribute block (same shape as the root block;
    slots 0..6 = STR, CON, DEX, PER, INT, WIS, LUCK, dword 35 is the
    doubling input 0x1400cb64(key, 0x18) reads).
    containers: three parsed containers (None when absent); each is a
    tuple of item records (48 signed dwords of the 0xc0 record).
    attrs_offset: the block's byte offset in the hero body (a parse
    position for editors, not saved data).
    """

    name: str
    position_pair: tuple
    life: int
    ep: int
    ap: int
    name_id: int = 0
    attrs: tuple = ()
    containers: tuple = ()
    attrs_offset: int = -1


class SavedHeroTail(NamedTuple):
    """BT_HERO tail after the owner groups (native FUN_1401e690 tail +
    FUN_1401d84c + FUN_1401e340 container header + placed children).

    pre_dwords: the two FUN_1400126c dwords after the groups.
    stamps: the 128-byte regen stamp region (actor+0xf5c..+0xfbc).
    status_records: count x 5 signed dwords (actor+0x110c, stride 0x14;
    field0 = IDSPEC id).
    container_header: FUN_1401e340 leading dword (child count in saves
    observed: 0 clean, 2 combat).
    children: placed-actor records parsed to exact chunk end.
    trailing_children_len: bytes after the container header (kept for
    span reporting; children are parsed from it).
    """

    pre_dwords: tuple
    stamps: bytes
    status_records: tuple
    container_header: int
    trailing_children_len: int
    children: tuple = ()


def load_hero_tail(world):
    """Parse the BT_HERO tail exactly (evidence/bt-hero-tail-parity-20261213).

    Raises SavError on truncation or a status count exceeding payload.
    """
    try:
        _length, body = load_hero(world)
    except struct.error as exc:
        raise SavError('BT_HERO header is truncated') from exc
    _records, off = _walk_owner_groups(body)

    def need(nbytes, what):
        if off + nbytes > len(body):
            raise SavError('BT_HERO tail truncated at %s' % what)

    need(8 + 128 + 4, 'stamps')
    pre_dwords = struct.unpack_from('<2i', body, off)
    stamps = bytes(body[off + 8:off + 8 + 128])
    off += 8 + 128
    (count,) = struct.unpack_from('<i', body, off)
    off += 4
    if count < 0 or count > (len(body) - off) // 0x14:
        raise SavError('BT_HERO status count exceeds payload')
    status_records = tuple(
        struct.unpack_from('<5i', body, off + row * 0x14)
        for row in range(count))
    off += count * 0x14
    need(4, 'container header')
    (container_header,) = struct.unpack_from('<i', body, off)
    off += 4
    children = _parse_child_actors(body, off)
    return SavedHeroTail(pre_dwords, stamps, status_records,
                          container_header, len(body) - off, children)


def _parse_child_actors(body, off):
    """Parse placed-actor children (FUN_1401e758 sequence) to exact end.

    Grammar per child: string, 2 dwords, pair, 3 dwords, 0x20 block,
    dword, dword, string, 3 dwords, string, string, dword, 0x11c block,
    discard dword, LIFE/EP/AP dwords, dword, 3 containers (presence
    dword; if nonzero: count dword, items of 0xc0 + count*0x14), then
    tail (128B stamps, status count, count*0x14 records).
    """
    children = []
    end = len(body)

    def dword():
        nonlocal off
        if off + 4 > end:
            raise SavError('BT_HERO child record truncated')
        value = struct.unpack_from('<i', body, off)[0]
        off += 4
        return value

    def text():
        nonlocal off
        if off + 4 > end:
            raise SavError('BT_HERO child string truncated')
        (nbytes,) = struct.unpack_from('<I', body, off)
        off += 4
        if nbytes > end - off:
            raise SavError('BT_HERO child string truncated')
        out = bytes(body[off:off + nbytes])
        off += nbytes
        return out.decode('cp1251')

    def skip(nbytes):
        nonlocal off
        if nbytes < 0 or off + nbytes > end:
            raise SavError('BT_HERO child record truncated')
        off += nbytes

    def container():
        if dword() == 0:
            return None
        items = []
        for _ in range(dword()):
            if off + 0xc0 > end:
                raise SavError('BT_HERO child item record truncated')
            record = struct.unpack_from('<48i', body, off)
            skip(0xc0)
            extra = dword()
            if extra < 0:
                raise SavError('BT_HERO child item extra count negative')
            skip(extra * 0x14)
            items.append(record)
        return tuple(items)


    while off < end:
        name = text()
        name_id = dword()
        dword()
        pair = (dword(), dword())
        dword()
        dword()
        dword()
        skip(0x20)
        dword()
        dword()
        text()
        dword()
        dword()
        dword()
        dword()
        text()
        text()
        dword()
        if off + 0x11c > end:
            raise SavError('BT_HERO child record truncated')
        attrs_offset = off
        attrs = struct.unpack_from('<71i', body, off)
        off += 0x11c
        dword()
        life = dword()
        ep = dword()
        ap = dword()
        dword()
        containers = (container(), container(), container())
        skip(128)
        scount = dword()
        if scount < 0:
            raise SavError('BT_HERO child status count negative')
        skip(scount * 0x14)
        children.append(SavedChildActor(name, pair, life, ep, ap, name_id,
                                        tuple(attrs), containers,
                                        attrs_offset))

    return tuple(children)





def iter_records(buf):
    """Yield (name, A, payload, end_off) for each per-level record."""
    _magic, world = load_world(buf)
    off = STREAM_OFF + struct.unpack_from('<I', buf, WORLD_OFF + 4)[0]
    count = struct.unpack_from('<I', buf, off)[0]
    off += 4
    for _ in range(count):
        nl = struct.unpack_from('<I', buf, off)[0]
        off += 4
        name = buf[off:off + nl].decode('ascii')
        off += nl
        a, dl, cl = struct.unpack_from('<3I', buf, off)
        off += 12
        out = _decompress(buf, off, dl, cl, name)
        off += cl
        yield name, a, out, off

def load_vars(world):
    """Return (count, [(name, value, kind)]) from the decompressed world."""
    tag = world.find(b'BT_VARS ')
    if tag < 0:
        raise SavError('BT_VARS marker absent')
    payload = tag + 12
    if payload > len(world):
        raise SavError('BT_VARS header truncated')
    total, = struct.unpack_from('<I', world, tag + 8)
    end = payload + total
    if end > len(world):
        raise SavError('BT_VARS overruns world')
    try:
        rows = load_vars_full(memoryview(world)[tag:end])
    except ValueError as exc:
        raise SavError(str(exc)) from exc
    return len(rows), rows


def load(buf):
    """(world_bytes, [(name, A, payload)]). Raises on trailing residue."""
    world_magic, world = load_world(buf)
    recs, end = [], None
    for n, a, p, end in iter_records(buf):
        recs.append((n, a, p))
    if end != len(buf):
        raise SavError('trailing residue %d bytes' % (len(buf) - end))
    return (world_magic, world), recs
