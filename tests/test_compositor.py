"""Assertion-based regression for the compositor mask path.

This EXISTS because tools/offline_scene_diff_corpus.py does not import
compositor and therefore cannot observe these changes at all.

It drives the REAL compositor.composite and the REAL native_clip.clip. It fails
if the compositor stops calling native_clip, ignores the returned rect, stops
dropping on ok=False, or if the green-channel coverage stencil is restored.

Fixtures are synthetic so every branch is exercised deliberately.
"""
import io
import struct
import sys
import unittest

sys.path.insert(0, 'replay')

from PIL import Image  # noqa: E402

import compositor  # noqa: E402
import native_clip  # noqa: E402


def make_csx(width, height, pixels, palette=None):
    """Encode a minimal CSX: int32 count, BGRA fill, palette, w, h, offsets, payload.

    Payload is one literal palette index per pixel (opcode = index), which is
    unambiguous for small indices.
    """
    if palette is None:
        palette = [(255, 0, 0, 0)] * 256   # stored B,G,R,A -> renders BLUE
    out = bytearray()
    out += struct.pack('<i', len(palette))
    out += bytes((255, 0, 255, 0))                # fill = colour key
    for p in palette:
        out += bytes(p)
    out += struct.pack('<ii', width, height)
    body = bytes(pixels)
    offsets, acc = [], 0
    for y in range(height):
        offsets.append(acc)
        acc += width
    offsets.append(acc)
    for o in offsets:
        out += struct.pack('<i', o)
    out += body
    return bytes(out)


class FakePak(dict):
    def read(self, key):
        return self[key]


class FakeScene:
    """Minimal stand-in exposing only what composite() touches."""

    def __init__(self, w, h, placements, layer=b''):
        self.name = 'test'
        self.width, self.height = w, h
        self.placements = placements
        self.lightmap_bytes = layer


def layer_png(w, h):
    buf = io.BytesIO()
    Image.new('RGB', (w, h), (0, 0, 0)).save(buf, format='PNG')
    return buf.getvalue()


class CompositorRegression(unittest.TestCase):

    def _run(self, w, h, placements, masks, cell_of=None, use_clip=True):
        pak = FakePak(masks)
        scene = FakeScene(w, h, placements, layer_png(w, h))
        out = 'tests/_tmp_composite.png'
        stats = compositor.composite(scene, out, pak, use_clip=use_clip, cell_of=cell_of)
        return Image.open(out).convert('RGB'), stats

    def _mask(self, idx):
        key = compositor.mask_key('test', idx)
        return key

    # A. in-bounds placement -> valid rect, pixels land where expected
    def test_A_in_bounds_placement_is_pasted(self):
        w = h = 64
        px = [1] * (w * h)                      # palette index 1
        masks = {self._mask(0): make_csx(w, h, px)}
        pl = [{'flag': 0, 'id': 0, 'x': 0, 'y': 0}]
        img, stats = self._run(w, h, pl, masks)
        self.assertEqual(stats['drawn'], 1)
        self.assertEqual(stats['dropped'], 0)
        self.assertEqual(img.getpixel((5, 5)), (0, 0, 255), 'mask not pasted at origin')

    # B. THE CRITICAL ONE - a different cell resolver must change the output,
    #    proving the clipped rect actually drives the paste.
    def test_B_clipped_rect_changes_output(self):
        w = h = 96
        px = [1] * (w * h)
        masks = {self._mask(0): make_csx(w, h, px)}
        pl = [{'flag': 0, 'id': 0, 'x': 10, 'y': 10}]

        img_a, _ = self._run(w, h, pl, masks, cell_of=lambda p: (0, 0))
        img_b, _ = self._run(w, h, pl, masks, cell_of=lambda p: (2, 2))

        a = [p for p in img_a.getdata() if p != (0, 0, 0)]
        b = [p for p in img_b.getdata() if p != (0, 0, 0)]
        self.assertNotEqual(
            img_a.tobytes(), img_b.tobytes(),
            'clip result is NOT reaching the paste - wiring is decorative')
        self.assertGreater(len(a), 0)
        self.assertGreater(len(b), 0)

    # C. empty intersection -> ok=False -> placement dropped, no pixels
    def test_C_empty_intersection_drops(self):
        w = h = 64
        px = [1] * (w * h)
        masks = {self._mask(0): make_csx(w, h, px)}
        pl = [{'flag': 0, 'id': 0, 'x': 0, 'y': 0}]
        # object bounds that cannot overlap the derived rect
        scene = FakeScene(w, h, pl, layer_png(w, h))
        img = 'tests/_tmp_composite.png'
        # cell index 100 against a record at x=0 gives delta 2400, which cannot
        # overlap the 64px object -> ok False -> drop
        stats = compositor.composite(scene, img, FakePak(masks), use_clip=True,
                                     cell_of=lambda p: (100, 100))
        self.assertEqual(stats['dropped'], 1)
        self.assertEqual(stats['drawn'], 0)
        out = Image.open(img).convert('RGB')
        self.assertEqual(len([p for p in out.getdata() if p != (0, 0, 0)]), 0,
                         'dropped placement still painted pixels')

    # C2. clip() really does report ok=False for an impossible intersection
    def test_C2_clip_returns_false_for_empty(self):
        ok, rect, extent, _, _ = native_clip.clip(5000, 5000, 0, 0, 24, 18)
        self.assertFalse(ok)
        self.assertIsNone(rect)

    # D. the green-channel coverage stencil must NOT be in the normal path.
    def test_D_no_coverage_stencil_in_normal_path(self):
        import inspect
        src = inspect.getsource(compositor)
        self.assertNotIn('mask_consumer', src,
                         'coverage stencil module referenced in the normal path')
        self.assertNotIn('mask_layer', src,
                         'coverage stencil call restored to the normal path')

    # D2. behaviourally: a magenta-keyed mask must paste its literal colours,
    #     not a coverage-shaded white silhouette.
    def test_D2_magenta_pixels_are_not_covered_away(self):
        w = h = 32
        pal = [(0, 0, 0, 0)] * 256
        pal[0] = (255, 0, 255, 0)                # colour key
        pal[1] = (0, 255, 0, 0)                  # stored B=0,G=255,R=0 -> green
        px = [0] * (w * h)
        px[0] = 1                                 # one non-key pixel, top-left
        masks = {self._mask(0): make_csx(w, h, px, pal)}
        pl = [{'flag': 0, 'id': 0, 'x': 0, 'y': 0}]
        img, stats = self._run(w, h, pl, masks)
        self.assertEqual(stats['drawn'], 1)
        self.assertEqual(img.getpixel((0, 0)), (0, 255, 0),
                         'literal palette colour not preserved')


if __name__ == '__main__':
    unittest.main(verbosity=2)