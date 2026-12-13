"""Nominal clock advance for a selected rest duration.

Native rest temporarily speeds up the clock (observed with 1 and 3
selected hours). Project the requested game time, not the extra clock
time from native updates at the start and end of the action.
"""
from __future__ import annotations

# Client.dll 0x120990d6 initializes these five slots in minutes.
REST_HOUR_CHOICES = (1, 3, 6, 12, 24)


def advance_rest(hour: int, minute: int, *, hours: int) -> tuple[int, int, bool]:
    """Return the nominal (hour, minute, crossed_midnight) after rest."""
    if hours not in REST_HOUR_CHOICES:
        raise ValueError(f'unsupported rest duration: {hours} hours')
    days, minutes = divmod((hour + hours) * 60 + minute, 24 * 60)
    return minutes // 60, minutes % 60, days > 0
