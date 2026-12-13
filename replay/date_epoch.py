"""Game-date epoch and evaluator clock inputs, headless port.

Server init (0x1402fdc0, Zword-found via the unique 1124 immediate,
capstone-verified) seeds the clock with one of two dates depending
on *(g_1407fc64+0x8c): 1124/5/11 06:12 (main; slot0 reads 1124/5/11
06:52) or 1126/12/10 08:00 (alt campaign). RS_GetDayOrNight is
0x06000000 and RS_GetDaysFromBeginning is 0x06000002 (registration
sites 0x14042cba/0x14042d62); 6 + 49 packaged call sites consume
these inputs. Day/night shape and calendar are native (0x1405bb0c,
0x1405b140). Clock fields (manager +0x10..+0x2c, setter 0x1405bbc4):
year, month-1, day-1, ?, hour, min, sec, ? (0-based month/day).
"""
from __future__ import annotations

EPOCH_MAIN = (1124, 5, 11)
EPOCH_ALT = (1126, 12, 10)

RS_GET_DAY_OR_NIGHT = 0x06000000
RS_GET_DAYS_FROM_BEGINNING = 0x06000002

# Day/night shape (Server 0x1405bb0c, vtable slot +0xc of the clock
# manager): hour = [ecx+0x20], minute = [ecx+0x24], second = [ecx+0x28].
# Night 0.0 below 7 and from 22, day 1.0 from 8 to 20, linear fades
# across 07:00-08:00 and 21:00-22:00 (f64 1/60 steps). Field roles
# for minute/second are positional ([INFERENCE] names only).


def _leap(year: int) -> bool:
    """Native leap rule (0x1405b213: year & 3, no century rule)."""
    return year % 4 == 0


_MONTHS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def _days_from_civil(year: int, month: int, day: int) -> int:
    days = year * 365 + (year - 1) // 4
    days += sum(_MONTHS[:month - 1])
    if month > 2 and _leap(year):
        days += 1
    return days + day


def days_from_beginning(year: int, month: int, day: int,
                        epoch=EPOCH_MAIN) -> int:
    """Days since `epoch` (native month lengths + year%4 leap).

    Native (0x14040de8) returns the ABSOLUTE civil count; scripts use
    differences, so this relative form is equivalent for every gate.
    """
    return (_days_from_civil(year, month, day)
            - _days_from_civil(*epoch))


def day_night(hour: int, minute: int = 0, second: int = 0) -> float:
    """Native day/night blend (Server 0x1405bb0c)."""
    if hour < 7 or hour >= 22:
        return 0.0
    if 8 <= hour <= 20:
        return 1.0
    frac = (minute + second / 60.0) / 60.0
    return frac if hour == 7 else 1.0 - frac
