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
from global_map import _region_font_color, render_static_global_map
from pak_reader import Pak  # noqa: E402
from sound_map import load_locimages, load_region_names, load_region_texts  # noqa: E402
from PIL import Image, ImageChops, ImageDraw, ImageStat
from ui_font import ui_font

BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))


class TestGlobalMapPreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scripts = Pak(os.path.join(BASE, 'scripts.pak'))
        cls.engine = Pak(os.path.join(BASE, 'engineres.pak'))
        cls.strings = Pak(os.path.join(BASE, 'sdb.pak'))

    def test_pins_regions_and_preview_keying_use_real_resources(self):
        preview = render_static_global_map(
            self.scripts, self.engine, scale=1, sdb_pak=self.strings)
        background = Image.open(io.BytesIO(self.engine.read(
            'engineres\\globalmap\\map_visible.bmp'))).convert('RGB')
        self.assertEqual(preview.size, (1600, 1200))

        pins = load_locimages(self.scripts)
        regions = load_region_names(self.scripts)
        region_texts = load_region_texts(
            self.strings, (string_id for _, _, string_id in regions))
        self.assertEqual(len(pins), 37)
        self.assertEqual(len(regions), 21)
        self.assertEqual(len(region_texts), 21)
        self.assertEqual(region_texts[253], 'Светлоградский лес')
        self.assertEqual(region_texts[254], 'Северные земли')
        self.assertEqual(region_texts[273], 'Западный Турберн')
        with self.assertRaisesRegex(ValueError, 'missing global-map region'):
            load_region_texts(self.strings, (999999,))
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

        x, y, string_id = next(
            region for region in regions if region[2] == 254)
        font = ui_font(10)
        glyph_signatures = {
            (font.getmask(char).size, bytes(font.getmask(char)))
            for char in 'СЕВЕРНЫЕЗЕМЛИ'}
        self.assertGreaterEqual(len(glyph_signatures), 4)
        label_draw = ImageDraw.Draw(background)
        label_box = label_draw.textbbox(
            (x, y), region_texts[string_id], font=font)
        id_box = label_draw.textbbox((x, y), str(string_id), font=font)
        pin_boxes = []
        for _level, pin_x, pin_y, image_key in pins:
            icon = Image.open(io.BytesIO(self.engine.read(
                'engineres\\globalmap\\pictures\\%s.bmp' % image_key)))
            pin_boxes.append((pin_x, pin_y,
                              pin_x + icon.width, pin_y + icon.height))
        self.assertFalse(any(
            label_box[0] < right and left < label_box[2]
            and label_box[1] < bottom and top < label_box[3]
            for left, top, right, bottom in pin_boxes))
        other_boxes = (
            label_draw.textbbox(
                (other_x, other_y), region_texts[other_id], font=font)
            for other_x, other_y, other_id in regions
            if other_id != string_id)
        self.assertFalse(any(
            label_box[0] < box[2] and box[0] < label_box[2]
            and label_box[1] < box[3] and box[1] < label_box[3]
            for box in other_boxes))
        label_change = ImageChops.difference(
            preview.crop(label_box), background.crop(label_box)).getbbox()
        self.assertIsNotNone(label_change)
        self.assertGreater(label_change[2] - label_change[0],
                           id_box[2] - id_box[0])
        color = _region_font_color(self.scripts)
        name_reference = background.copy()
        ImageDraw.Draw(name_reference).text(
            (x, y), region_texts[string_id], fill=color, font=font)
        numeric_reference = background.copy()
        ImageDraw.Draw(numeric_reference).text(
            (x, y), str(string_id), fill=color, font=font)
        name_error = sum(ImageStat.Stat(ImageChops.difference(
            preview.crop(label_box), name_reference.crop(label_box))).sum)
        numeric_error = sum(ImageStat.Stat(ImageChops.difference(
            preview.crop(label_box), numeric_reference.crop(label_box))).sum)
        self.assertLess(name_error, numeric_error * 0.25,
                        'rendered label is not the readable packaged name')

    def test_scaled_preview_dimensions_and_scale_boundary(self):
        preview = render_static_global_map(
            self.scripts, self.engine, scale=2, sdb_pak=self.strings)
        self.assertEqual(preview.size, (800, 600))
        for invalid in (0, -1, True, 1.5):
            with self.subTest(scale=invalid):
                with self.assertRaises(ValueError):
                    render_static_global_map(
                        self.scripts, self.engine, scale=invalid,
                        sdb_pak=self.strings)


if __name__ == '__main__':
    unittest.main()
