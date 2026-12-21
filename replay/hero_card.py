"""GoldenLand hero card from a save file, headless port.

Composes save_info (name/date/time/combat flag), hero_core (grid, base
stats, XP, unspent points), XP level and the saved worn owner into one card.
Grounded on both live sheets: Vertas lv1 (XP 0, pts 300, all-5s,
279,71, 11.05.1124 06:52, town) and Cergx lv20 (XP 19389, pts 91, base
8/11/20/13/9/7/11, 56,86, 11.09.1125 21:05, combat). Fame, derived AC
and equipment bonuses are sheet-only (not stored) and stay out. Worn items
retain kind, template reference and amount; they are not assigned to UI slots.
Effective stats add proven attribute effects (6 str, 7 const, 8 attn,
9 dex, 10 int, 11 wis, 12 luck) from worn rows: rings/bracelets (kinds 15/17) use their
template rows when non-empty, else saved rows; other kinds use saved rows.
`worn_bonuses` names the proven non-attribute totals (damage dealt,
resistances, immunities, maxima, armor class, crit, AP, fame); base
sheet values for those fields are not stored in the save, so only the
worn bonuses are published. Derived sheet maxima (LIFE/ENERGY/AP/
capacity) are computed by `derived_stats` from effective attributes
using formulas fitted to native single-attribute sheet sweeps
(tests/fixtures/con_sweep_life.json, str_int_sweep.json,
wis_attn_sweep.json, vertas_sheet.json, dex_sweep.json); level
terms are fitted on the three observed heroes, so other levels
may deviate.
"""
from __future__ import annotations

from replay.alt_factor import (ap_value, capacity_value, encumbrance_term,
                               magic_resist_value, pool_bound_c304,
                               pool_bound_c3b0)
import struct

from replay.hero_core import parse_hero_core
from replay.save_info import current_date, is_combat_save, parse_bt_info, save_time
from replay.item_stats import load_item_stats
from replay.date_epoch import day_night
from replay.effect_rows import ctx_effect_records, modifier_value
from replay.save_reader import (load_hero_effect_mods, load_hero_worn,
                                load_hero_worn_mods, load_info_clock)
from replay.xp_level import xp_to_level


def _f32(value: float) -> float:
    return struct.unpack('<f', struct.pack('<f', value))[0]


def _native_round(value: float) -> int:
    return int(_f32(value + (0.5 if value > 0 else -0.5)))


# Client FUN_1201e384 crit constants (DAT_12123e24/e28/e2c, f32).
_CRIT_C_LUCK = struct.unpack('<f', bytes.fromhex('0c 02 ab 3e'))[0]
_CRIT_C_SKILL = struct.unpack('<f', bytes.fromhex('83 c0 2a 3f'))[0]
_CRIT_C_HALF = struct.unpack('<f', bytes.fromhex('00 00 00 3f'))[0]
_CRIT_PCT = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]
# AC global branch constant (Client .data 0x12123f08) and crit
# low-life threshold (0x12123e20), both file-read this pass.
_AC_C_GLOBAL = struct.unpack('<f', bytes.fromhex('cd cc ac 3f'))[0]
_CRIT_C_LOW = struct.unpack('<f', bytes.fromhex('9a 99 19 3e'))[0]


def _ac_value(dex: int, skill6: int, e29_total: int, *,
              global_mode: bool = False, skill4: int = 0) -> int:
    """Client FUN_1201f7a0 sheet AC base (row term 0; see evidence).

    round619c((dex + skill6) * 0.334f) then the mod-29 flat total,
    clamped [0, 50].  The native worn-row term
    ((condition*0.005+0.5) * unsigned(row+0x24)) is taken as 0: every
    direct sheet frame fits base+mod29 with T=0 (slot0/1/2/3/4, the
    dex sweep at con>=13, and the con<13 re-measurement frames in
    tests/fixtures/ac_con_remeasure.json). The mined ac_crit con<13
    deviation is resolved: con10/12 totals were misreads, con6 is
    requirement gating of the +2-dex chainmail at load (dex_eff 20),
    and row+0x24 (template rec[10]=tail[9]) is 0 for every clothing
    ref (evidence/template-record-dump-20261213.json), so T=0 is
    structural for clothing, not fitted.
    The x1.35 branch (global mode setting DAT_12106bc0+0x8c != 0 and
    skill4 > 14, applied to the mod-29 result BEFORE rounding) is
    an explicit input: save-side callers pass nothing (no save-side
    state for the setting), preserving prior outputs.
    """
    base = _f32(_f32(dex + skill6) * _CRIT_C_LUCK)
    total = _f32(base + e29_total)
    if global_mode and skill4 > 14:
        total = _f32(total * _AC_C_GLOBAL)
    value = _native_round(total)
    return 0 if value < 1 else 50 if value > 50 else value


