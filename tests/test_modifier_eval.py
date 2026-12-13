import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.modifier_eval import (modifier_apply, row_applicable,
                                  row_transform, status_rows,
                                  worn_template_rows)


def applicable(level=10, sublevel=0, condition=0.0):
    return lambda row: row_applicable(row[2], row[3], level, sublevel,
                                      condition)


class ModifierEvalTests(TestCase):
    def test_identity_without_rows(self):
        self.assertEqual(modifier_apply(7.5, 0x13, [], applicable()), 7.5)

    def test_flat_and_percent_terms(self):
        rows = [(0x13, 5, 0x40, 0), (0x13, 50, 0x80, 0), (0x99, 100, 0x40, 0)]
        # 100 + 5 + f32(f32(50*0.01f)*100) = 100+5+50.
        self.assertEqual(modifier_apply(100.0, 0x13, rows, applicable()),
                         155.0)

    def test_maximum_discards_terms(self):
        rows = [(0x13, 5, 0x40, 0), (0x13, -30, 0x100, 0),
                (0x13, 20, 0x100, 0), (0x13, 7, 0x40, 0)]
        self.assertEqual(modifier_apply(100.0, 0x13, rows, applicable()),
                         -30.0)

    def test_flat_beats_maximum_bit(self):
        rows = [(0x13, 4, 0x40 | 0x100, 0)]
        self.assertEqual(modifier_apply(10.0, 0x13, rows, applicable()), 14.0)

    def test_applicability_gates(self):
        rows = [(0x13, 5, 0x40 | 0x200, 0), (0x13, 6, 0x40, 0)]
        self.assertEqual(modifier_apply(10.0, 0x13, rows, applicable()), 16.0)
        rows = [(0x13, 5, 0x40 | 0x02, 0)]
        self.assertEqual(
            modifier_apply(10.0, 0x13, rows, applicable(condition=0.0)), 10.0)
        self.assertEqual(
            modifier_apply(10.0, 0x13, rows, applicable(condition=1.0)), 15.0)

    def test_row_transform(self):
        self.assertEqual(row_transform(10.0, 5, 0), 10.0)
        self.assertEqual(row_transform(10.0, 5, 0x40), 15.0)
        self.assertEqual(row_transform(10.0, 50, 0x80), 14.999999888241291)
        self.assertEqual(row_transform(10.0, 5, 0x100), 5.0)
        # Sequential: +5 flat, then x(5*0.01f+1) percent, then max.
        self.assertEqual(row_transform(10.0, 5, 0x40 | 0x80),
                         15.749999983236194)
        self.assertEqual(row_transform(10.0, 5, 0xC0 | 0x100), 5.0)

    def test_materialization_copies(self):
        statuses = [(3, 5, 0x40, 0, -1), (4, 6, 0x20, 0, -1),
                    (5, 7, 0x20, 9, -1)]
        self.assertEqual(status_rows(statuses),
                         [(3, 5, 0x40, 0, -1), (5, 7, 0x20, 9, -1)])
        items = [(True, False, [(1, 2, 0x40, 0, 0)]),
                 (False, False, [(9, 9, 0x40, 0, 0)]),
                 (True, True, [(8, 8, 0x40, 0, 0)]),
                 (True, False, [])]
        self.assertEqual(worn_template_rows(items), [(1, 2, 0x40, 0, 0)])

    def test_level_range(self):
        packed = (12 << 24) | (2 << 16) | (3 << 8) | 1
        rows = [(0x13, 5, 0x40 | 0x08, packed)]
        self.assertEqual(
            modifier_apply(10.0, 0x13, rows, applicable(level=2, sublevel=0)),
            10.0)
        self.assertEqual(
            modifier_apply(10.0, 0x13, rows,
                           applicable(level=3, sublevel=1)),
            15.0)
        self.assertEqual(
            modifier_apply(10.0, 0x13, rows,
                           applicable(level=12, sublevel=2)),
            15.0)
        self.assertEqual(
            modifier_apply(10.0, 0x13, rows,
                           applicable(level=12, sublevel=3)),
            10.0)


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
