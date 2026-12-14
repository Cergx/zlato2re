"""Enemy-AI attack arming model (Server.dll resolver FUN_14019b84).

Corrected static model (evidence/enemy-ai-arming-closed-20261214.json):

1. INITIAL SELECTION: the resolver picks a weapon mask uniformly at
   random from the actor's mask list at actor+0x67c (count at +0x68c)
   via FUN_140061e4(0, count-1) and stores it at actor+0xf54
   (0x14019d24 / 0x1401a0ec). List entries are attack masks
   (0x40 melee / 0x80 special / 0x100 ranged).
2. OVERRIDE-OR-KEEP: FUN_1401d598 then either keeps the picked mask
   (FUN_1402b228 gate == 0, or selector FUN_1402b518 result > 2) or
   overwrites +0xf54: selector 0 -> 0x100, 1 -> 0x40, 2 -> 0x80.
3. CAST branch is separate: +0xf54 = 0x200 directly (0x14019c12).

Live trace runs/mask-source-live/live-short: every +0xf54 write on
Ilon came from the RNG store 0x14019d24, alternating 0x40/0x100, and
the consumed value before both CALL_CALCs was the RNG pick (keep
branch; sub-branch indistinguishable). Ilon's observed list values
are therefore (0x100, 0x40) and Ilon is modelled with the keep
branch (``b228_ok=False``); which keep sub-branch native Ilon takes
is unknown.
"""
from __future__ import annotations

import random

MASK_MELEE = 0x40
MASK_SPECIAL = 0x80
MASK_RANGED = 0x100
MASK_CAST = 0x200

# Live-short observed Ilon +0xf54 writes: 0x40 and 0x100 only.
ILON_WEAPON_MASKS = (MASK_RANGED, MASK_MELEE)


def rng_weapon_pick(masks, rng: random.Random) -> tuple[int, int]:
    """Native FUN_140061e4(0, count-1) pick over actor+0x67c list.

    Returns (index, mask). ``masks`` is the actor's +0x67c list;
    an empty list is a native edge the resolver guards elsewhere
    (count==0 exits before picking on the +0x678&0x20 path), so we
    refuse instead of inventing a mask.
    """
    if not masks:
        raise ValueError('empty weapon mask list')
    index = rng.randrange(len(masks))
    return index, masks[index]


def d598_resolve(mask: int, b228_ok: bool, selector: int) -> tuple[int, bool]:
    """FUN_1401d598 override-or-keep. Returns (final_mask, overridden).

    ``b228_ok`` is FUN_1402b228(world, actor_id) != 0; ``selector``
    is FUN_1402b518 result (world-table record field +0x264).
    """
    if not b228_ok:
        return mask, False
    if selector == 0:
        return MASK_RANGED, True
    if selector == 1:
        return MASK_MELEE, True
    if selector == 2:
        return MASK_SPECIAL, True
    return mask, False


def arm_enemy_attack(masks, rng: random.Random, b228_ok: bool,
                     selector: int) -> dict:
    """Full resolver arming: RNG pick, then d598 override-or-keep."""
    index, picked = rng_weapon_pick(masks, rng)
    final, overridden = d598_resolve(picked, b228_ok, selector)
    return {'pick_index': index, 'pick_mask': picked,
            'final_mask': final, 'overridden': overridden}
