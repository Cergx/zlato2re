"""replay/spell_fx.self_check() promoted to a regression.

Spell effects are layered CSX filmstrip pairs: BoilingBlood decodes to 25
200x200 frames with a grow-decay occupancy lifecycle (empty first frame,
dense middle, near-empty last). Missing layers return None (defensive, like
the appearance lookup); a non-CSX pair raises from the decoder. A compositor
that stops compositing, drops the front layer, or mistiles frames turns
these red.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.normpath(os.path.join(HERE, '..', '.tmp')), exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from pak_reader import Pak  # noqa: E402
from spell_fx import spell_frames  # noqa: E402

_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
BACK = 'magic\\bitmap\\dark\\boilingblood_dark\\blood.csx'
FRONT = 'magic\\bitmap\\dark\\boilingblood_dark\\front_blood.csx'


def magic_pak():
    return Pak(os.path.join(BASE, 'magic.pak'))


def occupancy(frame):
    import numpy as np
    return int((np.array(frame.convert('RGB'), dtype=int).sum(axis=2) > 30).sum())


class TestSpellFx(unittest.TestCase):

    def test_pair_composites_to_25_square_frames(self):
        frames = spell_frames(magic_pak(), BACK, FRONT)
        self.assertIsNotNone(frames)
        self.assertEqual(len(frames), 25)
        for f in frames:
            self.assertEqual(f.size, (200, 200))

    def test_grow_decay_lifecycle(self):
        frames = spell_frames(magic_pak(), BACK, FRONT)
        occ = [occupancy(f) for f in frames]
        self.assertEqual(occ[0], 0)
        self.assertGreater(max(occ[8:13]), 3000)
        self.assertLess(occ[-1], 100)

    def test_missing_layer_returns_none(self):
        self.assertIsNone(spell_frames(magic_pak(), BACK, BACK[:-4] + 'x.csx'))

    def test_front_layer_contributes(self):
        """Front frame 8 carries ~2-3k occupied px (load-bearing layer)."""
        mp = magic_pak()
        from spell_fx import _sheet_rgba
        front8 = _sheet_rgba(mp, FRONT).crop((0, 8 * 200, 200, 9 * 200))
        self.assertGreater(occupancy(front8), 1000)


if __name__ == '__main__':
    unittest.main()
