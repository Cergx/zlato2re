"""Save-derived inputs for the calculator stages, bound to the
native slice layout measured live (slice_dump_slot1.json).

The runtime record behind the slice is the BT_HERO core block
verbatim: [stats x7, a, xp, c, xppts, skills x32] at slice words
0..42 (skill 0 at word 11, matching FUN_1400cb64's +0x7c base).
Bonus arrays (stat words 75..81, skill words 98+) were all zero
in the live dump with the +0xc bonus flag clear, so the adapter
publishes zero bonuses and has_bonus False. Modifier rows are
the worn items' saved rows with flags, matching the live slice
buffer row for row (the runtime item records materialize the
saved instance rows). FUN_14050dd0 status rows are empty at
load.
"""
from __future__ import annotations

import struct

from replay import save_reader as _sav
from replay.alt_factor import load_slice_words
from replay.hero_core import parse_hero_core
from replay.modifier_eval import modifier_apply
from replay.save_editor import NativeSave
from replay.xp_level import xp_to_level


def _saved_worn_rows(save_bytes):
    """Raw saved modifier rows (effect, amount, flags, packed)
    of worn-group records in native order."""
    ns = NativeSave(save_bytes)
    body = memoryview(ns._world)[ns._life_offset
                                  - _sav.HERO_ROOT_LIFE_OFFSET:]
    rows = []
    for owner, _ordinal, _item, extras, count in _sav._owner_records(body):
        if owner != 2:
            continue
        for i in range(count):
            rows.append(struct.unpack_from('<IiII', body,
                                           extras + i * 0x14))
    return rows


def hero_slice_inputs(save_bytes: bytes) -> dict:
    """Stage inputs for one saved hero: slice words, skills,
    zero bonus arrays, modifier rows, and dec0 context."""
    from replay.save_reader import load_world, load_hero_inventory
    world = load_world(save_bytes)[1]
    core = parse_hero_core(world)
    record = [*core['stats'], core['a'], core['xp'], core['c'],
              core['xppts'], *core['skills']]
    words = load_slice_words(record)
    rows = _saved_worn_rows(save_bytes)
    return {
        'words': words,
        'skills': core['skills'],
        'stat_bonuses': [0] * SLICE_STAT_BONUS_COUNT,
        'skill_bonuses': [0] * 27,
        'has_bonus': False,
        'modifier_rows': rows,
        'level': xp_to_level(core['xp']),
        'sublevel': 0,
        'condition': 0.0,
        'carried_weight': _carried_weight(world),
    }


def _carried_weight(world):
    """Total carried weight in template weight_units over the
    wallet and worn records (the FUN_1400c0ac vtable+0x3c sum on
    the native side; coins carry zero weight)."""
    from replay.item_stats import load_item_stats
    from replay.save_reader import load_hero_inventory
    wallet, worn = load_hero_inventory(world)
    total = 0
    for item in list(wallet.items) + list(worn):
        try:
            total += load_item_stats(
                item.item_reference)['weight_units'] * item.amount
        except Exception:
            continue
    return total


SLICE_STAT_BONUS_COUNT = 7


def fighter_fields(inputs):
    """Fighter keyword fields carrying the slice stage inputs.

    max_life is the native Server 0x1400c304 bound over the slice
    modifier rows (slot1 Cergx: 80, the live-observed sheet maximum;
    identity-only evaluation of the same sheet gives 63). Slice
    words 0/1/8 are strength/constitution/XP, matching the hero
    sheet dwords maximum_life_from_sheet reads."""
    from replay.alt_factor import (ap_value, capacity_value,
                                   encumbrance_term, pool_tier,
                                   cc84_clamp)
    from replay.life_regen import maximum_life_from_sheet
    rows = inputs['modifier_rows']
    app = applicable_for(inputs)
    capacity_raw = capacity_value(
        _stat(inputs, 0, 6, 75, 999), _stat(inputs, 1, 7, 76, 999),
        pool_tier(cc84_clamp(inputs['words'][8])),
        _skill(inputs, 6, 999), False,
        lambda v: modifier_apply(v, 0x1E, rows, app))
    overload = encumbrance_term(inputs.get('carried_weight', 0),
                                capacity_raw)
    return {
        'skills': tuple(inputs['skills']),
        'modifier_rows': tuple(inputs['modifier_rows']),
        'slice_words': tuple(inputs['words']),
        'max_life': maximum_life_from_sheet(
            inputs['words'], rows, app),
        # Native FUN_1400c458 over the slice rows (slot1: 38, the
        # live-observed sheet AP) with the FUN_1400c0ac overload
        # term from carried weight vs the capacity bound.
        'ap': ap_value(
            _skill(inputs, 26, 999), _stat(inputs, 2, 9, 77, 999),
            _stat(inputs, 3, 8, 78, 999), _skill(inputs, 6, 999),
            overload,
            lambda v: modifier_apply(v, 0x1B, rows, app)),
    }


