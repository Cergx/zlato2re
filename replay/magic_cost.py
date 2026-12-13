"""Spell cast AP/EP cost calculators (Server 0x14009768 / 0x14009918).

Reachable entry: magic entries are authored in ``scripts/magic.scr``
(parsed by the host loader FUN_00428cb8 in GoldenLand.exe into
0x4ccc-byte records; the Server image mirrors the same field offsets:
base_AP +0x4cb0, k_AP +0x4cb4, base_EP +0x4cb8, k_EP +0x4cbc,
school +0x118).  The cost calculators are called from the action
functions FUN_1401a878 / FUN_1401a15c / FUN_140265b4 (census), i.e.
the same action queue that prices weapon attacks -- spells and
weapon actions share the combat action system.

Semantics (decompile + asm-verified; the decompiler's ROUND is a
truncation: both calculators force FPU CW chop (``orl $0xc00``)
before ``fistpl``, asm at 0x14009791 / 0x14009950):

* scale (FUN_14009ebc): ``(intel + 2*skill17) * 0.01f + 1.0f`` where
  intel is the FUN_1400d4c0 getter return and skill17 the cb64
  type-0x11 sum; f32 constants at 0x1408dab8/0x1408dabc, x87 fmuls/
  fadds (extended-precision result, no f32 rounding of the product).
* EP cost (FUN_14009768): ``trunc(base_EP + k_EP*scale)``; if the
  school skill (cb64 by school, table below) is >= 10 the cost is
  halved (``sarl``); in global mode (*(DAT_1407fc64+0x8c) != 0):
  flags_f8 & 0x44 doubles it, flags & 8 with school LIGHT (1) or
  flags & 0x80 with school DARK (5) multiplies by trunc(cost*0.8f);
  minimum 1.
* AP cost (FUN_14009918): global mode off --
  ``trunc(base_AP + k_AP*scale)``, school skill >= 15 halves it
  (``sarl``), minimum 1.  Global mode on --
  ``trunc(base_AP + (k_AP*intel mod 2^32) * 0.1f)`` (integer imull
  first, asm 0x14009985), then flags_f8 & 0x10 adds 7, flags & 0x100
  with school != SHADOW (4) adds 6, minimum 5.  No school discount
  in global mode.

School enum (host parser FUN_004282bc): GOD=0, LIGHT=1, NATURE=2,
ELEMENTALS=3, SHADOW=4, DARK=5; school-skill cb64 types
0->0, 1->2, 2->5, 3->1, 4->4, 5->3 (identical table in both
calculators, asm-verified pushes).
"""
from __future__ import annotations

import struct

from replay.effect_rows import pool_read_delta

SCHOOL_NAMES = {0: 'GOD', 1: 'LIGHT', 2: 'NATURE', 3: 'ELEMENTALS',
                4: 'SHADOW', 5: 'DARK'}
SCHOOL_SKILL = {0: 0, 1: 2, 2: 5, 3: 1, 4: 4, 5: 3}

# f32 constants from the Server image (.data1), asm fmuls/fadds sites.
C_SCALE = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]   # 0x1408dab8
C_ONE = struct.unpack('<f', bytes.fromhex('00 00 80 3f'))[0]     # 0x1408dabc
C_DISCOUNT = struct.unpack('<f', bytes.fromhex('cd cc 4c 3f'))[0]  # 0x1408dab0
C_AP_GLOBAL = struct.unpack('<f', bytes.fromhex('cd cc cc 3d'))[0]  # 0x1408dab4


def spell_scale(intel: int, skill17: int) -> float:
    """FUN_14009ebc: (intel + 2*skill17) * 0.01f + 1.0f (x87 extended)."""
    return float(intel + 2 * skill17) * C_SCALE + C_ONE


def special_value(base_value: int, k_value: int, scale: float) -> int:
    """Special-effect magnitude in FUN_140549a0: trunc(base + k*scale).

    The spell resolver computes this per special row (stride 0x18:
    id +0, base_value +4, k_value +8) with the caster scale from
    FUN_14009ebc, same CW-chop fistpl idiom (asm 0x14054c55), and
    passes it to the effect applier FUN_1404f980.  Rows with ids
    0x4a..0x4d carry a second trunc(row[0x10]*scale + row[0xc])
    duration-like value; other ids pass 0 there.
    """
    return int(base_value + k_value * scale)


# IDSPEC ids (host registration FUN_0041fd20) and SPECF row-flag bits
# (FUN_0042016c).  VALUE_CHANGE_RELATIVE (0x80) is the row_transform
# percent mode, ABSOLUTE (0x40) flat, REPLACE (0x100) maximum.
IDSPEC_HEALTH_CURRENT = 0x30
IDSPEC_ENERGY_CURRENT = 0x31
SPECF_TIME_PERMANENT = 0x01
SPECF_VALUE_CHANGE_ABSOLUTE = 0x40
SPECF_VALUE_CHANGE_RELATIVE = 0x80
SPECF_VALUE_REPLACE = 0x100


def health_current_damage(current_life: int, amount: int, flags: int) -> int:
    """FUN_1404f980 case 0x30 (IDSPEC_HEALTH_CURRENT) out-delta.

    The applier reads the target LIFE pair (FUN_1400c280) and sets
    *out = current - round619c(row_transform(current, amount,
    flags)); it does not write the pool itself -- the resolver
    accumulates *out into the event damage total, applied by the
    generic damage pipeline.  Delegates to the ported case
    (effect_rows.pool_read_delta).  For dark_boiling_blood
    (amount -25, flags PERMANENT|RELATIVE = 0x81) the relative
    mode makes the magnitude percent-of-current: at LIFE 80 the
    delta is 80 - round(80 * (1 - 25*0.01f)) = 20.
    """
    return pool_read_delta(current_life, amount, flags)


def spell_ep_cost(base_ep: int, k_ep: int, school: int, school_skill: int,
                  intel: int, skill17: int, global_mode: bool,
                  flags_f8: int) -> int:
    """FUN_14009768 EP cost for one magic entry."""
    cost = int(base_ep + k_ep * spell_scale(intel, skill17))  # CW chop
    if school in SCHOOL_SKILL and school_skill >= 10:
        cost >>= 1  # sarl
    if global_mode:
        if flags_f8 & 0x44:
            cost *= 2
        if (flags_f8 & 8) and school == 1:
            cost = int(cost * C_DISCOUNT)
        if (flags_f8 & 0x80) and school == 5:
            cost = int(cost * C_DISCOUNT)
    return cost if cost >= 2 else 1


def spell_ap_cost(base_ap: int, k_ap: int, school: int, school_skill: int,
                  intel: int, skill17: int, global_mode: bool,
                  flags_f8: int) -> int:
    """FUN_14009918 AP cost for one magic entry."""
    if not global_mode:
        cost = int(base_ap + k_ap * spell_scale(intel, skill17))
        if school in SCHOOL_SKILL and school_skill >= 15:
            cost >>= 1  # sarl
        return cost if cost >= 2 else 1
    prod = (k_ap * intel) & 0xFFFFFFFF
    if prod >= 0x80000000:  # imull result read as signed by fildl
        prod -= 0x100000000
    cost = int(base_ap + prod * C_AP_GLOBAL)  # CW chop after faddp
    if flags_f8 & 0x10:
        cost += 7
    if (flags_f8 & 0x100) and school != 4:
        cost += 6
    return cost if cost >= 6 else 5
