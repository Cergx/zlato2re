"""Game-date epoch and evaluator clock inputs, headless port.

Server init (0x1402fdc0, Zword-found via the unique 1124 immediate,
capstone-verified) seeds the clock with one of two dates depending
on *(g_1407fc64+0x8c): 1124/5/11 06:12 (main; slot0 reads 1124/5/11
06:52) or 1126/12/10 08:00 (alt campaign). RS_GetDayOrNight is
0x06000000 and RS_GetDaysFromBeginning is 0x06000002 (registration
sites 0x14042cba/0x14042d62); 6 + 49 packaged call sites consume
these inputs. Calendar (Gregorian) and the night window are
[INFERENCE]: month lengths and the native hour threshold are
unobserved.
"""
from __future__ import annotations

import datetime

EPOCH_MAIN = (1124, 5, 11)
EPOCH_ALT = (1126, 12, 10)

RS_GET_DAY_OR_NIGHT = 0x06000000
RS_GET_DAYS_FROM_BEGINNING = 0x06000002


def days_from_beginning(year: int, month: int, day: int,
                        epoch=EPOCH_MAIN) -> int:
    """Proleptic-Gregorian days since `epoch` ([INFERENCE] calendar)."""
    base = datetime.date(*epoch)
    return (datetime.date(year, month, day) - base).days


def day_night(hour: int) -> float:
    """1.0 day / 0.0 night ([INFERENCE] night is 22:00-06:00)."""
    return 0.0 if hour < 6 or hour >= 22 else 1.0
