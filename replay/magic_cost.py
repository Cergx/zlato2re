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

from replay.alt_factor import alt_ranged_draw
from replay.effect_rows import (dmg_record_appends, pool_read_delta,
                               summon_search_cell,
                               pool_write_back, resist_roll, row_damage,
                               tail_out_value, transfer_energy,
                               transfer_health)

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
IDSPEC_TRANSFER_HEALTH = 0x1f
IDSPEC_TRANSFER_ENERGY = 0x20
IDSPEC_HACKING_DMG = 0x21
IDSPEC_CRUSHING_DMG = 0x22
IDSPEC_PRICKING_DMG = 0x23
IDSPEC_HEALTH_CURRENT = 0x30
IDSPEC_ENERGY_CURRENT = 0x31
IDSPEC_POISON_DMG = 0
IDSPEC_COLD_DMG = 1
IDSPEC_FIRE_DMG = 2
#: ids 0x24..0x29 (GODS..NATURE magic DMG): shared-tail draw arms.
IDSPEC_MAGIC_DMG_FIRST = 0x24
IDSPEC_MAGIC_DMG_LAST = 0x29
IDSPEC_DISPELL = 0x47
IDSPEC_MAP_WALKER = 0x48
#: SUMMON arms 0x4a-0x4d: spawn tech strings (Server .rdata).
IDSPEC_SUMMON_TECH = {
    0x4a: 'SUMMONED_L0.M59_Demishadow',
    0x4b: 'SUMMONED_L0.M60_Beast',
    0x4c: 'SUMMONED_L0.M32_Winged_Demon02',
    0x4d: 'SUMMONED_L0.M10_Violia',
}
#: Shared-tail non-passthrough arms (FUN_1404f980 tail draw):
#: ids 0/1/2 and 0x24-0x29. The 0x21-0x23 trio above passes the
#: computed damage through unchanged instead.
IDSPEC_DMG_DRAW = frozenset(
    (IDSPEC_POISON_DMG, IDSPEC_COLD_DMG, IDSPEC_FIRE_DMG)
    + tuple(range(IDSPEC_MAGIC_DMG_FIRST, IDSPEC_MAGIC_DMG_LAST + 1)))
#: Shared-tail passthrough damage arms (FUN_1404f980: *out = computed
#: damage, accumulated by the resolver into event damage).
IDSPEC_DMG_PASSTHROUGH = frozenset((
    IDSPEC_HACKING_DMG, IDSPEC_CRUSHING_DMG, IDSPEC_PRICKING_DMG))
#: flags bit 0x400: when clear, shared-tail DMG arms run the resist
#: pre-gate (FUN_140061e4(0,100) roll below the getter percent ->
#: no effect); the resolver battery always sets it (Dec13 census).
#: Buff/append arms: ids with NO case in the FUN_1404f980 switch.
#: The resolver (FUN_140549a0) appends their rows itself via
#: FUN_1401792c when the applier returns 0 (the default case).
#: Every other id 0..0x4d is handled by an explicit f980 arm.
IDSPEC_BUFF = frozenset(set(range(0x4E)) - {
    0, 1, 2, 0x1F, 0x20, 0x21, 0x22, 0x23,
    0x24, 0x25, 0x26, 0x27, 0x28, 0x29,
    0x30, 0x31, 0x47, 0x48, 0x4A, 0x4B, 0x4C, 0x4D})
#: Resolver school-resist getters (FUN_140549a0 pre-roll dispatch by
#: param_1+0x118): school -> (getter VA, school-skill stat idx,
#: modifier id). All six share one body: FUN_1400619c(
#: FUN_14007fb0(base + stat[idx] + stat[0x11], mod)) with the
#: settings bonus below; stat idx equals SCHOOL_SKILL[school] and
#: mod = 0x2a + stat idx.
SCHOOL_RESIST_GETTERS = {
    0: (0x1400CCB8, 0, 0x2A),
    1: (0x1400CE08, 2, 0x2C),
    2: (0x1400D000, 5, 0x2F),
    3: (0x1400CD60, 1, 0x2B),
    4: (0x1400CF58, 4, 0x2E),
    5: (0x1400CEB0, 3, 0x2D),
}

#: Resolver side rows (FUN_140549a0, first-append only, packed
#: time != 0): param_1+0x4cac key -> (side row idspec, msg id or
#: None). The side row copies the main row's amount/flags/time
#: with only the id replaced.
SIDE_ROWS = {
    0x27: (0x3E, 0xEA),
    8: (0x3F, 0xEB),
    0x2C: (0x43, None),
    2: (0x44, None),
    6: (0x45, None),
    0x22: (0x46, None),
}