def _crit_value(luck: int, skill24: int, e51_total: int, *,
                global_mode: bool = False, flags_f8: int = 0,
                life_current=None, life_max=None) -> int:
    """Client FUN_1201e384 sheet crit (no x5 branch; see below).

    Gate: fab4 type-24 sum zero -> 0.  Base
    round619c((luck*0.334f + skill24*0.667f) * 0.5f) with the mod-51
    percent term from the e51 total (percent reading verified by the
    luck sweep: flat +3 would give 9 at luck 27, observed 6; slot1's
    e51 template row flags=129 is percent).  Clamp: <1 -> 0, >9 -> 10.
    skill24 is the sheet skill (bonus bank excluded: slot1's +40
    type-24 template row would clamp crit to 10, native is 4).
    The native x5 branch (global mode setting + flags&0x44 +
    LIFE_current < LIFE_max*0.15f) is an explicit input applied
    AFTER the [0,10] clamp with no re-clamp (native FUN_1201e384
    tail); save-side callers pass nothing, preserving prior
    outputs (slot1 combat save reads 4, not 20).  Slot4 reads 0
    by the gate, matching its live sheet frame (crit_strip.json's
    '5%' was AC misread as crit; see evidence/crit-getter-20261213.json).
    """
    if skill24 == 0:
        return 0
    base = _f32(_f32(_f32(luck * _CRIT_C_LUCK)
                     + _f32(skill24 * _CRIT_C_SKILL)) * _CRIT_C_HALF)
    if e51_total:
        base = _f32(base + _f32(_f32(e51_total * _CRIT_PCT) * base))
    value = _native_round(base)
    value = 0 if value < 1 else 10 if value > 9 else value
    if (global_mode and (flags_f8 & 0x44)
            and life_current is not None and life_max is not None
            and _f32(life_current) < _f32(life_max * _CRIT_C_LOW)):
        value *= 5
    return value


# effect -> sheet-order stat index (str, const, dex, attn, int, wis, luck);
# each pinned by a one-dword native zeroing experiment (see RE_TASKS row 2).
# Effects 9/10 corrected 2026-12-13: direct sheet frames with only one
# of greaves 297 (saved row (9,2)) / chainmail 381 (saved row (10,2))
# worn show 9 -> intelligence and 10 -> dexterity
# (tests/fixtures/ac_con_remeasure.json con8/con9 frames); the former
# mapping was masked by both items being worn in every base fixture.
_EFFECT_STAT = {6: 0, 7: 1, 8: 3, 9: 4, 10: 2, 11: 5, 12: 6}


def _clothing_requirement(reference):
    """(is_clothing, tail10 word) for a worn reference."""
    try:
        stats = load_item_stats(reference)
    except Exception:
        return False, None
    if stats['header'][0] not in (12, 14):
        return False, None
    return True, stats.get('con_requirement_word')


def _displayed_stat(sheet_stats, worn_mods, exclude_reference, stat):
    total = sheet_stats[stat]
    for kind, reference, saved in worn_mods:
        if reference == exclude_reference:
            continue
        rows = saved
        if kind in (15, 17):
            rows = _template_rows(reference)
            if rows is None:
                rows = saved
        for effect, amount in rows:
            if _EFFECT_STAT.get(effect) == stat:
                total += amount
    return total


def _displayed_con(sheet_stats, worn_mods, exclude_reference):
    return _displayed_stat(sheet_stats, worn_mods, exclude_reference, 1)


def _gated_worn_mods(worn_mods, sheet_stats, level):
    """Drop clothing rows failing the native load-time con gate.

    Measured (tests/fixtures/ac_con_remeasure.json, 12 sheet frames):
    a clothing item (header class 12/14) is worn at load only when the
    displayed constitution reaches tail[10] + level//4; below that the
    native returns it to the backpack, so neither its modifier rows
    nor its resist intrinsics apply. The candidate's own con modifiers
    are excluded from its test (no measured clothing instance carries
    one). Meets-gate clothing is untouched.
    """
    dropped = set()
    checked = set()
    for _kind, reference, _rows in worn_mods:
        if reference in checked:
            continue
        checked.add(reference)
        is_clothing, word = _clothing_requirement(reference)
        if not is_clothing or word is None:
            continue
        if _displayed_con(sheet_stats, worn_mods,
                          reference) < word + level // 4:
            dropped.add(reference)
    if not dropped:
        return worn_mods, dropped
    return (tuple(m for m in worn_mods if m[1] not in dropped), dropped)



