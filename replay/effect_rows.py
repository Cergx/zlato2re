"""Server.dll FUN_1404f980: damage-tail effect-row application.

One call applies one target effect row [id, amount_field, flags,
packed, ?] after a calculator hit. Entry gates on the row flags
against the global phase float (0x14088e14 vtable+0xc): bit 0x02
requires phase 1.0, bit 0x04 requires phase 0.0. The amount field
expands through FUN_140061e4 unless its range bits are the empty
pattern. Cases ported here: pool drains 0x1f/0x20 (via the
FUN_1400888c row transform and the c280/c1fc pool pairs), the
read-only 0x30 and write-back 0x31 pool rows, and the caseD_0
resist roll plus damage formula shared by ids 0,1,2 and
0x21..0x29 (factor and immunity getters stay explicit inputs).
Summon cases 0x4a..0x4d and the status tail (caseD_3) are not
modeled.
"""
from __future__ import annotations

import struct

from replay.alt_factor import alt_ranged_draw
from replay.modifier_eval import row_transform


def _f32(value: float) -> float:
    return struct.unpack('<f', struct.pack('<f', value))[0]


def _i32(value: int) -> int:
    return struct.unpack('<i', struct.pack('<I', value & 0xFFFFFFFF))[0]


def _native_round(value: float) -> int:
    return int(_f32(value + (0.5 if value > 0 else -0.5)))


def entry_allowed(flags: int, phase: float) -> bool:
    """FUN_1404f980 head gates: bit 0x02 needs phase 1.0, bit 0x04
    needs phase 0.0 (constants 0x140922e0 = 1.0f for bit 0x02,
    0x140922dc = 0.0f for bit 0x04; corrected 2026-12-14, was
    swapped — evidence/entry-gate-correction-20261214.json)."""
    if flags & 0x02 and phase != 1.0:
        return False
    if flags & 0x04 and phase != 0.0:
        return False
    return True


def expand_amount(amount_field: int, draw: int | None) -> int:
    """Entry amount expansion: lo16/hi16 signed range draw unless
    the range bits (12..27) are the empty pattern for the sign bit."""
    field = amount_field & 0xFFFFFFFF
    lo = struct.unpack('<h', struct.pack('<H', field & 0xFFFF))[0]
    hi = struct.unpack('<h', struct.pack('<H', (field >> 16) & 0xFFFF))[0]
    middle = field & 0xFFFF000
    if field & 0x8000:
        needed = middle != 0xFFFF0000
    else:
        needed = middle != 0
    if needed:
        return alt_ranged_draw(lo, hi, draw)
    return _i32(field)


def _clamp_drain(delta: int, current: int) -> int:
    if delta < 1:
        delta = 1
    if current < delta:
        delta = current
    return delta


def transfer_health(attacker_pair, target_life, amount, flags):
    """Case 0x1f (IDSPEC_TRANSFER_HEALTH): drain target LIFE into
    the attacker.

    The native arm reads the target's current LIFE directly from
    actor+0x14fc (not via the pool pair), transforms it with the
    row, clamps the delta to [1, current], and writes the attacker's
    LIFE through the FUN_14019674 setter from its FUN_1400c280
    (current, max) pair, capped at max. attacker_pair is that
    explicit pair or None when the getter fails; returns
    (delta, new_life) with new_life None when the drain is zero or
    the getter failed. (Renamed 2026-12-13: formerly
    pool_drain_energy, which swapped the pool names; registration
    FUN_0041fd20 binds 0x1f to TRANSFER_HEALTH.)
    """
    transformed = _native_round(row_transform(float(target_life),
                                              amount, flags))
    delta = _clamp_drain(transformed - target_life, target_life)
    new_life = None
    if delta != 0 and attacker_pair is not None:
        current, maximum = attacker_pair
        new_life = delta + current
        if maximum <= new_life:
            new_life = maximum
    return delta, new_life


def transfer_energy(attacker_pair, target_energy, amount, flags):
    """Case 0x20 (IDSPEC_TRANSFER_ENERGY): drain target ENERGY into
    the attacker.

    Both pairs come from the explicit FUN_1400c1fc getter; either
    None fails the case with no writes. Writes are direct field
    stores: attacker+0x1500 = min(max, current+delta) clamped >= 0,
    target+0x1500 = target_current - delta. Returns
    (new_attacker, new_target) or None. (Renamed 2026-12-13 from
    pool_drain_life; registration binds 0x20 to TRANSFER_ENERGY.)
    """
    if attacker_pair is None:
        return None
    transformed = _native_round(row_transform(float(target_energy),
                                              amount, flags))
    delta = _clamp_drain(transformed - target_energy, target_energy)
    if delta == 0:
        return None
    atk_current, atk_max = attacker_pair
    new_attacker = delta + atk_current
    if atk_max <= new_attacker:
        new_attacker = atk_max
    if new_attacker < 0:
        new_attacker = 0
    return new_attacker, target_energy - delta