#: f980 head day/night gate compares (file f32s): night phase
#: _DAT_140922dc = 0.0f, day phase _DAT_140922e0 = 1.0f. The
#: clock service (DAT_14088e14 slot +0xc) returns the phase.
NIGHT_PHASE = 0.0
DAY_PHASE = 1.0


def amount_word_randomize(amount: int, draw: int | None) -> int:
    """FUN_1404f980 head amount-word range decode (asm-verified
    0x1404f9b5-0x1404fa0c): lo = signed16(word & 0xffff),
    hi = signed16(word >> 16); when (word & 0x8000) == 0 the
    draw fires iff (word & 0x0ffff000) != 0; when bit 0x8000 is
    set the asm compares (word & 0x0ffff000) against 0xffff0000
    -- unreachable, so the draw always fires. The draw itself is
    FUN_140061e4(lo, hi) via alt_factor.alt_ranged_draw with the
    explicit _rand() value. Plain small amounts never fire.
    """
    word = amount & 0xFFFFFFFF
    if (word & 0x8000) == 0 and (word & 0x0FFFF000) == 0:
        return amount
    lo = word & 0xFFFF
    if lo & 0x8000:
        lo -= 0x10000
    hi = (word >> 16) & 0xFFFF
    if hi & 0x8000:
        hi -= 0x10000
    return alt_ranged_draw(lo, hi, draw)


def _f32(x: float) -> float:
    return struct.unpack('<f', struct.pack('<f', x))[0]


def round_half_619c(x: float) -> int:
    """FUN_1400619c: (int)ROUND((x > 0.0f ? +0.5f : -0.5f) + x).

    Constants file-read 2026-12-15: 0x1408d7a0 = +0.5f,
    0x1408d7a4 = -0.5f, 0x1408d7a8 = 0.0f. ROUND truncates under
    the CW chop the callers force, so this is round-half-away.
    """
    return int(x + 0.5) if x > 0 else int(x - 0.5)


def school_resist_getter(school: int, *, modified: float,
                         school_skill_stat: int,
                         settings_on: bool) -> int:
    """Shared body of the six FUN_1400ccb8-family getters.

    ``modified`` is the FUN_14007fb0 result for
    base + school-stat + stat-0x11 under modifier 0x2a+stat-idx
    (the caller applies effect_rows.modifier_value); the base
    term FUN_1400d5a8 needs the actor record and stays an input.
    Bonus +0x14 when the *(DAT_1407fc64+0x8c) settings flag is on
    and the school stat exceeds 0xe; clamp [0, 0x5a] via
    (<1 -> 0, >0x59 -> 0x5a).
    """
    if school not in SCHOOL_RESIST_GETTERS:
        raise ValueError('unknown school for resist getter: %r' % (school,))
    value = round_half_619c(modified)
    if settings_on and school_skill_stat > 0xE:
        value += 0x14
    if value < 1:
        return 0
    if value > 0x59:
        return 0x5A
    return value


def school_resist_roll(pct: int, draw: int | None) -> int:
    """FUN_14006288((float)pct * _DAT_140925d4) Bernoulli outcome.

    _DAT_140925d4 = 0.01f (file f32 0.009999999776482582);
    FUN_14006288(p): p <= 0.0f -> 0, p > 1.0f -> 1 (no draw),
    else ``_rand() * (1/32767) < p`` in x87 extended precision
    (exact rational compare, per the 2026-12-13 calc_gate pin).
    ``draw`` is the explicit _rand() result in [0, 32767].
    """
    from fractions import Fraction
    p = _f32(_f32(float(pct)) * _f32(0.01))
    if p <= 0.0:
        return 0
    if p > 1.0:
        return 1
    if draw is None:
        raise ValueError('school resist roll requires draw')
    return 1 if Fraction(draw, 32767) < Fraction(p) else 0


SPECF_RESIST_GATE_BYPASS = 0x400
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


