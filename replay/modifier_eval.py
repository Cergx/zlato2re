"""Server.dll FUN_14007fb0 modifier evaluator, with FUN_1400dec0.

Mirrors the client lookup in replay/hero_effective.py on the server
slice: rows are 0x14-byte records [type, amount, flags, packed]
walked in order over occupied slots; the 0x100 maximum rule (when
reached) discards flat/percent terms and returns the largest-
magnitude 0x100 row value; otherwise the result is the input plus
the flat (0x40) and percent (0x80) terms in row order. Flag
priority per row is flat > percent > maximum, as in the native
branch order at 0x1400815f..0x14008318. Percent terms are
row_value * 0.01f * input in f32 steps. Applicability is the
explicit dec0 predicate over (flags, packed, level, sublevel,
condition), identical in shape to the client test.
"""
from __future__ import annotations

import struct


def _f32(value: float) -> float:
    return struct.unpack('<f', struct.pack('<f', value))[0]


FLAG_FLAT = 0x40
FLAG_PERCENT = 0x80
FLAG_MAXIMUM = 0x100
PERCENT_SCALE = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]


def row_applicable(flags, packed, level, sublevel, condition):
    """FUN_1400dec0: condition bits 0x02/0x04 against the slice
    float at +0x3c (1.0/0.0), level-range bit 0x08 against the
    packed nibbles, never bit 0x200."""
    if flags & 0x02 and condition != 1.0:
        return False
    if flags & 0x04 and condition != 0.0:
        return False
    if flags & 0x08:
        min_level = (packed >> 8) & 0xF
        min_sublevel = packed & 0xF
        max_level = (packed >> 0x18) & 0xF
        max_sublevel = (packed >> 0x10) & 0xF
        if min_level > level:
            return False
        if min_level == level and sublevel < min_sublevel:
            return False
        if level > max_level:
            return False
        if level == max_level and sublevel > max_sublevel:
            return False
    if flags & 0x200:
        return False
    return True


def row_transform(value, amount, flags):
    """FUN_1400888c: one effect row applied to a value, sequential.

    Flat (0x40) adds the amount, percent (0x80) scales by
    amount*0.01f + 1.0, maximum (0x100) replaces with the amount.
    All set bits apply in that order (register-only x87, so plain
    double arithmetic on the widened f32 constant).
    """
    result = float(value)
    if flags & FLAG_FLAT:
        result += amount
    if flags & FLAG_PERCENT:
        result = (amount * PERCENT_SCALE + 1.0) * result
    if flags & FLAG_MAXIMUM:
        result = float(amount)
    return result


def status_rows(statuses):
    """FUN_14050dd0 copy rule: actor status records (+0x110c)
    become slice modifier rows unless timed-out.

    A record copies verbatim unless flags&0x20 is set with the
    packed low word zero (expired timed status)."""
    copied = []
    for record in statuses:
        _type, _amount, flags, packed, _last = record
        if flags & 0x20 and (packed & 0xFFFF) == 0:
            continue
        copied.append(tuple(record))
    return copied


def worn_template_rows(items):
    """FUN_14050a38 worn-item copy rule.

    items are (template_present, template_flag80, rows) per worn
    container slot; templates that are absent, flag-0x80 set, or
    rowless contribute nothing. Surviving rows concatenate in
    container order."""
    copied = []
    for present, flag80, rows in items:
        if not present or flag80 or not rows:
            continue
        copied.extend(tuple(row) for row in rows)
    return copied


def modifier_apply(value, modifier_id, rows, applicable):
    """FUN_14007fb0(value, modifier_id) over explicit occupied rows.

    rows are (type, amount, flags, packed) in native order;
    applicable(row) is the explicit FUN_1400dec0 stage. Returns
    the native float result (f32-valued).
    """
    acc = _f32(value)
    terms = []
    maximum = 0.0
    max_mode = False
    for row in rows:
        row_type, amount, flags, _packed = row
        if row_type != modifier_id:
            continue
        if not applicable(row):
            continue
        if flags & FLAG_FLAT:
            terms.append(_f32(amount))
        elif flags & FLAG_PERCENT:
            terms.append(_f32(_f32(amount * PERCENT_SCALE) * acc))
        elif flags & FLAG_MAXIMUM:
            candidate = _f32(amount)
            if max_mode:
                if abs(maximum) < abs(candidate):
                    maximum = candidate
            else:
                max_mode = True
                maximum = candidate
    if max_mode:
        return maximum
    for term in terms:
        acc = _f32(acc + term)
    return acc
