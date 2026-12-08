import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

"""Unit tests for automation.picker_gate pure helpers (no fixtures)."""
import unittest

from PIL import Image

from automation.picker_gate import (foreground_ok, green_row_counts, measure_pad,
                                    old_rule_accepts, outline_edges, stationary_mad)


def frame(size, paint):
    image = Image.new('RGB', size)
    pixels = image.load()
    for x, y, color in paint:
        pixels[x, y] = color
    return image


class PickerGateTest(unittest.TestCase):
    def test_pad_measures_right_bottom_black_only(self):
        image = frame((10, 10), [(0, 0, (9, 9, 9)), (7, 6, (1, 2, 3))])
        self.assertEqual(measure_pad(image)['pad'], (2, 3))
        self.assertEqual(measure_pad(image)['content_origin'], (0, 0))

    def test_pad_reports_blank_frame(self):
        self.assertEqual(measure_pad(Image.new('RGB', (8, 8)))['pad'], None)

    def test_green_counts_and_edge_groups(self):
        paint = [(x, 2, (10, 200, 10)) for x in range(30)] + [(x, 3, (10, 200, 10)) for x in range(30)]
        counts = green_row_counts(frame((30, 8), paint), (0, 0), 0, 30)
        self.assertEqual((counts[2], counts[3], max(counts[:2] + counts[4:])), (30, 30, 0))
        self.assertEqual(outline_edges([0] * 8), [])
        self.assertEqual(outline_edges([0, 0, 250, 250, 0, 10, 0, 0]), [[2, 3]])

    def test_green_ignores_gray_and_red(self):
        paint = [(0, 0, (150, 150, 150)), (1, 0, (200, 50, 50)), (2, 0, (10, 200, 10))]
        self.assertEqual(green_row_counts(frame((3, 1), paint), (0, 0), 0, 3), [1])

    def test_stationary_mad_zero_on_identical(self):
        image = frame((4, 4), [(1, 1, (9, 9, 9))])
        self.assertEqual(stationary_mad(image, image, (0, 0), {'all': (0, 0, 4, 4)}), {'all': 0.0})

    def test_old_rule_accepts_close_means_pair(self):
        self.assertTrue(old_rule_accepts([131.42, 137.80]))
        self.assertTrue(old_rule_accepts([131.36, 142.63]))
        self.assertFalse(old_rule_accepts([108.78, 107.60]))

    def test_foreground_matrix(self):
        expected = {'hwnd': 7, 'pid': 9, 'process_path': 'C:/g/GoldenLand.exe'}
        ok, reason = foreground_ok(dict(expected, foreground=True), expected)
        self.assertEqual((ok, reason), (True, 'foreground_valid'))
        self.assertEqual(foreground_ok(dict(expected, foreground=False), expected), (False, 'focus_lost'))
        self.assertEqual(foreground_ok(dict(expected, foreground=True, hwnd=8), expected),
                         (False, 'identity_mismatch:hwnd'))
        self.assertEqual(foreground_ok(dict(expected, foreground=True, pid=1), expected),
                         (False, 'identity_mismatch:pid'))
        self.assertEqual(foreground_ok(dict(expected, foreground=True, process_path='C:/g/Other.exe'), expected),
                         (False, 'identity_mismatch:process_path'))


if __name__ == '__main__':
    unittest.main()
