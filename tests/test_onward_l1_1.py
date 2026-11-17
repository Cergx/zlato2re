"""RE-C252: one authored L1_2 onward handoff to L1_1 and its interaction."""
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


def inspect(session):
    buf = io.StringIO()
    session.print_inspect(buf)
    return json.loads(buf.getvalue())


class OnwardDriver:
    def __init__(self, out, fault):
        self.out = out
        self.fault = fault
        self.stage = 0
        self.mark = 0
        self.choices = []
        self.boundary = {}
        self.exit_command = None
        self.exit_point = None
        self.speaker = None

    def _take(self):
        text = self.out.getvalue()
        segment = text[self.mark:]
        self.mark = len(text)
        return segment

    def _choice(self, segment, label):
        line = [row for row in segment.splitlines()
                if row.startswith('Choices:')][-1]
        ordinal, key = re.findall(r'choose (\d+)=(\d+)', line)[0]
        self.choices.append((label, ordinal, int(key)))
        return 'choose %s\n' % ordinal

    def _exit(self, segment, expected_script):
        line = next(row.strip() for row in segment.splitlines()
                    if row.strip().startswith('exit-select ')
                    and row.split()[1] == expected_script)
        parts = line.split()
        assert parts[0] == 'exit-select' and len(parts) == 4, line
        assert parts[1] == expected_script, line
        self.exit_command = parts
        self.exit_point = (int(parts[2]), int(parts[3]))
        return line

    def readline(self):
        session = self.session
        seg = self._take()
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
            self.boundary['earned'] = inspect(session)
            self.stage = 5
            return 'exits\n'
        if self.stage == 5:
            line = self._exit(seg, 'tg_exit_L1_2.scr')
            assert self.exit_point == (28, 2935), line
            self.boundary['first_exit'] = line
            self.stage = 6
            return line + '\n'
        if self.stage == 6:
            assert 'Exit handoff: L1_2 entry=L1_2_e_L1_3' in seg
            self.stage = 7
            return 'speakers\n'
        if self.stage == 7:
            line = next(row for row in seg.splitlines()
                        if 'person=L0.P741_priest1' in row)
            self.speaker = re.search(r'select=speaker (\S+)', line).group(1)
            self.stage = 8
            return 'go %s\n' % self.speaker
        if self.stage == 8:
            self.stage = 9
            return 'open\n'
        if self.stage == 9:
            assert 'Page 5224' in seg
            self.stage = 10
            return self._choice(seg, 'priest')
        if self.stage == 10:
            assert 'Closed without a page' in seg
            self.boundary['after_priest'] = inspect(session)
            self.stage = 11
            return 'exits\n'
        if self.stage == 11:
            line = self._exit(seg, 'tg_exit_L1_1.scr')
            assert self.exit_point == (4028, 2645), line
            self.boundary['onward_exit'] = line
            self.stage = 12
            self.fault['armed'] = True
            return 'exit-point tg_exit_L1_1.scr %d %d\n' % self.exit_point
        if self.stage == 12:
            assert ('Exit point: script=tg_exit_L1_1.scr resource=levels\\pack'
                    '\\l1_2\\bitmaps\\triggers\\trigger_51.csx point=[4028, '
                    '2645] local=[415, 9] status=hit' in seg)
            self.boundary['after_point'] = frozen(session)
            self.stage = 13
            return 'exit-select tg_exit_L1_1.scr %d %d\n' % self.exit_point
        if self.stage == 13:
            assert ('Refused: exit-select source/preparation failed: injected '
                    'onward scene failure; state unchanged.' in seg)
            self.boundary['after_fault'] = frozen(session)
            self.stage = 14
            return 'exit-select tg_exit_L1_1.scr %d %d\n' % self.exit_point
        if self.stage == 14:
            assert ('Exit point selected: script=tg_exit_L1_1.scr resource='
                    'levels\\pack\\l1_2\\bitmaps\\triggers\\trigger_51.csx '
                    'point=[4028, 2645] local=[415, 9] pixel=' in seg)
            assert 'Exit handoff: L1_1 entry=L1_1_e_L1_2 x=36 y=60 direction=5' in seg
            self.boundary['installed'] = inspect(session)
            self.boundary['installed_context'] = {
                'level': session.level,
                'target': list(session.target),
                'entry': dict(session.entry_point),
                'walker': [session.walker.x, session.walker.y],
                'new_scene': session.walk_scene
                is not session.walk_origin_scene,
            }
            self.stage = 15
            return 'speakers\n'
        if self.stage == 15:
            line = next(row for row in seg.splitlines()
                        if 'person=L1_1.P389_Crying_Guardian' in row)
            self.speaker = re.search(r'select=speaker (\S+)', line).group(1)
            assert self.speaker == 'L1_1.P389_Crying_Guardian'
            self.stage = 16
            return 'go %s\n' % self.speaker
        if self.stage == 16:
            assert 'Arrived: speaker=L1_1.P389_Crying_Guardian' in seg
            self.stage = 17
            return 'open\n'
        if self.stage == 17:
            assert 'Page 2237 (L1_1.P389_Crying_Guardian)' in seg
            self.stage = 18
            return self._choice(seg, 'guardian')
        if self.stage == 18:
            assert 'Closed the conversation' in seg
            assert 'committed CryindgGuard_povtor=3' in seg
            self.boundary['guardian_close'] = inspect(session)
            self.stage = 19
            return 'restart\n'
        if self.stage == 19:
            assert ('Restarted at the declared outside walk start; no page '
                    'was published' in seg)
            self.boundary['restart'] = inspect(session)
            self.stage = 20
            return 'open\n'
        if self.stage == 20:
            assert 'Page 16546' in seg
            assert 'choose 1=13649' in seg
            self.boundary['fresh_kotar'] = True
            self.stage = 21
            return 'quit\n'
        raise AssertionError('onward stage overflow')


