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
"""
from __future__ import annotations

from replay.hero_core import parse_hero_core
from replay.save_info import current_date, is_combat_save, parse_bt_info, save_time
from replay.item_stats import load_item_stats
from replay.save_reader import load_hero_worn, load_hero_worn_mods
from replay.xp_level import xp_to_level


# effect -> sheet-order stat index (str, const, dex, attn, int, wis, luck);
# each pinned by a one-dword native zeroing experiment (see RE_TASKS row 2).
_EFFECT_STAT = {6: 0, 7: 1, 8: 3, 9: 2, 10: 4, 11: 5, 12: 6}


def _template_rows(reference):
    try:
        rows = load_item_stats(reference)['template_mods']
    except (KeyError, OSError, ValueError):
        return None
    if not rows:
        return None
    return tuple((effect, amount) for effect, amount, _flags, _zero in rows)


def _effective_rows(worn_mods, template_rows_of):
    for kind, reference, saved in worn_mods:
        rows = saved
        if kind in (15, 17):
            rows = template_rows_of(reference) or saved
        yield from rows


def effect_totals(worn_mods, template_rows_of=_template_rows):
    """Summed worn amounts by effect id (same row selection as stats)."""
    totals = {}
    for effect, amount in _effective_rows(worn_mods, template_rows_of):
        totals[effect] = totals.get(effect, 0) + amount
    return totals


def effective_stats(stats, worn_mods, template_rows_of=_template_rows):
    """Base stats plus worn attribute effects (see module docstring)."""
    out = list(stats)
    for effect, amount in _effective_rows(worn_mods, template_rows_of):
        index = _EFFECT_STAT.get(effect)
        if index is not None:
            out[index] += amount
    return tuple(out)


def hero_card(world: bytes) -> dict:
    """Full hero card from decompressed world bytes."""
    name, info = parse_bt_info(world)
    core = parse_hero_core(world)
    worn_mods = load_hero_worn_mods(world)
    return {
        'name': name,
        'level': xp_to_level(core['xp']),
        'xp': core['xp'],
        'xppts': core['xppts'],
        'stats': core['stats'],
        'effective_stats': effective_stats(core['stats'], worn_mods),
        'effect_totals': effect_totals(worn_mods),
        'grid': core['grid'],
        'date': current_date(info),
        'time': save_time(info),
        'combat': is_combat_save(info),
        'worn': load_hero_worn(world),
    }
