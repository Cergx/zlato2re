"""Rest time advance, headless port.

Measured live: one rest = +3h08m game time (13:58 -> 17:06), no date
change by itself, A/C/XPPTS untouched, BT_INFO[4] not reset. This
module applies the clock arithmetic (midnight wrap included); the
date rollover on wrap is the native calendar's, not modeled here.
"""
from __future__ import annotations

REST_MINUTES = 3 * 60 + 8


def advance_rest(hour: int, minute: int) -> tuple[int, int, bool]:
    """Advance one rest; returns (hour, minute, wrapped_past_midnight)."""
    total = hour * 60 + minute + REST_MINUTES
    wrapped = total >= 24 * 60
    total %= 24 * 60
    return total // 60, total % 60, wrapped
