"""Recovered factor for a successful Server.dll attack with mask 0x100.

0x1400a4f8 under x87 precision control 00 and round-to-nearest: skill 6
plus a scaled stat form the base, up to three resource rows add weighted
terms built from vtable slot +0x2c and [row+0x84], the row field read
unsigned. The caller supplies every dependent return explicitly; the 0x13
modifier transform itself is unrecovered. Stops at the clamped percent:
downstream damage application is a separate stage.
"""
from __future__ import annotations

from dataclasses import dataclass
import struct
from typing import Iterable

from replay.calc_gate import p_roll
from replay.physical_damage import physical_damage_after_defense


def _f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


def _native_round(value: float) -> int:
    # 0x1400619c adds signed 0.5 in the current precision, then truncates.
    return int(_f32(value + (0.5 if value > 0 else -0.5)))


# 0x1400a4f8 constants from the Server image (.data1).
ALT_C_STAT = struct.unpack('<f', bytes.fromhex('0c 02 ab 3e'))[0]
ALT_C_COEF = struct.unpack('<f', bytes.fromhex('0a d7 a3 3b'))[0]
ALT_C_HALF = 0.5
ALT_C_FINAL = struct.unpack('<f', bytes.fromhex('fa 7e aa 3e'))[0]


@dataclass(frozen=True)
class AltFactor:
    argument: float
    percent: int


def alt_branch_factor(skill6: int, stat5a8: int,
                      rows: Iterable[tuple[int, int]],
                      modifier_result: float) -> AltFactor:
    """0x1400a4f8: raw factor argument plus the 0..90 clamped percent.

    Each row is the value returned by vtable slot +0x2c and [row+0x84]
    for a non-null +0x28 row; absent rows are simply not supplied.
    skill6, stat5a8 and the +0x2c returns are explicit dependent inputs,
    as is modifier_result, the 0x14007fb0(id 0x13) return. Precision:
    every x87 result is f32-valued (single-precision control; the
    f64 accumulator slot at [esp+0x1c] only widens f32 values), so
    each step rounds through _f32. Row values are fild-signed plus
    the sign-table correction {0.0, 2^32} at 0x1408db18 (the
    unsigned read, `row_value & 0xFFFFFFFF`); the accumulator starts
    at the 0.0 constant 0x1408db10. Audit note: an f64 reinterpretation
    of the listing diverges from both live captures' argument bits
    (25.08490562438965 / 25.05660057067871 vs expected), while this
    f32-step model reproduces them exactly.
    """
    weighted_rows = 0.0
    for modifier, row_value in rows:
        weight = _f32(_f32(modifier * ALT_C_COEF) + ALT_C_HALF)
        term = _f32(weight * (row_value & 0xFFFFFFFF))
        weighted_rows = _f32(weighted_rows + term)
    base = _f32(skill6 + _f32(stat5a8 * ALT_C_STAT))
    argument = _f32(base + _f32(weighted_rows * ALT_C_FINAL))
    return AltFactor(argument,
                     max(0, min(90, _native_round(_f32(modifier_result)))))


def alt85_branch_factor(skill6: int, stat540: int,
                        rows: Iterable[tuple[int, int]],
                        modifier_result: float) -> AltFactor:
    """0x1400a6b4: the 0x80 branch factor, same arithmetic as
    alt_branch_factor with its own explicit inputs.

    Constants at 0x1408db20/24/28/2c equal the 0x1400a4f8 ones
    (0.005f/0.5/0.0/0.334f, asm-verified at 0x1400a6f2); rows carry
    [row+0x8c] instead of [row+0x84]; stat540 is the explicit
    0x1400d540 return and modifier_result the explicit
    0x14007fb0(id 0x15) return.
    """
    return alt_branch_factor(skill6, stat540, rows, modifier_result)


def alt40_branch_factor(skill6: int, stat610: int,
                        rows: Iterable[tuple[int, int]],
                        modifier_result: float) -> AltFactor:
    """0x1400a870: the 0x40 branch factor, same arithmetic as
    alt_branch_factor with its own explicit inputs.

    Constants at 0x1408db38/3c/40/44 equal the 0x1400a4f8 ones
    (0.005f/0.5/0.0/0.334f); rows carry [row+0x7c]; stat610 is
    the explicit 0x1400d610 return and modifier_result the
    explicit 0x14007fb0(id 0x14) return.
    """
    return alt_branch_factor(skill6, stat610, rows, modifier_result)


# 0x1400c57c / 0x140061e4 constants from the Server image (.data1).
RNG_C_SCALE = struct.unpack('<d', bytes.fromhex('80 00 40 00 20 00 00 3f'))[0]
RNG_C_SPAN = struct.unpack('<d', bytes.fromhex('1d 77 4a 07 eb ff ef 3f'))[0]