def _group_requirement(reference):
    """(sheet stat index, requirement) the native group packer tests.

    Measured classes only: headers 11/12/13/14 test explicit
    constitution (297: 13, 381: 12; 265 header 11: 9 relocated at
    displayed 3 in runs/re-2788-resave-con1.sav; 330 header 13: 9
    relocated at displayed 5 in runs/re-2791-resave-class13.sav),
    headers 3/4 test explicit dexterity (702: 13 at displayed 2,
    runs/re-2785/resave-dex0.sav; 713 header 3: 5 relocated at displayed
    1 in runs/re-2791-resave-class3.sav), and header 5 tests explicit
    attention (742: 10 relocated at displayed 1 in runs/re-2793-resave-c.sav).
    Other classes are unmeasured and not gated.
    """
    try:
        stats = load_item_stats(reference)
    except Exception:
        return None
    klass = stats['header'][0]
    requirements = stats.get('requirements') or {}
    if klass in (11, 12, 13, 14):
        return 1, requirements.get('constitution')
    if klass in (3, 4):
        return 2, requirements.get('dexterity')
    if klass == 5:
        return 3, requirements.get('attention')
    return None


def _con_word(reference):
    """The record's con_requirement_word (the sheet-effect gate word)."""
    try:
        return load_item_stats(reference).get('con_requirement_word')
    except Exception:
        return None


def effect_source_mods(worn_mods, backpack_mods, sheet_stats, level=0):
    """The sheet-effect input: worn mods plus failing backpack records.

    Measured: 297 moved to the backpack by file edit alone (never worn in
    that file) still contributes int+2 at displayed con 12
    (runs/re-2797-probe-sheetA.png, intelligence 11 at sheet con 8).
    Wholesale backpack aggregation is refuted: on base slot1 it would
    change the totals far beyond the retained native frames. Backpack
    records failing their own group requirement reproduce those points
    (evidence/rl5-c618-effect-source-census-and-probe-20261221.json).
    A further native read (runs/re-2800/sheet.png, save
    runs/re-2788-resave-con1.sav with 265, 297, 381 failing at displayed
    con 3) showed the worn-only values: none contributed, 265 included
    (class 11, con word 7, group requirement 9). So a failing backpack
    record contributes only when it also passes the sheet-effect gate
    (word + level // 4 against the displayed con) - the same check the
    worn gate applies, with the record's own word whatever its class.
    Records without a word keep contributing (unmeasured).
    """
    extra = []
    for kind, reference, saved in backpack_mods:
        requirement = _group_requirement(reference)
        if requirement is None:
            continue
        stat, need = requirement
        if need is None or need <= 1:
            continue
        if _displayed_stat(sheet_stats, worn_mods,
                           reference, stat) >= need:
            continue
        word = _con_word(reference)
        if word is not None and _displayed_con(
                sheet_stats, worn_mods,
                reference) < word + level // 4:
            continue
        extra.append((kind, reference, saved))
    return tuple(worn_mods) + tuple(extra)


def _class15_min_level(reference):
    """The class-15 placement word (minimum hero level) or None.

    RE-C643 r2 (Iteration2952), bound natively through the proven F5
    oracle: item 76 (word 19) is relocated to the backpack at level 18
    and kept at level 19; item 6 (word 7) is relocated at level 6 and
    kept at level 7; raising attention to 20 at level 7 does not keep 76
    (runs/re-2952/resave-V*.sav). The word is never interpreted as a
    sheet stat - _group_requirement stays None for class 15.
    """
    try:
        return load_item_stats(reference).get('min_level')
    except Exception:
        return None


