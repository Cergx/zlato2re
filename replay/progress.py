"""Read-only campaign-progress join across the save browser slices.

Joins, per slot: visited-level count + current-scene candidate
(visited_vs_current), the LastPhrase/LastAnswer dialogue checkpoint
(dialogue_checkpoints), and the BT_HERO body length (load_hero). All
inputs are recorded save bytes; no cross-slot inference is drawn.
"""
from typing import NamedTuple

from automation.host_paths import resolve_host_path
from save_browser import (
    configured_save_slots,
    dialogue_checkpoints,
    visited_vs_current,
)
from save_reader import load_hero, load_world


class SlotProgressCard(NamedTuple):
    number: int
    visited_count: int
    current_candidate: str | None
    last_phrase: float | None
    last_answer: float | None
    kotar_povtor: float | None
    hero_body_len: int | None


def progress_cards():
    """One card per slot joining the three progress slices."""
    slots = configured_save_slots()
    progress = {row.number: row for row in visited_vs_current(slots)}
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
            prog.current_candidate if prog else slot.scene_candidate,
            check.last_phrase if check else None,
            check.last_answer if check else None,
            check.kotar_povtor if check else None,
            hero_len))
    return tuple(cards)