@dataclass(frozen=True)
class AltRange:
    ok: bool
    low: int | None
    high: int | None
    term_lo: float | None = None
    term_hi: float | None = None


def alt_branch_range(handle: int, row_fields: tuple[int, int] | None = None,
                     *, v2c: int | None = None, f94: float | None = None,
                     g7c8: float | None = None, mod_lo: float | None = None,
                     mod_hi: float | None = None) -> AltRange:
    """0x1400c57c: damage range for a resolved handle, or a miss record.

    row_fields holds [row+0x84] and [row+0x88] for a non-null +0x28
    row. handle -1 zeroes both bounds; a valid handle without a row
    fails with the bounds untouched. v2c, f94 and g7c8 are the
    explicit +0x2c, 0x140094cc and 0x14007cc8 returns; mod_lo and
    mod_hi are the explicit 0x14007fb0(id 0x21) returns, one per
    bound. term_lo and term_hi expose the pre-modifier inputs.
    """
    if handle == -1:
        return AltRange(True, 0, 0)
    if row_fields is None:
        return AltRange(False, None, None)
    if v2c is None or f94 is None or g7c8 is None:
        raise ValueError('dependent returns required for a present row')
    if mod_lo is None or mod_hi is None:
        raise ValueError('modifier 0x21 results required for a present row')
    r1, r2 = row_fields
    scale = _f32(_f32(_f32(v2c * ALT_C_COEF) + ALT_C_HALF) * f94)
    g = 0.0 if r1 == 0 else g7c8
    term_lo = _f32(_f32(_f32(r1 & 0xFFFFFFFF) * scale) + g)
    term_hi = _f32(_f32(_f32(r2 & 0xFFFFFFFF) * scale) + g)
    return AltRange(True, _native_round(_f32(mod_lo)),
                    _native_round(_f32(mod_hi)), term_lo, term_hi)


def alt_range_c704(handle: int, row_fields: tuple[int, int] | None = None,
                   *, v2c: int | None = None, f94: float | None = None,
                   g7c8: float | None = None, mod_lo: float | None = None,
                   mod_hi: float | None = None) -> AltRange:
    """0x1400c704: second damage-range resolver (calculator main).

    row_fields holds [row+0x8c] and [row+0x90] for a non-null +0x28
    row. handle -1 zeroes both bounds and returns ok; a valid
    handle without a row fails untouched. v2c/f94/g7c8 are the
    explicit +0x2c / 0x140094cc / 0x14007cc8 returns (g7c8 is
    replaced by 0.0 when [row+0x8c] is 0); mod_lo/mod_hi are the
    explicit 0x14007fb0(id 0x23) returns, one per bound.
    """
    if handle == -1:
        return AltRange(True, 0, 0)
    if row_fields is None:
        return AltRange(False, None, None)
    if v2c is None or f94 is None or g7c8 is None:
        raise ValueError('dependent returns required for a present row')
    if mod_lo is None or mod_hi is None:
        raise ValueError('modifier 0x23 results required for a present row')
    r1, r2 = row_fields
    scale = _f32(_f32(_f32(v2c * ALT_C_COEF) + ALT_C_HALF) * f94)
    g = 0.0 if r1 == 0 else g7c8
    term_lo = _f32(_f32(r1 & 0xFFFFFFFF) * scale) + g
    term_hi = _f32(_f32(r2 & 0xFFFFFFFF) * scale) + g
    return AltRange(True, _native_round(_f32(mod_lo)),
                    _native_round(_f32(mod_hi)), term_lo, term_hi)


def alt_range_c88c(handle: int, row_fields: tuple[int, int] | None = None,
                   *, v2c: int | None = None, f94: float | None = None,
                   g7c8: float | None = None, mod_lo: float | None = None,
                   mod_hi: float | None = None) -> AltRange:
    """0x1400c88c: the 0x40 branch range resolver.

    row_fields holds [row+0x7c] and [row+0x80]. Unlike the other
    resolvers, handle -1 still builds bounds from the explicit
    +0x2c-independent returns: lo term f94+g7c8, hi term
    8*f94+g7c8 (0x1408dc3c = 8.0f). A valid handle without a row
    fails untouched. mod_lo/mod_hi are the explicit
    0x14007fb0(id 0x22) returns, one per bound.
    """
    if handle == -1:
        if f94 is None or g7c8 is None:
            raise ValueError('dependent returns required for handle -1')
        if mod_lo is None or mod_hi is None:
            raise ValueError('modifier 0x22 results required for handle -1')
        return AltRange(True, _native_round(_f32(mod_lo)),
                        _native_round(_f32(mod_hi)),
                        _f32(f94) + g7c8, _f32(8.0 * f94) + g7c8)
    if row_fields is None:
        return AltRange(False, None, None)
    if v2c is None or f94 is None or g7c8 is None:
        raise ValueError('dependent returns required for a present row')
    if mod_lo is None or mod_hi is None:
        raise ValueError('modifier 0x22 results required for a present row')
    r1, r2 = row_fields
    scale = _f32(_f32(_f32(v2c * ALT_C_COEF) + ALT_C_HALF) * f94)
    g = 0.0 if r1 == 0 else g7c8
    term_lo = _f32(_f32(r1 & 0xFFFFFFFF) * scale) + g
    term_hi = _f32(_f32(r2 & 0xFFFFFFFF) * scale) + g
    return AltRange(True, _native_round(_f32(mod_lo)),
                    _native_round(_f32(mod_hi)), term_lo, term_hi)