def _group_gated_worn_mods(worn_mods, sheet_stats, level=None):
    """Drop records the native group packer returns to the backpack.

    Measured on native menu-saves read back by ordered groups (raw
    groups, never the port's relocated view): ref 297 (explicit
    constitution 13) is in the backpack at displayed 12 and worn at 13;
    ref 381 (12) is in the backpack at 11 and worn at 12
    (runs/re-2783/resave-dword8.sav, 5516-slot16); weapon 702
    (dexterity 13) is in the backpack at displayed 2
    (runs/re-2785/resave-dex0.sav). This is a DIFFERENT native check from
    the sheet-effect gate above (tail[10] + level//4): on one dword-8
    load the sheet applies 297's effect row and not 381's while the
    written save holds 297 in the backpack and 381 worn. The candidate's
    own modifiers are excluded as above.
    """
    dropped = set()
    checked = set()
    for _kind, reference, _rows in worn_mods:
        if reference in checked:
            continue
        checked.add(reference)
        if level is not None:
            min_level = _class15_min_level(reference)
            if min_level is not None and level < min_level:
                dropped.add(reference)
                continue
        requirement = _group_requirement(reference)
        if requirement is None:
            continue
        stat, need = requirement
        if need is None or need <= 1:
            continue
        if _displayed_stat(sheet_stats, worn_mods, reference, stat) < need:
            dropped.add(reference)
    if any(kind == 3 and reference in dropped
           for kind, reference, _rows in worn_mods):
        # worn ammo follows a relocated header-3 weapon (Iteration2793:
        # 713 relocated, 919 went with it; probe a: 713 already in the
        # backpack, 919 stays worn). Scope is the measured header 3 only.
        dropped |= {reference for kind, reference, _rows in worn_mods
                    if kind == 10}
    if any(kind == 5 and reference in dropped
           for kind, reference, _rows in worn_mods):
        # worn companion follows a relocated header-5 record
        # (Iteration2793c: 742 relocated, 918 moved; Iteration2795a: 742
        # already in the backpack, 918 stays worn). The measured pair only.
        dropped |= {reference for kind, reference, _rows in worn_mods
                    if kind == 8}
    return dropped


def _template_rows(reference):
    try:
        rows = load_item_stats(reference)['template_mods']
    except (KeyError, OSError, ValueError):
        return None
    if not rows:
        return None
    # Template row flags carry an activation subtype in the low bits
    # (65/129 -> 1, 66 -> 2, 68/132 -> 4). Only subtype 1 applies on
    # the native sheet: bracelet 76's (44, 25, flags 68) adds no light
    # immunity in either bracelet slot (bracelet_swap.json), and ring
    # 239's subtype-2/4 rows (stats +1s, fire -50, light -50) change
    # nothing when swapped in (subtype239.json).
    return tuple((effect, amount) for effect, amount, flags, _zero in rows
                 if (flags & 63) == 1)


def _effective_rows(worn_mods, template_rows_of):
    for kind, reference, saved in worn_mods:
        rows = saved
        if kind in (15, 17):
            rows = template_rows_of(reference)
            if rows is None:
                rows = saved
        yield from rows


def effect_totals(worn_mods, template_rows_of=_template_rows,
                  status_records=(), phase=0.0, level=0, sublevel=0):
    """Summed worn amounts by effect id (same row selection as stats).

    With status_records (BT_HERO tail, FUN_14050dd0-filtered): ids
    present in active status rows are recomputed over the combined
    worn+status row list via FUN_14007fb0 modifier_value (base 0),
    matching the native ctx-list aggregation (REPLACE dominates,
    RELATIVE prescales by base 0 -> contributes 0, gates apply).
    Worn rows enter as absolute (flags 0x40) in the combined list.
    """
    totals = {}
    worn_rows = list(_effective_rows(worn_mods, template_rows_of))
    for effect, amount in worn_rows:
        totals[effect] = totals.get(effect, 0) + amount
    active = ctx_effect_records(status_records)
    if active:
        for effect_id in {r[0] for r in active}:
            combined = [(e, a, 0x40, 0, 0) for (e, a) in worn_rows
                        if e == effect_id]
            combined += [r for r in active if r[0] == effect_id]
            totals[effect_id] = int(modifier_value(
                0.0, combined, effect_id, phase=phase,
                level=level, sublevel=sublevel))
    return totals


# effect -> worn bonus field name; each pinned by a native one-dword
# experiment (see RE_TASKS row 2 fixtures). Capacity (30) stays in raw
# amount units here; its display scaling (amt5 -> +0.6 shown) is applied
# only inside derived_stats (single measured point).
_BONUS_FIELDS = {
    1: 'damage_cold', 33: 'damage_chopping', 34: 'damage_crushing',
    35: 'damage_piercing',
    3: 'resist_poison', 4: 'resist_cold', 5: 'resist_fire',
    17: 'resist_shadow_magic', 18: 'resist_nature_magic',
    19: 'resist_chopping',
    42: 'immunity_gods', 43: 'immunity_elemental', 44: 'immunity_light',
    45: 'immunity_darkness', 46: 'immunity_shadow', 47: 'immunity_nature',
    22: 'life_max', 23: 'energy_max', 30: 'capacity_max_raw',
    29: 'armor_class', 51: 'crit_chance', 27: 'action_points', 28: 'fame',
}


