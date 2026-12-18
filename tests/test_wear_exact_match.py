"""Tests for tools/wear_exact_match.py.

Pure helpers only: the frame work runs on retained run artifacts and is not
a test dependency. The refusal rule is tested directly because it is the
place where a tie could silently become a first-entry pick.
"""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from wear_exact_match import (common_mask, exact_errors, q565,
                              scan_verdict, single_coverage)


def layer(colour, alpha=255, size=(4, 4)):
    out = np.zeros(size + (4,), dtype=np.uint8)
    out[..., :3] = colour
    out[..., 3] = alpha
    return out


class QuantizeTest(unittest.TestCase):
    def test_truncates_to_565(self):
        self.assertEqual(q565((255, 255, 255)), (248, 252, 248))
        self.assertEqual(q565((200, 100, 51)), (200, 100, 48))
        self.assertEqual(q565((1, 2, 3)), (0, 0, 0))


class ExactErrorsTest(unittest.TestCase):
    def setUp(self):
        placed = [('a', layer((200, 100, 50)), 0, 0)]
        _mask, _cover, self.alpha, self.rgb = single_coverage(placed)

    def screen(self, colour):
        image = np.zeros((16, 16, 3), dtype=np.int64)
        image[1:5, 2:6] = colour
        return image

    def test_zero_when_prediction_matches(self):
        self.assertEqual(exact_errors(self.alpha, self.rgb, [(2, 1), (3, 2)],
                                      (0, 0),
                                      self.screen((200, 100, 48))), 0)

    def test_one_error_per_wrong_pixel(self):
        self.assertEqual(exact_errors(self.alpha, self.rgb, [(2, 1), (3, 2)],
                                      (0, 0),
                                      self.screen((0, 0, 0))), 2)

    def test_shifted_origin_breaks_it(self):
        # a single matching pixel: shifting the origin reads a black one
        image = np.zeros((16, 16, 3), dtype=np.int64)
        image[1, 2] = (200, 100, 48)
        self.assertEqual(exact_errors(self.alpha, self.rgb, [(2, 1)], (0, 0),
                                      image), 0)
        self.assertEqual(exact_errors(self.alpha, self.rgb, [(2, 1)], (1, 0),
                                      image), 1)


class CommonMaskTest(unittest.TestCase):
    def test_only_pixels_single_and_opaque_everywhere(self):
        solid = [('a', layer((10, 10, 10), size=(6, 6)), 0, 0)]
        holey = [('a', layer((10, 10, 10), size=(6, 6)), 0, 0)]
        holey[0][1][0, 0, 3] = 0
        two = [('a', layer((10, 10, 10), size=(6, 6)), 0, 0),
               ('b', layer((20, 20, 20), size=(2, 2)), 2, 2)]
        mask = common_mask([solid, holey, two])
        self.assertFalse(mask[0, 0])       # transparent in one variant
        self.assertFalse(mask[2, 2])       # two layers in one variant
        self.assertTrue(mask[1, 1])
        self.assertEqual(int(mask.sum()), 31)


class RefusalRuleTest(unittest.TestCase):
    def test_unique_zero_wins(self):
        self.assertEqual(scan_verdict([[1, 1]]), 'UNIQUE_ZERO_CELL')

    def test_tie_is_refused_not_first_pick(self):
        self.assertEqual(scan_verdict([[1, 1], [1, 5]]), 'REFUSED_TIE')

    def test_no_zero_is_refused(self):
        self.assertEqual(scan_verdict([]), 'REFUSED_NO_ZERO')


if __name__ == '__main__':
    unittest.main()