def alt_ranged_draw(low: int, high: int, rng: int | None = None) -> int:
    """0x140061e4: low plus the truncated scaled RNG draw.

    high <= low returns low without reading the RNG. Otherwise rng
    is the explicit raw 0..32767 value feeding the 1/32767 scale.
    """
    if high <= low:
        return low
    if rng is None:
        raise ValueError('raw RNG value required for a nonempty range')
    scaled = _f32(rng * RNG_C_SCALE)
    span = _f32((high - low) + RNG_C_SPAN)
    return low + int(_f32(scaled * span))


# 0x1405691e sequence constants from the Server image (.data1).
CRIT_C_PCT = struct.unpack('<d', bytes.fromhex('7b 14 ae 47 e1 7a 84 3f'))[0]
DEF_C_PCT = struct.unpack('<d', bytes.fromhex('7b 14 ae 47 e1 7a 74 3f'))[0]

# 0x1400bbf4 crit-multiplier constants (f32, Server .data1).
CRITM_C_NONE = struct.unpack('<f', bytes.fromhex('00 00 40 40'))[0]
CRITM_C_HIGH = struct.unpack('<f', bytes.fromhex('00 00 20 41'))[0]
CRITM_C_BONUS = struct.unpack('<f', bytes.fromhex('00 00 80 3f'))[0]
CRITM_C_SCALE = struct.unpack('<f', bytes.fromhex('cd cc cc 3d'))[0]
# Weapon-row kind -> weapon-skill id tested for the +1 bonus (switch
# at 0x1400bcb2; kinds 3/4/5 share skill 9).
_CRITM_ROW_SKILL = {0: 12, 1: 13, 2: 10, 3: 9, 4: 9, 5: 9, 6: 8, 7: 7}


def crit_mult(skills, d678, row_kind, row_flag10, mod52):
    """0x1400bbf4: crit damage multiplier from explicit stage inputs.

    skills maps skill id -> attacker-slice value (0x1400cb64 reads);
    d678 is the explicit 0x1400d678 return; row_kind/row_flag10 are
    the weapon row's +4 kind and +8 bit-0x10 flag (row_kind None =
    no row); mod52 is the explicit FUN_14007fb0(·, 0x34) stage.
    The accumulator is f32 at the scale multiply (fild/fmuls/
    fstpl), double afterwards. Bonus thresholds are the unsigned
    compares at 0x1400bc3f (skill6 >= 10), 0x1400bc79 (skill24 >=
    16) and 0x1400bcd1.. (row skills >= 5).
    """
    acc = _f32((skills[24] + (d678 >> 1)) * CRITM_C_SCALE)
    if skills[6] >= 10:
        acc += CRITM_C_BONUS
    acc = float(mod52(_f32(acc)))
    if skills[24] >= 16:
        acc += CRITM_C_HIGH
    if row_kind is None:
        if skills[14] >= 5:
            acc += CRITM_C_NONE
    elif row_flag10:
        if skills[11] >= 5:
            acc += CRITM_C_BONUS
    else:
        skill_id = _CRITM_ROW_SKILL.get(row_kind)
        if skill_id is not None and skills[skill_id] >= 5:
            acc += CRITM_C_BONUS
    return acc


# 0x1400bb04 crit-percent constants (f32, Server .data1).
CRITP_C_RATIO = struct.unpack('<f', bytes.fromhex('9a 99 19 3e'))[0]
CRITP_C_HALF = struct.unpack('<f', bytes.fromhex('00 00 00 3f'))[0]
CRITP_C_D458 = struct.unpack('<f', bytes.fromhex('0c 02 ab 3e'))[0]
CRITP_C_S24 = struct.unpack('<f', bytes.fromhex('83 c0 2a 3f'))[0]