def worn_bonuses(totals):
    """Named worn bonuses from effect totals (proven fields only)."""
    return {name: totals[effect] for effect, name in _BONUS_FIELDS.items()
            if effect in totals}


def effective_stats(stats, worn_mods, template_rows_of=_template_rows,
                    status_records=(), phase=0.0, level=0, sublevel=0):
    """Base stats plus worn attribute effects (see module docstring).

    Stat effects present in active status records are recomputed
    over the combined worn+status rows via modifier_value with the
    sheet stat as base (FUN_14007fb0 semantics); other stats keep
    the proven worn-sum path.
    """
    out = list(stats)
    worn_rows = list(_effective_rows(worn_mods, template_rows_of))
    for effect, amount in worn_rows:
        index = _EFFECT_STAT.get(effect)
        if index is not None:
            out[index] += amount
    active = ctx_effect_records(status_records)
    if active:
        stat_ids = {r[0] for r in active}
        for effect_id in stat_ids:
            index = _EFFECT_STAT.get(effect_id)
            if index is None:
                continue
            combined = [(e, a, 0x40, 0, 0) for (e, a) in worn_rows
                        if e == effect_id]
            combined += [r for r in active if r[0] == effect_id]
            out[index] = int(modifier_value(
                float(stats[index]), combined, effect_id,
                phase=phase, level=level, sublevel=sublevel))
    return tuple(out)


# Physical-resist sheet getters (Client FUN_1201d244/d088/cecc,
# snapshot slots 0x1c/0x1d/0x1e): three worn-slot objects scanned by
# predicate (class or flags bit), each contributing
# (cond*0.005+0.5)*template_tail_field; cond = save record +0xb4
# durability. See evidence/resist-getters-20261213.json.
_RESIST_SLOTS = ((12, 0x100000), (11, 0x4000), (14, 0x200000))


