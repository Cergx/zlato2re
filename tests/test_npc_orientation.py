"""The npc orientation analysis tool: mirror, shift, gaps, coinciding anchors."""
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'replay'))

import npc_orientation as orientation


def asymmetric_frame():
    """A small frame whose opaque pixels are NOT mirror-symmetric."""
    image = Image.new('RGBA', (9, 7), (0, 0, 0, 0))
    pixels = image.load()
    for y in range(0, 7):
        pixels[1, y] = (220, 40, 60, 255)       # a tall thin bar ...
        pixels[2, y] = (180, 60, 40, 255)
    for y in range(5, 7):
        pixels[6, y] = (10, 200, 10, 255)       # ... and a short one far right
    pixels[7, 2] = (10, 10, 10, 255)
    return image


class NpcOrientationTest(unittest.TestCase):
    def test_mirror_is_distinguished_on_asymmetric_pixels(self):
        frame = asymmetric_frame()
        lum, mask = orientation.cell_gray(frame)
        ys, xs = np.nonzero(mask)
        want = lum[ys, xs]
        width = frame.width
        mirrored = frame.transpose(Image.FLIP_LEFT_RIGHT)
        lum_m, mask_m = orientation.cell_gray(mirrored)
        ys_m, xs_m = np.nonzero(mask_m)
        want_m = lum_m[ys_m, xs_m]
        # a screen holding the STRAIGHT sprite matches straight perfectly
        # and the mirrored template far worse (same pixel count, other
        # arrangement)
        screen = np.zeros((12, 14))
        screen[ys, xs] = want
        self.assertAlmostEqual(orientation.ncc(want, screen[ys, xs]), 1.0)
        # the mirrored template reads the SAME straight screen at its own
        # mirrored pixel positions: same pixel count, wrong arrangement
        self.assertLess(orientation.ncc(want_m, screen[ys_m, xs_m]), 0.5)
        self.assertEqual(mask.sum(), mask_m.sum())

    def _mirror_support_case(self, width, ax):
        """A frame whose only opaque pixel sits AT the support column."""
        frame = Image.new('RGBA', (width, 5), (0, 0, 0, 0))
        frame.putpixel((ax, 2), (255, 0, 0, 255))
        frame.putpixel((0, 0), (0, 255, 0, 255))
        return frame

    def test_mirror_support_is_width_minus_ax(self):
        # odd and even widths, non-central support: the flipped frame's
        # support is W-ax, and the placement uses it for the mirrored frame
        for width, ax in ((9, 2), (8, 2), (9, 7), (8, 5)):
            frame = self._mirror_support_case(width, ax)
            mirrored = frame.transpose(Image.FLIP_LEFT_RIGHT)
            lum, mask = orientation.cell_gray(mirrored)
            ys, xs = np.nonzero(mask)
            # the pixel that WAS at ax is now at W-1-ax
            self.assertIn((width - 1 - ax), set(xs.tolist()))
            # place so the flipped support lands exactly on a world point
            point = (100, 50)
            variants = orientation.support_variants(width, ax)
            self.assertEqual(variants['W-ax'], width - ax)
            screen = np.zeros((60, 120))
            px = point[0] - (width - ax) + xs
            py = point[1] - 2 + ys
            screen[py, px] = lum[ys, xs]
            self.assertAlmostEqual(
                orientation.ncc(lum[ys, xs], screen[py, px]), 1.0)
            # the straight support is wrong for the flipped frame when
            # W-ax != ax (one pixel at least)
            if width - ax != ax:
                px_bad = point[0] - ax + xs
                bad = screen[py, px_bad]
                self.assertLess(orientation.ncc(lum[ys, xs], bad), 0.99)

    def test_mirror_correction_is_exactly_one_pixel(self):
        # odd W: W-ax and W-1-ax differ by exactly 1; the double flip
        # returns the original support
        W, ax = 57, 28
        self.assertEqual(W - ax, 29)
        self.assertEqual(W - 1 - ax, 28)
        self.assertEqual((W - 1 - ax) + 1, W - ax)
        self.assertEqual(W - (W - ax), ax)

    def test_double_reflection_returns_the_support(self):
        frame = self._mirror_support_case(8, 3)
        twice = frame.transpose(Image.FLIP_LEFT_RIGHT).transpose(
            Image.FLIP_LEFT_RIGHT)
        self.assertEqual(list(twice.getdata()), list(frame.getdata()))
        W, ax = 8, 3
        self.assertEqual(W - (W - ax), ax)

    def test_one_step_shift_loses(self):
        frame = asymmetric_frame()
        lum, mask = orientation.cell_gray(frame)
        ys, xs = np.nonzero(mask)
        want = lum[ys, xs]
        screen = np.zeros((12, 14))
        screen[ys + 2, xs + 2] = want
        exact = orientation.ncc(want, screen[ys + 2, xs + 2])
        shifted = orientation.ncc(want, screen[ys + 1, xs + 2])
        self.assertAlmostEqual(exact, 1.0)
        self.assertLess(shifted, exact)

    def test_missing_frame_is_unknown_not_a_match(self):
        # no candidate rows at all -> refused, never silently accepted
        status, best, second = orientation.verdict([])
        self.assertTrue(status.startswith('refused'))
        self.assertIsNone(best)
        rows = [{'ncc': 0.90, 'rgb': 0.9, 'action': 'rt_go', 'row': 0,
                 'column': 0, 'mirror': False, 'shift': [0, 0],
                 'opaque': 500, 'origin': [0, 0]}]
        status, best, _ = orientation.verdict(rows)
        self.assertTrue(status.startswith('refused'))

    def test_coinciding_support_formulas(self):
        # odd width: ax and W-1-ax are the SAME point
        odd = orientation.support_variants(57, 28)
        self.assertEqual(odd['ax'], odd['W-1-ax'])
        self.assertNotEqual(odd['ax'], odd['W-ax'])
        self.assertEqual(orientation.equivalent(odd), [['W-1-ax', 'ax']])
        # even width: ax and W-ax coincide instead
        even = orientation.support_variants(54, 27)
        self.assertEqual(even['ax'], even['W-ax'])
        self.assertNotEqual(even['ax'], even['W-1-ax'])
        self.assertEqual(orientation.equivalent(even), [['W-ax', 'ax']])
        # tb_go: all three differ - the class is empty
        wide = orientation.support_variants(70, 42)
        self.assertEqual(orientation.equivalent(wide), [])


if __name__ == '__main__':
    unittest.main()