def resolve_cast(*, caster_ep, caster_ap, caster_life, caster_life_max,
                 caster_energy=None, caster_energy_max=None,
                 target_life, target_energy, target_locked=False,
                 base_ep, k_ep, base_ap, k_ap, school, school_skill,
                 intel, skill17, global_mode, flags_f8,
                 idspec, amount, flags, factor_pct=None, base_damage=0,
                 addon=False, draw_rng=None, attacker_skill2=0,
                 attacker_skill3=0, resist_pct=None, resist_draw=None,
                 target_status_count=None, target_reload_ok=None,
                 summon_pos=None, summon_draw=None, time_scale=None,
                 summon_center=None, summon_accept=None,
                 duration_base=0, duration_k=0,
                 pre_roll=False, school_resist=None, school_draw=None,
                 weapon_immune=False, spell_flags_110=0,
                 side_row_key=None, clock_phase=None, amount_draw=None):
    """Joined contained cast chain: costs -> debit -> one IDSpec arm.

    Costs come from spell_ep_cost/spell_ap_cost; an unaffordable
    cast (cost above the caster pool, the picker exclusion in
    FUN_1401a878) returns None without writes. The debit is applied
    (pools clamped at 0, as in the ai_arm resolver port of
    FUN_140265b4's inline debit) before the effect arm runs; an arm
    that fails its pair getter still leaves the debit in place,
    matching the native send-then-resolve order. Arms: 0x1f
    TRANSFER_HEALTH and 0x20 TRANSFER_ENERGY (effect_rows
    transfers), 0x30 HEALTH_CURRENT (damage through the
    FUN_14019674 setter rule: a locked target (+0xf58) keeps its
    LIFE when the new value would decrease it), 0x31
    ENERGY_CURRENT (pool_write_back direct store), the 0x21-0x23
    DMG trio (passthrough tail) and the shared-tail draw arms
    0/1/2 + 0x24-0x29 (resist pre-gate when flags&0x400 is clear,
    then row_damage, then the tail draw), 0x47 DISPELL (status
    count reset + context reload outcome), 0x48 MAP_WALKER
    (global flag), the FUN_140549a0 pre-roll (pre_roll gate:
    school_resist_pct via school_resist_getter + school_draw
    through FUN_14006288; resisted -> delta 0, result_flags
    0x800/0x1800, debits stand) and 0x4a-0x4d SUMMON (spawn request with
    explicit resolved cell + draw). Ids with no FUN_1404f980 case
    (IDSPEC_BUFF: RES/IMMUN/stat/CHT/status families) append their
    row via the resolver path (effect_row; flags | 0x400, packed
    duration when flags & 0x38). Other IDSpec ids raise
    ValueError (fail-closed; not ported here). Returns
    the post-cast pools plus ep_cost/ap_cost/delta.
    """
    ep_cost = spell_ep_cost(base_ep, k_ep, school, school_skill,
                            intel, skill17, global_mode, flags_f8)
    ap_cost = spell_ap_cost(base_ap, k_ap, school, school_skill,
                            intel, skill17, global_mode, flags_f8)
    if ep_cost > caster_ep or ap_cost > caster_ap:
        return None
    out = {
        'ep_cost': ep_cost, 'ap_cost': ap_cost,
        'caster_ep': max(0, caster_ep - ep_cost),
        'caster_ap': max(0, caster_ap - ap_cost),
        'caster_life': caster_life, 'caster_energy': caster_energy,
        'target_life': target_life, 'target_energy': target_energy,
        'delta': None,
    }

    def _resisted() -> bool:
        # Shared-tail resist pre-gate (flags&0x400 clear): the
        # caller supplies the getter percent and the FUN_140061e4
        # draw; resist_roll raises when the draw is missing. Ids
        # 0/1/2 have no per-id getter in the f980 switch: their gate
        # percent is the _DAT_140922dc global (file 0.0f), so the
        # gate never fires for them.
        if flags & SPECF_RESIST_GATE_BYPASS:
            return False
        if idspec in (IDSPEC_POISON_DMG, IDSPEC_COLD_DMG, IDSPEC_FIRE_DMG):
            return False
        if resist_pct is None:
            raise ValueError('resist gate requires resist_pct')
        return resist_roll(resist_pct, resist_draw)

    def _append_row():
        # Resolver append branch (f980 returned 0): packed time
        # when flags&0x38, row flags | 0x400, side row on the
        # first append with packed != 0.
        packed_time = 0
        if flags & 0x38:
            total = int(duration_k * spell_scale(intel, skill17)
                        + duration_base)
            hours = int(total / 60)
            packed_time = (total - hours * 60) * 0x100 | hours
        out['delta'] = 0
        out['effect_row'] = (idspec, raw_amount, flags | 0x400,
                             packed_time)
        if packed_time != 0 and side_row_key in SIDE_ROWS:
            side_id, side_msg = SIDE_ROWS[side_row_key]
            out['side_row'] = (side_id, raw_amount, flags | 0x400,
                               packed_time)
            out['side_msg'] = side_msg

    def _completion_flags():
        # FUN_140549a0 completion bits (pre-roll gate held):
        # 0x800 when no special produced out > 0; 0x1000 when
        # (appended or positive) and spell bit0 set.
        if not pre_roll:
            return
        positive = (out.get('delta') or 0) > 0
        appended = 'effect_row' in out
        bits = 0 if positive else 0x800
        if (appended or positive) and (spell_flags_110 & 1):
            bits |= 0x1000
        out['result_flags'] = bits

    if pre_roll:
        # FUN_140549a0 pre-roll (gate: target resolved and
        # (target+0x14 & 0x3e) == 2 -- caller passes pre_roll):
        # pct zeroed when spell flags (param_1+0x110) bit 1 set;
        # resisted when FUN_14006288(pct*0.01f) != 0 or the target
        # weapon word +0x244 == 1. Resisted: delta 0, result bits
        # 0x800 (0x1800 when bit 0 set), msg 0xfc; debits stand.
        pct = 0 if (spell_flags_110 & 2) else school_resist
        if pct is None:
            raise ValueError('pre-roll requires school_resist')
        if school_resist_roll(pct, school_draw) != 0 or weapon_immune:
            out['delta'] = 0
            out['resisted'] = True
            out['result_flags'] = (0x1800 if (spell_flags_110 & 1)
                                     else 0x800)
            out['resist_msg'] = 0xFC
            return out

    # f980 randomizes its stack copy only: arms see the drawn
    # amount, the resolver append row keeps the original.
    raw_amount = amount
    amount = amount_word_randomize(amount, amount_draw)

    if clock_phase is not None and (
            ((flags & 2) and clock_phase != DAY_PHASE)
            or ((flags & 4) and clock_phase != NIGHT_PHASE)):
        # f980 head time gates: mismatch returns 0 before the
        # switch, so the resolver appends the row instead of
        # applying the arm.
        _append_row()
        out['time_gated'] = True
        _completion_flags()
        return out

    if idspec == IDSPEC_TRANSFER_HEALTH:
        delta, new_life = transfer_health(
            (caster_life, caster_life_max), target_life, amount, flags)
        out['delta'] = delta
        if new_life is not None:
            out['caster_life'] = new_life
    elif idspec == IDSPEC_TRANSFER_ENERGY:
        if caster_energy is None or caster_energy_max is None:
            raise ValueError('TRANSFER_ENERGY requires caster energy pair')
        result = transfer_energy(
            (caster_energy, caster_energy_max), target_energy, amount, flags)
        if result is not None:
            out['caster_energy'], out['target_energy'] = result
            out['delta'] = target_energy - result[1]
    elif idspec == IDSPEC_HEALTH_CURRENT:
        damage = health_current_damage(target_life, amount, flags)
        out['delta'] = damage
        new_life = target_life - damage
        if not target_locked or new_life >= target_life:
            out['target_life'] = new_life
    elif idspec == IDSPEC_ENERGY_CURRENT:
        new_energy = pool_write_back(target_energy, amount, flags)
        out['delta'] = target_energy - new_energy
        out['target_energy'] = new_energy
    elif idspec in IDSPEC_DMG_PASSTHROUGH:
        # Shared tail: *out = computed damage (passthrough, no
        # randomization for the trio); the resolver accumulates it
        # into event damage and the generic pipeline applies it, so
        # target pools stay untouched here. factor_pct (the FUN_
        # 1400a4f8/a870/a6b4 getter percent) is an explicit input.
        if factor_pct is None:
            raise ValueError('DMG arm requires factor_pct')
        if _resisted():
            out['delta'] = 0
        else:
            damage = row_damage(
                factor_pct, amount, flags, base_damage, addon=addon,
                draw_rng=draw_rng, effect_id=idspec,
                attacker_skill2=attacker_skill2,
                attacker_skill3=attacker_skill3)
            out['delta'] = tail_out_value(idspec, damage, addon=addon,
                                          draw_rng=draw_rng)
    elif idspec in IDSPEC_DMG_DRAW:
        # Shared tail, non-passthrough (ids 0/1/2, 0x24-0x29):
        # resist pre-gate, row_damage, then for ids 0/1 the
        # FUN_1401792c record appends with *out untouched (id 0
        # addon+flags&0x10 returns 0 early); id 2 and 0x24-0x29
        # use the tail draw (id 2: [1, damage]; rest
        # [damage>>1, damage]) — evidence/dispell-context-
        # 20261215.json sibling census in idspec-dispatcher file.
        if factor_pct is None:
            raise ValueError('shared-tail DMG arm requires factor_pct')
        if _resisted():
            out['delta'] = 0
            out['records'] = []
        else:
            damage = row_damage(
                factor_pct, amount, flags, base_damage, addon=addon,
                draw_rng=draw_rng, effect_id=idspec,
                attacker_skill2=attacker_skill2,
                attacker_skill3=attacker_skill3)
            if idspec in (IDSPEC_POISON_DMG, IDSPEC_COLD_DMG):
                records, out_value, ret = dmg_record_appends(
                    idspec, damage, flags, addon=addon,
                    draw_rng=draw_rng, time_scale=time_scale)
                out['records'] = records
                out['delta'] = out_value
                out['dispatcher_return'] = ret
            else:
                out['delta'] = tail_out_value(idspec, damage, addon=addon,
                                              draw_rng=draw_rng)
    elif idspec == IDSPEC_DISPELL:
        # target+0x14f4 (status count) := 0, then FUN_1400e020 ->
        # FUN_14007e20(ctx, target_key): record lookup via vcall
        # slot+4; found -> ctx+0x14 := key and the 71-dword stat
        # block ctx+0x50..+0x168 is copied from the record (then
        # vcall slot+0xc recompute and slot+0x10(ctx+0x40) visit);
        # not found -> the same 71 dwords are zeroed and ctx+0x14
        # is left unchanged. Record presence stays the explicit
        # target_reload_ok input (evidence/dispell-context-
        # 20261215.json).
        if target_status_count is None:
            raise ValueError('DISPELL arm requires target_status_count')
        out['delta'] = 0
        out['target_status_count'] = 0
        if target_reload_ok is not None:
            out['target_context'] = ('reloaded' if target_reload_ok
                                     else 'zeroed')
            out['target_context_block'] = ('copied-71'
                                           if target_reload_ok
                                           else 'zeroed-71')

    elif idspec == IDSPEC_MAP_WALKER:
        # *(DAT_1407fb70+0x8c) := 1 (global settings flag; consumer
        # state not modeled in the port).
        out['delta'] = 0
        out['map_walker'] = True
    elif idspec in IDSPEC_SUMMON_TECH:
        # Spawn at the FUN_1400fccc-resolved neighbour cell: either
        # an explicit summon_pos, or derived here from
        # summon_center + the caller's accept(x, y) predicate via
        # summon_search_cell (first ring, native order); draw is
        # the explicit FUN_140061e4(0,7) result; duration is the
        # native param_4 (amount minutes) split /1440, /60, %60
        # with C trunc division. Spawn record internals
        # (FUN_1405241c: constants 2/4/-1/0x11/9000, capacity gate,
        # 0x578 slot stride) are recorded as a request, not modeled
        # (evidence/summon-spawn-20261215.json).
        if summon_pos is None and summon_center is not None \
                and summon_accept is not None:
            summon_pos = summon_search_cell(summon_center, summon_accept)
        if summon_pos is None or summon_draw is None:
            raise ValueError('SUMMON arm requires summon_pos and '
                             'summon_draw')
        sign = 1 if amount >= 0 else -1
        days, rem = divmod(abs(amount), 0x5a0)
        hours, minutes = divmod(rem, 0x3c)
        out['delta'] = 0
        out['summon'] = {
            'tech': IDSPEC_SUMMON_TECH[idspec],
            'pos': tuple(summon_pos), 'draw': summon_draw,
            'duration': {'days': sign * days, 'hours': sign * hours,
                         'minutes': sign * minutes}}
    elif idspec in IDSPEC_BUFF:
        # No FUN_1404f980 case: the applier returns 0 and the
        # resolver (FUN_140549a0) appends the row itself via
        # FUN_1401792c(target, &row) with flags | 0x400. The time
        # field packs trunc(k_duration*scale + base_duration) as
        # (minutes % 60) << 8 | (minutes / 60) (C trunc division),
        # computed only when flags & 0x38 (TIME_INTERVAL/IMMEDIATE/
        # DELAYED bits); otherwise the packed field stays 0.
        _append_row()
    else:
        raise ValueError('unsupported IDSpec arm for resolve_cast: %#x' % idspec)
    _completion_flags()
    return out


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
