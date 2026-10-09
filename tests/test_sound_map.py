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

from sound_map import (anim_sfx, dialogue_lines, load_locimages,  # noqa: E402
                       load_region_names, load_soundmap, resolve, track_at,
                       vo_for_dialogue_ref, vo_for_sef_resource)
from pak_reader import Pak  # noqa: E402

_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))


def sounds_pak():
    return Pak(os.path.join(BASE, 'sounds.pak'))


class TestSoundMap(unittest.TestCase):

    def test_ui_click_resolves_to_riff(self):
        raw = resolve(sounds_pak(), 'sounds\\ui\\panel\\inventory')
        self.assertIsNotNone(raw)
        self.assertEqual(raw[:4], b'RIFF')

    def test_every_play_on_click_resolves_exactly(self):
        """All 28 UI PLAY_ON_CLICK paths resolve via resolve() (RIFF).

        Measured 2026-10-07: 28 unique extensionless click paths across
        scripts.pak UI scripts. resolve() already appends .wav/.ogg,
        so no fallback is needed - except one script-side quirk:
        sounds\\ui\\inventory\\panel\\relax_do has an extra inventory
        segment (bytes live at sounds\\ui\\panel\\relax_do.wav).
        Pinned as a documented gap, not silently normalized.
        """
        from ui_panel import parse_objects
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        snd = sounds_pak()
        clicks = set()
        for k in sp.by_name:
            if not k.endswith('.scr'):
                continue
            try:
                src = sp.read(k).decode('cp1251', 'replace')
            except Exception:
                continue
            for line in src.splitlines():
                s = line.strip()
                if s.startswith('PLAY_ON_CLICK'):
                    clicks.add(s.split('"')[1])
        self.assertEqual(len(clicks), 28)
        missing = sorted(c for c in clicks
                         if resolve(snd, c) is None)
        self.assertEqual(missing,
                         ['sounds\\ui\\inventory\\panel\\relax_do'])
        for c in sorted(clicks):
            raw = resolve(snd, c)
            if raw is not None:
                self.assertEqual(raw[:4], b'RIFF', c)

    def test_dialogue_ref_case_folds_to_bytes(self):
        """Native-case 'Kotar\\da.ogg' hits lowercase pak bytes (OggS)."""
        sp = sounds_pak()
        raw = vo_for_dialogue_ref(sp, 'Kotar\\da.ogg')
        self.assertIsNotNone(raw)
        self.assertEqual(raw[:4], b'OggS')
        self.assertIsNone(vo_for_dialogue_ref(sp, 'Hero'))
        self.assertIsNone(vo_for_dialogue_ref(sp, 'Nope\\nope.ogg'))

    def test_vo_for_sef_resource_kotar(self):
        """L1_3.P1_Kotar bridges to the kotar VO dir (join proof)."""
        lines = vo_for_sef_resource(sounds_pak(), 'L1_3.P1_Kotar')
        self.assertGreaterEqual(len(lines), 8)
        self.assertTrue(all(k.endswith('.ogg') for k in lines))

    def test_vo_for_sef_resource_unknown_is_silent(self):
        """No fuzzy pick: unmatched stem or bad id returns []."""
        sp = sounds_pak()
        self.assertEqual(vo_for_sef_resource(sp, 'L9_9.P1_Dragosh'), [])
        self.assertEqual(vo_for_sef_resource(sp, 'GM'), [])
        self.assertEqual(vo_for_sef_resource(sp, ''), [])

    def test_global_soundmap_regions(self):
        """Rect lookup: region centers hit their track, far field is None."""
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        recs = load_soundmap(sp)
        self.assertEqual(len(recs), 6)
        self.assertEqual(track_at(recs, 10, 200, 'music'), 'music\\gl01.ogg')
        self.assertEqual(track_at(recs, 200, 10, 'music'), 'music\\gl02.ogg')
        self.assertIsNone(track_at(recs, -500, -500, 'music'))
        self.assertEqual(track_at(recs, 194, 189, 'environment'),
                         'sounds\\globalmap\\effects\\sealoop')
        self.assertIsNone(track_at(recs, 194, 189, 'bogus_kind'))
        # every path resolves to real bytes (extensionless + .ogg alike)
        sounds = sounds_pak()
        music = Pak(os.path.join(BASE, 'music.pak'))
        for kind, _x, _y, _r, path in recs:
            pak = music if path.startswith('music') else sounds
            raw = resolve(pak, path)
            self.assertIsNotNone(raw, path)
            self.assertGreater(len(raw), 100000, path)

    def test_globalmap_pins_and_regions(self):
        """37 pins + 21 region labels parse; known pin resolves."""
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        pins = load_locimages(sp)
        regs = load_region_names(sp)
        self.assertEqual(len(pins), 37)
        self.assertEqual(len(regs), 21)
        self.assertIn(('L73_A', 1080, 326, '1080_326'), pins)
        self.assertIn((54, 320, 253), regs)
        self.assertEqual([p for p in pins if p[0] == 'Nope'], [])

    def test_globalmap_pins_have_pictures(self):
        """Every locimage imgkey resolves to a pictures BMP (37/37).

        The join is by imgkey filename, not coords: L77's locimage
        sits at (177,1049) but names 117_1049.bmp (transposed-x typo
        in the coord fields, observed not corrected).
        """
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        ep = Pak(os.path.join(BASE, 'engineres.pak'))
        pins = load_locimages(sp)
        pfiles = {k.split('\\')[-1] for k in ep.by_name
                  if 'globalmap' in k.lower() and 'pictures' in k
                  and k.count('\\') == 3}
        missing = [(lvl, img) for lvl, _x, _y, img in pins
                   if img + '.bmp' not in pfiles]
        self.assertEqual(missing, [])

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
