"""Hero spellbook from the BT_HERO sheet, headless port.

Sheet dword 42 is a known-spells bitmask (slot0 Vertas: 0,
slot1 Cergx: 8195 = bits {0, 1, 13}: dark_boiling_blood,
dark_control_last + spell 13). Ids join replay/spells.
"""
from __future__ import annotations

from replay.spells import load_spells

SPELLBOOK_DWORD = 42


def known_spell_ids(sheet_dwords) -> list[int]:
    """Known spell ids from the 71-dword hero sheet."""
    mask = sheet_dwords[SPELLBOOK_DWORD]
    return [bit for bit in range(32) if mask & (1 << bit)]


def known_spells(sheet_dwords) -> list[dict]:
    """Known spells with sdb lit/tech/desc."""
    spells = load_spells()
    out = []
    for sid in known_spell_ids(sheet_dwords):
        entry = spells.get(sid, {})
        out.append({'id': sid, 'lit': entry.get('lit'),
                    'tech': entry.get('tech'), 'desc': entry.get('desc')})
    return out
