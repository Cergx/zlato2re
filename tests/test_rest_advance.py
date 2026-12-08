"""Rest advance tests (row 25)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.rest_advance import REST_MINUTES, advance_rest


class RestAdvanceTest(unittest.TestCase):
    def test_rest_constant(self):
        self.assertEqual(REST_MINUTES, 188)

    def test_measured_case(self):
        self.assertEqual(advance_rest(13, 58), (17, 6, False))

    def test_midnight_wrap(self):
        self.assertEqual(advance_rest(22, 30), (1, 38, True))


if __name__ == '__main__':
    unittest.main()
