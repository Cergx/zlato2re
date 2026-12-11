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
  A pass sequence adds one modifier via `sub_14047284(item, attempts)`
  (leaf, no rolls); the special identity/amount semantics of that call are
  not decoded, so generated instances carry `mod_attempts` plus
  `mods_unresolved=True` instead of invented modifier rows.

The RNG is explicit input state: `MsvcRand(state)` is the MSVC core
`sub_1406c09f` (`state = state*0x343FD + 0x269EC3`, output bits 16..30).
Which state the native process holds at first entry depends on the
wall-clock srand seed at server init plus every intervening draw; that
state is not in any save and is therefore a caller-supplied input here.

Not ported: the loader's second pass (the `0x1404b64c` loop with its own
modifier branch at `0x1404b9f5`). Its role is unconfirmed; do not treat
first-pass output as complete stock for revisited levels until it is.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass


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


@dataclass(frozen=True)
class GeneratedInstance:
    tech: str
    amount: int
    condition: int = 100
    mod_attempts: int = 0
    mods_unresolved: bool = False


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
            if (amount == 1 and template.flags & 4
                    and template.existing_mod_field == 0):
                attempts = _mod_attempts(template.flags, rng)
            out.append(GeneratedInstance(
                tech=row['id'], amount=amount, condition=condition,
                mod_attempts=attempts, mods_unresolved=attempts > 0))
            remaining -= amount
    return out
