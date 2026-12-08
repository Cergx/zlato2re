"""Hero inventory (uid, amount) list from BT_HERO, headless port.

Layout (10/10 saves): item records are 49 dwords (196 bytes), starting
at dword 510; the uid sits at record+0, the amount at record+2. Money
(uid 812) is always record 0. The walk stops at the first uid outside
1..1847. Amounts grounded: fresh money 1000 matches hero_items.inv,
plus 12 sane stack sizes (quest x1, arrows x50, food x3).
record+1 is a per-hero constant (Vertas 39, Cergx 2; owner-ish,
parked); record+3 is 100 everywhere (parked). Worn equipment lives
elsewhere. Labels join via replay/item_labels.
"""
from __future__ import annotations

import struct

RECORD_DWORDS = 49
FIRST_RECORD = 510
MAX_UID = 1848


def inventory_uids(hero: bytes) -> list[int]:
    """Walk the record stride; return the uid of each valid record."""
    return [uid for uid, _amount in inventory_items(hero)]


def inventory_items(hero: bytes, start: int = FIRST_RECORD,
                    ) -> list[tuple[int, int]]:
    """Walk the record stride from `start`; (uid, amount) per record.

    Hero blocks repeat every 500 dwords (Cergx 510, Zemfira 1010 in
    slot1); block 2+ validity is NOT guaranteed (slot4 block2 is
    other data), so callers pass start explicitly per hero.
    """
    found = []
    index = start
    n = len(hero) // 4
    while index + 2 < n:
        uid = struct.unpack_from('<i', hero, index * 4)[0]
        if not 1 <= uid < MAX_UID:
            break
        amount = struct.unpack_from('<i', hero, (index + 2) * 4)[0]
        if amount < 0:
            raise ValueError('negative amount %d at record dword %d'
                             % (amount, index))
        found.append((uid, amount))
        index += RECORD_DWORDS
    return found
