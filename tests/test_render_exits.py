"""Regression: TDSC exit overlay over the port's L1_3 render."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from automation.host_paths import resolve_host_path  # noqa: E402
from pak_reader import Pak  # noqa: E402
from render_exits import (
    EXIT_GREEN, STATIC_BLUE, TRIGGER_RED, overlay_exit_markers, render_exits)

BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
OUT = os.path.join(HERE, '_tmp_exits_l1_3.png')


class TestRenderExits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pak = Pak(os.path.join(BASE, 'levels.pak'))
        _path, cls.dots, cls.statics = render_exits(pak, 'l1_3', OUT)

    def test_22_triggers_plotted_exit_offmap(self):
        names = [d[0] for d in self.dots]
        self.assertEqual(len(self.dots), 22)
        self.assertNotIn('L1_3_T11_exit_to_L1_2', names)

    def test_statics_plotted(self):
        names = [s[0] for s in self.statics]
        self.assertEqual(len(self.statics), 5)
        self.assertIn('L1_3_static_0', names)
        by_name = dict((s[0], (s[1], s[2])) for s in self.statics)
        self.assertEqual(by_name['L1_3_static_0'], (1937, 256))

    def test_l1_2_plots_ten_exits(self):
        from travel import exit_positions

        pak = Pak(os.path.join(BASE, 'levels.pak'))
        out = os.path.join(HERE, '_tmp_exits_l1_2.png')
        _path, dots, _statics = render_exits(pak, 'l1_2', out)
        exits = [d for d in dots if d[3] == 'exit']
        self.assertEqual(len(exits), 10)
        by_name = dict((d[0], (d[1], d[2])) for d in exits)
        self.assertEqual(by_name['L1_2_T57_enter_L1_3'], (3730, 261))
        positions = exit_positions(pak, 'l1_2')
        self.assertEqual(len(positions), 10)

    def test_exit_record_is_west_edge(self):
        from tdsc_reader import load_tdsc
        pak = Pak(os.path.join(BASE, 'levels.pak'))
        recs = {r[5]: r for r in
                load_tdsc(pak, 'levels\\lvl\\l1_3.lvl')}
        exit_rec = recs['L1_3_T11_exit_to_L1_2']
        self.assertEqual((exit_rec[2], exit_rec[3]), (-1, 2933))

    def test_dots_use_trigger_palette(self):
        self.assertEqual(TRIGGER_RED, (255, 0, 0))
        self.assertEqual(EXIT_GREEN, (0, 200, 0))

    def test_scaled_overlay_projects_source_coordinates(self):
        from PIL import Image

        image = Image.new('RGB', (100, 60), (0, 0, 0))
        dots = (('exit', 40, 20, 'exit'), ('trigger', 80, 40, 'trigger'))
        statics = (('static', 60, 40),)
        overlay_exit_markers(image, dots, statics, scale=2)

        self.assertEqual(image.getpixel((16, 10)), EXIT_GREEN)
        self.assertEqual(image.getpixel((36, 20)), TRIGGER_RED)
        self.assertEqual(image.getpixel((26, 20)), STATIC_BLUE)
        self.assertEqual(image.getpixel((40, 20)), (0, 0, 0))




if __name__ == '__main__':
    unittest.main(verbosity=2)
