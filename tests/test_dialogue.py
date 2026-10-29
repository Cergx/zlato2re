"""PORT_ONLY text-candidate and placement-helper contracts.

These tests pin the existing resource/parser outputs used by the port viewer.
They do not assert native speech, speaker assignment, proximity behavior,
placement-to-text linkage, or dialogue-VM parity.

Shapes established by probing the real API:
  dialogue_for_level(pak, level) -> level-wide text candidates (names may pass)
  nearest_placement(scene, x, y) -> nearest port placement within heuristic reach
  level_persons(pak, level) -> person-script paths in scripts.pak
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
from interaction import (dialogue_for_level, level_persons,
                         nearest_placement, REACH,
                         captured_reply_transition)

SLICE_LEVEL = 'l93_4'
SLICE_PERSONS = 4
SLICE_TEXT_CANDIDATES = 4
SLICE_PLACEMENT_POINT = (909, 1461)
# Recorded level-wide strings; this tuple is not a native speaker/dialogue map.
SLICE_TEXT = ('Велес', 'Кронер', 'Белобог',
              'Призрак Верховного Жреца Котара')


def scripts_pak():
    # scripts.pak, NOT levels.pak - probed, levels.pak gives 0 for l93_4.
    return Pak(os.path.join(BASE, 'scripts.pak'))


def levels_pak():
    return Pak(os.path.join(BASE, 'levels.pak'))


class TestDialogueSurface(unittest.TestCase):

    def test_slice_level_has_the_recorded_text_candidate_surface(self):
        sp = scripts_pak()
        persons = level_persons(sp, SLICE_LEVEL)
        candidates = dialogue_for_level(sp, SLICE_LEVEL)
        self.assertEqual(len(persons), SLICE_PERSONS,
                         'person count for %s changed' % SLICE_LEVEL)
        self.assertEqual(len(candidates), SLICE_TEXT_CANDIDATES,
                         'text-candidate count for %s changed' % SLICE_LEVEL)

    def test_text_candidates_are_resolved_names_not_placeholders(self):
        candidates = dialogue_for_level(scripts_pak(), SLICE_LEVEL)
        self.assertEqual(len(candidates), SLICE_TEXT_CANDIDATES)
        self.assertEqual(tuple(candidates), SLICE_TEXT,
                         'level text candidates for %s changed' % SLICE_LEVEL)
        for i, text in enumerate(candidates):
            self.assertTrue(text.strip(), 'candidate %d is empty' % i)
            self.assertTrue(any('А' <= c <= 'я' or c == 'Ё' for c in text),
                            'candidate %d is not resolved Cyrillic: %r'
                            % (i, text))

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

    def test_port_candidate_point_resolves_to_a_real_placement(self):
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        hit = nearest_placement(scene, *SLICE_PLACEMENT_POINT)
        self.assertIsNotNone(hit, 'no port placement near %s'
                             % (SLICE_PLACEMENT_POINT,))
        self.assertIn('x', hit)
        self.assertLessEqual(abs(hit['x'] - SLICE_PLACEMENT_POINT[0]), REACH)
        self.assertLessEqual(abs(hit['y'] - SLICE_PLACEMENT_POINT[1]), REACH)

    def test_port_candidate_point_lies_inside_scene_bounds(self):
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        x, y = SLICE_PLACEMENT_POINT
        self.assertTrue(0 <= x < scene.width and 0 <= y < scene.height,
                        'point %s outside the %dx%d scene'
                        % (SLICE_PLACEMENT_POINT, scene.width, scene.height))

    def test_port_far_point_has_no_reachable_placement_candidate(self):
        """Control: the port helper finds no placement at a distant point."""
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        hit = nearest_placement(scene, 0, 0)
        far = hit is None or (abs(hit['x']) > REACH or abs(hit['y']) > REACH)
        self.assertTrue(far, 'distant point unexpectedly has a port candidate')

    def test_port_panel_name_label_uses_nearest_person_geometry(self):
        """The optional presentation label is the nearest rendered name only.

        l93_4's nearest rendered person at this coordinate is Chernobog, but
        the test makes no native speaker-attribution claim.
        """
        from interaction import nearest_person
        scene = load_scene(levels_pak(), SLICE_LEVEL, levels_pak())
        who = nearest_person(scene, 120 * 12, 127 * 9)
        self.assertIsNotNone(who, 'no rendered person near the test point')
        self.assertEqual(who.get('display_name'), 'Чернобог')
        self.assertIsNone(nearest_person(scene, 0, 0))

    def test_optional_name_label_renders_in_port_panel(self):
        """The port renderer draws its optional name label; semantics are unknown."""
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
        self.assertIsNotNone(diff.getbbox(), 'name label changed nothing')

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

    def test_native_kotar_capture_edges_remain_constrained(self):
        from input_play import _observed_kotar_pages
        import json
        pages = _observed_kotar_pages(
            levels_pak(), Pak(os.path.join(BASE, 'sdb.pak')), 'l1_3')
        self.assertEqual(len(pages), 4)
        # This helper describes verified capture links, not the viewer's
        # selected-reply implementation. The viewer calculates stage-1 choices.
        self.assertEqual(pages[0]['selected_reply_key'], '0x3551')
        self.assertEqual(
            captured_reply_transition(pages, 0), (1, 'Я слушаю.'))
        self.assertEqual(pages[1]['selected_reply_key'], '0x31ad')
        self.assertEqual(
            captured_reply_transition(
                pages, 1), (2, 'Да, конечно. Продолжайте, учитель.'))

        # An unselected stage-1 alternative cannot be advanced when its
        # captured transition verification is ablated.
        changed = [dict(page) for page in pages]
        changed[1]['selection_transition_verified'] = False
        self.assertIsNone(captured_reply_transition(changed, 1))

        self.assertEqual(pages[2]['keys'], [0x31b3, 0x31b4])
        self.assertEqual(captured_reply_transition(pages, 2),
                         (3, 'И я - один из этих трех да?'))
        self.assertEqual(pages[3]['keys'], [0x52, 0x31b7, 0x3aad])
        self.assertIn('Нет. Ими стали Сигер', pages[3]['lines'][0])
        self.assertIn('тебя, Вертас', pages[3]['lines'][0])
        self.assertNotIn('%%HeroName', pages[3]['lines'][0])
        self.assertEqual(pages[3]['lines'][1:], [
            'Меня?! Но почему меня?',
            'Мне все это не очень интересно. Лучше сразу скажите, зачем вызывали.',
        ])
        self.assertIsNone(captured_reply_transition(pages, 3))
        self.assertNotIn(0x3aad, pages[2]['keys'])
        self.assertEqual(pages[3]['keys'][1:], [0x31b7, 0x3aad])

        for mutation in ('selected_reply_key', 'destination', 'verification'):
            changed = [dict(page) for page in pages]
            if mutation == 'selected_reply_key':
                changed[2]['selected_reply_key'] = '0x3aad'
            elif mutation == 'destination':
                changed[3]['keys'] = [0xdead]
            else:
                changed[2]['selection_transition_verified'] = False
            with self.subTest(mutation=mutation):
                self.assertIsNone(captured_reply_transition(changed, 2))

        changed = [dict(page) for page in pages]
        changed[0]['selection_transition_verified'] = False
        self.assertIsNone(captured_reply_transition(changed, 0))

    def test_stage2_capture_rejects_altered_record_or_unassociated_hits(self):
        import copy
        import json
        from input_play import _validated_stage2_capture
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'kotar-stage2-selection.json'), encoding='utf-8') as stream:
            capture = json.load(stream)
        for mutation in ('reply', 'record', 'time', 'site', 'failed-branch'):
            changed = copy.deepcopy(capture)
            if mutation == 'reply':
                changed['record']['selected_reply_key'] = '0x3aad'
            elif mutation == 'record':
                changed['next_record']['record_prefix_hex'] = (
                    '04000000adde0000020000000200000010000000')
            elif mutation == 'time':
                changed['post_record_hits'][0]['utc'] = changed['selection_utc']
            elif mutation == 'site':
                changed['post_record_hits'][0]['address'] = '0xdead'
            else:
                changed['run_id'] = '20261009T054750Z-kotar-stage2-select-31b4'
            with self.subTest(mutation=mutation):
                with self.assertRaises(ValueError):
                    _validated_stage2_capture(changed)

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

    def test_fitted_initial_kotar_phrase_uses_the_full_tight_frame(self):
        from PIL import Image, ImageChops, ImageDraw
        from input_play import _observed_kotar_pages, _wrap_dialogue, overlay_dialogue
        from ui_font import ui_font

        pages = _observed_kotar_pages(
            levels_pak(), Pak(os.path.join(BASE, 'sdb.pak')), 'l1_3')
        page = pages[0]
        self.assertEqual(page['keys'], [0x40A2, 0x3551])
        self.assertEqual(page['speaker'], 'Верховный Жрец Котар')
        size = (242, 182)
        font = ui_font()
        background = (32, 64, 96)
        wrapped = _wrap_dialogue(page['lines'][:1], font, size[0] - 36)
        self.assertEqual(len(wrapped), 6)
        self.assertTrue(wrapped[-1].endswith('жизнь.'))

        rendered = overlay_dialogue(
            Image.new('RGB', size, background), page['lines'][:1],
            speaker=page['speaker'], fit_to_content=True)
        panel = (8, 0, size[0] - 8, size[1])
        untexted_panel = Image.new('RGB', size, background)
        ImageDraw.Draw(untexted_panel).rectangle(
            list(panel), fill=(8, 8, 16), outline=(210, 180, 90))
        for index in range(len(wrapped)):
            y = 32 + index * 24
            line_box = (18, y, size[0] - 8, y + 22)
            self.assertIsNotNone(
                ImageChops.difference(
                    rendered.crop(line_box),
                    untexted_panel.crop(line_box)).getbbox(),
                'source phrase line %d was not rendered' % (index + 1))

        marker = 'жизнь.'
        final_line = wrapped[-1]
        marker_x = 18 + int(font.getlength(final_line[:-len(marker)]))
        marker_y = 32 + 24 * (len(wrapped) - 1)
        marker_box = (
            marker_x - 1, marker_y,
            marker_x + int(font.getlength(marker)) + 3,
            marker_y + 22)
        self.assertIsNotNone(
            ImageChops.difference(
                rendered.crop(marker_box),
                untexted_panel.crop(marker_box)).getbbox(),
            'the final source-backed word was clipped')
        with self.assertRaises(ValueError):
            overlay_dialogue(
                Image.new('RGB', size, background),
                ['слово ' * 2000], fit_to_content=True)
if __name__ == '__main__':
    unittest.main(verbosity=2)