"""RE-C249: explicit PORT_ONLY point-selected source exit."""
import io
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

import travel  # noqa: E402
from replay.placed_terminal import (PlacedTerminalSession,  # noqa: E402
                                    PlacedSessionRefused)
from tests.test_farewell_walk_checkpoint import FROZEN_KEYS, frozen  # noqa: E402

PROGRESS_KEYS = ('committed_overrides', 'quest_requests', 'current_owner',
                 'calculated_diary', 'calculated_diary_rows')


class TestExitPoint(unittest.TestCase):

    def test_edges_active_transparent_outside_without_state_change(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        before = frozen(session)
        cases = [
            ((-1, 2935), 'boundary'),
            ((71, 2935), 'boundary'),
            ((28, 2933), 'boundary'),
            ((28, 3030), 'boundary'),
            ((28, 2935), 'hit'),
            ((0, 2935), 'transparent'),
            ((100, 2935), 'outside'),
        ]
        for point, expected in cases:
            hit = session.exit_point('tg_exit_L1_2.scr', *point)
            self.assertEqual(hit['status'], expected, point)
            self.assertEqual(hit['point'], list(point))
            self.assertEqual(hit['domain']['rectangle'], [-1, 2933, 72, 97])
            self.assertEqual(hit['domain']['active_pixels'], 4565)
            self.assertEqual(hit['domain']['active_bbox'], [0, 2935, 69, 3027])
            self.assertEqual(hit['domain']['point_space'], 'client-map-pixel')
        self.assertEqual(
            session.exit_point('tg_exit_L1_2.scr', 28, 2935)['pixel_index'], 61)
        self.assertEqual(
            session.exit_point('tg_exit_L1_2.scr', 0, 2935)['pixel_index'], -1)
        with self.assertRaisesRegex(
                PlacedSessionRefused, r'expected one packaged outgoing exit script'):
            session.exit_point('wrong.scr', 28, 2935)
        self.assertEqual(set(before), FROZEN_KEYS)
        self.assertEqual(frozen(session), before)
        self.assertEqual(session.level, 'l1_3')

    def test_joined_readout_selected_fault_retry_and_priest_continuation(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        choices = []
        boundary = {}
        selected_points = []
        fault = {'armed': True}
        original_scene = travel.load_destination_scene
        restored = []

        def fail_once(*args, **kwargs):
            if fault['armed']:
                fault['armed'] = False
                travel.load_destination_scene = original_scene
                restored.append(travel.load_destination_scene is original_scene)
                raise OSError('injected destination source failure')
            return original_scene(*args, **kwargs)

        class Driver:
            def __init__(self, out):
                self.out = out
                self.stage = 0
                self.mark = 0
                self.point = None

            def _take(self, text):
                segment = text[self.mark:]
                self.mark = len(text)
                return segment

            @staticmethod
            def _inspect():
                buf = io.StringIO()
                session.print_inspect(buf)
                return json.loads(buf.getvalue())

            def _choice(self, segment, label):
                line = [row for row in segment.splitlines()
                        if row.startswith('Choices:')][-1]
                ordinal, key = re.findall(r'choose (\d+)=(\d+)', line)[0]
                choices.append((label, ordinal, int(key)))
                return 'choose %s\n' % ordinal

            def readline(self):
                seg = self._take(self.out.getvalue())
                if self.stage == 0:
                    self.stage = 1
                    return 'open\n'
                if self.stage == 1:
                    assert 'Page 16546' in seg
                    self.stage = 2
                    return self._choice(seg, 'farewell-1')
                if self.stage == 2:
                    assert 'Page 12711' in seg
                    self.stage = 3
                    return self._choice(seg, 'farewell-2')
                if self.stage == 3:
                    assert 'Page 15151' in seg
                    self.stage = 4
                    return self._choice(seg, 'farewell-3')
                if self.stage == 4:
                    assert 'Closed the conversation' in seg
                    boundary['earned'] = self._inspect()
                    boundary['earned_frozen'] = frozen(session)
                    self.stage = 5
                    return 'exit-point tg_exit_L1_2.scr 28 2935\n'
                if self.stage == 5:
                    self.assert_readout(seg)
                    self.point = selected_points[-1]
                    boundary['readout_frozen'] = frozen(session)
                    self.stage = 6
                    return 'exit-select tg_exit_L1_2.scr %d %d\n' % self.point
                if self.stage == 6:
                    assert ('Refused: exit-select source/preparation failed: '
                            'injected destination source failure; state '
                            'unchanged.' in seg)
                    self.assert_readout_after_fault()
                    boundary['after_fault'] = frozen(session)
                    self.stage = 7
                    return 'exit-select tg_exit_L1_2.scr %d %d\n' % self.point
                if self.stage == 7:
                    assert ('Exit point selected: script=tg_exit_L1_2.scr '
                            'resource=levels\\pack\\l1_3\\bitmaps\\triggers\\'
                            'trigger_11.csx point=[28, 2935] local=[29, 2] '
                            'pixel=61 target=L1_2 entry=L1_2_e_L1_3' in seg)
                    assert ('Exit handoff: L1_2 entry=L1_2_e_L1_3 x=309 y=51 '
                            'direction=3' in seg)
                    boundary['installed'] = self._inspect()
                    boundary['installed_context'] = {
                        'level': session.level,
                        'target': list(session.target),
                        'entry': dict(session.entry_point),
                        'walker': [session.walker.x, session.walker.y],
                        'new_scene': session.walk_scene
                        is not session.walk_origin_scene,
                    }
                    self.stage = 8
                    return 'go L0.P741_priest1\n'
                if self.stage == 8:
                    assert 'Arrived: speaker=L0.P741_priest1' in seg
                    assert 'nearest=L0.P741_priest1@289,59 distance=6' in seg
                    self.stage = 9
                    return 'open\n'
                if self.stage == 9:
                    assert 'Page 5224 (L0.P741_priest1)' in seg
                    assert 'Удачного пути тебе, послушник.' in seg
                    self.stage = 10
                    return self._choice(seg, 'destination')
                if self.stage == 10:
                    assert 'Closed without a page (closed_without_page)' in seg
                    boundary['destination_close'] = self._inspect()
                    self.stage = 11
                    return 'quit\n'
                raise AssertionError('driver stage overflow')

            @staticmethod
            def assert_readout(segment):
                line = [row for row in segment.splitlines()
                        if row.startswith('Exit point:')][-1]
                x, y = re.findall(r'point=\[(-?\d+), (-?\d+)\]', line)[0]
                assert line.index('status=hit') >= 0
                assert 'pixel=61' in line
                selected_points.append((int(x), int(y)))

            @staticmethod
            def assert_readout_after_fault():
                boundary['after_fault_query'] = frozen(session)

        out = io.StringIO()
        with mock.patch.object(travel, 'load_destination_scene',
                               side_effect=fail_once):
            code = session.run(stdin=Driver(out), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertEqual(restored, [True])
        self.assertEqual(selected_points, [(28, 2935)])
        self.assertEqual([(label, key) for label, _ordinal, key in choices],
                         [('farewell-1', 13649), ('farewell-2', 15021),
                          ('farewell-3', 13699), ('destination', 568)])
        self.assertEqual(set(boundary['earned_frozen']), FROZEN_KEYS)
        self.assertEqual(boundary['earned_frozen'], boundary['readout_frozen'])
        self.assertEqual(boundary['readout_frozen'], boundary['after_fault'])
        earned = {key: boundary['earned'][key] for key in PROGRESS_KEYS}
        installed = {key: boundary['installed'][key] for key in PROGRESS_KEYS}
        destination = {key: boundary['destination_close'][key]
                       for key in PROGRESS_KEYS}
        self.assertEqual(installed, earned)
        self.assertEqual(destination, earned)
        self.assertEqual(earned['committed_overrides'], {
            'Kotar_povtor': 1.0, 'L1_Svetlograd_s1_MainQuest': 1.0})
        self.assertEqual(earned['quest_requests'], [
            {'command_id': 117440516, 'reference': 'road'},
            {'command_id': 117440513, 'reference': 'road',
             'stage_reference': 'road_1'}])
        self.assertEqual([(item['kind_u32'], item['item_reference'],
                           item['amount'])
                          for item in earned['current_owner']['items']],
                         [(18, 812, 1000), (25, 1019, 1)])
        self.assertEqual(earned['calculated_diary']['pending'], [])
        self.assertEqual(earned['calculated_diary']['roots'], [{
            'key': 482, 'value_word': 0, 'flag_word': 1, 'selector': 255,
            'date_words': [1124, 5, 11], 'children': [483],
            'completed_children': [], 'end_date_words': None}])
        self.assertEqual(earned['calculated_diary_rows'], [{
            'key': 482, 'title': 'Дорога в Марвию',
            'descriptions': [
                'Шурба-Хал живет в Марвии. Чтобы попасть в Марвию, '
                'необходимо узнать, где находятся ворота, которые туда ведут. '],
            'partition_word': 0, 'date_text': '11.05.1124'}])
        self.assertEqual(boundary['installed_context']['level'], 'l1_2')
        self.assertEqual(boundary['installed_context']['target'], [309, 51])
        self.assertEqual(boundary['installed_context']['entry']['name'],
                         'L1_2_e_L1_3')
        self.assertEqual(boundary['installed_context']['entry']['x'], 309)
        self.assertEqual(boundary['installed_context']['entry']['y'], 51)
        self.assertEqual(boundary['installed_context']['entry']['direction'], 3)
        self.assertEqual(boundary['installed_context']['walker'], [3714, 463])
        self.assertTrue(boundary['installed_context']['new_scene'])
        self.assertEqual(session.level, 'l1_2')
        self.assertEqual((session.walker.x, session.walker.y), (3546, 487))
        self.assertEqual(session.committed, {
            'Kotar_povtor': 1.0, 'L1_Svetlograd_s1_MainQuest': 1.0})
        self.assertEqual(len(session.quest_requests), 2)
        self.assertEqual(len(session.calculated_diary.roots), 1)
        self.assertEqual(
            [(item.kind, item.item_reference, item.amount)
             for item in session.hero_owner.current_owner.items],
            [(18, 812, 1000), (25, 1019, 1)])
        self.assertIsNone(session.view)
        self.assertNotIn('Traceback', text)

    def test_named_open_page_wrong_source_outside_and_masked_refusals(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.walk_open()
        page_open = frozen(session)
        stages = {}

        class Driver:
            stage = 0

            def readline(self):
                if self.stage == 0:
                    stages['page'] = frozen(session)
                    self.stage = 1
                    return 'exit-select tg_exit_L1_2.scr 28 2935\n'
                if self.stage == 1:
                    stages['after_page_refusal'] = frozen(session)
                    self.stage = 2
                    return 'dismiss\n'
                if self.stage == 2:
                    stages['closed'] = frozen(session)
                    self.stage = 3
                    return 'exit-select wrong.scr 28 2935\n'
                if self.stage == 3:
                    stages['after_wrong'] = frozen(session)
                    self.stage = 4
                    return 'exit-select tg_exit_L1_2.scr 100 2935\n'
                if self.stage == 4:
                    stages['after_outside'] = frozen(session)
                    self.stage = 5
                    return 'exit-select tg_exit_L1_2.scr 0 2935\n'
                if self.stage == 5:
                    stages['after_masked'] = frozen(session)
                    self.stage = 6
                    return 'exit-select tg_exit_L1_2.scr 28 2933\n'
                if self.stage == 6:
                    stages['after_boundary'] = frozen(session)
                    self.stage = 7
                    return 'quit\n'
                raise AssertionError('driver stage overflow')

        out = io.StringIO()
        code = session.run(stdin=Driver(), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn('Refused: cannot select an exit while a page is open; '
                      'dismiss it first; state unchanged.', text)
        self.assertIn('Refused: expected one packaged outgoing exit script '
                      "'wrong.scr' from l1_3, found 0; state unchanged.", text)
        self.assertIn('Refused: source point [100, 2935] on tg_exit_L1_2.scr '
                      'is outside, not an active mask pixel; no handoff; '
                      'state unchanged.', text)
        self.assertIn('Refused: source point [0, 2935] on tg_exit_L1_2.scr is '
                      'transparent, not an active mask pixel; no handoff; '
                      'state unchanged.', text)
        self.assertIn('Refused: source point [28, 2933] on tg_exit_L1_2.scr '
                      'is boundary, not an active mask pixel; no handoff; '
                      'state unchanged.', text)
        self.assertEqual(set(page_open), FROZEN_KEYS)
        self.assertEqual(stages['page'], page_open)
        self.assertEqual(stages['after_page_refusal'], page_open)
        self.assertEqual(stages['closed'], stages['after_wrong'])
        self.assertEqual(stages['closed'], stages['after_outside'])
        self.assertEqual(stages['closed'], stages['after_masked'])
        self.assertEqual(stages['closed'], stages['after_boundary'])
        self.assertEqual(session.level, 'l1_3')
        self.assertEqual((session.walker.x, session.walker.y), (3354, 643))
        self.assertNotIn('Traceback', text)


if __name__ == '__main__':
    unittest.main()
