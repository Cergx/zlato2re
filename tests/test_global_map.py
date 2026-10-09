"""Positive controls for the static PORT_ONLY global-map preview."""
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from automation.host_paths import resolve_host_path  # noqa: E402
from global_map import render_static_global_map  # noqa: E402
from pak_reader import Pak  # noqa: E402
from sound_map import load_locimages, load_region_names  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))


class TestGlobalMapPreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scripts = Pak(os.path.join(BASE, 'scripts.pak'))
        cls.engine = Pak(os.path.join(BASE, 'engineres.pak'))

    def test_pins_regions_and_preview_keying_use_real_resources(self):
        preview = render_static_global_map(
            self.scripts, self.engine, scale=1)
        background = Image.open(io.BytesIO(self.engine.read(
            'engineres\\globalmap\\map_visible.bmp'))).convert('RGB')
        self.assertEqual(preview.size, (1600, 1200))

        pins = load_locimages(self.scripts)
        regions = load_region_names(self.scripts)
        self.assertEqual(len(pins), 37)
        self.assertEqual(len(regions), 21)
        known = next(p for p in pins if p[0] == 'L33_1')
        self.assertEqual(known, ('L33_1', 1170, 413, '1170_413'))
        icon = Image.open(io.BytesIO(self.engine.read(
            'engineres\\globalmap\\pictures\\1170_413.bmp'))).convert('RGB')
        icon_pixels = icon.load()
        magenta = next((x, y) for y in range(icon.height)
                       for x in range(icon.width)
                       if icon_pixels[x, y] == (255, 0, 255))
        opaque = next((x, y) for y in range(icon.height)
                      for x in range(icon.width)
                      if icon_pixels[x, y] != (255, 0, 255))
        self.assertEqual(
            preview.getpixel((known[1] + magenta[0], known[2] + magenta[1])),
            background.getpixel((known[1] + magenta[0],
                                 known[2] + magenta[1])))
        self.assertEqual(
            preview.getpixel((known[1] + opaque[0], known[2] + opaque[1])),
            icon_pixels[opaque[0], opaque[1]])

        x, y, _string_id = regions[0]
        before = background.crop((x, y, x + 36, y + 18))
        after = preview.crop((x, y, x + 36, y + 18))
        self.assertIsNotNone(ImageChops.difference(before, after).getbbox())

    def test_scaled_preview_dimensions_and_scale_boundary(self):
        preview = render_static_global_map(
            self.scripts, self.engine, scale=2)
        self.assertEqual(preview.size, (800, 600))
        for invalid in (0, -1, True, 1.5):
            with self.subTest(scale=invalid):
                with self.assertRaises(ValueError):
                    render_static_global_map(
                        self.scripts, self.engine, scale=invalid)


if __name__ == '__main__':
    unittest.main()
