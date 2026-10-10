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
from render_exits import EXIT_GREEN, TRIGGER_RED, render_exits  # noqa: E402

BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
OUT = os.path.join(HERE, '_tmp_exits_l1_3.png')


class TestRenderExits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pak = Pak(os.path.join(BASE, 'levels.pak'))
        _path, cls.dots = render_exits(pak, 'l1_3', OUT)

    def test_22_triggers_plotted_exit_offmap(self):
        names = [d[0] for d in self.dots]
        self.assertEqual(len(self.dots), 22)
        self.assertNotIn('L1_3_T11_exit_to_L1_2', names)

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


if __name__ == '__main__':
    unittest.main(verbosity=2)