def derived_stats(effective, totals, level, worn_items=(), skills=(),
                  encumbrance=0):
    """Sheet maxima from effective (str, const, dex, attn, int, wis, luck).

    Fitted to the native sweep fixtures named in the module docstring.
    A dexterity sweep (dex_sweep.json) showed dexterity moves only AP
    (+1 each). A same-hero XP sweep (level_sweep.json) measured the
    level terms directly: LIFE +1/level (exact L1-L17 and slot2 lv14;
    Vertas needs a +8 luck term at luck 5, single point), ENERGY adj
    by level tier (-6/-4/-2/-1/0), AP -3 below lv20, capacity
    +0.11/level. Vertas/slot2 capacity and Vertas ENERGY/AP deviate
    from these formulas by up to ~4 (see fixtures). Effect 30 adds
    0.12 per amount (one measured point: amt5 -> +0.6).
    """
    strength, const, dex, attn, intel, wis, luck = effective
    # Magic resist base: native FUN_1400d350 (wis + skill5 +
    # skill17) with identity mod18 — the worn type-0x12 row is not
    # reflected in the sheet base (see magic_resist_value).
    magic_base = magic_resist_value(
        wis, skills[5] if len(skills) > 5 else 0,
        skills[17] if len(skills) > 17 else 0, lambda v: v)
    # Immunities (immunity_sum.json): base + worn sum + extra, where
    # extra = max(0, base-7 + (level>=10) + (attn>=14) - 1). The attn
    # term is pinned by the e54 synth (attn 14->13 dropped slot1
    # shadow/elemental 16/18 -> 15/17). Elemental worn appears
    # excluded below level 10 (slot1 L1/L5 elemental 15 vs 17).
    # Slot2 natives sit above this on every immunity (unexplained
    # hero-intrinsic, like its AC/crit deviations).
    immunity_extra = max(0, magic_base - 7 + (1 if level >= 10 else 0)
                         + (1 if attn >= 14 else 0) - 1)
    immunities = {
        'shadow': magic_base + totals.get(46, 0) + immunity_extra,
        'elemental': (magic_base + immunity_extra
                      + (totals.get(43, 0) if level >= 10 else 0)),
        'nature': magic_base + totals.get(47, 0) + immunity_extra,
        'light': magic_base + totals.get(44, 0) + immunity_extra,
        'gods': magic_base + totals.get(42, 0) + immunity_extra,
        'darkness': magic_base + totals.get(45, 0) + immunity_extra,
    }
    return {
        # Native Server 0x1400c304 pool bound on the effective stats
        # (was an empirical sweep fit: it missed slot3/slot4 natives
        # 42/36 by -4/-6). Modifier 0x16 stays identity here; no base
        # hero carries type-0x16 rows, and the sheet-side life effect
        # total (16) is published separately in worn_bonuses.
        'life_max': pool_bound_c304(strength, const, level, lambda v: v),
        # Native Server 0x1400c3b0 pool bound on effective intel/wis
        # (was an empirical fit missing Vertas 21 and slot3 36).
        # Modifier 0x17 stays identity: no base hero carries
        # type-0x17 rows.
        'energy_max': pool_bound_c3b0(intel, wis, level, lambda v: v),
        # Native FUN_1400c458 on effective dex/attn and sheet skills
        # 26/6; modifier 0x1b as the flat effect-27 total (percent
        # rows would need the row list). The encumbrance term
        # (carried weight vs capacity bound, from the caller) is not
        # part of the sheet's AP maximum: four native points (the
        # crafted dword-7/8/9 sheets and the level-4 sheet) show
        # max - current == the term while the shown maximum equals
        # the unpenalized value (evidence/
        # rl5-c624-ap-max-reproduction-20261221.json). The term stays
        # in the current pool below; the capacity branch is still
        # unbound.
        'action_points_max': ap_value(
            skills[26] if len(skills) > 26 else 0, dex, attn,
            skills[6] if len(skills) > 6 else 0, 0,
            lambda v: v + totals.get(27, 0)),
        'action_points': ap_value(
            skills[26] if len(skills) > 26 else 0, dex, attn,
            skills[6] if len(skills) > 6 else 0, encumbrance,
            lambda v: v + totals.get(27, 0)),
        # Native FUN_1400c0ac capacity bound /10 (sheet decimals):
        # Vertas 20.1 and slot2 41.4 match town sheet reads exactly.
        # Combat-scene sheet reads (slot1 52.8, slot3 36.08) carry
        # the actor-flag x1.1 branch, which no save field records;
        # the skill6>4 x1.5 branch uses the sheet skill. Modifier
        # 0x1e stays identity (no base hero carries type-0x1e rows;
        # effect-30 totals remain published in worn_bonuses).
        'capacity_max': round(capacity_value(
            strength, const, level,
            skills[6] if len(skills) > 6 else 0, False,
            lambda v: v) / 10.0, 2),
        # AC: native FUN_1201f7a0 base (see _ac_value); replaces the
        # empirical dex-sweep fit ((dex+2)//3 - const band), which
        # missed slot2/slot3/slot4 natives by -1.
        'armor_class': _ac_value(dex,
                                 skills[6] if len(skills) > 6 else 0,
                                 totals.get(29, 0)),
        # Physical resists: native getter formula (see
        # _physical_resists); replaces the empirical base+intrinsic
        # fit, which missed naked/low-CON heroes.
        'resist': _physical_resists(effective, skills, worn_items,
                                     totals),
        'magic_resist_base': magic_base,
        'immunities': immunities,
    }


def _physical_resists(effective, skills, worn_items, totals):
    """Native resist getter formula (FUN_1201d244/d088/cecc, x87 flow).

    base[ESP+0x14] = fab4(key,6) + ATTR*0.334 (fab4 = sheet[6] +
    bonus[6]; bonus allocation has no known save persistence, read
    as 0). acc sums (cond*0.005+0.5)*field over the first worn entry
    matching each slot predicate (class 12/11/14 or flags bits
    0x100000/0x4000/0x200000); field = template damage pair first
    (crushing/hacking/pricking). Result = modifier(base + acc*0.334)
    rounded, clamped [0,90] (0x59<->90). The modifier's SET/PCT
    harvest channels are approximated by the flat effect total
    (ADD channel): no base hero carries mod 0x13/0x14/0x15 rows
    (verified slot0/slot1 worn sets), so identity+total matches;
    SET/PCT-flagged rows would need the row list, not totals.
    """
    _str, const, dex, attn, _int, _wis, _luck = effective
    skills6 = skills[6] if len(skills) > 6 else 0
    # acc coefficients are the f32 constants at the getter tails
    # (Client.dll .data1): chopping 0.3330000042915344 (0x12123dc4),
    # piercing/crushing 0.33399999141693115 (0x12123dec/e04); the attr
    # coefficient stays 0.334 for all kinds (prep-call slots 0x12123dd4
    # pattern). See evidence/resist-kind-mapping-20261213.json.
    specs = (
        ('crushing', const, 'crushing', 0x14, 0.33399999141693115),
        ('piercing', dex, 'pricking', 0x15, 0.33399999141693115),
        ('chopping', attn, 'hacking', 0x13, 0.3330000042915344),
    )
    out = {}
    for name, attr, field_key, mod_id, acc_coef in specs:
        acc = 0.0
        for cls, bit in _RESIST_SLOTS:
            item = next((it for it in worn_items
                         if it.kind == cls or it.flags & bit), None)
            if item is None:
                continue
            field = 0
            dmg = load_item_stats(item.item_reference).get('damage')
            if dmg and dmg.get(field_key):
                field = dmg[field_key][0] or 0
            acc += (item.condition * 0.005 + 0.5) * field
        base = skills6 + _f32(attr * 0.334)
        value = _f32(base + _f32(acc) * acc_coef) + totals.get(mod_id, 0)
        rounded = _native_round(value)
        out[name] = 0 if rounded < 1 else 90 if rounded > 89 else rounded
    return out


