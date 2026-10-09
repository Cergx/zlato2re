"""Level container corpus conformance as a suite regression.

175 .lvl files from levels.pak (+ overlay when present): every file
parses with exact byte closure (size == sum of block headers + payloads),
plus a pinned l1_3 spot-check (12 blocks, BLK_LVER len 4, BLK_MHDR len
726632). The closure assertion is the load-bearing one: a reader change
that mis-sizes a block fails on all 175, not just the spot level.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from lvl_reader import Level, load_level  # noqa: E402
from pak_reader import Pak  # noqa: E402


class TestLevelCorpus(unittest.TestCase):

    def test_all_lvl_close_exactly_with_l1_3_spot(self):
        pak = Pak(os.path.join(BASE, 'levels.pak'))
        lvls = [e.name for e in pak.entries
                if e.name.lower().endswith('.lvl')]
        self.assertEqual(len(lvls), 175)
        for name in lvls:
            lvl = Level(pak.read(name))
            self.assertEqual(lvl.size,
                             sum(12 + b.length for b in lvl.blocks),
                             name)
        lvl = load_level(pak, 'levels\\lvl\\l1_3.lvl')
        self.assertEqual(len(lvl), 12)
        self.assertEqual(lvl.first('BLK_LVER').length, 4)
        self.assertEqual(lvl.first('BLK_MHDR').length, 726632)


if __name__ == '__main__':
    unittest.main(verbosity=2)
