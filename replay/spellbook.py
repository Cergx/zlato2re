"""Hero spellbook from the BT_HERO sheet, headless port.

Server 14016dd8 tests and sets a bit in a WORD per school at actor
+0x10a0. The saved sheet starts at +0xff0. Spell ids are SDB keys,
not bit positions.
"""
from __future__ import annotations

from replay.spells import load_spells

# Native registry entry +0x118 (school), +0x4cc0 (bit), joined to SDB
# by tech name. See evidence/rl5-c650-learned-20261222.json.
_SCHOOL_SPELLS = (
    (26, 31, 35, 38, 29, 34, 37, 33, 28, 32, 27, 30, 36),
    (48, 44, 41, 49, 39, 50, 51, 42, 43, 46, 40, 47, 45),
    (58, 64, 55, 57, 54, 59, 63, 52, 56, 61, 60, 62, 53),
    (13, 25, 19, 22, 14, 20, 23, 16, 21, 24, 17, 18, 15),
    (68, 75, 76, 67, 65, 71, 74, 73, 72, 70, 69, 77, 66),
    (2, 5, 7, 10, 3, 9, 4, 0, 6, 12, 11, 8, 1),
)


def known_spell_ids(sheet_dwords) -> list[int]:
    """Known spell ids from the 71-dword hero sheet."""
    learned = []
    for school, ids in enumerate(_SCHOOL_SPELLS):
        mask = (sheet_dwords[44 + school // 2] >> (16 * (school % 2))) & 0xffff
        if mask:
            learned.extend(sid for bit, sid in enumerate(ids) if mask & (1 << bit))
    learned.sort()  # stable selector order, not the native tab layout
    return learned


def known_spells(sheet_dwords) -> list[dict]:
    """Known spells with sdb lit/tech/desc."""
    spells = load_spells()
    out = []
    for sid in known_spell_ids(sheet_dwords):
        entry = spells.get(sid, {})
        out.append({'id': sid, 'lit': entry.get('lit'),
                    'tech': entry.get('tech'), 'desc': entry.get('desc')})
    return out