class TestOnwardL1_1(unittest.TestCase):

    def test_earned_l1_2_onward_guardian_fault_retry_and_restart(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        domain = travel.native_trigger_domain(
            session.levels, 'l1_2', 'tg_exit_L1_1.scr')
        self.assertEqual(domain['stored_origin'], [3613, 2636])
        self.assertEqual(domain['rectangle'], [3613, 2636, 420, 309])
        self.assertEqual(domain['representative_point'], [4028, 2645])
        self.assertEqual(domain['active_pixels'], 78285)
        fault = {'armed': False}
        restored = []
        real_scene = travel.load_destination_scene

        def fail_once(*args, **kwargs):
            if fault['armed']:
                fault['armed'] = False
                travel.load_destination_scene = real_scene
                restored.append(travel.load_destination_scene is real_scene)
                raise OSError('injected onward scene failure')
            return real_scene(*args, **kwargs)

        out = io.StringIO()
        driver = OnwardDriver(out, fault)
        driver.session = session
        with mock.patch.object(travel, 'load_destination_scene',
                               side_effect=fail_once):
            code = session.run(stdin=driver, stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertEqual(restored, [True])
        self.assertEqual([(label, key)
                          for label, _ordinal, key in driver.choices],
                         [('farewell-1', 13649), ('farewell-2', 15021),
                          ('farewell-3', 13699), ('priest', 568),
                          ('guardian', 2238)])
        self.assertEqual(driver.boundary['first_exit'],
                         'exit-select tg_exit_L1_2.scr 28 2935')
        self.assertEqual(driver.boundary['onward_exit'],
                         'exit-select tg_exit_L1_1.scr 4028 2645')
        self.assertEqual(set(driver.boundary['after_point']), FROZEN_KEYS)
        self.assertEqual(set(driver.boundary['after_fault']), FROZEN_KEYS)
        self.assertEqual(driver.boundary['after_point'],
                         driver.boundary['after_fault'])
        earned = {key: driver.boundary['earned'][key] for key in PROGRESS_KEYS}
        before = {key: driver.boundary['after_priest'][key]
                  for key in PROGRESS_KEYS}
        installed = {key: driver.boundary['installed'][key]
                     for key in PROGRESS_KEYS}
        after = {key: driver.boundary['guardian_close'][key]
                 for key in PROGRESS_KEYS}
        self.assertEqual(before, earned)
        for key in ('quest_requests', 'current_owner', 'calculated_diary',
                    'calculated_diary_rows'):
            self.assertEqual(installed[key], earned[key])
            self.assertEqual(after[key], earned[key])
        self.assertEqual(installed['committed_overrides'], {
            'Kotar_povtor': 1.0, 'L1_Svetlograd_s1_MainQuest': 1.0})
        self.assertEqual(after['committed_overrides'], {
            'Kotar_povtor': 1.0, 'L1_Svetlograd_s1_MainQuest': 1.0,
            'CryindgGuard_povtor': 3.0})
        self.assertEqual(driver.boundary['installed_context'], {
            'level': 'l1_1', 'target': [36, 60],
            'entry': {'name': 'L1_1_e_L1_2', 'x': 36, 'y': 60,
                      'direction': 5, 'source_level': 'l1_2',
                      'script_name': 'tg_exit_L1_1.scr',
                      'target_level': 'L1_1'},
            'walker': [438, 544], 'new_scene': True})
        self.assertEqual(driver.boundary['restart']['walker'], {
            'level': 'l1_3', 'x': 3354, 'y': 643,
            'start': [3354, 643], 'step': 12})
        self.assertEqual(driver.boundary['restart']['committed_overrides'], {})
        self.assertIsNone(driver.boundary['restart']['current_owner'])
        self.assertEqual(driver.boundary['restart']['quest_requests'], [])
        self.assertIsNone(driver.boundary['restart']['calculated_diary'])
        self.assertTrue(driver.boundary['fresh_kotar'])
        self.assertNotIn('Traceback', text)


if __name__ == '__main__':
    unittest.main()
