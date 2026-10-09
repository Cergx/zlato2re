"""render_with_player composition, asserted rather than printed.

The player figure is composited from a BMP cutout (PLAYER_BOX 67,360,214,574).
Following the A/B shape already proven in the person tests: render the same
scene with and without the player and require the frames to differ, and require
the output mode to stay RGB. No assertion on an exact opaque-pixel total - that
is an incidental measurement of a sprite cutout, not a contract.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
TMP = os.path.normpath(os.path.join(HERE, '..', '.tmp'))
os.makedirs(TMP, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from PIL import Image, ImageChops                       # noqa: E402
from scene_render import Pak, load_scene, render, render_with_player  # noqa: E402

LEVEL = 'l1_3'
PLAYER_AT = (2088, 1566)


def scene():
    pak = Pak(os.path.join(BASE, 'levels.pak'))
    return load_scene(pak, LEVEL, pak)


class TestRenderWithPlayer(unittest.TestCase):

    def test_player_composition_changes_the_frame(self):
        sc = scene()
        bare = os.path.join(TMP, '_rwp_off.png')
        withp = os.path.join(TMP, '_rwp_on.png')
        render(sc, bare, scale=1)
        render_with_player(sc, withp, *PLAYER_AT, scale=1)
        with Image.open(bare) as a, Image.open(withp) as b:
            self.assertEqual(a.size, b.size, 'player changed the frame size')
            self.assertIsNotNone(
                ImageChops.difference(a.convert('RGB'), b.convert('RGB'))
                .getbbox(),
                'compositing the player did not change a single pixel')

    def test_composited_output_stays_rgb(self):
        sc = scene()
        out = os.path.join(TMP, '_rwp_mode.png')
        render_with_player(sc, out, *PLAYER_AT, scale=1)
        with Image.open(out) as im:
            self.assertEqual(im.mode, 'RGB',
                             'compositing left the frame in %s' % im.mode)

    def test_player_position_changes_where_the_figure_lands(self):
        """A control: the same player drawn elsewhere must move the diff."""
        sc = scene()
        paths = []
        for i, at in enumerate((PLAYER_AT, (PLAYER_AT[0], PLAYER_AT[1] - 120))):
            p = os.path.join(TMP, '_rwp_pos%d.png' % i)
            render_with_player(sc, p, *at, scale=1)
            paths.append(p)
        with Image.open(paths[0]) as a, Image.open(paths[1]) as b:
            self.assertIsNotNone(
                ImageChops.difference(a.convert('RGB'), b.convert('RGB'))
                .getbbox(),
                'moving the player 120 px changed nothing; the composition is '
                'position-independent and this A/B proves nothing')

    def test_mutation_control__identical_positions_give_identical_frames(self):
        """Control: proves the position A/B above can actually fail."""
        sc = scene()
        p1 = os.path.join(TMP, '_rwp_same1.png')
        p2 = os.path.join(TMP, '_rwp_same2.png')
        render_with_player(sc, p1, *PLAYER_AT, scale=1)
        render_with_player(sc, p2, *PLAYER_AT, scale=1)
        with Image.open(p1) as a, Image.open(p2) as b:
            self.assertIsNone(
                ImageChops.difference(a.convert('RGB'), b.convert('RGB'))
                .getbbox(),
                'the same position rendered differently; the frame is not '
                'deterministic and every A/B here is meaningless')


if __name__ == '__main__':
    unittest.main(verbosity=2)