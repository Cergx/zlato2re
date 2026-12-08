"""GoldenLand hero level from lifetime XP, headless port.

Level thresholds are NOT stored (no 100/21000 array in Server.dll or
saves); both live sheets fit T(n) = 50*n*(n-1) exactly:
Vertas (slot0, XP 0) is level 1 with next at 100 = T(2);
Cergx (slot1, XP 19389) is level 20 with next at 21000 = T(21),
and T(20) = 19000 <= 19389. BT_HERO stores XP + unspent points;
the sheet level is derived. Over-constrained (one parameter, four
checks), but a third hero would strengthen it further.
"""
from __future__ import annotations


def level_threshold(level: int) -> int:
    """Minimum lifetime XP for `level` (level >= 1)."""
    if level < 1:
        raise ValueError('level starts at 1')
    return 50 * level * (level - 1)


def xp_to_level(xp: int) -> int:
    """Hero level for lifetime `xp` (max n with T(n) <= xp)."""
    if xp < 0:
        raise ValueError('xp is not negative')
    n = 1
    while level_threshold(n + 1) <= xp:
        n += 1
    return n