def pool_read_delta(current, amount, flags):
    """Case 0x30: *out = current - round(row_transform(current))."""
    transformed = _native_round(row_transform(float(current), amount, flags))
    return current - transformed


def pool_write_back(current, amount, flags):
    """Case 0x31: pool becomes round(row_transform(current))."""
    return _native_round(row_transform(float(current), amount, flags))


# caseD_0 constants (Server .data1).
RD_C_DEFSCALE = struct.unpack('<d', bytes.fromhex(
    '00 00 00 00 00 00 e0 3f'))[0]
RD_C_SKILLBONUS = struct.unpack('<f', bytes.fromhex('9a 99 99 3f'))[0]
RD_C_VARLO = struct.unpack('<f', bytes.fromhex('cd cc 4c 3f'))[0]
RD_C_VARHI = struct.unpack('<f', bytes.fromhex('cd cc 8c 3f'))[0]
RD_C_FACTOR = struct.unpack('<f', bytes.fromhex('0a d7 23 bc'))[0]
RD_C_BASE = struct.unpack('<f', bytes.fromhex('00 00 80 3f'))[0]
RD_C_SCALE80 = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]


def physical_resist_pct(skills, base_skill, mod_result, *, addon=False):
    """0x1400a2b8/0xa378/0xa438: physical resist percent builders.

    Base is round(mod_result) over the family skill (20/25/22 for
    ids 0/1/2, modifiers 3/4/5); each of skills 17, 1, 20 above 4
    adds 10; add-on skill 1 above 14 adds 30. Clamp [0, 90].
    """
    value = _native_round(mod_result)
    for skill_id in (17, 1, 20):
        if skills[skill_id] > 4:
            value += 10
    if addon and skills[1] > 14:
        value += 30
    return 0 if value < 1 else 90 if value > 90 else value


def immunity_resist_pct(skills, k, mod_result, *, addon=False):
    """0x1400ccb8..0x1400d000 (ids 0x24..0x29): elemental resist pct.

    mod_result is the explicit FUN_14007fb0(id 0x2a+k) return over
    (d5a8 + skill_k + skill_17); add-on skill k above 14 adds 20;
    clamp [0, 90].
    """
    value = _native_round(mod_result)
    if addon and skills[k] > 14:
        value += 20
    return 0 if value < 1 else 90 if value > 90 else value


#: f980 resist-gate globals (Server .data1 file values): trio scale
#: _DAT_140922c0 and ids 0/1/2 default _DAT_140922dc, both 0.0f in
#: the file image (runtime settings may override; unobserved live).
RESIST_GATE_SCALE_TRIO = 0.0
RESIST_GATE_DEFAULT = 0.0
RG_C_ADDON = struct.unpack('<f', bytes.fromhex('cd cc ac 3f'))[0]  # 0x1408dc48


def physical_resist_gate_pct(mod_result, *, addon=False):
    """FUN_1400ca4c: trio (0x21-0x23) resist-gate percent.

    mod_result is the explicit FUN_14007fb0(id 0x1d) return; addon
    (global mode on and skill 4 > 14) multiplies by 1.35f before
    round619c; clamp [0, 50] (0x32, tighter than the 90 family).
    The f980 gate scales this by _DAT_140922c0 (see
    RESIST_GATE_SCALE_TRIO; supplied explicitly by the caller).
    """
    value = _f32(mod_result) * RG_C_ADDON if addon else mod_result
    rounded = _native_round(value)
    return 0 if rounded < 1 else 50 if rounded > 50 else rounded


DMG_FACTOR_MODIFIERS = {0x21: 0x13, 0x22: 0x14, 0x23: 0x15}


def dmg_factor_pct(effect_id, mod_result):
    """FUN_1400a4f8/a870/a6b4: physical DMG factor percent (ids
    0x21/0x22/0x23). mod_result is the explicit FUN_14007fb0 return
    over the getter's modifier-transformed sum (modifier ids
    0x13/0x14/0x15 respectively; see DMG_FACTOR_MODIFIERS); the
    getter tail is round619c then clamp [0, 90], identical to
    immunity_factor_pct. Raises ValueError for other ids.
    """
    if effect_id not in DMG_FACTOR_MODIFIERS:
        raise ValueError('no dmg factor getter for id %#x' % effect_id)
    value = _native_round(mod_result)
    return 0 if value < 1 else 90 if value > 90 else value