_RANGED_KINDS = (3, 4, 5)
_DAMAGE_EFFECT = {'crushing': 34, 'hacking': 33, 'pricking': 35}


def _weapon_skill(kind, stats):
    """(skills index or None, accuracy addend) for a weapon, or None.

    Kinds 3/4/5 (bows/crossbows) use ranged (dword 20 -> index 9) with
    hit+skill+5 accuracy; kind-0 throwing weapons (header 0,16,25) use
    throwing (dword 22 -> index 11) likewise. Other melee kinds (sword,
    axe) add no skill to sheet damage and use hit+7 accuracy
    (melee_weapons.json). Unlisted kinds are unmodelled.
    """
    if kind in _RANGED_KINDS:
        return 9, 5
    if kind == 0 and tuple(stats['header']) == (0, 16, 25):
        return 11, 5
    if kind in (0, 1):
        return None, 7
    return None


def weapon_damage(worn, totals, skills, effective, level):
    """Sheet damage ranges for the first worn modelled weapon.

    Fitted to native sheet readings (tests/fixtures/skill_bonus.json,
    weapon_swaps.json, throwing_damage.json, slot3_damage.json):
    each end = round(template*factor) + weapon skill (capped at 15:
    a stored 30 displayed as 15 at lv20, and skill 15 at lv8 adds
    the full 15) + worn damage effect amount. Factor by level tier
    (slot3_damage.json): lv8 reads 1.03 (all ends fit), lv14 reads
    0.79 (all ends fit), lv15/16/20 read 0.72 (factor15.json).
    Below any template requirement (attention/strength/wisdom/
    constitution/dexterity words) the weapon is inactive (unarmed
    crushing 1-8, accuracy 62).
    """
    for kind, reference, _amount, *_rest in worn:
        if kind not in (0, 1) + _RANGED_KINDS:
            continue
        stats = load_item_stats(reference)
        selected = _weapon_skill(kind, stats)
        if selected is None:
            continue
        skill_index, acc_add = selected
        damage = stats['damage']
        if damage is None:
            return None
        req = stats['requirements']
        if (effective[2] < req['dexterity'] or effective[0] < req['strength']
                or effective[3] < req['attention'] or effective[5] < req['wisdom']
                or effective[1] < req['constitution']
                or effective[4] < req['intellect']):
            return {'reference': reference, 'active': False,
                    'crushing': (1, 8), 'piercing': (0, 0), 'chopping': (0, 0),
                    'accuracy': 62}
        skill = (0 if skill_index is None
                 else min(skills[skill_index], 15))
        # Factor follows the RECORD kind (melee_factor.json,
        # throwing_kind3.json): melee records (kind 0/1, no skill)
        # scale flat 1.2; kind4 records scale flat 0.72 (702 native
        # and 632 swapped in, at L8/L14/L20); kind3/kind5 records use
        # the level tiers (742 kind5, bow 713 kind3 at L4 reads 1.03).
        factor = (1.2 if skill_index is None else 0.72 if kind == 4 else
                  1.03 if level < 10 else 0.79 if level < 15 else 0.72)
        ranges = {}
        for name, template in damage.items():
            if template == (0, 0):
                ranges[name] = (0, 0)
                continue
            bonus = totals.get(_DAMAGE_EFFECT[name], 0)
            ranges[name] = tuple(int(end * factor + 0.5) + skill + bonus
                                  for end in template)
        if skill_index is None:
            accuracy = min(90, stats['hit_chance'] + acc_add)
        elif skills[skill_index] >= 10:
            # Accuracy (accuracy.json, slot3 ranged8/9/12/15 + attn
            # 10/13/25): hit + skill + level + (attn-13)//3, cap 90.
            accuracy = min(90, stats['hit_chance'] + skill + level
                           + (effective[3] - 13) // 3)
        else:
            # Below skill 10 the skill term floors at 9.
            accuracy = min(90, stats['hit_chance'] + max(skill, 9)
                           + (effective[3] - 13) // 3)
        return {'reference': reference, 'active': True,
                'crushing': ranges['crushing'], 'piercing': ranges['pricking'],
                'chopping': ranges['hacking'],
                'accuracy': accuracy}
    return {'reference': None, 'active': False,
            'crushing': (1, 8), 'piercing': (0, 0), 'chopping': (0, 0),
            'accuracy': 53}


def _encumbrance(world, effective, level, skills):
    """AP overload term from carried template weights vs the
    no-flag capacity bound (same units as FUN_1400c0ac output)."""
    from replay.item_stats import load_item_stats
    from replay.save_reader import load_hero_inventory
    wallet, worn = load_hero_inventory(world)
    weight = 0
    for item in list(wallet.items) + list(worn):
        try:
            weight += load_item_stats(
                item.item_reference)['weight_units'] * item.amount
        except Exception:
            continue
    capacity = capacity_value(effective[0], effective[1], level,
                              skills[6] if len(skills) > 6 else 0,
                              False, lambda v: v)
    return encumbrance_term(weight, capacity)


def hero_card(world: bytes) -> dict:
    """Full hero card from decompressed world bytes."""
    name, info = parse_bt_info(world)
    core = parse_hero_core(world)
    # one effect source for every consumer: worn plus the backpack records
    # the packer returns (effect_source_mods), then the sheet-effect gate
    worn_mods = load_hero_effect_mods(world)
    level = xp_to_level(core['xp'])
    worn_mods, dropped_refs = _gated_worn_mods(worn_mods, core['stats'],
                                               level)
    try:
        _clock = load_info_clock(world)
        _phase = day_night(_clock[4], _clock[5], _clock[6])
    except Exception:
        _phase = 0.0
    # Native save-load (FUN_1401d84c asm): record byte count =
    # stale actor +0x14f4 x 0x14 (0 on fresh load); the file count
    # dword is transferred to a stack temp and discarded. Saved
    # status records therefore never reach the loaded actor
    # (live: crafted record dropped, resave empty — evidence/
    # buff-record-sheet-load-drop-20261215.json). The save viewer
    # mirrors fresh-load semantics; explicit runtime status lists
    # still flow through effect_totals/effective_stats params.
    _status = ()
    # The container words read by the 0x08 gate (record +0x2C/+0x30)
    # have no bound producer yet: their meaning as hero level/sub-level
    # is unproven, so the save view passes the explicit unknown 0,0
    # (FUN_1400dec0 edge arithmetic only).
    totals = effect_totals(worn_mods, status_records=_status,
                           phase=_phase, level=0, sublevel=0)
    effective = effective_stats(core['stats'], worn_mods,
                                status_records=_status, phase=_phase,
                                level=0, sublevel=0)
    worn = load_hero_worn(world)
    weapon = weapon_damage(worn, totals, core['skills'], effective, level)
    # Crit: native Client FUN_1201e384 formula (see _crit_value);
    # replaces the empirical armed+e51+luck fit, which missed the
    # slot2/slot3 natives by -3 (heroes_deviations.json).
    crit = _crit_value(effective[6],
                       core['skills'][24] if len(core['skills']) > 24 else 0,
                       totals.get(51, 0))
    return {
        'name': name,
        'level': level,
        'xp': core['xp'],
        'xppts': core['xppts'],
        'stats': core['stats'],
        'effective_stats': effective,
        'derived_stats': derived_stats(effective, totals, level,
                                       [it for it in worn
                                        if it.item_reference
                                        not in dropped_refs],
                                       core['skills'],
                                       _encumbrance(world, effective,
                                                    level, core['skills'])),
        'skills': core['skills'],
        'weapon_damage': weapon,
        'crit_chance': crit,
        'effect_totals': totals,
        'worn_bonuses': worn_bonuses(totals),
        'grid': core['grid'],
        'date': current_date(info),
        'time': save_time(info),
        'combat': is_combat_save(info),
        'worn': worn,
    }