def crit_pct(skill24, d458, mod51, *, addon=False, flags44=False,
             c280_pair=None):
    """0x1400bb04: crit percent from explicit stage inputs.

    d458 is the explicit 0x1400d458 return; mod51 is the explicit
    FUN_14007fb0(·, 0x33) stage; c280_pair is the explicit
    FUN_1400c280 out-pair (local_20, local_24), read only under the
    add-on + flags-0x44 branch. Clamp [0, 10] precedes the ×5.
    """
    if skill24 == 0:
        return 0
    inner = _f32(_f32(d458 * CRITP_C_D458) + _f32(skill24 * CRITP_C_S24))
    value = _native_round(mod51(_f32(inner * CRITP_C_HALF)))
    value = 0 if value < 1 else 10 if value > 9 else value
    if addon and flags44 and c280_pair is not None:
        if c280_pair[0] < _f32(c280_pair[1] * CRITP_C_RATIO):
            value *= 5
    return value


# 0x1400ca4c defense-percent constants (f32, Server .data1).
DEFP_C_ADDON = struct.unpack('<f', bytes.fromhex('cd cc ac 3f'))[0]
DEFP_C_ROW = struct.unpack('<f', bytes.fromhex('0a d7 a3 3b'))[0]
DEFP_C_HALF = struct.unpack('<f', bytes.fromhex('00 00 00 3f'))[0]
DEFP_C_SCALE = struct.unpack('<f', bytes.fromhex('0c 02 ab 3e'))[0]


def def_pct(d540, skill6, row, mod29, *, addon=False, skill4=0):
    """0x1400ca4c: defense percent from explicit stage inputs.

    d540 is the explicit 0x1400d540 return; row is None or the
    explicit (vtable+0x2c value, row+0x24 value) pair; mod29 is
    the explicit FUN_14007fb0(·, 0x1d) stage, applied before the
    add-on skill4 multiplier. Clamp [0, 50].
    """
    value = _f32((d540 + skill6) * DEFP_C_SCALE)
    if row is not None:
        value = _f32(_f32(_f32(row[0] * DEFP_C_ROW) + DEFP_C_HALF)
                     * row[1]) + value
    value = float(mod29(_f32(value)))
    if addon and skill4 > 14:
        value = _f32(value * DEFP_C_ADDON)
    result = _native_round(value)
    return 0 if result < 1 else 50 if result > 50 else result


# 0x1400bde0 accuracy-percent constants (Server .data1).
ACC_C_ROWSCALE = struct.unpack('<d', bytes.fromhex('33 33 33 33 33 33 e3 3f'))[0]
ACC_C_TAIL = struct.unpack('<f', bytes.fromhex('00 00 40 bf'))[0]
ACC_C_BONUS20 = struct.unpack('<f', bytes.fromhex('00 00 a0 41'))[0]
ACC_C_BONUS15 = struct.unpack('<f', bytes.fromhex('00 00 70 41'))[0]
ACC_C_SCALE = struct.unpack('<f', bytes.fromhex('0c 02 ab 3e'))[0]
ACC_C_D5A8 = struct.unpack('<f', bytes.fromhex('00 00 c0 3f'))[0]
ACC_C_BASE = struct.unpack('<f', bytes.fromhex('00 00 48 42'))[0]
_ACC_ROW_SKILL = {0: 12, 1: 13, 2: 10, 6: 8, 7: 7}


def accuracy_pct(skills, d458, d5a8, row, mod_ranged, mod_melee, *,
                 addon=False, flags20=False):
    """0x1400bde0: accuracy percent from explicit stage inputs.

    skills maps skill id -> 0x1400cb64 value; d458/d5a8 are the
    explicit 0x1400d458/0x1400d5a8 returns; row is None or
    (kind, flag10, row28) for the vtable+0x28 weapon row;
    mod_ranged/mod_melee are the explicit FUN_14007fb0 stages
    (0x38 for kinds 3/4/5, else 0x32). Asm-verified term order:
    f32 base sum, double row scaling, then the (d458>>1)*-0.75f
    tail; clamp [0, 90].
    """
    half = d458 >> 1
    acc = _f32(_f32(_f32(d5a8 * ACC_C_D5A8) + _f32(skills[24] * 2))
               + _f32(half))
    acc = _f32(acc * ACC_C_SCALE) + ACC_C_BASE
    ranged = False
    if row is None:
        if skills[14] > 9:
            acc += ACC_C_BONUS20
    else:
        kind, flag10, row28 = row
        acc = (float(row28) + acc) * ACC_C_ROWSCALE
        if kind in (3, 4, 5):
            ranged = True
            if skills[9] > 9:
                acc += ACC_C_BONUS15
            if addon and flags20:
                acc += ACC_C_BONUS20
        elif flag10:
            if skills[11] > 9:
                acc += ACC_C_BONUS15
        else:
            skill_id = _ACC_ROW_SKILL.get(kind)
            if skill_id is not None and skills[skill_id] > 9:
                acc += ACC_C_BONUS15
    acc += _f32(half * ACC_C_TAIL)
    mod = mod_ranged if ranged else mod_melee
    result = _native_round(mod(_f32(acc)))
    return 0 if result < 1 else 90 if result > 90 else result


