"""Default-rate native calendar projection for calculated quest admissions.

Server 14030110 supplies startup words; 1405BBC4 converts month/day to
zero-based fields. 1405BC84 advances at 60 game milliseconds per tick ms,
using 360-day/30-day decomposition and Gregorian ordinal helpers. In
particular, duration years==0 contributes ZERO calendar days: retain that
native behavior rather than replacing it with a familiar wall-clock calendar.
No speed-control, save restore or native frame/pause scheduling is claimed.
"""
from dataclasses import dataclass, replace
from datetime import date


@dataclass(frozen=True)
class GameClock:
    year: int
    month: int
    day: int
    weekday: int
    hour: int
    minute: int
    second: int = 0
    millisecond: int = 0
    last_tick: int = 0
    active: bool = True
    weekday_bias: int = 0

    @classmethod
    def fresh(cls, variant=0, tick_ms=0):
        # Literal setter inputs in native startup, NOT a captured date.
        words = ((1124, 5, 11, 0, 6, 12, 0, 0) if variant == 0 else
                 (1126, 12, 10, 0, 8, 0, 0, 0))
        ordinal = date(*words[:3]).toordinal() - 1
        return cls(*words, last_tick=tick_ms & 0xffffffff,
                   weekday_bias=(words[3] - ordinal % 7 + 7))

    def snapshot(self):
        """Native +18 callback's eight public words, already one-based MD."""
        return (self.year, self.month, self.day, self.weekday,
                self.hour, self.minute, self.second, self.millisecond)

    def start(self, tick_ms):
        # Native +28 refreshes tick baseline; paused elapsed is not charged.
        return replace(self, active=True, last_tick=tick_ms & 0xffffffff)

    def stop(self):
        return replace(self, active=False)

    def hold_at(self, tick_ms):
        """Account running time through a PORT_ONLY hold action, then stop."""
        return self.update(tick_ms).stop()

    def update(self, tick_ms):
        if not self.active:
            return self
        tick = tick_ms & 0xffffffff
        return replace(self.advance((tick - self.last_tick) & 0xffffffff),
                       last_tick=tick)

    def finish_rest(self, hours, tick_ms):
        """Resolve a PORT_ONLY rest at its nominal calendar deadline."""
        clock = self.update(tick_ms)
        days, hour = divmod(clock.hour + hours, 24)
        ordinal = date(clock.year, clock.month, clock.day).toordinal() - 1 + days
        deadline = date.fromordinal(ordinal + 1)
        return replace(clock, year=deadline.year, month=deadline.month,
                       day=deadline.day, weekday=(ordinal + clock.weekday_bias) % 7,
                       hour=hour)

    def advance(self, elapsed_ms):
        if not 0 <= elapsed_ms <= 0xffffffff:
            raise ValueError('elapsed tick delta must be an unsigned dword')
        if not self.active:
            return self
        # Default constructor multiplier1.0 * native scale60.0 is integral.
        years, rest = divmod(elapsed_ms * 60, 31_104_000_000)
        months, rest = divmod(rest, 2_592_000_000)
        days, rest = divmod(rest, 86_400_000)
        hours, rest = divmod(rest, 3_600_000)
        minutes, rest = divmod(rest, 60_000)
        seconds, milliseconds = divmod(rest, 1_000)
        seconds_carry, milliseconds = divmod(self.millisecond + milliseconds, 1000)
        minutes_carry, seconds = divmod(self.second + seconds + seconds_carry, 60)
        hours_carry, minutes = divmod(self.minute + minutes + minutes_carry, 60)
        day_carry, hours = divmod(self.hour + hours + hours_carry, 24)
        # 1405B140 returns0 for year0 even when duration days/months are nonzero.
        duration_days = (date(years, months + 1, 1).toordinal() - 1 + days
                         if years else 0)
        ordinal = date(self.year, self.month, self.day).toordinal() - 1
        ordinal += duration_days + day_carry
        calendar = date.fromordinal(ordinal + 1)
        return replace(self, year=calendar.year, month=calendar.month,
                       day=calendar.day, weekday=(ordinal + self.weekday_bias) % 7,
                       hour=hours, minute=minutes, second=seconds,
                       millisecond=milliseconds)


def journal_date(snapshot):
    """Host narrows Y/M/D to u16/u8/u8; Client formats unsigned D.M.Y."""
    year, month, day = snapshot[:3]
    return '%02u.%02u.%04u' % (day & 0xff, month & 0xff, year & 0xffff)
