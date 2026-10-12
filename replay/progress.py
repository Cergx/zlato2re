"""Read-only campaign-progress join across save slices.

Each card joins visited per-level record count, the area key selected from
BT_INFO, a dialogue checkpoint, and BT_HERO length. The area key follows the
native Server load path; no saved position or entity state is inferred.
"""
from typing import NamedTuple

from automation.host_paths import resolve_host_path
from save_browser import (
    configured_save_slots,
    dialogue_checkpoints,
    visited_and_saved_area,
)
from save_reader import load_hero, load_world


class SlotProgressCard(NamedTuple):
    number: int
    visited_count: int
    saved_area_key: str
    last_phrase: float | None
    last_answer: float | None
    kotar_povtor: float | None
    hero_body_len: int | None


def progress_cards():
    """One card per slot joining the three progress slices."""
    slots = configured_save_slots()
    progress = {row.number: row for row in visited_and_saved_area(slots)}
    checkpoints = {row.number: row for row in dialogue_checkpoints()}
    base = resolve_host_path(
        'authoritative_zlato2', must_exist=True) / 'Saves'
    cards = []
    for slot in slots:
        try:
            _magic, world = load_world((base / slot.file_name).read_bytes())
            hero_len = load_hero(world)[0]
        except Exception:
            hero_len = None
        prog = progress.get(slot.number)
        check = checkpoints.get(slot.number)
        cards.append(SlotProgressCard(
            slot.number,
            prog.visited_count if prog else len(slot.level_record_names),
            prog.saved_area_key if prog else slot.saved_area_key,
            check.last_phrase if check else None,
            check.last_answer if check else None,
            check.kotar_povtor if check else None,
            hero_len))
    return tuple(cards)
