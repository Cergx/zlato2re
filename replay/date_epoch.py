"""Game-date epoch and evaluator clock inputs, headless port.

Server init (0x1402fdc0, Zword-found via the unique 1124 immediate,
capstone-verified) seeds the clock with one of two dates depending
on *(g_1407fc64+0x8c): 1124/5/11 06:12 (main; slot0 reads 1124/5/11
06:52) or 1126/12/10 08:00 (alt campaign). RS_GetDayOrNight is
0x06000000 and RS_GetDaysFromBeginning is 0x06000002 (registration
sites 0x14042cba/0x14042d62); 6 + 49 packaged call sites consume
these inputs. Calendar (Gregorian) is [INFERENCE]; the day/night
shape is native (0x1405bb0c).
"""
from __future__ import annotations

import datetime

EPOCH_MAIN = (1124, 5, 11)
EPOCH_ALT = (1126, 12, 10)

RS_GET_DAY_OR_NIGHT = 0x06000000
RS_GET_DAYS_FROM_BEGINNING = 0x06000002

# Day/night shape (Server 0x1405bb0c, vtable slot +0xc of the clock
# manager): hour = [ecx+0x20], minute = [ecx+0x24], second = [ecx+0x28].
# Night 0.0 below 7 and from 22, day 1.0 from 8 to 20, linear fades
# across 07:00-08:00 and 21:00-22:00 (f64 1/60 steps). Field roles
# for minute/second are positional ([INFERENCE] names only).


def days_from_beginning(year: int, month: int, day: int,
                        epoch=EPOCH_MAIN) -> int:
    """Proleptic-Gregorian days since `epoch` ([INFERENCE] calendar)."""
    base = datetime.date(*epoch)
    return (datetime.date(year, month, day) - base).days


def day_night(hour: int, minute: int = 0, second: int = 0) -> float:
    """Native day/night blend (Server 0x1405bb0c)."""
    if hour < 7 or hour >= 22:
        return 0.0
    if 8 <= hour <= 20:
        return 1.0
    frac = (minute + second / 60.0) / 60.0
    return frac if hour == 7 else 1.0 - frac
