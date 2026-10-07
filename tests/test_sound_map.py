"""replay/sound_map.self_check() promoted to a regression.

Sound joins are the native contract behind all future audio: UI clicks
resolve extensionless PLAY_ON_CLICK paths to RIFF wavs, dialogue VO is
per-NPC per-line .ogg, and creature sfx mirror sprite anim names. A lookup
that stops trying extensions, drops a prefix, or mis-keys an anim turns
these red. No playback is asserted - only key resolution to real bytes.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.normpath(os.path.join(HERE, '..', '.tmp')), exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from pak_reader import Pak  # noqa: E402
from sound_map import anim_sfx, dialogue_lines, resolve  # noqa: E402

BASE = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')


def sounds_pak():
    return Pak(os.path.join(BASE, 'sounds.pak'))


class TestSoundMap(unittest.TestCase):

    def test_ui_click_resolves_to_riff(self):
        raw = resolve(sounds_pak(), 'sounds\\ui\\panel\\inventory')
        self.assertIsNotNone(raw)
        self.assertEqual(raw[:4], b'RIFF')

    def test_vo_for_sef_resource_kotar(self):
        """L1_3.P1_Kotar bridges to the kotar VO dir (join proof)."""
        from sound_map import vo_for_sef_resource
        lines = vo_for_sef_resource(sounds_pak(), 'L1_3.P1_Kotar')
        self.assertGreaterEqual(len(lines), 8)
        self.assertTrue(all(k.endswith('.ogg') for k in lines))

    def test_vo_for_sef_resource_unknown_is_silent(self):
        """No fuzzy pick: unmatched stem or bad id returns []."""
        from sound_map import vo_for_sef_resource
        sp = sounds_pak()
        self.assertEqual(vo_for_sef_resource(sp, 'L9_9.P1_Dragosh'), [])
        self.assertEqual(vo_for_sef_resource(sp, 'GM'), [])
        self.assertEqual(vo_for_sef_resource(sp, ''), [])

    def test_missing_key_returns_none(self):
        self.assertIsNone(resolve(sounds_pak(), 'sounds\\ui\\nope'))

    def test_vo_lines_per_npc(self):
        lines = dialogue_lines(sounds_pak(), 'alfey')
        self.assertGreaterEqual(len(lines), 8)
        self.assertTrue(all(k.endswith('.ogg') for k in lines))

    def test_anim_sfx_mirrors_sprite_states(self):
        sfx = anim_sfx(sounds_pak(), 'aspid', 'attack')
        self.assertGreaterEqual(len(sfx), 2)
        self.assertTrue(all(k.endswith('.wav') for k in sfx))
        self.assertEqual(anim_sfx(sounds_pak(), 'aspid', 'nope_anim'), [])


if __name__ == '__main__':
    unittest.main()
