"""RE-C250: ordinary walk exits advertise a mask-derived source command."""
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
from replay.placed_terminal import PlacedTerminalSession  # noqa: E402
from tests.test_farewell_walk_checkpoint import FROZEN_KEYS, frozen  # noqa: E402

PROGRESS_KEYS = ('committed_overrides', 'quest_requests', 'current_owner',
                 'calculated_diary', 'calculated_diary_rows')


class TestExitDiscovery(unittest.TestCase):

    def test_walk_exits_publish_actual_active_point_and_command_read_only(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        before = frozen(session)
        listing = io.StringIO()
        session.print_exits(listing)
        text = listing.getvalue()
        self.assertIn('Exits from l1_3 (packaged WD_LoadArea; PORT_ONLY walk '
                      'point selection):', text)
        commands = [line.strip() for line in text.splitlines()
                    if line.strip().startswith('exit-select ')]
        self.assertEqual(commands, ['exit-select tg_exit_L1_2.scr 28 2935'])
        self.assertIn('point=[28, 2935] resource=levels\\pack\\l1_3\\bitmaps'
                      '\\triggers\\trigger_11.csx rectangle=[-1, 2933, 72, 97] '
                      'key=0 active=4565 entry=L1_2_e_L1_3 direction=3 '
                      'target=L1_2', text)
        self.assertIn('PORT_ONLY strict-interior/fill-key policy, not native '
                      'hover', text)
        self.assertNotIn('  travel ', text)
        self.assertEqual(set(before), FROZEN_KEYS)
        self.assertEqual(frozen(session), before)

    def test_walk_exits_distinguish_supported_and_diagnostic_edges(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        before = frozen(session)
        listing = io.StringIO()
        session.print_exits(listing)
        text = listing.getvalue()
        self.assertIn('exit-select tg_exit_L10_2.scr 2880 262', text)
        self.assertIn('target=L10_2; PORT_ONLY strict-interior/fill-key policy',
                      text)
        self.assertIn('exit-select tg_exit_L10_5.scr 0 1079', text)
        self.assertIn('target=L10_5; PORT_ONLY strict-interior/fill-key policy',
                      text)
        # RL_24 was admitted as a walk edge (commit abf38dd81) and its
        # packaged entry exists, so it lists as a supported exit-select;
        # a 181-level scan found no entry-unavailable edge in the
        # current packaged corpus, so l10_1 asserts none appear here.
        self.assertIn('exit-select tg_exit_RL_24.scr 2765 1897', text)
        self.assertNotIn('(entry unavailable; no executable command)', text)
        self.assertNotIn('  travel ', text)
        self.assertEqual(frozen(session), before)

    def test_ordinary_discovery_fault_retry_selection_speaker_and_priest(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        choices = []
        boundary = {}
        commands = {}
        fault = {'armed': True}
        original_domain = travel.native_trigger_domain
        restored = []

        def fail_once(*args, **kwargs):
            if fault['armed']:
                fault['armed'] = False
                travel.native_trigger_domain = original_domain
                restored.append(travel.native_trigger_domain is original_domain)
                raise OSError('injected mask source failure')
            return original_domain(*args, **kwargs)

        class Driver:
            def __init__(self, out):
                self.out = out
                self.stage = 0
                self.mark = 0
                self.exit_command = None
                self.exit_point = None
                self.speaker = None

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
                    return 'exits\n'
                if self.stage == 5:
                    assert ('Refused: exit source read failed: injected mask '
                            'source failure; state unchanged.' in seg)
                    assert 'Exits from l1_3' not in seg
                    assert 'exit-select ' not in seg
                    boundary['after_fault'] = frozen(session)
                    self.stage = 6
                    return 'exits\n'
                if self.stage == 6:
                    self.take_listing(seg)
                    boundary['after_listing'] = frozen(session)
                    self.stage = 7
                    return 'exit-point %s %d %d\n' % (
                        self.exit_command[1], *self.exit_point)
                if self.stage == 7:
                    assert ('Exit point: script=tg_exit_L1_2.scr resource='
                            'levels\\pack\\l1_3\\bitmaps\\triggers\\'
                            'trigger_11.csx point=[28, 2935] local=[29, 2] '
                            'status=hit pixel=61 active=4565 ' in seg)
                    boundary['after_query'] = frozen(session)
                    self.stage = 8
                    return 'exit-select %s %d %d\n' % (
                        self.exit_command[1], *self.exit_point)
                if self.stage == 8:
                    assert ('Exit point selected: script=tg_exit_L1_2.scr '
                            'resource=levels\\pack\\l1_3\\bitmaps\\'
                            'triggers\\trigger_11.csx point=[28, 2935] '
                            'local=[29, 2] pixel=61 target=L1_2 '
                            'entry=L1_2_e_L1_3' in seg)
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
                    self.stage = 9
                    return 'speakers\n'
                if self.stage == 9:
                    self.take_speaker(seg)
                    self.stage = 10
                    return 'go %s\n' % self.speaker
                if self.stage == 10:
                    assert ('Arrived: speaker=%s' % self.speaker) in seg
                    self.stage = 11
                    return 'open\n'
                if self.stage == 11:
                    assert 'Page 5224 (L0.P741_priest1)' in seg
                    assert 'Удачного пути тебе, послушник.' in seg
                    self.stage = 12
                    return self._choice(seg, 'destination')
                if self.stage == 12:
                    assert 'Closed without a page (closed_without_page)' in seg
                    boundary['destination_close'] = self._inspect()
                    self.stage = 13
                    return 'quit\n'
                raise AssertionError('driver stage overflow')

            def take_listing(self, segment):
                commands['listing'] = segment
                line = next(row.strip() for row in segment.splitlines()
                            if row.strip().startswith('exit-select '))
                parts = line.split()
                self.assertEqual if False else None
                assert parts[0] == 'exit-select' and len(parts) == 4, line
                self.exit_command = parts[:2]
                self.exit_point = (int(parts[2]), int(parts[3]))
                assert self.exit_point == (28, 2935)
                commands['exit'] = line

            def take_speaker(self, segment):
                commands['speakers'] = segment
                line = next(row.strip() for row in segment.splitlines()
                            if 'person=L0.P741_priest1' in row)
                self.speaker = re.findall(r'select=speaker (\S+)', line)[0]
                assert self.speaker == 'L0.P741_priest1'

        out = io.StringIO()
        with mock.patch.object(travel, 'native_trigger_domain',
                               side_effect=fail_once):
            code = session.run(stdin=Driver(out), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertEqual(restored, [True])
        self.assertEqual(commands['exit'],
                         'exit-select tg_exit_L1_2.scr 28 2935')
        self.assertEqual([(label, key) for label, _ordinal, key in choices],
                         [('farewell-1', 13649), ('farewell-2', 15021),
                          ('farewell-3', 13699), ('destination', 568)])
        self.assertEqual(set(boundary['earned_frozen']), FROZEN_KEYS)
        self.assertEqual(boundary['earned_frozen'], boundary['after_fault'])
        self.assertEqual(boundary['after_fault'], boundary['after_listing'])
        self.assertEqual(boundary['after_listing'], boundary['after_query'])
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


if __name__ == '__main__':
    unittest.main()
