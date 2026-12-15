import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.pathcost import PathCost


class PathCostTest(unittest.TestCase):
    def test_mode0_f_formula_and_pop_order(self):
        pc = PathCost(64)
        pc.seed(10, 0, 0)
        pc.insert(0, 0, 10)   # g10 h10 f130
        pc.insert(5, 0, 10)   # g10 h5  f70
        pc.insert(5, 5, 14)   # g14 h=trunc(6.875)=6 -> f=14+72=86 (CW trunc)
        e = pc.entries[(5, 5)]
        self.assertEqual((e.g, e.f), (14, 86))
        self.assertEqual(pc.budget_g(), 10)
        self.assertEqual(pc.pop(), (5, 0))
        self.assertEqual(pc.cur_g, 10)
        self.assertEqual(pc.pop(), (5, 5))
        self.assertEqual(pc.cur_g, 14)
        self.assertEqual(pc.pop(), (0, 0))
        self.assertIsNone(pc.pop())
        self.assertEqual(pc.budget_g(), 0)

    def test_equal_f_stable_insertion_order(self):
        pc = PathCost(64)
        pc.seed(0, 0, 0)
        pc.insert(3, 0, 10)   # f=10+36=46
        pc.insert(0, 3, 10)   # f=46 equal -> after existing
        self.assertEqual(pc.pop(), (3, 0))
        self.assertEqual(pc.pop(), (0, 3))

    def test_improve_tail_fields_only_no_reposition(self):
        pc = PathCost(64)
        pc.seed(10, 0, 0)
        pc.insert(0, 0, 10)        # f130
        pc.insert(9, 0, 10)        # f22 head
        self.assertEqual(pc.pop(), (9, 0))   # cur_g=10
        pc.insert(1, 0, 100)       # g110 h9 f218 tail
        # candidate g=20 f=128 < 218 improves, but tail keeps position
        self.assertTrue(pc.improve(1, 0, 10))
        self.assertEqual(pc.pop(), (0, 0))   # f130 pops before f128 tail
        self.assertEqual(pc.pop(), (1, 0))

    def test_improve_rejects_non_improving_and_empty(self):
        pc = PathCost(64)
        pc.seed(10, 0, 0)
        self.assertFalse(pc.improve(0, 0, 10))   # empty list gate
        pc.insert(0, 0, 10)
        self.assertFalse(pc.improve(0, 0, 10))   # equal f not <
        self.assertFalse(pc.improve(0, 0, 20))   # worse

    def test_improve_middle_repositions(self):
        pc = PathCost(64)
        pc.seed(20, 0, 0)
        pc.insert(0, 0, 10)    # h20 f=10+240=250
        pc.insert(1, 0, 10)    # h19 f=10+228=238
        pc.insert(2, 0, 10)    # h18 f=10+216=226 head order: 2,1,0
        # improve middle (1,0) with step 0 -> g0 f=228? not <238. use pop to
        # raise cur_g inverse: instead improve (0,0) step10 after pop (2,0):
        self.assertEqual(pc.pop(), (2, 0))     # cur_g=10, head=(1,0)
        # improve (0,0): cand g=10+10=20 f=20+240=260 not <250
        self.assertFalse(pc.improve(0, 0, 10))
        # fresh manager: middle entry lowered below head via cheaper step
        pc2 = PathCost(64)
        pc2.seed(20, 0, 0)
        pc2.insert(0, 0, 10)   # f250
        pc2.insert(5, 0, 10)   # h15 f=10+180=190
        pc2.insert(9, 0, 10)   # h11 f=10+132=142 -> order 9,5,0
        self.assertTrue(pc2.improve(5, 0, 0))  # g0 f180 <190, reposition
        self.assertEqual(pc2.pop(), (9, 0))
        self.assertEqual(pc2.pop(), (5, 0))
        self.assertEqual(pc2.pop(), (0, 0))

    def test_mode1_negative_heuristic_and_max_f(self):
        pc = PathCost(64)
        pc.seed(10, 10, 1)
        pc.insert(0, 0, 10)    # h=round(13.75)=14 f=10+57600-1344=56266
        pc.insert(9, 9, 10)    # h=1 f=10+57600-96=57514
        self.assertEqual(pc.max_f, 57514)
        # far cell has smaller f and pops first (mode-1 quirk)
        self.assertEqual(pc.pop(), (0, 0))
        self.assertEqual(pc.pop(), (9, 9))

    def test_mode1_unsigned_max_on_negative_f(self):
        pc = PathCost(64)
        pc.seed(10000, 0, 1)
        pc.insert(0, 0, 10)    # f=10+57600-960000=-902390
        self.assertEqual(pc.max_f, (-902390) & 0xFFFFFFFF)

    def test_mode1_unsigned_order_negative_f_sorts_last(self):
        # asm jae/jb compares are unsigned: a negative mode-1 f is
        # huge and pops after a positive-f entry (signed port bug).
        pc = PathCost(64)
        pc.seed(10000, 0, 1)
        pc.insert(0, 0, 10)      # f=-902390 (unsigned huge)
        pc.insert(9999, 0, 10)   # h=1 -> f=57514
        self.assertEqual(pc.pop(), (9999, 0))
        self.assertEqual(pc.pop(), (0, 0))

    def test_heuristic_rounding(self):
        pc = PathCost(64)
        pc.seed(7, 3, 0)
        # dx7 dy3 lo3 hi7 -> round(1.125+7)=round(8.125)=8
        pc.insert(0, 0, 10)
        self.assertEqual(pc.entries[(0, 0)].f, 10 + 8 * 12)


if __name__ == '__main__':
    unittest.main(verbosity=2)
