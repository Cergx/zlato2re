"""Date epoch tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.date_epoch import (EPOCH_ALT, EPOCH_MAIN,
                               RS_GET_DAY_OR_NIGHT,
                               RS_GET_DAYS_FROM_BEGINNING,
                               day_night, days_from_beginning)


class DateEpochTest(unittest.TestCase):
    def test_epochs(self):
        self.assertEqual(EPOCH_MAIN, (1124, 5, 11))
        self.assertEqual(EPOCH_ALT, (1126, 12, 10))

    def test_command_ids(self):
        self.assertEqual(RS_GET_DAY_OR_NIGHT, 0x06000000)
        self.assertEqual(RS_GET_DAYS_FROM_BEGINNING, 0x06000002)

    def test_slot0_is_day_zero(self):
        self.assertEqual(days_from_beginning(1124, 5, 11), 0)

    def test_elapsed_days_crossing_leap_year(self):
        self.assertEqual(days_from_beginning(1125, 5, 11), 365)
        self.assertEqual(days_from_beginning(1125, 9, 11), 488)
    def test_day_night(self):
        self.assertEqual(day_night(6), 0.0)
        self.assertEqual(day_night(7), 0.0)
        self.assertAlmostEqual(day_night(7, 30), 0.5)
        self.assertEqual(day_night(8), 1.0)
        self.assertEqual(day_night(20), 1.0)
        self.assertAlmostEqual(day_night(21, 30), 0.5)
        self.assertEqual(day_night(22), 0.0)


if __name__ == '__main__':
    unittest.main()
