"""Nominal rest projection tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.rest_advance import advance_rest


class RestAdvanceTest(unittest.TestCase):
    def test_one_hour_preserves_minutes(self):
        self.assertEqual(advance_rest(13, 41, hours=1), (14, 41, False))

    def test_three_hours_use_selected_duration(self):
        self.assertEqual(advance_rest(15, 21, hours=3), (18, 21, False))

    def test_exact_midnight_is_next_day(self):
        self.assertEqual(advance_rest(23, 0, hours=1), (0, 0, True))

    def test_longer_panel_choices_roll_over(self):
        for hours, expected in ((6, (3, 5, True)), (12, (9, 5, True)),
                                (24, (21, 5, True))):
            with self.subTest(hours=hours):
                self.assertEqual(advance_rest(21, 5, hours=hours), expected)

    def test_values_not_offered_by_panel_are_rejected(self):
        for hours in (0, 2, 25):
            with self.subTest(hours=hours), self.assertRaises(ValueError):
                advance_rest(21, 5, hours=hours)


if __name__ == '__main__':
    unittest.main()
