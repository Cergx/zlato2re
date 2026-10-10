"""Regression: debug placement rectangles must not ship in normal renders.

They used to be drawn unconditionally by render()/render_with_player(), so the
vertical-slice frame carried green scaffolding over the scene. Both now draw them
only when debug=True.

The control matters: the test asserts debug=True *does* draw them, otherwise a
silently broken marker path would pass the "no green pixels" assertion.
"""
import io
import os
import sys
import unittest

sys.path.insert(0, 'replay')

from PIL import Image  # noqa: E402

from scene_render import DEBUG_MARK, render, render_with_player  # noqa: E402
from input_play import compose  # noqa: E402

OUT = os.path.join('tests', '_tmp_render.png')


class FakeScene:
    """Minimal scene: a mid-grey layer plus placements on it.

    The layer must NOT contain the marker colour itself, or the assertion could
    pass for the wrong reason.
    """

    name = 'test'
    width, height = 240, 180
    lightmap_bytes = None
    persons = []          # real Scene always has this; DRAW_PERSONS reads it
    placements = [{'flag': 0, 'id': 0, 'x': 24, 'y': 36},
                  {'flag': 0, 'id': 1, 'x': 120, 'y': 90}]


def _layer_bytes():
    buf = io.BytesIO()
    Image.new('RGB', (FakeScene.width, FakeScene.height), (90, 90, 90)).save(
        buf, format='JPEG')
    return buf.getvalue()


def _count_marker(path):
    im = Image.open(path).convert('RGB')
    return sum(1 for px in im.getdata() if px == DEBUG_MARK)


class RenderDebugRegression(unittest.TestCase):

    def setUp(self):
        FakeScene.lightmap_bytes = _layer_bytes()

    def test_normal_render_has_no_debug_markers(self):
        render_with_player(FakeScene(), OUT, 60, 60)
        self.assertEqual(_count_marker(OUT), 0,
                         'debug placement markers leaked into a normal render')

    def test_render_default_path_has_no_markers(self):
        """The SHIPPED default: render() called with no debug argument at all.
        render_with_player is the slice path; render() is the plain path - both
        must be clean by default."""
        render(FakeScene(), OUT)
        self.assertEqual(_count_marker(OUT), 0,
                         'render() default path leaked debug markers')

    def test_slice_compose_default_path_has_no_markers(self):
        """The SHIPPED slice path. input_play.compose() had its OWN copy of the
        marker loop, so fixing scene_render alone left 1680 green pixels in the
        frame - caught only by measuring the actual output."""
        from scene_render import Player
        sprite = Image.new('RGBA', (20, 30), (255, 0, 0, 255))
        player = Player(FakeScene(), 60, 60)
        img = compose(FakeScene(), player, sprite)
        # count on the RETURNED image - reading OUT here would observe a stale
        # file and the assertion would pass without exercising compose at all
        found = sum(1 for px in img.getdata() if px == DEBUG_MARK)
        self.assertEqual(found, 0,
                         'slice compose() path leaked %d debug markers' % found)

    def test_slice_compose_debug_control(self):
        """CONTROL - compose(debug=True) must still draw them, otherwise the
        assertion above could pass simply because the markers stopped drawing."""
        from scene_render import Player
        sprite = Image.new('RGBA', (20, 30), (255, 0, 0, 255))
        player = Player(FakeScene(), 60, 60)
        img = compose(FakeScene(), player, sprite, debug=True)
        found = sum(1 for px in img.getdata() if px == DEBUG_MARK)
        self.assertGreater(found, 0, 'compose(debug=True) drew no markers')

    def test_static_hud_overlay_preserves_uncovered_scene_pixels(self):
        from input_play import _overlay_static_hud

        scene = Image.new('RGB', (8, 6), (20, 40, 60))
        layer = Image.new('RGBA', (8, 6), (0, 0, 0, 0))
        layer.putpixel((2, 3), (200, 150, 100, 255))
        result = _overlay_static_hud(scene, layer)

        self.assertEqual(result.getpixel((2, 3)), (200, 150, 100))
        self.assertEqual(result.getpixel((0, 0)), (20, 40, 60))
        self.assertEqual(scene.getpixel((2, 3)), (20, 40, 60))

    def test_debug_render_does_draw_markers(self):
        """CONTROL - proves the marker path still works and the test above is not
        passing simply because the markers stopped being drawn at all."""
        render_with_player(FakeScene(), OUT, 60, 60, debug=True)
        self.assertGreater(_count_marker(OUT), 0,
                           'debug markers are not drawn even with debug=True')

    def test_mutation_control(self):
        """CONTROL - inspect the LAYER itself, not an output file. The layer must
        not contain the marker colour, otherwise 'zero marker pixels' could pass
        for reasons that have nothing to do with the marker code."""
        layer = Image.open(io.BytesIO(FakeScene.lightmap_bytes)).convert('RGB')
        found = sum(1 for px in layer.getdata() if px == DEBUG_MARK)
        self.assertEqual(found, 0,
                         'layer contains %d marker-coloured pixels; the no-marker '
                         'assertion would be vacuous' % found)


if __name__ == '__main__':
    unittest.main(verbosity=2)