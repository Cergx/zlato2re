import os
import sys
import unittest
from dataclasses import replace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'replay'))
from game_clock import GameClock, journal_date


class GameClockTests(unittest.TestCase):
    def test_default_rate_carries_milliseconds_through_midnight(self):
        clock = GameClock.fresh()
        self.assertEqual(clock.advance(1).snapshot()[4:], (6, 12, 0, 60))
        self.assertEqual(clock.advance(1000).snapshot()[4:], (6, 13, 0, 0))
        self.assertEqual(clock.advance(1_080_000).snapshot(),
                         (1124, 5, 12, 1, 0, 12, 0, 0))

    def test_pause_discards_elapsed_until_start_refreshes_tick(self):
        clock = GameClock.fresh(tick_ms=1000).stop()
        self.assertEqual(clock.update(500_000), clock)
        started = clock.start(500_000)
        self.assertEqual(started.update(501_000).snapshot()[4:], (6, 13, 0, 0))


    def test_hold_accounts_through_action_and_resume_excludes_held_interval(self):
        clock = GameClock.fresh(tick_ms=100)
        held = clock.hold_at(110)
        self.assertFalse(held.active)
        self.assertEqual(held.last_tick, 110)
        self.assertEqual(held.snapshot()[4:], (6, 12, 0, 600))
        self.assertEqual(held.update(900_000).snapshot(), held.snapshot())
        resumed = held.start(900_000)
        self.assertEqual(resumed.update(900_010).snapshot()[4:],
                         (6, 12, 1, 200))
    def test_unsigned_tick_wrap_is_a_small_forward_interval(self):
        clock = GameClock.fresh(tick_ms=0xfffffff0)
        self.assertEqual(clock.update(0x10).snapshot(), clock.advance(32).snapshot())
        self.assertEqual(clock.update(0x10).last_tick, 0x10)

    def test_calendar_carry_uses_gregorian_leap_and_year_boundaries(self):
        for year, month, day, expected in (
                (1124, 2, 28, (1124, 2, 29)),
                (1126, 2, 28, (1126, 3, 1)),
                (1200, 2, 28, (1200, 2, 29)),
                (1300, 2, 28, (1300, 3, 1)),
                (1124, 12, 31, (1125, 1, 1))):
            clock = replace(GameClock.fresh(), year=year, month=month, day=day,
                            hour=23, minute=59, second=59, millisecond=940)
            self.assertEqual(clock.advance(1).snapshot()[:3], expected)
            self.assertEqual(clock.advance(1).snapshot()[4:], (0, 0, 0, 0))

    def test_native_zero_duration_year_drops_whole_day_not_hour_carry(self):
        clock = GameClock.fresh()
        self.assertEqual(clock.advance(1_440_000).snapshot(), clock.snapshot())
        self.assertEqual(clock.advance(1_439_999).snapshot(),
                         (1124, 5, 12, 1, 6, 11, 59, 940))
        self.assertEqual(clock.advance(1_000_000_000).snapshot(),
                         (1125, 4, 14, 2, 16, 52, 0, 0))

    def test_rest_uses_calendar_deadline_not_default_rate_duration(self):
        for start, hours, expected in (
                ((1124, 2, 28), 24, (1124, 2, 29, 23)),
                ((1124, 12, 31), 1, (1125, 1, 1, 0))):
            with self.subTest(start=start, hours=hours):
                clock = replace(GameClock.fresh(tick_ms=100),
                                year=start[0], month=start[1], day=start[2],
                                hour=23, minute=12, second=30, millisecond=120)
                rested = clock.finish_rest(hours, 110)
                self.assertEqual(rested.snapshot()[:3] + (rested.hour,), expected)
                self.assertEqual(rested.snapshot()[5:], (12, 30, 720))
                self.assertEqual(rested.weekday, (clock.update(110).weekday + 1) % 7)
                self.assertEqual(rested.update(115).snapshot()[5:], (12, 31, 20))

    def test_journal_wire_narrowing_and_unsigned_field_order(self):
        self.assertEqual(journal_date((0x10464, 0x105, 0x10b)), '11.05.1124')
        self.assertEqual(journal_date(GameClock.fresh(1).snapshot()), '10.12.1126')


if __name__ == '__main__':
    unittest.main()