def immunity_factor_pct(skills, k, mod_result):
    """0x1400d0a8..0x1400d350: elemental factor pct (damage side).

    mod_result is the explicit FUN_14007fb0(id 0x0d+k) return over
    (d3d8 + skill_k + skill_17); clamp [0, 90], no add-on bonus.
    """
    value = _native_round(mod_result)
    return 0 if value < 1 else 90 if value > 90 else value


STATUS_CAP = 0x32


def status_append(records, capacity, record):
    """FUN_1401792c: append a 5-dword status record at +0x110c.

    No-op when the count reaches capacity or the hard cap 50.
    Returns the (possibly unchanged) record list; the native
    writes count+1 at +0x14f4 only on append.
    """
    if record is None:
        return records
    if len(records) < STATUS_CAP and len(records) < capacity:
        return [*records, tuple(record)]
    return records


def status_remove_at(records, index):
    """FUN_1401798c: remove the record at index, shifting left.

    No-op when index is out of range. The native leaves the
    vacated tail slot's bytes in place (count at +0x14f4 drops);
    the port returns a fresh list without the record.
    """
    if 0 <= index < len(records):
        return [*records[:index], *records[index + 1:]]
    return list(records)


def idspec_id01_records(row_id, row_flags, value, *, mode_global, roll, rate):
    """FUN_1404f980 id0/id1 in-dispatcher record appends.

    value is the native iVar6 base computed inside f980 before the
    append switch; roll(lo, hi) is the explicit FUN_140061e4 stage;
    rate is the DAT_1407fbdc+0x8c return; mode_global is the
    DAT_1407fc64+0x8c flag (0 = live random mode). Returns
    (records, out_value, early): out_value None means the native
    leaves *param_5 untouched; early is the id0 return-0 path
    (mode_global set and row flags & 0x10: log only, no append).
    Live shape check (Mirror of Pain, s39/s40): id0 appends
    (0, roll(1, value), 0x50, 8, -1).
    """
    if row_id == 0:
        if mode_global == 0:
            return ([(0, roll(1, value), 0x50, 8, -1)], None, False)
        if row_flags & 0x10:
            return ([], None, True)
        rec_flags = 0x41 if row_flags & 1 else 0x50
        return ([(0, value, rec_flags, 8, -1)], None, False)
    if row_id == 1:
        if mode_global == 0:
            packed_raw = rate * roll(1, value)
            out = None
        else:
            packed_raw = rate * 5
            out = value
        packed = ((packed_raw // 0x3C // 0x3C) & 0xFF) | \
            (((packed_raw // 0x3C) % 0x3C & 0xFF) << 8)
        return ([(0x1B, -1, 0x50, packed, -1),
                 (0x40, -1, 0x50, packed, -1)], out, False)
    return ([], None, False)


def has_silence(records):
    """FUN_14016b94: True when any record's field0 is 0x49.

    Field0 is the IDSPEC id (registration FUN_0041fd20), so 0x49 is
    IDSPEC_SILENCE — the cast-blocking status check.
    """
    return any(record[0] == 0x49 for record in records)


def tick_poison(records, elapsed, addon_global):
    """FUN_1401757c record loop: field0==0 (IDSPEC_POISON_DMG)
    records tick as a damage pool.

    Per record: field1 is the remaining damage pool. In decrement
    mode (global add-on off, or record flags field2 & 0x10 clear)
    taken = min(field1, elapsed) is subtracted from field1 and
    accumulated; in multiplicative mode (add-on on and flags&0x10)
    accumulated += field1 * elapsed with field1 unchanged. Records
    with field0 == 0 and field1 <= 0 then expire (removed, order
    preserved). Returns (records, damage); the caller applies
    damage through the FUN_14019674 set_life setter as
    LIFE - damage when damage > 0 (native subtracts from +0x14fc).
    """
    damage = 0
    out = []
    for record in records:
        rec = list(record)
        if rec[0] == 0:
            if not addon_global or (rec[2] & 0x10) == 0:
                taken = rec[1] if rec[1] < elapsed else elapsed
                rec[1] -= taken
                damage += taken
            else:
                damage += rec[1] * elapsed
        out.append(tuple(rec))
    out = [rec for rec in out if not (rec[0] == 0 and rec[1] <= 0)]
    return out, damage


def tick_elapsed(f0, f2, f3, f4, rate):
    """FUN_1401757c elapsed: (((f0*24 + f2)*60 + f3)*60 + f4)/rate.

    The stamp tuple is [year, month, day, weekday, hour, minute,
    second, millisecond] (bound from save tails: slot0 block
    (1124,5,11,0,6,52,50,280) == BT_INFO date/time; evidence/
    stamp-tuple-fields-20261213.json). After the provider+4 HMS
    subtraction the composition reads idx2=day (f0), idx4=hour
    (f2), idx5=minute (f3), idx6=second (f4); the provider getter
    copy bumps idx1 (month) and idx2 (day) by 1 (0-based storage
    to 1-based calendar). rate is the global DAT_1407fbdc+0x8c
    divisor clamped to >= 1. C-style truncation toward zero.
    """
    if rate < 1:
        rate = 1
    total = ((f0 * 0x18 + f2) * 0x3C + f3) * 0x3C + f4
    quotient = abs(total) // rate
    return quotient if total >= 0 else -quotient


def _packed_low_duration(field3):
    return (field3 >> 8 & 0xFF) + (field3 & 0xFF) * 0x3C


def _pack_low(left):
    return (left % 0x3C) * 0x100 | (left // 0x3C)


def tick_timed_durations(records, elapsed):
    """FUN_1405719c record loop (duration part): two packed
    durations can live in field3, driven by flags field2 bits.

    Bit 0x10 (low halfword): seconds = (f3>>8 & 0xff) +
    (f3 & 0xff)*60. Decrement repacks the WHOLE field3
    (high halfword zeroed); expiry removes the record.
    Bit 0x20 (checked on the possibly shifted record after a
    0x10 removal): if the low halfword is zero, the high
    halfword carries the duration (f3>>24) + ((f3>>16)&0xff)*60
    with the same repack into the high halfword; expiry removes
    the record. Otherwise the low halfword is the duration:
    decrement preserves the high halfword; expiry clears only
    the low halfword (record stays).

    The native index dance is replicated: after a 0x10-branch
    removal the 0x20 branch re-applies to the PREVIOUS record
    (the native index decrements onto it) and the shifted-in
    record is then processed fully; after a 0x20-high-branch
    removal the shifted record is likewise processed fully.
    Removal at index 0 wraps the native
    unsigned index (reads before the array); the port skips
    the garbage 0x20 read in that corner and resumes at 0.

    elapsed is the FUN_1405719c record-tick elapsed
    ((f0*24 + f2)*60 + f3, zero->1 when the seconds field
    changed) — the caller computes it; no pool application for
    active records exists in FUN_1405719c beyond duration
    advance/expiry (regen above the loop is life_regen's stage).
    """
    out = [list(record) for record in records]
    index = 0
    while index < len(out):
        current = index
        rec = out[index]
        if rec[2] & 0x10:
            duration = _packed_low_duration(rec[3])
            if elapsed < duration:
                rec[3] = _pack_low(duration - elapsed)
            else:
                del out[index]
                current = index - 1
                if current < 0:
                    # Native unsigned wrap reads before the array
                    # for its 0x20 check, then resumes at index 0
                    # (the shifted record) next iteration.
                    index = 0
                    continue
                rec = out[current]
        index = current
        if rec[2] & 0x20:
            field3 = rec[3]
            if (field3 & 0xFFFF) == 0:
                duration = (field3 >> 24) + ((field3 >> 16) & 0xFF) * 0x3C
                if elapsed < duration:
                    left = duration - elapsed
                    rec[3] = ((left % 0x3C) * 0x1000000
                              | (left // 0x3C) * 0x10000)
                else:
                    del out[current]
                    # Native: index = current-1 in-branch, then
                    # loop-bottom +1 lands back on current, so the
                    # shifted record is processed fully next.
                    index = current
                    continue
            else:
                duration = _packed_low_duration(field3)
                if elapsed < duration:
                    left = duration - elapsed
                    rec[3] = (field3 & 0xFFFF0000) | _pack_low(left)
                else:
                    rec[3] = field3 & 0xFFFF0000
        index += 1
    return [tuple(record) for record in out]


def _row_gate(flags, packed, phase, level, sublevel):
    """FUN_1400dec0 row validity gate.

    Bit 0x02 requires phase == 1.0 (day constant _DAT_1408dc68),
    bit 0x04 requires phase == 0.0 (night _DAT_1408dc64); bit 0x08
    is a LEVEL RANGE against the container's level/sub-level
    (FUN_1400dec0 0x1400df06..0x1400df4a: 0x2c(%ebx) and
    0x30(%ebx)); bit 0x200 always invalidates. Packed layout:
    min_level=(f3>>8)&0xf, min_sub=f3&0xf, max_level=(f3>>24)&0xf,
    max_sub=(f3>>16)&0xf. The check is the lexicographic range
    (min_level, min_sub) <= (level, sub) <= (max_level, max_sub):
    at level == min the sub-level must not fall below min_sub, at
    level == max it must not exceed max_sub (AT&T operand order:
    0x1400df1e cmpl %ebp,%eax = eax - min_level; 0x1400df27
    jle after cmpl 0x30(%ebx),%edi = min_sub - point; 0x1400df41
    cmpl %ebp,%eax = eax - max_level; 0x1400df48 jge after
    cmpl 0x30(%ebx),%edx = max_sub - point).
    """
    if flags & 0x02 and phase != 1.0:
        return False
    if flags & 0x04 and phase != 0.0:
        return False
    if flags & 0x08:
        min_level = (packed >> 8) & 0xF
        min_sub = packed & 0xF
        max_level = (packed >> 24) & 0xF
        max_sub = (packed >> 16) & 0xF
        if level < min_level:
            return False
        if level == min_level and sublevel < min_sub:
            return False
        if level > max_level:
            return False
        if level == max_level and sublevel > max_sub:
            return False
    if flags & 0x200:
        return False
    return True


def combined_totals(worn_mods, records, *, phase=0.0, level=0, sublevel=0):
    """The native one-call aggregation: worn rows and status records.

    Not the sum of two partial calls - a replace or relative status row
    changes the result of the combined aggregation. The clock inputs are
    the same ones the hero card passes to the row gate.
    """
    from replay.hero_card import effect_totals
    return effect_totals(worn_mods or (), status_records=records,
                         phase=phase, level=level, sublevel=sublevel)


def active_totals(records, *, phase=0.0, level=0, sublevel=0):
    """Named stat totals of the live status records.

    The same hero_card aggregation as the save-backed card, over empty
    worn rows: the contribution of the status records alone. Imported
    lazily because hero_card imports this module.
    """
    from replay.hero_card import effect_totals
    return effect_totals([], status_records=records,
                         phase=phase, level=level, sublevel=sublevel)


def ctx_effect_records(records):
    """FUN_14050dd0 active-record filter for the ctx row list.

    Skips records with flags&0x20 set AND nonzero low halfword of
    field3 (the still-running low duration under the 0x20 branch);
    all other records are copied verbatim (5-dword rows).
    """
    return tuple(r for r in records
                 if not (r[2] & 0x20 and (r[3] & 0xFFFF) != 0))


MOD_RELATIVE_SCALE = _f32(0.01)  # _DAT_1408d9c4 (file bytes)


def modifier_value(base, rows, mod_id, *, phase=0.0, level=0, sublevel=0):
    """FUN_14007fb0: aggregate ctx-list rows for one modifier id.

    Rows are 5-dwords [id, amount, flags, packed, ?]. Per gated row
    (FUN_1400dec0) with row[0] == mod_id, in order: flags&0x40 ->
    additive raw amount; elif flags&0x80 -> additive +=
    amount * 0.01f * base (f32 prescale); elif flags&0x100 ->
    replace: first sets the value, later rows keep the
    max-absolute amount; no mode bits -> row contributes nothing.
    Any replace row discards the additive sum (returns the replace
    value); otherwise returns base + additive (sequential f32
    adds in row order). Empty/no-match returns base unchanged.
    """
    base = _f32(base)
    additive = []
    replace_seen = False
    replace_val = 0.0
    for row in rows:
        if row[0] != mod_id:
            continue
        flags = row[2]
        if not _row_gate(flags, row[3], phase, level, sublevel):
            continue
        amount = row[1]
        if flags & 0x40:
            additive.append(_f32(amount))
        elif flags & 0x80:
            additive.append(_f32(_f32(_f32(amount) * MOD_RELATIVE_SCALE)
                                 * base))
        elif flags & 0x100:
            if not replace_seen:
                replace_val = _f32(amount)
                replace_seen = True
            elif abs(amount) > abs(replace_val):
                replace_val = _f32(amount)
    if replace_seen:
        return replace_val
    total = base
    for term in additive:
        total = _f32(total + term)
    return total


def dmg_record_appends(effect_id, damage, flags, *, addon=False,
                       draw_rng=None, time_scale=None):
    """FUN_1404f980 shared-tail record appends for ids 0/1.

    Returns (records, out_value, dispatcher_return):
    id 0 (POISON): addon+flags&0x10 -> ([], None, 0) (native logs
    and returns 0 without appending or setting *out); addon ->
    ([(0, damage, 0x41 if flags&1 else 0x50, 8, -1)], 0, 1);
    no-addon -> amount drawn [1, damage], record flags 0x50,
    out untouched (0). id 1 (COLD): duration source =
    time_scale*5 (addon, out=damage) or time_scale*draw[1,damage]
    (no addon, out untouched); packed field3 =
    ((dur/60)/60 & 0xff) | (((dur/60)%60 & 0xff) << 8) (C trunc
    division; dur >= 0 in native call sites); records
    [(0x1b,-1,0x50,packed,-1), (0x40,-1,0x50,packed,-1)] — the
    second append reuses the same stack slots with field0:=0x40.
    Other ids: ([], None, 1) — caller uses tail_out_value.
    Appends go through FUN_1401792c semantics (capacity checks
    live in the caller's record list, not modeled here).
    """
    if effect_id == 0:
        if addon:
            if flags & 0x10:
                return [], None, 0
            return [(0, damage, 0x41 if flags & 1 else 0x50, 8, -1)], 0, 1
        amount = alt_ranged_draw(1, damage, draw_rng)
        return [(0, amount, 0x50, 8, -1)], 0, 1
    if effect_id == 1:
        if time_scale is None:
            raise ValueError('COLD append requires time_scale')
        # Native time_scale is a dword stack slot; the pack below
        # is integer math (C trunc division on dur >= 0).
        time_scale = int(time_scale)
        if addon:
            dur = time_scale * 5
            out_value = damage
        else:
            dur = time_scale * alt_ranged_draw(1, damage, draw_rng)
            out_value = 0
        packed = (((dur // 60) // 60) & 0xFF) | \
            ((((dur // 60) % 60) & 0xFF) << 8)
        return [(0x1B, -1, 0x50, packed, -1),
                (0x40, -1, 0x50, packed, -1)], out_value, 1
    return [], None, 1


def tail_out_value(effect_id, damage, *, addon=False, draw_rng=None):
    """caseD_3 *param_5 selection after the damage computation.

    Ids 0x21..0x23 and the add-on path pass the damage through;
    otherwise a draw over [1, damage] for id 2 or
    [damage>>1, damage] for other ids.
    """
    if effect_id in (0x21, 0x22, 0x23) or addon:
        return damage
    if effect_id == 2:
        return alt_ranged_draw(1, damage, draw_rng)
    return alt_ranged_draw(damage >> 1, damage, draw_rng)


SUMMON_TECHS = {
    0x4A: 'SUMMONED_L0_M59_Demishadow',
    0x4B: 'SUMMONED_L0_M60_Beast',
    0x4C: 'SUMMONED_L0_M32_Winged_Demon02',
    0x4D: 'SUMMONED_L0_M10_Violia',
}


SUMMON_NEIGHBOR_ORDER = ((-1, 0), (0, -1), (1, 0), (0, 1),
                         (1, 1), (1, -1), (-1, 1), (-1, -1))


def summon_search_cell(center, accept):
    """FUN_1400fccc neighbour search (first ring, native order).

    Tries the 8 neighbor offsets in native order and returns the
    first cell where accept(x, y) is true (the FUN_1400fb6c
    predicate: unvisited, in bounds, footprint cells walkable);
    falls back to the center. Native ring expansion
    (FUN_140029dc) beyond the first ring is not modeled here —
    callers needing it supply summon_pos directly.
    """
    cx, cy = center
    for dx, dy in SUMMON_NEIGHBOR_ORDER:
        if accept(cx + dx, cy + dy):
            return (cx + dx, cy + dy)
    return (cx, cy)


def summon_case(effect_id):
    """Cases 0x4a..0x4d: summon tech name, or None for other ids.

    The native spawns the creature at the target position and
    logs it; *out stays at the caller's initial 0. Spawn and
    logging internals are not modeled.
    """
    return SUMMON_TECHS.get(effect_id)


def status_clear(records):
    """Case 0x47: status count at +0x14f4 reset to 0."""
    return []


def global_flag_case(effect_id):
    """Case 0x48: sets the global at DAT_1407fb70+0x8c to 1."""
    return effect_id == 0x48


BATTERY_C_PCT = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]
_BATTERY_MARKERS = {0x27: 0x3E, 8: 0x3F, 0x2C: 0x43, 2: 0x44, 6: 0x45,
                    0x22: 0x46}


def effect_battery(rows, scale, f980, *, resist_pct=0, resist_draw=None,
                   target_field244=0, atk_flags=0, atk_type=None,
                   target_present=True, id01=None):
    """FUN_140549a0: post-hit effect battery over 0x18-stride rows.

    rows are (id, f4, f8, fc, f10, flags) tuples; scale is the
    explicit FUN_14009ebc return; f980(rec, base_damage) is the
    explicit FUN_1404f980 stage returning (handled, out_value).
    Returns (out_flags, total, statuses). Preset flags 0x420;
    the immunity pre-gate (resist_pct*0.01f roll, or target
    field244 == 1) exits with total 0 and bit 0x800. Unhandled
    rows append status records through status_append semantics
    (capacity 50 modeled by the caller-visible list length) and
    the first timed row also appends its type marker. With id01
    given ({'values': {row_index: value}, 'mode_global', 'roll',
    'rate'}), handled id0/id1 rows instead append the native
    in-dispatcher records from idspec_id01_records.
    """
    from replay.calc_gate import p_roll

    flags = 0x420
    if not target_present:
        return flags, 0, []
    resist = 0 if (atk_flags & 0x02) else resist_pct
    if p_roll(_f32(resist * BATTERY_C_PCT), resist_draw) \
            or target_field244 == 1:
        flags |= 0x800
        if atk_flags & 0x01:
            flags |= 0x1000
        return flags, 0, []
    total = 0
    statuses = []
    any_unhandled = False
    any_positive = False
    marker_done = False
    for row_index, (row_id, f4, f8, fc, f10, row_flags) in enumerate(rows):
        # Resolver fistpl sites (0x14054c5c/0x14054c9f/0x14054ced) run
        # under CW chop (orl $0xc00): truncation toward zero, unlike
        # the explicit FUN_1400619c round used by the pool cases.
        amount = int(f4 + f8 * scale)
        packed = 0
        rec_flags = row_flags | 0x400
        base_damage = 0
        if row_id in (0x4A, 0x4B, 0x4C, 0x4D):
            base_damage = int(f10 * scale + fc)
        rec = (row_id, amount, rec_flags, packed, -1)
        handled, out_value = f980(rec, base_damage)
        if not handled:
            if rec_flags & 0x38:
                timed = int(f10 * scale + fc)
                packed = (timed % 0x3C) * 0x100 | (timed // 0x3C)
                rec = (row_id, amount, rec_flags, packed, -1)
            any_unhandled = True
            statuses = status_append(statuses, STATUS_CAP, rec)
            if not marker_done and packed != 0:
                marker_done = True
                marker = _BATTERY_MARKERS.get(atk_type)
                if marker is not None:
                    statuses = status_append(
                        statuses, STATUS_CAP,
                        (marker, amount, rec_flags, packed, -1))
        else:
            if id01 is not None and row_id in (0, 1):
                recs, out01, early = idspec_id01_records(
                    row_id, row_flags, id01['values'][row_index],
                    mode_global=id01.get('mode_global', 0),
                    roll=id01.get('roll'), rate=id01.get('rate', 1))
                for one in recs:
                    statuses = status_append(statuses, STATUS_CAP, one)
                if early:
                    out_value = 0
                elif out01 is not None:
                    out_value = out01
            total += out_value
            if out_value > 0:
                any_positive = True
    if not any_positive:
        flags |= 0x800
    if (any_unhandled or any_positive) and (atk_flags & 0x01):
        flags |= 0x1000
    return flags, total, statuses


_SPAWN_DIRECTIONS = ((-1, 0), (0, -1), (1, 0), (0, 1),
                     (1, 1), (1, -1), (-1, 1), (-1, -1))


def spawn_search(origin, probe, expand):
    """FUN_1400fccc: spiral placement search around origin.

    probe(dx, dy) returns a free (x, y) or None for that
    direction step; expand() advances the search ring and
    returns False when exhausted, falling back to origin.
    Directions probe in native order (-1,0),(0,-1),(1,0),(0,1),
    (1,1),(1,-1),(-1,1),(-1,-1) per ring.
    """
    while True:
        for dx, dy in _SPAWN_DIRECTIONS:
            found = probe(dx, dy)
            if found is not None:
                return found
        if not expand():
            return origin


def grid_spawn_probe(center, visited, stride, width, height, blocked):
    """FUN_1400fb6c probe bound to a mutable center cell.

    Candidate = center + (dx, dy); rejected (and marked visited)
    when already visited, out of bounds, or blocked by the
    explicit occupancy predicate. Returns the probe callable
    consumed by spawn_search.
    """
    def probe(dx, dy):
        x, y = center[0] + dx, center[1] + dy
        index = x + stride * y
        if 0 <= index < len(visited) and visited[index]:
            return None
        if not (0 <= x < width and 0 <= y < height) or blocked(x, y):
            if 0 <= index < len(visited):
                visited[index] = 2
            return None
        return (x, y)

    return probe


def frontier_expand(frontier, center):
    """FUN_140029dc pop-frontier semantics: advance the mutable
    center to the next prepared cell; False when exhausted.
    Frontier entries are (key, cell) pairs from frontier_insert
    (plain cells are also accepted)."""
    def expand():
        if not frontier:
            return False
        entry = frontier.pop(0)
        cell = entry[1] if (isinstance(entry, tuple) and len(entry) == 2
                            and isinstance(entry[1], (tuple, list))) \
            else entry
        center[0], center[1] = cell
        return True

    return expand


FRONTIER_C_DIAG = struct.unpack('<f', bytes.fromhex('00 00 c0 3e'))[0]


def frontier_key(cell, origin, base, mode):
    """FUN_140025cc priority key: ROUND(min*0.375f + max) scaled
    by 12 (mode 0, ascending) or negated by 0x60 from 0xe100
    (mode nonzero), plus the explicit base addend."""
    dx = abs(origin[0] - cell[0])
    dy = abs(origin[1] - cell[1])
    dist = _native_round(min(dx, dy) * FRONTIER_C_DIAG + max(dx, dy))
    if mode == 0:
        return base + dist * 0xC
    return base + 0xE100 - dist * 0x60


def frontier_insert(frontier, cell, origin, base=0, mode=0):
    """FUN_140025cc: insert (key, cell) keeping ascending key
    order (stable for equal keys). Returns the new key."""
    key = frontier_key(cell, origin, base, mode)
    index = 0
    while index < len(frontier) and frontier[index][0] < key:
        index += 1
    frontier.insert(index, (key, cell))
    return key


def summon_descriptor(tech, x, y, draw, time8=()):
    """FUN_1405241c descriptor: five string slots (tech, empty,
    'hero', empty, empty), kind 0x11, value 9000, coords, draw,
    and the caller's 8-dword time block (zero-padded)."""
    padded = tuple(time8)[:8] + (0,) * max(0, 8 - len(time8))
    return {
        'strings': (tech, '', 'hero', '', ''),
        'kind': 0x11,
        'value': 9000,
        'x': x,
        'y': y,
        'draw': draw,
        'block2_kind': 2,
        'time8': padded,
    }


def summon_enqueue(queue, capacity, descriptor):
    """FUN_1405241c queue append at DAT_14088dc4+0x2794: copies
    into the next slot only while count < capacity."""
    if len(queue) < capacity:
        queue.append(descriptor)
        return True
    return False


SUMMON_DESCRIPTOR_WORDS = 0x578 // 4


def summon_copy(source_words):
    """FUN_1404307c: blockwise copy of the 0x578-byte spawn
    descriptor into its queue slot. The block offsets tile the
    source and destination identically (five 0x42-dword string
    blocks with scalar runs between), so the copy is verbatim;
    short sources zero-pad to the full slot."""
    words = list(source_words[:SUMMON_DESCRIPTOR_WORDS])
    words.extend([0] * (SUMMON_DESCRIPTOR_WORDS - len(words)))
    return words


def resist_roll(resist_pct: float, draw: int | None) -> bool:
    """caseD_0 gate (flags 0x400 clear): True when the draw falls
    below the resist percent and the row is resisted. The caller
    supplies draw as the explicit FUN_140061e4(0,100) result."""
    if draw is None:
        raise ValueError('resist draw required')
    return float(draw) < resist_pct


def row_damage(factor_pct, amount, flags, base_damage, *, addon=False,
               draw_rng=None, effect_id=0, attacker_skill3=0,
               attacker_skill2=0):
    """caseD_0 damage from the explicit factor percent.

    Dispatch on flags & 0x1c0: 0x40/0x100 use the amount alone,
    0x80 uses amount*base_damage*0.01f; other bit patterns deal
    0 (then clamped to the 1 minimum). Add-on variance draws
    between the 0.8/1.1 scaled bounds. The skill bonus multiplies
    by 1.2f for id 0x27 (attacker skill 3 > 14) and id 0x26
    (attacker skill 2 > 14) under add-on.
    """
    bits = flags & 0x1C0
    damage = 0
    if bits in (0x40, 0x100):
        scaled = _f32(_f32(_f32(factor_pct * RD_C_FACTOR) + RD_C_BASE)
                      * _f32(amount))
        if not addon:
            damage = _native_round(scaled)
        else:
            damage = alt_ranged_draw(
                _native_round(_f32(scaled * RD_C_VARLO)),
                _native_round(_f32(scaled * RD_C_VARHI)), draw_rng)
    elif bits == 0x80:
        scaled = _f32(_f32(_f32(factor_pct * RD_C_FACTOR) + RD_C_BASE)
                      * _f32(_i32(amount * base_damage)) * RD_C_SCALE80)
        if not addon:
            damage = _native_round(scaled)
        else:
            damage = alt_ranged_draw(
                _native_round(_f32(scaled * RD_C_VARLO)),
                _native_round(_f32(scaled * RD_C_VARHI)), draw_rng)
    if addon:
        if effect_id == 0x27 and attacker_skill3 > 14:
            damage = _native_round(_f32(damage * RD_C_SKILLBONUS))
        if effect_id == 0x26 and attacker_skill2 > 14:
            damage = _native_round(_f32(damage * RD_C_SKILLBONUS))
    if damage < 1:
        damage = 1
    return damage