def _skill(inputs, skill_id, cap):
    from replay.alt_factor import skill_value
    return skill_value(inputs['skills'], inputs['skill_bonuses'],
                       skill_id, inputs['has_bonus'], cap)


def _stat(inputs, word_index, mod_id, bonus_index, cap):
    from replay.alt_factor import stat_getter
    rows = inputs['modifier_rows']
    app = applicable_for(inputs)
    bonus = inputs['stat_bonuses'][bonus_index - 75] \
        if inputs['has_bonus'] else 0
    return stat_getter(inputs['words'][word_index],
                       lambda v: modifier_apply(v, mod_id, rows, app),
                       bonus, inputs['has_bonus'], cap)


def crit_kwargs(inputs, row_kind, row_flag10, *, cap, crit_draw=None,
                def_draw=None, addon=False, flags44=False,
                c280_pair=None, def_row=None):
    """alt_crit_defense kwargs bound from slice inputs.

    d458 = stat_getter(words[6], mod 0x0c, bonus word 81);
    d678 = stat_getter(words[0], mod 6, bonus word 75);
    d540 = stat_getter(words[2], mod 9, bonus word 77).
    Caps are the runtime globals at DAT_1407fb64/68+0x8c, passed
    explicitly (unread offline; values above all observed stats
    leave the results unchanged)."""
    from replay.alt_factor import (crit_mult, crit_pct, def_pct)
    rows = inputs['modifier_rows']
    app = applicable_for(inputs)

    def mod(mid):
        return lambda v: modifier_apply(v, mid, rows, app)

    skills = {i: _skill(inputs, i, cap) for i in range(27)}
    return {
        'crit_pct': crit_pct(skills[24],
                             _stat(inputs, 6, 0x0C, 81, cap), mod(0x33),
                             addon=addon, flags44=flags44,
                             c280_pair=c280_pair),
        'crit_draw': crit_draw,
        'crit_mult': crit_mult(skills,
                               _stat(inputs, 0, 6, 75, cap),
                               row_kind, row_flag10, mod(0x34)),
        'def_draw': def_draw,
        'def_pct': def_pct(_stat(inputs, 2, 9, 77, cap), skills[6],
                           def_row, mod(0x1D), addon=addon,
                           skill4=skills[4]),
    }


def element_resists(inputs):
    """Sheet element immunities by skill index 0..5 from the slice
    rows (FUN_1400ccb8..0x1400d000 family): attn stat getter plus
    skill_i plus skill17 through modifier 42+i. The runtime global
    gate for the +20 branch is off in the observed scenes."""
    from replay.alt_factor import attn_resist_value
    rows = inputs['modifier_rows']
    app = applicable_for(inputs)
    attn = _stat(inputs, 3, 8, 78, 999)
    return {
        i: attn_resist_value(
            attn, _skill(inputs, i, 999), _skill(inputs, 17, 999),
            lambda v, mid=42 + i: modifier_apply(v, mid, rows, app))
        for i in range(6)
    }


def applicable_for(inputs):
    """dec0 predicate bound to the adapter's level/sublevel/
    condition context."""
    from replay.modifier_eval import row_applicable
    return lambda row: row_applicable(row[2], row[3], inputs['level'],
                                      inputs['sublevel'],
                                      inputs['condition'])
