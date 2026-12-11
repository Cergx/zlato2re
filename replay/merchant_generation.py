"""First-pass merchant stock generation from a parsed .inv template.

Port of the confirmed part of Server.dll `sub_1404b1c0` (first pass),
decoded instruction-level with Zword (store `zword-clean3`):

- level gate: `min_level + level_offset <= level <= max_level + level_offset`
  (`level_offset` is the f32 at person+0x44; its source is not resolved,
  inv008 has no `level_offset` header key). Gate failure consumes no rolls.
- chance roll `sub_14006288(thr)`: thr <= 0 -> fail and thr > 1 -> pass,
  both without a draw; otherwise one rand draw, pass iff
  `rand * CHANCE_SCALE_F32 < thr` (strict), thr == 1.0 draws.
  Site threshold: `f32(0.01 * f32(chance_percent))`.
- quantity roll `sub_140061e4(min, max)`: max <= min returns min without
  a draw; else one draw,
  `min + trunc((max - min + 0.99999) * (rand * QTY_SCALE_F64))`.
- spawn loop: amount = min(template cap, remaining); modifiers only when
  amount == 1, flags & 4 and the template's existing-mod field (+0x78) is 0:
    - flags & 0x40: thresholds 0.09, 0.08, ..., 0.01 (9 * 0.01f decreasing),
      at most 9 rolls;
    - otherwise: thresholds 0.45, 0.30, 0.15 (step -0.15f from 0.45f),
      at most 3 rolls.
  A pass sequence adds modifiers via `sub_14047284(item, attempts)`.
  That chain is partly ported: candidates come from the item object's
  special list (clone of the .itm template list), filtered to the
  manager's kind-valid specials; while more remain than `attempts`, it
  removes `qty_roll(0, count-1)` picks (order-preserving), consuming
  one draw per pick while count > 1. Each kept special then builds
  its 20-byte record (tier pick, amount-range pick, scaled amount
  roll, adjustment roll — `_build_mod_record`) from an explicit
  `SpecialTemplate`. The specials.scr -> native-field mapping lives
  in the EXE specials manager loader (`scripts/item_class_specials/
  specials.scr`, path string present in GoldenLand.exe) and is the
  first missing source; without wired templates kept specials carry
  `mods_unresolved=True`.

The RNG is explicit input state: `MsvcRand(state)` is the MSVC core
`sub_1406c09f` (`state = state*0x343FD + 0x269EC3`, output bits 16..30).
Which state the native process holds at first entry depends on the
wall-clock srand seed at server init plus every intervening draw; that
state is not in any save and is therefore a caller-supplied input here.

Second pass (`0x1404b64c` loop, modifier branch at `0x1404b9f5`): entry
is unconditional after the first pass completes (loop-exit `jmp` to
`0x1404b64c`, or fallthrough from the create-fail registration block);
only a zero row count returns early. It therefore runs at first
creation in the same call, not only on update. Mechanics ported in
`generate_second_pass`: same level gate; row chance == 0.0 spawns
without a roll; otherwise one roll with
`thr = f32((chance_f32 * 0.01) / person38_f32)`. Quantity (segment
`0x1404b718`, `fld dword` 1.0f at `0x14091EE8` — not a qword load):
ends in `qty_roll(a, b)` with `a = ceil_trunc(min_qty / d)` and
`b = ceil_trunc(max_qty / d)`, d = f32 at person+0x3C, where
`ceil_trunc(x) = trunc(x)` if x is integral else `trunc(x + 1)`
(unsigned-adjusted dividends for negative ints). It draws iff b > a.
(An earlier max_qty reduction from a qword misread of the constant is
withdrawn.) The modifier branch mirrors the first pass
thresholds/caps (`_mod_attempts` reused).

Header mapping (parser `sub_14047784` stores, template struct):
`regenerate_chance` -> person+0x40 as `f32(value * 0.01)`;
`chance_decrease` -> person+0x38 raw f32; `quantity_decrease` ->
person+0x3C raw f32; `level_offset` -> person+0x44 raw f32.
`stock_params_from_header` applies exactly this to a `parse_inv`
header; `generate_stock_from_inv` wires it into a full loader call.

Entry gate (prologue, before both passes): the loader always rolls
`chance_roll(person40_f32)`; only if it fails **and** arg4 == 0 does it
return without generating. Callers decoded: `0x14018990` site
`0x14018d19` pushes arg4=1, `0x1401edc4` site `0x1401f144` pushes
arg4=1, `0x1401e758` site `0x1401ebb7` pushes arg4=0. The roll consumes
a draw whenever the threshold is in (0, 1], bypass or not. Sources of
the person fields +0x38/+0x40 (pass2 divisor / entry threshold) are not
resolved; both are explicit inputs to `generate_stock`.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, replace


def _f32_from_hex(byte_order_hex: str) -> float:
    return struct.unpack('<f', bytes.fromhex(byte_order_hex))[0]


def _f64_from_hex(byte_order_hex: str) -> float:
    return struct.unpack('<d', bytes.fromhex(byte_order_hex))[0]


def f32(value: float) -> float:
    """Round a Python float to the nearest f32 value (as a double)."""
    return struct.unpack('<f', struct.pack('<f', value))[0]


# Native FP constants (Server.dll .rdata, instruction-decoded sites).
CHANCE_SCALE_F32 = _f32_from_hex('00010038')   # 0x1408D7C4, ~1/32767
QTY_SCALE_F64 = _f64_from_hex('800040002000003f')  # 0x1408D7B8
QTY_SPAN_ADD_F64 = _f64_from_hex('1d774a07ebffef3f')  # 0x1408D7B0 = 0.99999
PERCENT_SCALE_F64 = 0.01                       # 0x14091EE0
MOD0X40_STEP_F32 = _f32_from_hex('0ad7233c')   # 0x14091EEC ~= 0.01f
MOD_STEP_F32 = _f32_from_hex('9a9919be')       # 0x14091EF0 = -0.15f
MOD_BASE_F32 = _f32_from_hex('6666e63e')       # 0x14091EF4 = 0.45f (push 3EE66666h)


class MsvcRand:
    """MSVC rand core `sub_1406c09f` with explicit state input."""

    def __init__(self, state: int = 0):
        self.state = state & 0xFFFFFFFF
        self.draws = 0

    def rand(self) -> int:
        self.state = (self.state * 0x343FD + 0x269EC3) & 0xFFFFFFFF
        self.draws += 1
        return (self.state >> 16) & 0x7FFF


def chance_roll(rng, thr: float) -> bool:
    """`sub_14006288`: fast paths consume no draw (thr <= 0 / thr > 1)."""
    if thr <= 0.0:
        return False
    if thr > 1.0:
        return True
    return rng.rand() * CHANCE_SCALE_F32 < thr


def qty_roll(rng, minimum: int, maximum: int) -> int:
    """`sub_140061e4`: returns minimum without a draw when maximum <= minimum."""
    if maximum <= minimum:
        return minimum
    offset = int(((maximum - minimum) + QTY_SPAN_ADD_F64)
                 * (rng.rand() * QTY_SCALE_F64))
    return minimum + offset


@dataclass(frozen=True)
class ItemTemplate:
    """Per-tech inputs the loader reads from the created item row.

    cap: amount cap at row+0x34 (None = uncapped); flags: row+0xC;
    existing_mod_field: row+0x78, nonzero skips the modifier branch.
    """
    cap: int | None = None
    flags: int = 0
    existing_mod_field: int = 0
    # Itemclass name for loader-default candidate pools ('' = no scr
    # class for this item; native kind key is the .itm hdr0 index,
    # cloned into item+8 and passed to the specials manager).
    itemclass: str | None = None
    # sub_14047284 inputs: item-template special candidates (item+0x4C
    # list) and the manager's kind-valid special set for filtering.
    # None = source not wired (selection unresolved, no draws consumed).
    special_candidates: tuple[int, ...] | None = None
    valid_specials: frozenset[int] | None = None
    # Native special-template records by special_id (manager
    # [0x14088df4] vtable+0x1c lookup). None = record source not wired.
    special_templates: dict[int, 'SpecialTemplate'] | None = None


@dataclass(frozen=True)
class SpecialTemplate:
    """Native special record layout used by the record builder.

    tier_present: nonzero flags at +0x6C/+0x7C/+0x8C; tier_flags:
    +0x68/+0x78/+0x88; tier_scale: f32 +0x70/+0x80/+0x90;
    amount_modes: +0x08/+0x18/+0x28; amount_factors: f32
    +0x10/+0x20/+0x30; range_present: nonzero +0x0C/+0x1C/+0x2C.
    Semantics (EXE loader `0x4216ac` stores): tier slots are the VALUE
    rows in file order (flag bit at +0x68.., access at +0x6C..,
    baseval f32 at +0x70..); amount slots are the first three TIME
    rows in file order (flag bit at +0x08.., access at +0x0C..,
    mod_val f32 at +0x10..). Flag bits are registered by `0x42016c`:
    VALUE 0x40/0x80/0x100, TIME 0x1/0x2/0x4/0x8/0x10/0x20.
    """
    tier_present: tuple[bool, bool, bool]
    tier_flags: tuple[int, int, int]
    tier_scale: tuple[float, float, float]
    amount_modes: tuple[int, int, int]
    amount_factors: tuple[float, float, float]
    range_present: tuple[bool, bool, bool]


@dataclass(frozen=True)
class GeneratedInstance:
    tech: str
    amount: int
    condition: int = 100
    mod_attempts: int = 0
    specials: tuple[int, ...] = ()
    mod_records: tuple[tuple[int, int, int, int, int], ...] = ()
    mods_unresolved: bool = False


def _build_mod_record(rng, special_id: int, tmpl: SpecialTemplate,
                      level: int) -> tuple[int, int, int, int, int]:
    """One 20-byte record from `sub_14047284` (`0x14047499` loop).

    Roll order: tier pick `qty_roll(0, tiers-1)`, amount-range pick
    `qty_roll(0, ranges-1)`, amount `qty_roll(lo, hi)` from
    `scaled = trunc(level * tier_scale * amount_factor)`, then the
    flags&0x80 / amount==1 adjustment roll. Fields +0xC/+0x10 stay 0
    (zeroed stack record, never written in the decoded segment).
    """
    present = [i for i, p in enumerate(tmpl.tier_present) if p]
    pick = qty_roll(rng, 0, len(present) - 1)
    flags = 0
    scale = 0.0
    if pick < len(present):
        tier = present[pick]
        flags = tmpl.tier_flags[tier]
        scale = float(f32(tmpl.tier_scale[tier]))
    eax = qty_roll(rng, 0, sum(tmpl.range_present) - 1)
    mode = 0
    for tier in range(3):
        if not tmpl.range_present[tier]:
            continue
        if eax == 0:
            scale *= float(f32(tmpl.amount_factors[tier]))
            mode = tmpl.amount_modes[tier]
            break
        eax -= 1
    flags_rec = flags | mode
    scaled = int(level * scale)
    if scale < 0.0:
        lo = scaled >> 1
        if lo < 0:
            lo = -1
        hi = scaled if scaled >= 0 else -1
        amount = qty_roll(rng, lo, hi)
        if flags_rec & 0x80:
            if amount > -3:
                amount -= qty_roll(rng, 0, 3)
        elif amount == -1:
            amount -= qty_roll(rng, 0, 1)
    else:
        lo = scaled >> 1
        if lo <= 0:
            lo = 1
        hi = scaled if scaled > 0 else 1
        amount = qty_roll(rng, lo, hi)
        if flags_rec & 0x80:
            if amount < 3:
                amount += qty_roll(rng, 0, 3)
        elif amount == 1:
            amount += qty_roll(rng, 0, 1)
    return (special_id, amount, flags_rec, 0, 0)


def _apply_modifiers(rng, template: ItemTemplate, attempts: int, level: int):
    """`sub_14047284` selection + record build (decoded `0x14047284`+).

    Candidates (item+0x4C list) are kept only when present in the
    manager's kind-valid list, then `qty_roll(0, count-1)` picks are
    removed (order-preserving) while more remain than attempts; each
    kept special then builds its record (see `_build_mod_record`).
    Returns (kept_special_ids, records, unresolved); unresolved is True
    when candidate/record sources are not wired for a kept special.
    """
    if attempts == 0:
        return (), (), False
    if template.special_candidates is None or template.valid_specials is None:
        return (), (), True
    selected = [s for s in template.special_candidates
                if s in template.valid_specials]
    while len(selected) > attempts:
        del selected[qty_roll(rng, 0, len(selected) - 1)]
    if not selected:
        return (), (), False
    templates = template.special_templates
    if templates is None or any(s not in templates for s in selected):
        return tuple(selected), (), True
    records = tuple(_build_mod_record(rng, s, templates[s], level)
                    for s in selected)
    return tuple(selected), records, False


def _mod_attempts(flags: int, rng) -> int:
    """Modifier roll branch at 0x1404BAD9; returns attempts (0 = no add)."""
    attempts = 0
    if flags & 0x40:
        if not chance_roll(rng, f32(9.0 * MOD0X40_STEP_F32)):
            return 0
        while True:
            attempts += 1
            if attempts >= 9:
                return attempts
            thr = f32((9 - attempts) * MOD0X40_STEP_F32)
            if not chance_roll(rng, thr):
                return attempts
    else:
        if not chance_roll(rng, MOD_BASE_F32):
            return 0
        while True:
            attempts += 1
            if attempts >= 3:
                return attempts
            thr = f32(attempts * MOD_STEP_F32 + MOD_BASE_F32)
            if not chance_roll(rng, thr):
                return attempts


def generate_first_pass(rows, level: int, rng, templates, *,
                        level_offset: float = 0.0,
                        condition: int = 100) -> list[GeneratedInstance]:
    """Confirmed first-pass generation over parsed .inv rows.

    rows: parse_inv items ({'id': tech, 'nums': [min_level, max_level,
    chance_percent, min_qty, max_qty]}). templates: tech -> ItemTemplate;
    a missing tech fails closed with KeyError.
    """
    offset = f32(level_offset)
    out: list[GeneratedInstance] = []
    for row in rows:
        nums = row['nums']
        if len(nums) < 5:
            raise ValueError(f'inv row needs 5 nums: {row!r}')
        min_level, max_level, chance_pct, min_qty, max_qty = nums[:5]
        if not (min_level + offset <= level <= max_level + offset):
            continue
        thr = f32(PERCENT_SCALE_F64 * f32(chance_pct))
        if not chance_roll(rng, thr):
            continue
        if f32(chance_pct) == 0.0:
            continue
        remaining = qty_roll(rng, min_qty, max_qty)
        if remaining <= 0:
            continue
        template = templates[row['id']]
        while remaining > 0:
            if template.cap is None:
                amount = remaining
            else:
                amount = min(template.cap, remaining)
            if amount <= 0:
                raise ValueError(
                    f'non-positive amount for {row["id"]!r}: cap={template.cap}')
            attempts = 0
            specials: tuple[int, ...] = ()
            records: tuple[tuple[int, int, int, int, int], ...] = ()
            unresolved = False
            if (amount == 1 and template.flags & 4
                    and template.existing_mod_field == 0):
                attempts = _mod_attempts(template.flags, rng)
                specials, records, unresolved = _apply_modifiers(
                    rng, template, attempts, level)
            out.append(GeneratedInstance(
                tech=row['id'], amount=amount, condition=condition,
                mod_attempts=attempts, specials=specials,
                mod_records=records, mods_unresolved=unresolved))
            remaining -= amount
    return out


def _ceil_trunc(x: float) -> int:
    """Trunc toward zero, or trunc(x + 1) when x is not integral.

    Mirrors the two fist/compare rounds of the `0x1404b718` segment
    (store trunc(x); if the stored integer differs from x, store
    trunc(x + 1) instead).
    """
    t = int(x)
    return t if t == x else int(x + 1.0)


def _pass2_qty_arg(value: int, divisor: float) -> int:
    unsigned = value if value >= 0 else value + 2**32
    return _ceil_trunc(unsigned / divisor)


def generate_second_pass(rows, level: int, rng, templates, *,
                         level_offset: float = 0.0, chance_divisor,
                         qty_divisor,
                         condition: int = 100) -> list[GeneratedInstance]:
    """Second-pass sweep (`0x1404b64c`) in the same loader call.

    chance_divisor is the f32 at person+0x38 and qty_divisor the f32 at
    person+0x3C (sources unresolved; required explicit inputs — a row
    reaching either computation with a divisor of None fails closed).
    Quantity ends in `qty_roll(_ceil_trunc(min/d), _ceil_trunc(max/d))`
    (segment `0x1404b718`; draws iff the max arg exceeds the min arg).
    Modifier entry/thresholds mirror the first pass (branch `0x1404b9f5`).
    """
    offset = f32(level_offset)
    out: list[GeneratedInstance] = []
    for row in rows:
        nums = row['nums']
        if len(nums) < 5:
            raise ValueError(f'inv row needs 5 nums: {row!r}')
        min_level, max_level, chance_pct, _min_qty, max_qty = nums[:5]
        if not (min_level + offset <= level <= max_level + offset):
            continue
        if f32(chance_pct) != 0.0:
            if chance_divisor is None:
                raise ValueError(
                    'pass2 chance divisor (person+0x38) is required')
            divisor = f32(chance_divisor)
            if divisor == 0.0:
                thr = float('inf')  # fdiv by zero -> passes without a draw
            else:
                thr = f32((f32(chance_pct) * PERCENT_SCALE_F64) / divisor)
            if not chance_roll(rng, thr):
                continue
        if qty_divisor is None:
            raise ValueError(
                'pass2 qty divisor (person+0x3C) is required')
        qdiv = f32(qty_divisor)
        if qdiv == 0.0:
            raise ValueError(
                'pass2 qty divisor (person+0x3C) is zero; native '
                'indefinite-value path is not ported')
        remaining = qty_roll(
            rng, _pass2_qty_arg(_min_qty, qdiv),
            _pass2_qty_arg(max_qty, qdiv))
        if remaining <= 0:
            continue
        template = templates[row['id']]
        while remaining > 0:
            if template.cap is None:
                amount = remaining
            else:
                amount = min(template.cap, remaining)
            if amount <= 0:
                raise ValueError(
                    f'non-positive amount for {row["id"]!r}: cap={template.cap}')
            attempts = 0
            specials: tuple[int, ...] = ()
            records: tuple[tuple[int, int, int, int, int], ...] = ()
            unresolved = False
            if (amount == 1 and template.flags & 4
                    and template.existing_mod_field == 0):
                attempts = _mod_attempts(template.flags, rng)
                specials, records, unresolved = _apply_modifiers(
                    rng, template, attempts, level)
            out.append(GeneratedInstance(
                tech=row['id'], amount=amount, condition=condition,
                mod_attempts=attempts, specials=specials,
                mod_records=records, mods_unresolved=unresolved))
            remaining -= amount
    return out


def generate_stock(rows, level: int, rng, templates, *,
                   entry_threshold: float, entry_bypass: bool = False,
                   level_offset: float = 0.0, pass2_chance_divisor,
                   pass2_qty_divisor,
                   condition: int = 100) -> list[GeneratedInstance]:
    """Full loader call: prologue gate roll, first pass, second pass.

    entry_threshold is the f32 at person+0x40 (source unresolved). The
    roll always happens; a failed roll aborts generation only when
    entry_bypass is False (native arg4 == 0).
    """
    if not chance_roll(rng, f32(entry_threshold)) and not entry_bypass:
        return []
    first = generate_first_pass(
        rows, level, rng, templates,
        level_offset=level_offset, condition=condition)
    second = generate_second_pass(
        rows, level, rng, templates,
        level_offset=level_offset, chance_divisor=pass2_chance_divisor,
        qty_divisor=pass2_qty_divisor, condition=condition)
    return first + second


@dataclass(frozen=True)
class StockParams:
    """Loader person-field scalars derived from an .inv header."""
    entry_threshold: float
    pass2_chance_divisor: float
    pass2_qty_divisor: float
    level_offset: float = 0.0


def _header_one(header, key: str) -> float:
    values = header.get(key)
    if not values:
        raise ValueError(f'inv header missing {key!r}')
    return float(values[0])


def stock_params_from_header(header) -> StockParams:
    """Parser stores (`sub_14047784`): regenerate_chance is scaled by the
    f64 constant 0.01 into person+0x40; chance_decrease/quantity_decrease
    are stored raw into person+0x38/+0x3C; level_offset raw into +0x44
    (absent key -> 0.0)."""
    level_offset = 0.0
    if header.get('level_offset'):
        level_offset = f32(float(header['level_offset'][0]))
    return StockParams(
        entry_threshold=f32(_header_one(header, 'regenerate_chance') * 0.01),
        pass2_chance_divisor=f32(_header_one(header, 'chance_decrease')),
        pass2_qty_divisor=f32(_header_one(header, 'quantity_decrease')),
        level_offset=level_offset)


# .itm hdr0 (save 'kind') -> scr itemclass name, EXE registry-traced
# (0x420208: explicit id pushes for 26 T_* names 0..25; scr sections
# exist for the 15 weapon/armour/jewellery names only).
HDR0_CLASS = {
    0: 'T_SWORD', 1: 'T_AXE', 2: 'T_SPEAR', 3: 'T_BOW', 4: 'T_CROSSBOW',
    5: 'T_HANDGUNS', 6: 'T_CROSIER', 7: 'T_MACE', 11: 'T_HELM',
    12: 'T_ARMOUR', 13: 'T_SHIELD', 14: 'T_ELBARMS', 15: 'T_BRACELET',
    16: 'T_AMULET', 17: 'T_RING',
}


def build_resource_item_templates(parsed, pak_data_dir):
    """Per-tech ItemTemplate inputs + (uid, hdr0, hdr1, hdr2, base) info.

    One uid per tech via load_item_labels; flags = hdr1 & ~0x80
    (join-exact 70/70; create clears 0x80 at 0x1404e7a1), cap = hdr2
    (traced: .itm file+16 -> template+0x30 at 0x41e613-619 ->
    item+0x34 at 0x1404f59c), itemclass from HDR0_CLASS. Base price
    is tail dword index 2 in parse_tag4 coordinates (the first stat
    read after the paths targets template+0xC at 0x41ea11, copied to
    item+0x10 at 0x1404f566; slot8 join 70/70). Raises ValueError
    unless each tech maps to exactly one uid with a full tail.
    """
    import os
    import struct
    from replay.item_catalog import parse_tag4_item_record
    from replay.item_labels import load_item_labels
    from replay.pak_reader import Pak
    items_pak = Pak(os.path.join(pak_data_dir, 'items.pak'))
    tech_to_uid = {}
    for uid, v in load_item_labels().items():
        tech_to_uid.setdefault(v['tech'], []).append(uid)
    templates = {}
    info = {}
    for item in parsed['items']:
        tech = item['id']
        if tech in templates:
            continue
        uids = tech_to_uid.get(tech) or []
        if len(uids) != 1:
            raise ValueError(
                'tech %s maps to %d uids, expected one' % (tech, len(uids)))
        uid = uids[0]
        record = parse_tag4_item_record(
            items_pak.read('items\\data\\%d.itm' % uid))
        h0, h1, h2 = record['unresolved_header']
        tail = record['opaque_tail']
        if len(tail) < 12:
            raise ValueError('tech %s tail too short for base price' % tech)
        base = struct.unpack_from('<I', tail, 8)[0]
        templates[tech] = ItemTemplate(
            cap=h2, flags=h1 & ~0x80, itemclass=HDR0_CLASS.get(h0, ''))
        info[tech] = (uid, h0, h1, h2, base)
    return templates, info

def filtered_candidate_pool(special_templates, kind_ids) -> tuple[int, ...]:
    """Base pool 0..len(templates)-1 filtered by a kind-valid id set,
    ascending pool order preserved (the order random selection sees).
    Native origin: the .inv parser epilogue rebuilds the template
    candidate list as the identity array 0..57 (count 58 hardcoded
    at 0x14047fa8, alloc 0xE8 bytes, [i]=i fill at 0x14047fd1)."""
    valid = frozenset(kind_ids)
    return tuple(i for i in range(len(special_templates)) if i in valid)


def generate_stock_from_inv(parsed, level: int, rng, templates, *,
                            entry_bypass: bool = False,
                            condition: int = 100, kind: str = 'T_AXE',
                            special_data=None) -> list[GeneratedInstance]:
    """Full loader call over a `parse_inv` result (rows + header).

    Templates without wired special inputs get loader defaults: the
    base pool 0..57 filtered by the template's itemclass list
    (ascending order preserved) as candidates, that list as
    valid_specials, and all parsed special templates. A template's
    `itemclass` overrides the `kind` parameter; '' means no scr
    class (empty pool). Native candidate origin (traced): the .inv
    parser frees any `special`-directive array (0x14047f89), then
    sets template+0x48 count=58 (0x14047fa8), allocates 0xE8 bytes
    into +0x4C and fills [i]=i (0x14047fd1) — identity candidates
    0..57 for every parsed template, read by the mod filter from
    the template struct. This-binding (instruction-level): the
    caller loads ecx=[ebp-14h] (inline inv template) at
    0x1404bb33 and pushes item separately as arg1 (esi); the
    callee does mov ebp,ecx at 0x1404728b, reads count from
    [ebp+48h], and at 0x140472eb/ed copies eax=ebp then loads
    edi=[eax+4Ch] (candidate id = [edi+ecx*4] at 0x140472f0);
    the item arrives as edx=[esp+68h] (0x140472c3) with only
    [item+8] (kind) read from it. The item+0x48/+0x4C pair copied
    at create (template+0x44/+0x48 stat dwords) is unrelated.
    """
    params = stock_params_from_header(parsed['header'])
    if special_data is None:
        special_data = load_special_data()
    all_templates, itemclasses = special_data
    effective = {}
    for tech, tmpl in templates.items():
        if (tmpl.special_candidates is None and tmpl.valid_specials is None
                and tmpl.special_templates is None):
            kind_name = tmpl.itemclass if tmpl.itemclass is not None else kind
            kind_ids = itemclasses.get(kind_name, ()) if kind_name else ()
            tmpl = replace(
                tmpl,
                special_candidates=filtered_candidate_pool(
                    all_templates, kind_ids),
                valid_specials=frozenset(kind_ids),
                special_templates=all_templates)
        effective[tech] = tmpl
    return generate_stock(
        parsed['items'], level, rng, effective,
        entry_threshold=params.entry_threshold, entry_bypass=entry_bypass,
        level_offset=params.level_offset,
        pass2_chance_divisor=params.pass2_chance_divisor,
        pass2_qty_divisor=params.pass2_qty_divisor, condition=condition)


_VALUE_FLAG_BITS = {
    'SPECF_VALUE_CHANGE_ABSOLUTE': 0x40,
    'SPECF_VALUE_CHANGE_RELATIVE': 0x80,
    'SPECF_VALUE_REPLACE': 0x100,
}
_TIME_FLAG_BITS = {
    'SPECF_TIME_PERMANENT': 0x1,
    'SPECF_TIME_DAY': 0x2,
    'SPECF_TIME_NIGHT': 0x4,
    'SPECF_TIME_INTERVAL': 0x8,
    'SPECF_TIME_IMMEDIATE': 0x10,
    'SPECF_TIME_DELAYED': 0x20,
}


def parse_special_templates(source: str) -> dict[int, SpecialTemplate]:
    """Build native-layout templates from specials.scr text.

    Mirrors the EXE loader (`0x4216ac`): VALUE rows fill tier slots in
    file order, TIME rows fill amount slots in file order (only the
    first three TIME slots are read by the Server record builder);
    access '+' marks presence; ids are block order.
    """
    import re
    templates: dict[int, SpecialTemplate] = {}
    pattern = re.compile(
        r"\bspecial_desc\s+(IDSPEC_\S+)(?:\s+random_sign)?\s*\{([\s\S]*?)\}",
        re.I)
    for match in pattern.finditer(source):
        value_rows: list[tuple[str, bool, float]] = []
        time_rows: list[tuple[str, bool, float]] = []
        for raw in re.sub(r"//.*$", "", match[2], flags=re.M).splitlines():
            toks = raw.split()
            if len(toks) < 4:
                continue
            name = toks[0].upper()
            try:
                value = float(toks[2])
            except ValueError:
                continue
            if name in _VALUE_FLAG_BITS:
                value_rows.append((name, toks[1] == '+', value))
            elif name in _TIME_FLAG_BITS:
                time_rows.append((name, toks[1] == '+', value))

        def slot(rows, i, bits):
            if i < len(rows):
                name, present, val = rows[i]
                return present, bits[name], f32(val)
            return False, 0, 0.0

        v = [slot(value_rows, i, _VALUE_FLAG_BITS) for i in range(3)]
        t = [slot(time_rows, i, _TIME_FLAG_BITS) for i in range(3)]
        templates[len(templates)] = SpecialTemplate(
            tier_present=tuple(s[0] for s in v),
            tier_flags=tuple(s[1] for s in v),
            tier_scale=tuple(s[2] for s in v),
            amount_modes=tuple(s[1] for s in t),
            amount_factors=tuple(s[2] for s in t),
            range_present=tuple(s[0] for s in t))
    return templates


def parse_itemclass_specials(source: str) -> dict[str, tuple[int, ...]]:
    """Itemclass -> special ids from the trailing sections of
    specials.scr (`itemclass T_X` then `special IDSPEC_Y` lines)."""
    import re
    names = re.findall(
        r"(?im)^\s*special_desc\s+(IDSPEC_\S+)", source)
    ids = {name.upper(): i for i, name in enumerate(names)}
    out: dict[str, list[int]] = {}
    current = None
    for raw in source.splitlines():
        line = re.sub(r"//.*$", "", raw).strip()
        if not line:
            continue
        toks = line.split()
        if toks[0].casefold() == 'itemclass' and len(toks) > 1:
            current = toks[1]
            out.setdefault(current, [])
        elif (toks[0].casefold() == 'special' and len(toks) > 1
              and current is not None and toks[1].upper() in ids):
            out[current].append(ids[toks[1].upper()])
    return {k: tuple(v) for k, v in out.items()}


def load_special_data():
    """(templates, itemclass_specials) from the packaged specials.scr."""
    import os
    from automation.host_paths import resolve_host_path
    from replay.pak_reader import Pak
    data = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    source = Pak(os.path.join(data, 'scripts.pak')).read(
        'scripts\\item_class_specials\\specials.scr').decode('cp1251')
    return parse_special_templates(source), parse_itemclass_specials(source)
