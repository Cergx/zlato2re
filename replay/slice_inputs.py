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
    from replay.save_reader import load_world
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
    }


SLICE_STAT_BONUS_COUNT = 7


def fighter_fields(inputs):
    """Fighter keyword fields carrying the slice stage inputs."""
    return {
        'skills': tuple(inputs['skills']),
        'modifier_rows': tuple(inputs['modifier_rows']),
        'slice_words': tuple(inputs['words']),
    }


def applicable_for(inputs):
    """dec0 predicate bound to the adapter's level/sublevel/
    condition context."""
    from replay.modifier_eval import row_applicable
    return lambda row: row_applicable(row[2], row[3], inputs['level'],
                                      inputs['sublevel'],
                                      inputs['condition'])