# 0x140094cc range-scale constants (f64, Server .data1).
RANGE94_C_V0 = struct.unpack('<d', bytes.fromhex('9a 99 99 99 99 99 b9 3f'))[0]
RANGE94_C_D678 = struct.unpack('<d', bytes.fromhex('7b 14 ae 47 e1 7a 84 3f'))[0]
RANGE94_C_BASE = struct.unpack('<d', bytes.fromhex('00 00 00 00 00 00 f0 3f'))[0]
RANGE94_C_BONUS = struct.unpack('<f', bytes.fromhex('66 66 86 3f'))[0]


def range_scale_94c(d678, skill26, vtable0_value, *, addon=False,
                    slice_flags=0, row_kind=None):
    """0x140094cc: range scale from explicit stage inputs.

    acc = d678*0.01 + 1.0 (f64); skill26 > 14 multiplies by
    (min(vtable0, 10)*0.1 + 1.0); add-on kind-matched flags
    (slice bit 4 with kind 0, bit 0x40 with kind 1) multiply
    by 1.05f each.
    """
    acc = d678 * RANGE94_C_D678 + RANGE94_C_BASE
    if skill26 > 14:
        value = vtable0_value
        if value > 10:
            value = 10
        acc = (value * RANGE94_C_V0 + RANGE94_C_BASE) * acc
    if addon and row_kind is not None:
        if slice_flags & 4 and row_kind == 0:
            acc *= RANGE94_C_BONUS
        if slice_flags & 0x40 and row_kind == 1:
            acc *= RANGE94_C_BONUS
    return acc


_G7C8_ROW_SKILL = {0: 12, 1: 13, 2: 10, 6: 8, 7: 7}


def weapon_skill_value(skills, row_kind, row_flag10):
    """0x14007cc8: weapon-skill addend for range resolvers.

    No row returns skill14*2; kinds 3/4/5 return skill9; the
    flag-0x10 row returns skill11; other kinds map 0/1/2/6/7 to
    skills 12/13/10/8/7; unlisted kinds return 0.0.
    """
    if row_kind is None:
        return float(skills[14] * 2)
    if row_kind in (3, 4, 5):
        return float(skills[9])
    if row_flag10:
        return float(skills[11])
    skill_id = _G7C8_ROW_SKILL.get(row_kind)
    return float(skills[skill_id]) if skill_id is not None else 0.0


# Pool-bound constants (f32, Server .data1): c304 uses
# 0x1408dbd4/0x1408dbd8, c3b0 uses 0x1408dbdc/0x1408dbe0.
POOL_C304_COEF = struct.unpack('<f', bytes.fromhex('0a d7 a3 3c'))[0]
POOL_C3B0_COEF = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]
POOL_C_BASE = struct.unpack('<f', bytes.fromhex('00 00 80 3f'))[0]


def cc84_clamp(value):
    """0x1400cc84: slice field +0x70 clamped to [0, 500000]."""
    if value < 1:
        return 0
    if value > 499999:
        return 500000
    return value


def pool_tier(cc84_value):
    """0x1400cbc0: triangular tier from the explicit 0x1400cc84
    return. Tier t holds while 50*(t+1)^2 <= value fails to
    advance; clamped to [1, 99]."""
    tier = 1
    if cc84_value > 99:
        step = 0x32
        while tier * step + step <= cc84_value:
            step += 0x32
            tier += 1
    if tier < 2:
        return 1
    if tier > 0x62:
        return 99
    return tier


def attn_resist_value(attn, skill_i, skill17, mod, global_on=False):
    """FUN_1400d000-family element immunity from explicit stage
    inputs: round(mod(attn + skill_i + skill17)), plus 20 when the
    runtime global gate (DAT_1407fc64+0x8c) is on and skill_i > 14;
    clamped below 1 -> 0, above 89 -> 90. Six siblings at
    0x1400ccb8..0x1400d000 pair skill0..5 with modifiers 42..47.

    These getters produce the sheet immunities (slot2 set matches
    the live sheet exactly: 15/17/15/23/15/15). Measured element
    mapping: skill4 -> shadow, skill1 -> elemental, skill3 ->
    darkness; skill0/2/5 are nature/light/gods in unmeasured order
    (every base hero reads 41/15/15 there)."""
    value = _native_round(mod(_f32(attn + skill_i + skill17)))
    if global_on and skill_i > 14:
        value += 20
    if value < 1:
        return 0
    if value > 89:
        return 90
    return value


