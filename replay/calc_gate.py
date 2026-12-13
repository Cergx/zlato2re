"""R/P/Q dispatch of one Server.dll calculator call, with the 0x8 precheck.

P is the probabilistic roll at 0x14006288: outside (0, 1] the result is
decided without a draw; otherwise the scaled 15-bit draw must be strictly
below the probability. R bypasses P when [*0x1407fb60+0x8c] is nonzero.
Q rejects when the +0x244 field in the target's referenced record is 1.
Before all that, the 0x8 precheck at 0x14055ffb rolls once: a 1 zeroes
the source AP and marks bit 0x8, anything else continues to R/P/Q.
"""
from __future__ import annotations

import struct


def _f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


# 0x1408d7c4 in the Server image: binary32 representation of 1/32767.
DRAW_SCALE = struct.unpack("<f", bytes.fromhex("00010038"))[0]
DRAW_MAX = 0x7FFF


def p_roll(prob: float, draw: int | None) -> bool:
    """0x14006288: True passes toward Q, False takes the early exit."""
    prob = _f32(prob)
    if not (prob > 0.0):
        return False
    if prob > 1.0:
        return True
    if draw is None or not 0 <= draw <= DRAW_MAX:
        raise ValueError(f'draw outside the 15-bit contract: {draw}')
    # Asm: fild draw + fmuls scale, fcompp vs the f32 prob widened --
    # the product stays in x87 extended precision (exact here: <=39-bit
    # mantissas), so compare unrounded, not _f32(product).
    return float(draw) * DRAW_SCALE < prob


def resolve_mask(input_mask: int, row_mask: int, slice_present: bool):
    """0x14055xxx mask normalization: input & weapon-row mask.

    Empty intersection refuses (None). A missing target slice
    (DAT_14088df8 lookup zero) forces 0x40 outright. With a slice,
    zero dispatch bits (0x1e0) refuses; multiple dispatch bits
    resolve by sequential overwrite priority 0x20 > 0x40 > 0x100
    > 0x80 (the 0x40 test is cancelled when 0x20 wins). Other
    bits pass through unchanged.
    """
    mask = input_mask & row_mask
    if mask == 0:
        return None
    if not slice_present:
        return 0x40
    cand = mask & 0x1E0
    count = sum(1 for bit in (0x20, 0x40, 0x80, 0x100) if cand & bit)
    if count == 0:
        return None
    if count > 1:
        has40 = bool(mask & 0x40)
        if mask & 0x20:
            cand = 0x20
            has40 = False
        if has40:
            cand = 0x40
        if cand & 0x100:
            cand = 0x100
        if cand & 0x80:
            cand = 0x80
    return (mask & ~0x1E0) | cand


# 0x1400a014 AP-cost constants (Server .data1).
APC_C_DISCOUNT = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]
APC_C_S26 = struct.unpack('<d', bytes.fromhex('9a 99 99 99 99 99 a9 bf'))[0]
APC_C_BASE = struct.unpack('<d', bytes.fromhex('00 00 00 00 00 00 f0 3f'))[0]
_APC_ROW_SKILL = {0: 12, 1: 13, 2: 10, 3: 9, 4: 9, 5: 9, 6: 8, 7: 7}


def ap_cost(skills, row, vtable0_value=0, *, addon=False, slice_flags=0):
    """0x1400a014: attack AP cost from explicit stage inputs.

    skills maps skill id -> 0x1400cb64 value; row is None or
    (kind, flag10, ap_value) for the vtable+0x28 weapon row
    ([row+0x18] is the base cost, 10 without a row); vtable0 is
    the explicit vtable+0x00 return capped at 10 in the skill26
    branch. Trained-skill discount: weapon skill > 14 removes
    round(30 * base * 0.01f). Add-on flag branches (+7, x2, +6)
    follow the native order at 0x1400a21d.
    """
    if row is None:
        kind, flag10, base = None, False, 10
    else:
        kind, flag10, base = row
    trained = False
    if row is None:
        trained = skills[14] > 14
    elif flag10 and kind not in (3, 4, 5):
        trained = skills[11] > 14
    else:
        skill_id = _APC_ROW_SKILL.get(kind)
        trained = skill_id is not None and skills[skill_id] > 14
    if trained:
        discount = _native_round(_f32(_f32(30 * base) * APC_C_DISCOUNT))
        if discount != 0:
            base -= discount
    if skills[26] > 9:
        value = vtable0_value
        if value > 10:
            value = 10
        base = _native_round((value * APC_C_S26 + APC_C_BASE) * base)
    if not addon:
        return base
    flags = slice_flags
    if flags & 0x88:
        if row is None:
            return _ap_cost_tail(base, row, flags)
        if kind != 6:
            base *= 2
    if flags & 0x10:
        base += 7
    return _ap_cost_tail(base, row, flags)


def _ap_cost_tail(base, row, flags):
    if row is None:
        return base
    kind, flag10, _ap = row
    if flags & 0x20:
        if kind in (0, 1, 6, 7) or (flag10 and kind not in (3, 4, 5)):
            base += 6
    if (flags & 0x100) and not flag10 and kind not in (3, 4, 5):
        base += 6
    return base


