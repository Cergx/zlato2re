"""Regression: BLK_SDSC static-placement decode over real level bytes."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from automation.host_paths import resolve_host_path  # noqa: E402
from lvl_reader import load_level  # noqa: E402
from pak_reader import Pak  # noqa: E402
from sdsc_reader import load_sdsc, read_sdsc  # noqa: E402

BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
L1_3 = 'levels\\lvl\\l1_3.lvl'


class TestSdsc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pak = Pak(os.path.join(BASE, 'levels.pak'))
        cls.records = load_sdsc(cls.pak, L1_3)

    def test_l1_3_first_record_matches_survey(self):
        self.assertEqual(self.records[0], (1, 2, 0, 1937, 256,
                                           'L1_3_static_0'))

    def test_corpus_closes_exactly(self):
        levels = [key for key in self.pak.by_name if key.endswith('.lvl')]
        self.assertEqual(len(levels), 175)
        total = 0
        for key in levels:
            total += len(read_sdsc(load_level(self.pak, key)))
        self.assertEqual(total, 309)

    def test_magics_are_1_2_or_3_2(self):
        for key in (key for key in self.pak.by_name if key.endswith('.lvl')):
            for rec in read_sdsc(load_level(self.pak, key)):
                self.assertIn((rec[0], rec[1]), ((1, 2), (3, 2)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
