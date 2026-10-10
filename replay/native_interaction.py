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
        'opens dialogue with reply row (iteration689). Reply submission/closure remains OPEN: iteration690 pre-click screenshot has no dialogue; iteration733 repeats missing precondition and ground-click-like scene change.',
        'iteration689-npc / iteration690-reply / iteration733-replytimeline'),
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
    InteractionRow(
        'icon-click', 'bow slot (170,705)',
        'silent; no mode toggle, cursor/label unchanged',
        'iteration710-bow'),
    InteractionRow(
        'icon-click', 'hammer slot (170,640)',
        'silent; matches the bow null, attack thread closed',
        'iteration711-hammer'),
    InteractionRow(
        'icon-click', 'M button (810,745)',
        'silent; no map panel',
        'iteration712-mapbtn'),
    InteractionRow(
        'icon-click', 'bottom-center bar (505,745)',
        'tick-marked ruler strip with 52 appears; function open',
        'iteration705-uibar'),
    InteractionRow(
        'npc-patrol', 'brown figure, slot2 camp',
        'absent pre-click, present post-click; blind clicks only move; '
        'presence confirmation required for targeting',
        'iteration706-brown2 / iteration707-brown3'),
)


def outcomes_for(click_class):
    """Rows for one click class."""
    return tuple(row for row in MATRIX if row.click_class == click_class)