def magic_resist_value(wis, skill5, skill17, mod18):
    """FUN_1400d350 magic resist from explicit stage inputs:
    round(mod18(wis + skill5 + skill17)), clamped below 1 -> 0,
    above 89 -> 90. mod18 is FUN_14007fb0(id 0x12).

    The sheet base (hero_card) excludes worn type-0x12 rows: slot1
    carries a flat +6 row that the native sheet base (11) does not
    reflect, while immunities built on 11 match the live sheet.
    The combat-path getter includes it; callers pass the stage
    explicitly.

    This is the last of six sibling getters in Server.dll
    0x1400d0a8..0x1400d3b8, one per element immunity, all of this
    shape (wis + skill_i + skill17 through mod 13+i, clamp
    [0, 90]): skill0/mod13 0x1400d0a8, skill1/mod14 0x1400d130,
    skill2/mod15 0x1400d1b8, skill3/mod16 0x1400d240,
    skill4/mod17 0x1400d2c8, skill5/mod18 0x1400d350. Which element
    name each skill index belongs to is unmeasured: every base hero
    carries equal skills 0..5, so hero_card keeps one sheet base."""
    value = _native_round(mod18(_f32(wis + skill5 + skill17)))
    if value < 1:
        return 0
    if value > 89:
        return 90
    return value


CAPACITY_SKILL6_MULT = 1.5
CAPACITY_FLAG_MULT = struct.unpack('<f', bytes.fromhex('cd cc 8c 3f'))[0]


def capacity_value(d678, d610, cbc0, skill6, flag_0x2000, mod30):
    """FUN_1400c0ac third output (capacity bound) from explicit
    stage inputs: round(mod30(float(d678*20 + d610*20 + cbc0))
    * (1.5 if skill6 > 4) * (1.1f if the actor 0x2000 flag branch
    applies)), clamped below 2 -> 1, above 9998 -> 9999. Constants
    are the .data1 double 1.5 at 0x1408dbc0 and float 1.1 at
    0x1408dbd0. The sheet displays this bound /10 with one decimal
    (Vertas 201 -> 20.1); the flag branch is runtime actor state,
    not a save field, so hero_card keeps its fitted formula."""
    value = float(mod30(_f32(d678 * 20 + d610 * 20 + cbc0)))
    if skill6 > 4:
        value *= CAPACITY_SKILL6_MULT
    if flag_0x2000:
        value *= float(CAPACITY_FLAG_MULT)
    result = _native_round(value)
    if result < 2:
        return 1
    if result > 9998:
        return 9999
    return result


def pool_bound_c304(d678, d610, cbc0, mod22):
    """0x1400c304: pool bound from explicit stage inputs.

    round(mod22(((d678>>1)*3 + d610*3) * (cbc0*0.02f + 1.0))),
    clamped: below 2 -> 1, above 999 -> 999. d678/d610/cbc0 are
    the explicit 0x1400d678/0x1400d610/0x1400cbc0 returns; mod22
    is the explicit FUN_14007fb0(id 0x16) stage.
    """
    inner = _f32(_f32(_f32(cbc0 * POOL_C304_COEF) + POOL_C_BASE)
                 * _f32((d678 >> 1) * 3 + d610 * 3))
    value = _native_round(mod22(inner))
    if value < 2:
        return 1
    if value > 999:
        return 999
    return value


AP_SKILL_COEF = struct.unpack('<f', bytes.fromhex('ab aa 2a 3f'))[0]
AP_BASE = struct.unpack('<f', bytes.fromhex('00 00 a0 40'))[0]


def encumbrance_term(weight_units, capacity_raw):
    """FUN_1400c458 overload term: (carried weight - capacity
    bound) // 10 with C++ truncation toward zero, floored at 0
    when below 1. Weight and capacity share the ×10 units the
    sheet displays divided by 10 (slot1: weight 482, capacity
    480 -> term 0, AP unchanged)."""
    diff = weight_units - capacity_raw
    term = diff // 10 if diff >= 0 else -((-diff) // 10)
    return term if term >= 1 else 0


def ap_value(skill26, d540, d5a8, skill6, encumbrance_term, mod27):
    """FUN_1400c458 action-points value from explicit stage inputs.

    round(mod27(skill26*2/3f + (d540 + (d5a8>>1))
                + (5.0 - encumbrance_term)
                + (5.0 if skill6 > 14 else 0))),
    clamped: below 6 -> 5, above 59 -> 60. encumbrance_term is the
    FUN_1400c0ac pair difference // 10 (0 when the native param_2
    branch zeroes it); mod27 is FUN_14007fb0(id 0x1b). Constants
    read from Server.dll .data1 at 0x1408dbe4/0x1408dbe8.
    """
    inner = _f32(skill26 * AP_SKILL_COEF)
    inner = _f32(inner + _f32(d540 + (d5a8 >> 1)))
    inner = _f32(inner + _f32(AP_BASE - encumbrance_term))
    if skill6 > 14:
        inner = _f32(inner + AP_BASE)
    value = _native_round(mod27(inner))
    if value < 6:
        return 5
    if value > 59:
        return 60
    return value