def q_reject(field244: int) -> bool:
    """0x14056112: [target+0x5e0] points to the record with field +0x244."""
    return field244 == 1


def dispatch_branch(mask: int):
    """0x1405611b dispatch on the calculator's already normalized mask."""
    masked = mask & 0x1E0
    if masked == 0x40:
        return {'branch': 'factor-0x40', 'entry': 0x1405715A}
    if masked == 0x100:
        return {'branch': 'alt-0x100', 'entry': 0x140568C5}
    if masked == 0x80:
        return {'branch': 'path-0x80', 'entry': 0x1405613D}
    if masked == 0x20:
        return {'branch': 'path-0x20', 'entry': 0x14056179}
    return {'branch': 'default', 'entry': 0x140568E7}

def _native_round(value: float) -> int:
    # 0x1400619c adds signed 0.5 in the current precision, then truncates.
    return int(_f32(value + (0.5 if value > 0 else -0.5)))


# 0x1400ba54 constants from the Server image (.data1).
PRE_SKILL_CAP = 5
PRE_C_SKILL = struct.unpack('<f', bytes.fromhex('0c 02 ab 3e'))[0]
PRE_C_STAT = struct.unpack('<f', bytes.fromhex('0c 02 2b 3e'))[0]
PRE_C_BASE = 10.0
PRE_C_HALF = 0.5
PRE_PCT_SCALE = 0.01


def precheck_base_percent(skill24: int, stat458: int | None = None):
    """0x1400ba54 formula before the 0x35 modifier: 0 or an f32 base.

    stat458 is the explicit 0x1400d458 return; native reads it only
    below the cap. fsubrs at 0x1400babe computes mem minus ST, so the
    base is (10 - (skill*C_SKILL + stat*C_STAT)) * 0.5, one f32
    rounding per x87 op.
    """
    if skill24 >= PRE_SKILL_CAP:
        return 0
    if stat458 is None:
        raise ValueError('stat458 required below the skill cap')
    total = _f32(_f32(skill24 * PRE_C_SKILL) + _f32(stat458 * PRE_C_STAT))
    return _f32(_f32(PRE_C_BASE - total) * PRE_C_HALF)


def precheck_percent(skill24: int, modifier_result: float | None = None):
    """0x1400ba54: modifier result rounded and clamped to 0..10.

    modifier_result is the explicit 0x14007fb0(id 0x35) return; the
    modifier's own transform is unrecovered. The cap path returns 0
    without touching it.
    """
    if skill24 >= PRE_SKILL_CAP:
        return 0
    if modifier_result is None:
        raise ValueError('modifier 0x35 result required below the skill cap')
    return max(0, min(10, _native_round(_f32(modifier_result))))


def percent_to_prob(percent: int) -> float:
    """Pre-roll scaling: fildl, double 0.01 multiply, f32 store."""
    return _f32(percent * PRE_PCT_SCALE)


def precheck_outcome(*, hit_config: int, prob: float, draw: int | None):
    """0x14055ffb region: roll 1 triggers the 0x8 exit, else pass on.

    prob comes from 0x1400ba54 upstream (unrecovered: explicit parameter)
    and the RNG draw is unsampled by the trace (explicit parameter).
    """
    if hit_config != 0:
        return {'outcome': 'pass'}
    if p_roll(prob, draw):
        return {'outcome': 'early', 'via': 'precheck-0x8'}
    return {'outcome': 'pass'}


def decide_call(prob: float, draw: int | None, field244: int, mask: int, *, hit_config: int = 0):
    """Evaluate this gate after the preliminary 0x8 check, if applicable."""
    if hit_config == 0 and not p_roll(prob, draw):
        return {'outcome': 'early', 'via': 'P'}
    if q_reject(field244):
        return {'outcome': 'early', 'via': 'Q'}
    return {'outcome': 'dispatch', **dispatch_branch(mask)}


def observed_branch(p_test: dict, branch_order: list):
    """Coherent early exit from observed records (draw unsampled).

    Used where the trace holds the P result and the branch order but not
    the RNG draw itself: the case confirms the observed branch.
    """
    if p_test == {'eax': 0, 'zf': True} and branch_order == ['BRANCH_E']:
        return {'outcome': 'early', 'via': 'P', 'observed': True}
    if branch_order == ['BRANCH_Q', 'BRANCH_E']:
        return {'outcome': 'early', 'via': 'Q', 'observed': True}
    raise ValueError(f'incoherent observed branch: {p_test} {branch_order}')

# P-early miss event: live-formula3 call 1 ([3,2,256] Ilon->Zemfira,
# P_ARG 0.64, P_TEST fail) returned [3,2,260,0,0] with RET al=1.
# Grounded: 0x1405609f orl $0x4 sets the bit on the P-fail path.
# Lacks 0x400, so the LIFE consumer takes no effect (POST_MISSING).
ALT_MISS_BIT = 0x4


def p_miss_event(src_key: int, tgt_key: int, mask: int, tail_word: int):
    """0x100 P-early miss output event (status 1, observed shape)."""
    return [src_key, tgt_key, (mask & 0x1C0) | ALT_MISS_BIT, 0, tail_word]
