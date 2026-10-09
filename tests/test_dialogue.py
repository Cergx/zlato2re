"""Dialogue surface of the vertical slice, asserted rather than printed.

input_play.py --slice l93_4 prints "4 persons, 4 prose lines" and "triggered
at x=909 y=1461", but a print is not a regression: nothing fails if the prose
disappears, the speaker names stop resolving, or the trigger point drifts.
These tests assert the same facts so a future change shows up as a failure.

Shapes established by probing the real API, not assumed:
  dialogue_for_level(pak, level) -> list[str] of SPEAKER NAMES
  nearest_placement(scene, x, y) -> dict with keys flag/id/x/y
  level_persons(pak, level) -> list[str] of person script paths,
      which lives in scripts.pak. levels.pak yields 0 for the same call.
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

from scene_render import Pak, load_scene                      # noqa: E402
from interaction import (dialogue_for_level, level_persons,   # noqa: E402
                         nearest_placement, REACH)

SLICE_LEVEL = 'l93_4'
SLICE_PERSONS = 4
SLICE_SPEAKERS = 4
SLICE_TRIGGER = (909, 1461)
# Recorded from the slice run; asserted so drift becomes visible.
SLICE_SPEAKER_NAMES = ('Велес', 'Кронер', 'Белобог',
                       'Призрак Верховного Жреца Котара')


def scripts_pak():
    # scripts.pak, NOT levels.pak - probed, levels.pak gives 0 for l93_4.
    return Pak(os.path.join(BASE, 'scripts.pak'))


def levels_pak():
    return Pak(os.path.join(BASE, 'levels.pak'))


class TestDialogueSurface(unittest.TestCase):

    def test_slice_level_has_the_recorded_prose_surface(self):
        sp = scripts_pak()
        persons = level_persons(sp, SLICE_LEVEL)
        speakers = dialogue_for_level(sp, SLICE_LEVEL)
        self.assertEqual(len(persons), SLICE_PERSONS,
                         'person count for %s changed' % SLICE_LEVEL)
        self.assertEqual(len(speakers), SLICE_SPEAKERS,
                         'speaker count for %s changed' % SLICE_LEVEL)

    def test_speakers_are_resolved_names_not_placeholders(self):
        speakers = dialogue_for_level(scripts_pak(), SLICE_LEVEL)
        self.assertEqual(len(speakers), SLICE_SPEAKERS)
        self.assertEqual(tuple(speakers), SLICE_SPEAKER_NAMES,
                         'speaker names for %s changed' % SLICE_LEVEL)
        for i, s in enumerate(speakers):
            self.assertTrue(s.strip(), 'speaker %d is empty' % i)
            # An unresolved speaker shows up as a placeholder, not Cyrillic.
            self.assertTrue(any('А' <= c <= 'я' or c == 'Ё' for c in s),
                            'speaker %d is not a resolved name: %r' % (i, s))

    def test_says_returns_names_that_pass_the_filter(self):
        """says() is the slice dialogue source; its output is NAMES here.

        Ghost stem joins 2 files -> ['Эдверт', 'Илон'], both person
        names, not speech (native tag-22 arm ignores strings; what the
        game displays is UNKNOWN). Pinned as observed filter behavior:
        is_prose admits any 3+ Cyrillic run, names included.
        """
        from interaction import says
        lines = says(scripts_pak(),
                     'scripts\\persons\\l0.p358_good_ghost.scr')
        self.assertEqual(lines, ['Эдверт', 'Илон'])

    def test_dialogue_trigger_resolves_to_a_real_placement(self):
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        hit = nearest_placement(scene, *SLICE_TRIGGER)
        self.assertIsNotNone(hit, 'no placement near %s' % (SLICE_TRIGGER,))
        self.assertIn('x', hit)
        self.assertLessEqual(abs(hit['x'] - SLICE_TRIGGER[0]), REACH)
        self.assertLessEqual(abs(hit['y'] - SLICE_TRIGGER[1]), REACH)

    def test_trigger_point_lies_inside_the_scene_bounds(self):
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        x, y = SLICE_TRIGGER
        self.assertTrue(0 <= x < scene.width and 0 <= y < scene.height,
                        'trigger %s outside the %dx%d scene'
                        % (SLICE_TRIGGER, scene.width, scene.height))

    def test_movement_control__a_far_point_has_no_reachable_placement(self):
        """Control: proves the trigger assertion is not vacuous."""
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        hit = nearest_placement(scene, 0, 0)
        far = hit is None or (abs(hit['x'] - 0) > REACH or abs(hit['y'] - 0) > REACH)
        self.assertTrue(far, 'a far-off point also reached a placement; '
                             'the trigger test proves nothing')

    def test_panel_attributes_nearest_rendered_person(self):
        """The speaker line names the nearest RENDERED person, by geometry.

        l93_4 has three rendered persons with display names; the trigger
        at Chernobog's feet must attribute Chernobog. A far-off point
        attributes nobody (None), proving the join observes distance.
        Speaker semantics are NOT claimed - this is the port's own
        presentation attribution.
        """
        from interaction import nearest_person
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        who = nearest_person(scene, 120 * 12, 127 * 9)
        self.assertIsNotNone(who, 'nobody near Chernobog')
        self.assertEqual(who.get('display_name'), 'Чернобог')
        self.assertIsNone(nearest_person(scene, 0, 0))

    def test_speaker_line_renders_in_panel(self):
        """compose_with_dialogue draws the speaker line when given one."""
        from input_play import compose_with_dialogue, Player, _player_sprite
        from PIL import ImageChops
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        p = Player(scene, 909, 1461)
        sprite = _player_sprite()
        box = (12, 12, 700, 150)
        a = compose_with_dialogue(scene, p, sprite, ['Строка'], 1, box,
                                  speaker='Чернобог')
        b = compose_with_dialogue(scene, p, sprite, ['Строка'], 1, box)
        diff = ImageChops.difference(a.convert('RGB'), b.convert('RGB'))
        self.assertIsNotNone(diff.getbbox(), 'speaker line changed nothing')

    def test_render_text_marks_prose_and_filters_controls(self):
        """dialogue_render: ghost .cs yields 75 lines, 1 Cyrillic prose
        ('Эдверт', tag 22); transcript brackets every tag."""
        from dialogue_render import (is_prose, load_dialogue, render_lines,
                                     render_text)
        r = load_dialogue(scripts_pak(),
                          'scripts\\dialogs\\l0.p358_good_ghost.d358.age.cs')
        lines = render_lines(r)
        self.assertEqual(len(lines), 75)
        prose = [(t, x) for t, x in lines if is_prose(x)]
        self.assertEqual(prose, [(22, 'Эдверт')])
        self.assertIn('[22] Эдверт', render_text(r))
        self.assertFalse(is_prose('LastPhrase'))
        self.assertFalse(is_prose('Kotar\\da.ogg'))

    def test_dialogue_key_resolves_known_and_rejects_ghost(self):
        """DialogueResolver: known .age key -> .cs path; ghost -> None;
        11 RS_StartDialog calls corpus-wide."""
        from dialogue_key import BS, DialogueResolver
        r = DialogueResolver(scripts_pak())
        got, how = r.resolve('scen2' + BS
                             + 'l93_4.p286_belobog.d286.age')
        self.assertTrue(got.lower().endswith('.cs'))
        self.assertTrue(how.startswith('path'))
        self.assertEqual(r.resolve('P999_NoSuchKey'), (None, None))
        self.assertEqual(len(r.keys_in(levels_pak())), 11)

if __name__ == '__main__':
    unittest.main(verbosity=2)