def pool_bound_c3b0(d4c0, d3d8, cbc0, mod23):
    """0x1400c3b0: pool bound from explicit stage inputs.

    round(mod23(((d4c0>>1)*3 + d3d8*3) * (cbc0*0.01f + 1.0))),
    clamped: below 1 -> 0, above 999 -> 999. mod23 is the
    explicit FUN_14007fb0(id 0x17) stage.
    """
    inner = _f32(_f32(_f32(cbc0 * POOL_C3B0_COEF) + POOL_C_BASE)
                 * _f32((d4c0 >> 1) * 3 + d3d8 * 3))
    value = _native_round(mod23(inner))
    if value < 1:
        return 0
    if value > 999:
        return 999
    return value


def c280_pair(v34_value, bound):
    """0x1400c280 out-pair from explicit stage inputs.

    v34_value is the explicit vtable+0x34 return; bound is the
    explicit 0x1400c304 return. The clamped value is written back
    through vtable+0x40 by the native; here only the pair
    (clamped, bound) consumed by crit_pct is modeled. Twin
    FUN_1400c1fc (vtable+0x38/+0x44, bound 0x1400c3b0) has the
    identical clamp shape for the +0x1500 pool.
    """
    value = v34_value
    if value < 1:
        value = 0
    elif bound <= value:
        value = bound
    return value, bound


SLICE_WORDS = 0x47
# Slice dword indexes (byte offsets from +0x50): stat fields used
# by the getters above.
SLICE_D678 = 0
SLICE_D610 = 1
SLICE_D540 = 2
SLICE_D5A8 = 3
SLICE_D4C0 = 4
SLICE_D3D8 = 5
SLICE_D458 = 6
SLICE_SKILLS = 11


def load_slice_words(record_words):
    """0x14007e20 copy semantics: 71 dwords from the vtable+4
    record into the slice at +0x50, or all-zero when absent.
    The vtable+0xc/+0x10 materialization hooks (bonus arrays,
    modifier rows) stay explicit caller inputs."""
    if record_words is None:
        return [0] * SLICE_WORDS
    words = list(record_words[:SLICE_WORDS])
    words.extend([0] * (SLICE_WORDS - len(words)))
    return words


def skill_value(base, bonus, skill_id, has_bonus, cap):
    """0x1400cb64: effective skill by id from explicit stage inputs.

    Ids above 26 return 0 (checked before any slice load); the
    bonus array (+0x198) adds only under the +0xc flag; clamp
    [0, cap] with the cap taken from DAT_1407fb68+0x8c.
    """
    if skill_id > 26:
        return 0
    value = base[skill_id]
    if has_bonus:
        value += bonus[skill_id]
    if value < 1:
        return 0
    if cap <= value:
        return cap
    return value


def stat_getter(raw, mod, bonus, has_bonus, cap):
    """Shared 0x1400d458/0x1400d540/0x1400d678 stat-getter shape.

    value = round(mod(float(raw))); if has_bonus (actor +0xc != 0)
    value += bonus; then clamp: below 2 -> 1, at/above cap -> cap.
    mod is the explicit FUN_14007fb0 stage for the variant's
    modifier id (d458: 0x0c on +0x68/bonus +0x184; d540: 9 on
    +0x58/bonus +0x174; d678: 6 on +0x50/bonus +0x16c; d5a8: 8 on
    +0x5c/bonus +0x178; d610: 7 on +0x54/bonus +0x170).
    """
    value = _native_round(mod(_f32(raw)))
    if has_bonus:
        value += bonus
    if value < 2:
        return 1
    if cap <= value:
        return cap
    return value


def stat_getter_d3d8(raw, mod, bonus, has_bonus, skill21, cap):
    """0x1400d3d8: stat_getter shape (mod 0x0b on +100, bonus
    +0x180) plus +1 when skill 21 exceeds 4, before the clamp."""
    value = _native_round(mod(_f32(raw)))
    if has_bonus:
        value += bonus
    if skill21 > 4:
        value += 1
    if value < 2:
        return 1
    if cap <= value:
        return cap
    return value


def stat_getter_d4c0(raw, mod, bonus, has_bonus, skill21, cap):
    """0x1400d4c0: stat_getter shape (mod 10 on +0x60, bonus
    +0x17c) plus +2 when skill 21 exceeds 9, before the clamp."""
    value = _native_round(mod(_f32(raw)))
    if has_bonus:
        value += bonus
    if skill21 > 9:
        value += 2
    if value < 2:
        return 1
    if cap <= value:
        return cap
    return value


