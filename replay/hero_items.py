"""Saved item references from the BT_HERO root actor's +0x10 owner."""
from __future__ import annotations

from replay.save_reader import load_hero_wallet

MAX_UID = 1848


def inventory_uids(world: bytes) -> list[int]:
    """Return recognized item references from the saved root owner wallet."""
    return [uid for uid, _amount in inventory_items(world)]


def inventory_items(world: bytes) -> list[tuple[int, int]]:
    """Return (UID, amount) rows from the saved root actor's +0x10 wallet.

    `world` is the decompressed save world containing its exactly framed
    BT_HERO chunk. The native wallet reader follows the stored item count and
    variable-sized extra records; a fixed 49-dword stride desynchronizes when
    an item has extras. Only references in the loaded item-label UID range are
    returned.
    """
    return [
        (item.item_reference, item.amount)
        for item in load_hero_wallet(world).items
        if 1 <= item.item_reference < MAX_UID
    ]
