"""GoldenLand hero card from a save file, headless port.

Composes save_info (name/date/time/combat flag), hero_core (grid, base
stats, XP, unspent points), XP level and the saved worn owner into one card.
Grounded on both live sheets: Vertas lv1 (XP 0, pts 300, all-5s,
279,71, 11.05.1124 06:52, town) and Cergx lv20 (XP 19389, pts 91, base
8/11/20/13/9/7/11, 56,86, 11.09.1125 21:05, combat). Fame, derived AC
and equipment bonuses are sheet-only (not stored) and stay out. Worn items
retain kind, template reference and amount; they are not assigned to UI slots.
"""
from __future__ import annotations

from replay.hero_core import parse_hero_core
from replay.save_info import current_date, is_combat_save, parse_bt_info, save_time
from replay.save_reader import load_hero_worn
from replay.xp_level import xp_to_level


def hero_card(world: bytes) -> dict:
    """Full hero card from decompressed world bytes."""
    name, info = parse_bt_info(world)
    core = parse_hero_core(world)
    return {
        'name': name,
        'level': xp_to_level(core['xp']),
        'xp': core['xp'],
        'xppts': core['xppts'],
        'stats': core['stats'],
        'grid': core['grid'],
        'date': current_date(info),
        'time': save_time(info),
        'combat': is_combat_save(info),
        'worn': load_hero_worn(world),
    }
