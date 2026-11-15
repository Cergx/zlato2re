"""RE-C247: earned Kotar farewell crosses the exact l1_3 -> L1_2 handoff."""
import io
import json
import os
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

import travel  # noqa: E402
from replay.placed_terminal import PlacedTerminalSession  # noqa: E402
from tests.test_farewell_walk_checkpoint import FROZEN_KEYS, frozen  # noqa: E402


class TestFarewellHandoff(unittest.TestCase):

    def test_joined_farewell_handoff_with_destination_source_fault_retry(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        choices = []
        boundary = {}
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
                self.bodies = []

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
                    assert 'nearest=L1_3.P1_Kotar@284,68' in seg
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
                    return 'travel l1_2 tg_exit_L1_2.scr\n'
                if self.stage == 5:
                    assert ('Refused: travel source read failed: injected '
                            'destination source failure; state unchanged.' in seg)
                    boundary['after_fault'] = frozen(session)
                    self.stage = 6
                    return 'travel l1_2 tg_exit_L1_2.scr\n'
                if self.stage == 6:
                    assert ('Travelled to l1_2 entry=L1_2_e_L1_3 x=309 y=51 '
                            'direction=3 script=tg_exit_L1_2.scr' in seg)
                    boundary['installed'] = self._inspect()
                    boundary['installed_context'] = {
                        'level': session.level,
                        'target': list(session.target),
                        'entry': dict(session.entry_point),
                        'walker': [session.walker.x, session.walker.y],
                        'start': list(session.walk_start),
                        'walker_scene_is_walk_scene': session.walker.scene
                        is session.walk_scene,
                        'new_scene': session.walk_scene
                        is not session.walk_origin_scene,
                    }
                    self.stage = 7
                    return 'go L0.P741_priest1\n'
                if self.stage == 7:
                    assert 'Arrived: speaker=L0.P741_priest1' in seg
                    assert 'nearest=L0.P741_priest1@289,59 distance=6' in seg
                    self.stage = 8
                    return 'open\n'
                if self.stage == 8:
                    assert 'Page 5224 (L0.P741_priest1)' in seg
                    assert 'Удачного пути тебе, послушник.' in seg
                    self.stage = 9
                    return self._choice(seg, 'destination')
                if self.stage == 9:
                    assert 'Closed without a page (closed_without_page)' in seg
                    boundary['destination_close'] = self._inspect()
                    self.stage = 10
                    return 'quit\n'
                raise AssertionError('driver stage overflow')

        out = io.StringIO()
        with mock.patch.object(travel, 'load_destination_scene',
                               side_effect=fail_once):
            code = session.run(stdin=Driver(out), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertEqual(restored, [True])
        self.assertEqual([(label, key) for label, _ordinal, key in choices],
                         [('farewell-1', 13649), ('farewell-2', 15021),
                          ('farewell-3', 13699), ('destination', 568)])
        self.assertEqual(set(boundary['earned_frozen']), FROZEN_KEYS)
        self.assertEqual(boundary['earned_frozen'], boundary['after_fault'])
        progress_keys = ('committed_overrides', 'quest_requests', 'current_owner',
                         'calculated_diary', 'calculated_diary_rows')
        earned = {key: boundary['earned'][key] for key in progress_keys}
        installed = {key: boundary['installed'][key] for key in progress_keys}
        destination = {key: boundary['destination_close'][key]
                       for key in progress_keys}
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
        installed_context = boundary['installed_context']
        self.assertEqual(installed_context['level'], 'l1_2')
        self.assertEqual(installed_context['target'], [309, 51])
        self.assertEqual(installed_context['entry']['name'], 'L1_2_e_L1_3')
        self.assertEqual(installed_context['entry']['x'], 309)
        self.assertEqual(installed_context['entry']['y'], 51)
        self.assertEqual(installed_context['entry']['direction'], 3)
        self.assertEqual(installed_context['walker'], [3714, 463])
        self.assertEqual(installed_context['start'], [3354, 643])
        self.assertTrue(installed_context['walker_scene_is_walk_scene'])
        self.assertTrue(installed_context['new_scene'])
        self.assertEqual(session.level, 'l1_2')
        self.assertEqual(session.entry_point['name'], 'L1_2_e_L1_3')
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

    def test_travel_requires_exact_script_and_retains_state_on_unknown_edge(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.walk_open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        before = frozen(session)
        with self.assertRaisesRegex(Exception,
                                    'no packaged outgoing script wrong.scr '
                                    'from l1_3'):
            session.walk_travel('l1_2', 'wrong.scr')
        self.assertEqual(frozen(session), before)
        # The actual edge is the one and only outgoing l1_3 edge.
        entry = session.walk_travel('l1_2', 'tg_exit_L1_2.scr')
        self.assertEqual(entry['name'], 'L1_2_e_L1_3')
        self.assertEqual(entry['x'], 309)
        self.assertEqual(entry['y'], 51)
        self.assertEqual(entry['direction'], 3)


if __name__ == '__main__':
    unittest.main()