# 0x14009ebc scale constants (f32, Server .data1).
SCALE9_C_K = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]
SCALE9_C_BASE = struct.unpack('<f', bytes.fromhex('00 00 80 3f'))[0]


def effect_scale_9ebc(d4c0_value, skill17):
    """0x14009ebc: (d4c0 + skill17*2) * 0.01f + 1.0."""
    return float(d4c0_value + skill17 * 2) * SCALE9_C_K + SCALE9_C_BASE


@dataclass(frozen=True)
class AltStrike:
    value: int
    crit: bool
    early: bool


def alt_crit_defense(base_draw: int, *, crit_pct: int, crit_draw: int | None,
                     crit_mult: float | None = None, hit_config: int,
                     def_pct: int | None = None,
                     def_draw: int | None = None) -> AltStrike:
    """0x1405691e: crit roll, then the hit_config-gated defense roll.

    Shared calculator prologue ahead of the mask dispatch, ported for
    the 0x100 chain. crit_pct and def_pct are the explicit 0x1400bb04
    and 0x1400ca4c returns; crit_draw and def_draw are the explicit
    raw 15-bit draws; crit_mult is the explicit 0x1400bbf4 return,
    read only when the crit roll fires; hit_config is the explicit
    [*0x1407fb60+0x8c] value. A fired defense roll returns early
    with bit 0x10 and the computed value preserved; the factor must
    not run on that path. Event handling and LIFE changes are out
    of scope.
    """
    if p_roll(crit_pct * CRIT_C_PCT, crit_draw):
        if crit_mult is None:
            raise ValueError('crit multiplier required when crit fires')
        value = _native_round(_f32(base_draw * crit_mult))
        crit = True
    else:
        value, crit = base_draw, False
    if hit_config != 0:
        return AltStrike(value, crit, False)
    if def_pct is None:
        raise ValueError('defense probability required when hit_config is zero')
    if p_roll(def_pct * DEF_C_PCT, def_draw):
        return AltStrike(value, crit, True)
    return AltStrike(value, crit, False)


# Output event assembly for the 0x100 chain.
ALT_MASK = 0x100
ALT_OUT_BASE = 0x401


@dataclass(frozen=True)
class AltOutcome:
    status: int
    event: list | None
    crit: bool
    percent: int | None


def alt_full_strike(src_key: int, tgt_key: int, tail_word: int,
                    range_bundle: dict, *, draw_rng: int | None = None,
                    crit_bundle: dict | None = None, hit_config: int,
                    defense_bundle: dict | None = None,
                    factor_bundle: dict | None = None,
                    damage_bundle: dict | None = None,
                    mask: int = ALT_MASK) -> AltOutcome:
    """Calculator chain from range construction to the output event.

    Mask 0x100 by default; masks 0x40/0x80 share the damage
    section and early-exit flag assembly (verified against the
    live15 0x40 event 0x441). range_bundle/factor_bundle may carry
    'range_fn'/'factor_fn' callables selecting the branch stages
    (alt_range_c88c/alt_range_c704, alt40/alt85_branch_factor);
    defaults are the 0x100 stages. Reuses the ported stages:
    range, draw, crit-defense, factor and the shared damage
    section. Each bundle carries the explicit inputs of its
    stage; final_addend rides in damage_bundle as addend. A
    failed range misses with status 0 and no event; a fired
    defense roll returns status 1 with bit 0x10 and the computed
    value preserved. Late bundles may be None on paths that never
    reach them. Event handling and LIFE changes stop past the
    returned record.
    """
    range_bundle = dict(range_bundle)
    range_fn = range_bundle.pop('range_fn', alt_branch_range)
    rng = range_fn(**range_bundle)
    if not rng.ok:
        return AltOutcome(0, None, False, None)
    if crit_bundle is None:
        raise ValueError('crit bundle required past the range')
    draw = alt_ranged_draw(rng.low, rng.high, draw_rng)
    strike = alt_crit_defense(draw, hit_config=hit_config, **crit_bundle,
                              **(defense_bundle or {}))
    if strike.early:
        flags = mask | (0x2 if strike.crit else 0) | 0x10
        return AltOutcome(1, [src_key, tgt_key, flags, strike.value,
                              tail_word], strike.crit, None)
    if factor_bundle is None or damage_bundle is None:
        raise ValueError('factor and damage bundles required past defense')
    factor_bundle = dict(factor_bundle)
    factor_fn = factor_bundle.pop('factor_fn', alt_branch_factor)
    factor = factor_fn(**factor_bundle)
    damage = physical_damage_after_defense(strike.value, factor.percent,
                                           **damage_bundle)
    flags = mask | ALT_OUT_BASE | (0x2 if strike.crit else 0)
    return AltOutcome(1, [src_key, tgt_key, flags, damage.total,
                          tail_word], strike.crit, factor.percent)
