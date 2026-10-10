"""PORT_ONLY viewport transform: world pixels move together; screen layers do not."""
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
REPLAY = os.path.join(ROOT, 'replay')
if REPLAY not in sys.path:
    sys.path.insert(0, REPLAY)

from PIL import Image, ImageChops, ImageDraw  # noqa: E402
import scene_render  # noqa: E402
from input_play import (  # noqa: E402
    KEYMAP, PAN_KEYMAP, Player, _overlay_static_hud, clamp_viewport_offset,
    compose, compose_with_dialogue, crop_viewport, viewport_geometry,
)
from unittest import mock  # noqa: E402


class FakeScene:
    name = 'viewport-test'
    width = 100
    height = 80
    persons = []
    placements = []

    def __init__(self):
        stream = io.BytesIO()
        Image.new('RGB', (self.width, self.height), (70, 80, 90)).save(
            stream, format='JPEG')
        self.lightmap_bytes = stream.getvalue()


class ViewportRegression(unittest.TestCase):

    @staticmethod
    def _centroid(image, color):
        points = [(x, y) for y in range(image.height)
                  for x in range(image.width)
                  if image.getpixel((x, y)) == color]
        if not points:
            raise AssertionError('feature color %r was cropped away' % (color,))
        return (sum(x for x, _y in points) / len(points),
                sum(y for _x, y in points) / len(points))

    def test_world_actor_and_landmarks_share_one_view_transform(self):
        source = Image.new('RGB', (100, 80), (0, 0, 0))
        draw = ImageDraw.Draw(source)
        draw.rectangle((24, 20, 27, 23), fill=(255, 0, 0))  # landmark A
        draw.rectangle((64, 20, 67, 23), fill=(0, 0, 255))  # world actor
        draw.rectangle((24, 52, 27, 55), fill=(0, 255, 0))  # landmark B

        before = crop_viewport(source, (0, 0))
        after = crop_viewport(source, (16, 8))
        self.assertEqual(before.size, source.size)
        self.assertEqual(after.size, source.size)
        red_before = self._centroid(before, (255, 0, 0))
        blue_before = self._centroid(before, (0, 0, 255))
        green_before = self._centroid(before, (0, 255, 0))
        red_after = self._centroid(after, (255, 0, 0))
        blue_after = self._centroid(after, (0, 0, 255))
        green_after = self._centroid(after, (0, 255, 0))
        self.assertAlmostEqual(blue_after[0] - blue_before[0], -20, delta=1)
        self.assertAlmostEqual(red_after[0] - red_before[0], -20, delta=1)
        self.assertAlmostEqual(green_after[0] - green_before[0], -20, delta=1)
        self.assertAlmostEqual(red_after[1] - red_before[1], -10, delta=1)
        self.assertAlmostEqual(green_after[1] - green_before[1], -10, delta=1)
        self.assertAlmostEqual(
            blue_before[0] - red_before[0],
            blue_after[0] - red_after[0], delta=1)
        self.assertAlmostEqual(
            green_before[1] - red_before[1],
            green_after[1] - red_after[1], delta=1)

    def test_viewport_offsets_clamp_at_each_scene_edge(self):
        self.assertEqual(viewport_geometry((100, 80)), (80, 64, 20, 16))
        self.assertEqual(clamp_viewport_offset((100, 80), (-8, -3)), (0, 0))
        self.assertEqual(clamp_viewport_offset((100, 80), (999, 999)), (20, 16))
        source = Image.new('RGB', (100, 80), (12, 34, 56))
        self.assertEqual(crop_viewport(source, (-8, -3)),
                         crop_viewport(source, (0, 0)))
        self.assertEqual(crop_viewport(source, (999, 999)),
                         crop_viewport(source, (20, 16)))

    def test_pan_keys_do_not_rebind_debug_arrows(self):
        self.assertTrue(set(PAN_KEYMAP).isdisjoint(KEYMAP))
        self.assertEqual(PAN_KEYMAP, {
            'h': (-1, 0), 'l': (1, 0), 'k': (0, -1), 'j': (0, 1),
        })

    def test_view_pan_does_not_mutate_the_entity_or_port_actor(self):
        with mock.patch.object(scene_render, '_appearance_paks',
                               return_value=(None, None)):
            scene = FakeScene()
            player = Player(scene, 60, 70)
            sprite = Image.new('RGBA', (12, 16), (240, 20, 40, 255))
            before = (player.x, player.y)
            first = compose(scene, player, sprite, scale=1,
                            viewport_offset=(0, 0))
            second = compose(scene, player, sprite, scale=1,
                             viewport_offset=(16, 8))
            self.assertNotEqual(ImageChops.difference(first, second).getbbox(),
                                None)
            self.assertEqual((player.x, player.y), before)

    def test_hud_and_dialogue_are_composited_in_fixed_screen_space(self):
        with mock.patch.object(scene_render, '_appearance_paks',
                               return_value=(None, None)):
            scene = FakeScene()
            player = Player(scene, 60, 70)
            sprite = Image.new('RGBA', (12, 16), (240, 20, 40, 255))
            box = (10, 10, 90, 45)
            first = compose_with_dialogue(
                scene, player, sprite, ['Captured phrase remains visible.'],
                scale=1, box=box, viewport_offset=(0, 0))
            second = compose_with_dialogue(
                scene, player, sprite, ['Captured phrase remains visible.'],
                scale=1, box=box, viewport_offset=(16, 8))
            self.assertEqual(first.getpixel((box[0], box[1])), (210, 180, 90))
            self.assertEqual(second.getpixel((box[0], box[1])), (210, 180, 90))
            self.assertNotEqual(
                ImageChops.difference(first, second).getbbox(), None)

            hud = Image.new('RGBA', (100, 80), (0, 0, 0, 0))
            ImageDraw.Draw(hud).rectangle((2, 60, 10, 68),
                                          fill=(200, 150, 80, 255))
            base = scene_image(scene)
            first_hud = _overlay_static_hud(crop_viewport(base, (0, 0)), hud)
            second_hud = _overlay_static_hud(crop_viewport(base, (16, 8)), hud)
            for y in range(60, 69):
                for x in range(2, 11):
                    self.assertEqual(first_hud.getpixel((x, y)), (200, 150, 80))
                    self.assertEqual(second_hud.getpixel((x, y)), (200, 150, 80))


def scene_image(scene):
    return Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')


if __name__ == '__main__':
    unittest.main(verbosity=2)
