"""Read-only open-world interaction matrix from recorded market runs.

Each row pins a click class to its observed outcome in slot8 (L1_2).
Rows reference the proving run manifest. This module presents recorded
values only; it drives no behavior.
"""
from typing import NamedTuple


class InteractionRow(NamedTuple):
    click_class: str
    target: str
    outcome: str
    run_id: str


MATRIX = (
    InteractionRow(
        'npc-click', 'standing woman (585,335)',
        'dialogue opens (jealous-husband + reply row); reply closes it',
        'iteration689-npc / iteration690-reply'),
    InteractionRow(
        'npc-click', 'northern figure (430,185)',
        'Vertas merchant tooltip 21/21 with party split; no dialogue',
        'iteration691-peasant'),
    InteractionRow(
        'member-click', 'party cluster (650,420)',
        'Segh tooltip 80/80-50/50 with displacement',
        'iteration673-selectmove'),
    InteractionRow(
        'merchant-click', 'melon-stall merchant (735,210)',
        'move-only; no trade window',
        'iteration696-merchant'),
    InteractionRow(
        'object-click', 'signpost head (610,290)',
        'move-only; no label or dialogue',
        'iteration686-signpost'),
    InteractionRow(
        'doorway-click', 'alley gap (150,450)',
        'move-only; no transition',
        'iteration697-doorway'),
    InteractionRow(
        'ground-click', 'open ground points',
        'party displaces with correct direction; camera fixed short, '
        'follows long; clicks while walking swallowed',
        'iteration671-slot1move / iteration674-stepwest / '
        'iteration675-settled'),
    InteractionRow(
        'hover-dwell', '8 edge/corner points, 3s each',
        'no labels; cursor stays arrow',
        'iteration695-hover'),
)


def outcomes_for(click_class):
    """Rows for one click class."""
    return tuple(row for row in MATRIX if row.click_class == click_class)
