"""GoldenLand BT_HERO core record, headless port.

Head layout ([len][gx,gy][?][7 base stats][A][XP][C][XPPTS]), grounded on
two live sheets: Cergx (slot1, lv20) base 8/11/20/13/9/7/11 vs sheet
8/15/22/14/9/11/11 (delta +0/+4/+2/+1/+0/+4/+0 worn equipment), grid
56,86, XP 19389, 91 points; Vertas (slot0, lv1, naked) base = sheet 5s,
grid 279,71, XP 0, 300 points. Level is derived (xp_level), never stored.
A (0-51 progress), C (7-13), E and ? open; ammo-count grammar open
((919,15,920,N) structs vs sheet 7x50+7 mismatch).
"""
from __future__ import annotations

import struct


class HeroCoreError(ValueError):
    pass


def parse_hero_core(world: bytes) -> dict:
    """Core fields from decompressed world bytes."""
    tag = world.find(b'BT_HERO ')
    if tag < 0:
        raise HeroCoreError('BT_HERO marker absent')
    off = tag + 8
    length, gx, gy, q = struct.unpack_from('<4i', world, off)
    stats = struct.unpack_from('<7i', world, off + 16)
    a, xp, c, pts = struct.unpack_from('<4i', world, off + 16 + 28)
    # Sheet dwords 11..42 (skills region): proven by save_editor
    # sheet_dword experiments (dword 20 = ranged skill, 18 = crushing,
    # 19 = staves, 31 = healing, 35 = art of war; see
    # tests/fixtures/skill_bonus.json and melee_skills.json).
    skills = struct.unpack_from('<32i', world, off + 16 + 44)
    return {'length': length, 'grid': (gx, gy), 'stats': stats,
            'a': a, 'xp': xp, 'c': c, 'xppts': pts, 'skills': skills}
