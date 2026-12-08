"""Stored root-group framing in BT_DIARY (C243 r3)."""
import io
import json
import struct
import sys
from unittest import mock
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
from save_reader import load_world  # noqa: E402
from pak_reader import Pak  # noqa: E402
from automation.host_paths import resolve_host_path  # noqa: E402
from quest_registration import DiaryRegistrations, QuestCatalog, QuestRegistrations  # noqa: E402
from game_clock import GameClock  # noqa: E402
from kotar_session import drain_calculated_quest_registrations  # noqa: E402
from replay.placed_terminal import (PlacedTerminalSession,  # noqa: E402
                                    PlacedSessionRefused)

FILES = {
    'baseline': ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Saves' / 'slot0.sav',
    '2005': ROOT / 'fixtures' / 'native-saves' / '2005-post-close.sav',
    '2006': ROOT / 'fixtures' / 'native-saves' / '2006-post-close-midwrite.sav',
}
BODY = 836633
LENGTH = 188
STRIDE = 0x58


class TestNativeDiaryRootGroup(unittest.TestCase):

    def _body(self, path):
        world = load_world(path.read_bytes())[1]
        return world[BODY:BODY + LENGTH]

    def test_outer_group_root_header_and_child_closure(self):
        for label, path in FILES.items():
            with self.subTest(label=label):
                body = self._body(path)
                outer = struct.unpack_from('<I', body, 0)[0]
                group_count = struct.unpack_from('<I', body, 4)[0]
                self.assertEqual(outer, 1)
                self.assertEqual(group_count, 2)
                self.assertEqual(group_count * STRIDE + 8 + 4, LENGTH)
                root = struct.unpack_from('<4I', body, 8)
                child = struct.unpack_from('<4I', body, 8 + STRIDE)
                pending = struct.unpack_from('<I', body, LENGTH - 4)[0]
                self.assertEqual(root, (482, 1, 0, 1))
                self.assertEqual(child, (482, 483, 0, 0xffffffff))
                self.assertEqual(pending, 0)

    def test_root_second_word_is_child_count_not_child_key(self):
        body = self._body(FILES['2005'])
        root_child_count = struct.unpack_from('<I', body, 12)[0]
        child_key = struct.unpack_from('<I', body, 8 + STRIDE + 4)[0]
        self.assertEqual(root_child_count, 1)
        self.assertEqual(child_key, 483)
        self.assertNotEqual(root_child_count, child_key)

    def test_port_close_requests_resolve_to_the_stored_root_and_child_keys(self):
        data = resolve_host_path('pak_data_dir', must_exist=True)
        catalog = QuestCatalog.from_pak(Pak(str(Path(data) / 'sdb.pak')))
        self.assertEqual(catalog.resolve('road'), 482)
        self.assertEqual(catalog.resolve('road_1'), 483)
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        references = [request['reference'] for request in session.quest_requests]
        self.assertEqual(references, ['road', 'road'])
        self.assertEqual(session.quest_requests[1]['stage_reference'], 'road_1')

    def test_consumed_root_matches_the_stored_child_483(self):
        data = resolve_host_path('pak_data_dir', must_exist=True)
        catalog = QuestCatalog.from_pak(Pak(str(Path(data) / 'sdb.pak')))
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        quests = QuestRegistrations().enqueue(
            session.quest_requests, catalog, GameClock.fresh())
        _quests, diary, notifications = drain_calculated_quest_registrations(
            quests, DiaryRegistrations())
        self.assertEqual(len(notifications), 2)
        roots = {root.key: root for root in diary.roots}
        self.assertEqual(roots[482].children, (483,))
        self.assertEqual(roots[482].completed_children, ())

    def test_ordinary_close_installs_calculated_diary_once(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        self.assertIsNone(session.calculated_diary)
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        diary = session.calculated_diary
        self.assertIsNotNone(diary)
        roots = {root.key: root for root in diary.roots}
        self.assertEqual(roots[482].children, (483,))
        self.assertEqual(roots[482].completed_children, ())
        self.assertEqual(roots[482].value_word, 0)
        self.assertEqual(roots[482].flag_word, 1)
        self.assertEqual(session.calculated_quests.pending, ())
        self.assertEqual(session.calculated_diary.roots, diary.roots)
        session.restart(open_page=False)
        self.assertIsNone(session.calculated_quests)
        self.assertIsNone(session.calculated_diary)

    def test_diary_readout_empty_and_installed(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        empty = io.StringIO()
        session.print_calculated_diary(empty)
        self.assertIn('state: empty', empty.getvalue())
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        first = io.StringIO()
        second = io.StringIO()
        session.print_calculated_diary(first)
        session.print_calculated_diary(second)
        self.assertEqual(first.getvalue(), second.getvalue())
        text = first.getvalue()
        self.assertIn('root key=482 title=Дорога в Марвию', text)
        self.assertIn('value_word=0 flag_word=1', text)
        self.assertIn('child key=483', text)
        self.assertIn('completed=no', text)

    def test_calculation_source_fault_refuses_before_close_and_retries(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        before = (session.view, session.closed_view, session.quest_requests,
                  session.calculated_diary)
        original = QuestCatalog.from_pak

        def fail(_pak):
            raise OSError('injected catalog source failure')

        with mock.patch.object(QuestCatalog, 'from_pak', staticmethod(fail)):
            with self.assertRaises(PlacedSessionRefused):
                session.choose(13699)
        self.assertEqual(
            (session.view, session.closed_view, session.quest_requests,
             session.calculated_diary), before)
        self.assertEqual(QuestCatalog.from_pak, original)
        session.choose(13699)
        self.assertIsNotNone(session.calculated_diary)
        self.assertEqual(session.calculated_diary.roots[0].children, (483,))

    def test_ordinary_terminal_reads_installed_diary_twice_and_clears_on_restart(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        script = '13649\n15021\n13699\ndiary\ndiary\nrestart\ndiary\nquit\n'
        out = io.StringIO()
        self.assertEqual(session.run(stdin=io.StringIO(script), stdout=out), 0)
        text = out.getvalue()
        self.assertEqual(text.count('root key=482 title=Дорога в Марвию'), 2)
        self.assertEqual(text.count('child key=483'), 2)
        self.assertEqual(text.count('state: empty'), 1)
        self.assertEqual(text.count('Closed the conversation'), 1)

    def test_held_loop_source_fault_refuses_then_installs_on_identical_retry(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        before = self._diary_session_state(session)
        original = QuestCatalog.from_pak
        calls = []
        refused_state = []
        restored_at_failure = []

        def fail_once(pak):
            if not calls:
                calls.append(1)
                refused_state.append(self._diary_session_state(session))
                QuestCatalog.from_pak = original
                restored_at_failure.append(QuestCatalog.from_pak is original)
                raise OSError('injected catalog source failure')
            return original(pak)

        out = io.StringIO()
        with mock.patch.object(QuestCatalog, 'from_pak', side_effect=fail_once):
            code = session.run(
                stdin=io.StringIO('13699\n13699\ndiary\nquit\n'), stdout=out)
        self.assertEqual(code, 0)
        self.assertEqual(refused_state, [before])
        self.assertEqual(restored_at_failure, [True])
        text = out.getvalue()
        self.assertEqual(text.count('Refused: calculated diary preparation refused: '
                                    'injected catalog source failure; state unchanged.'), 1)
        self.assertEqual(text.count('Closed the conversation'), 1)
        self.assertEqual(text.count('root key=482'), 1)
        self.assertIsNotNone(session.calculated_diary)

    @staticmethod
    def _diary_session_state(session):
        return (session.view, session.closed_view,
                list(session.quest_requests), session.committed,
                {person: dict(rows) for person, rows in
                 session.script_owners.items()},
                session.calculated_quests, session.calculated_diary,
                session.calculated_diary_rows)

    def test_post_close_open_refuses_and_keeps_installed_diary(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO(
            '13649\n15021\n13699\nopen\ndiary\nrestart\nquit\n'), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn('Refused: path produced neither D_Say nor close request; '
                      'state unchanged.', text)
        self.assertIn('root key=482', text)
        self.assertIn('Restarted at l1_3', text)
        self.assertIsNone(session.calculated_diary)
        self.assertIsNotNone(session.view)

    def test_transition_snapshot_retains_and_restores_calculated_diary(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        roots = session.calculated_diary.roots
        rows = session.calculated_diary_rows
        snapshot = session._snapshot_transition()
        self.assertIn('calculated_diary', snapshot)
        self.assertIn('calculated_quests', snapshot)
        self.assertIn('calculated_diary_rows', snapshot)
        session.calculated_diary = None
        session.calculated_quests = None
        session.calculated_diary_rows = ()
        session._restore_transition(snapshot)
        self.assertEqual(session.calculated_diary.roots, roots)
        self.assertEqual(session.calculated_diary_rows, rows)

    def _frozen_state(self, session):
        return json.loads(json.dumps({
            'view': session.view,
            'closed_view': session.closed_view,
            'last_reply': session.last_reply,
            'last_clear_header': (None if session.last_clear_header is None
                                  else session.last_clear_header.hex()),
            'trade_preview': session.trade_preview,
            'published': session.published,
            'delivery': vars(session.delivery),
            'presentation': vars(session.presentation),
            'committed': session.committed,
            'quest_requests': session.quest_requests,
            'script_owners': {person: dict(rows)
                              for person, rows in session.script_owners.items()},
            'owner': session._owner_json(),
            'calculated_quests': repr(session.calculated_quests),
            'calculated_diary': repr(session.calculated_diary),
            'calculated_diary_rows': repr(session.calculated_diary_rows),
            'party': session.party_json(),
            'party_result': session.party_result,
            'policy_state': session.policy_state.stored(),
            'policy_result': session.policy_result,
            'identity': session.identity(),
            'level': session.level,
            'target': list(session.target),
            'entry_point': session.entry_point,
            'resumed': session.resumed,
            'checkpoint_path': session.checkpoint_path,
        }, default=repr, sort_keys=True))

    def test_non_close_choose_does_not_require_catalog_or_clear_diary(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        original = QuestCatalog.from_pak

        def fail(_pak):
            raise AssertionError('non-close acquired catalog dependency')

        with mock.patch.object(QuestCatalog, 'from_pak', staticmethod(fail)):
            session.choose(7629)
        self.assertIsNone(session.calculated_diary)
        self.assertEqual(QuestCatalog.from_pak, original)

    def test_zero_delta_close_preserves_installed_diary_without_catalog(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        quests = session.calculated_quests
        diary = session.calculated_diary
        rows = session.calculated_diary_rows
        original = QuestCatalog.from_pak

        def fail(_pak):
            raise AssertionError('zero-delta close acquired catalog dependency')

        with mock.patch.object(QuestCatalog, 'from_pak', staticmethod(fail)):
            prepared = session._prepare_calculated_close(
                {'kind': 'placed_close'}, list(session.quest_requests))
        self.assertIsNone(prepared)
        session._install_calculated_close(prepared)
        self.assertIs(session.calculated_quests, quests)
        self.assertIs(session.calculated_diary, diary)
        self.assertEqual(session.calculated_diary_rows, rows)
        self.assertEqual(QuestCatalog.from_pak, original)

    def test_successful_load_clears_calculated_state_failed_load_preserves(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        with mock.patch.object(type(session).__bases__[0], 'resume',
                               side_effect=PlacedSessionRefused('failed load')):
            with self.assertRaises(PlacedSessionRefused):
                session.resume('checkpoint')
        self.assertIsNotNone(session.calculated_diary)
        with mock.patch.object(type(session).__bases__[0], 'resume',
                               return_value={}):
            session.resume('checkpoint')
        self.assertIsNone(session.calculated_quests)
        self.assertIsNone(session.calculated_diary)
        self.assertEqual(session.calculated_diary_rows, ())

    def test_actual_main_output_driven_refusal_retry_diary_restart_fresh(self):
        import re
        import replay.placed_terminal as terminal
        holder = {}
        boundary = []
        choices = []

        class Driver:
            def __init__(self, out):
                self.out = out
                self.stage = 0
                self.diaries = []
                self.retry = None
                self.fresh = None

            def _choice(self, text, label):
                line = [row for row in text.splitlines()
                        if row.startswith('Choices:')][-1]
                pairs = re.findall(r'choose (\d+)=(\d+)', line)
                self.stage += 1
                ordinal, key = pairs[0]
                choices.append((label, ordinal, int(key)))
                return 'choose %s\n' % ordinal

            @staticmethod
            def _diary_body(text):
                body = text[text.rfind('Diary ('):]
                for prompt in ('\nsession> ', '\nreply> '):
                    body = body.split(prompt, 1)[0]
                return body.strip()

            def readline(self):
                text = self.out.getvalue()
                if self.stage == 0:
                    assert 'Page 16546' in text and 'Choices:' in text
                    self.stage = 1
                    return 'diary\n'
                if self.stage == 1:
                    assert text.count('state: empty') == 1
                    return self._choice(text, 'opening')
                if self.stage == 2:
                    assert 'Page 12711' in text and 'Choices:' in text
                    return self._choice(text, 'continuation')
                if self.stage == 3:
                    assert 'Page 15151' in text and 'Replies: 13699' in text
                    self.retry = self._choice(text, 'farewell')
                    boundary.append(('before', self.owner._frozen_state(
                        holder['session'])))
                    return self.retry
                if self.stage == 4:
                    assert ('Refused: calculated diary preparation refused: '
                            'injected catalog source failure; state unchanged.'
                            in text)
                    boundary.append(('after_catch', self.owner._frozen_state(
                        holder['session'])))
                    self.stage += 1
                    return self.retry
                if self.stage == 5:
                    assert 'Closed the conversation' in text
                    holder['installed'] = holder['session'].calculated_diary
                    holder['installed_quests'] = holder['session'].calculated_quests
                    self.stage = 6
                    return 'diary\n'
                if self.stage == 6:
                    assert text.count('root key=482') == 1
                    self.diaries.append(self._diary_body(text))
                    self.stage = 7
                    return 'diary\n'
                if self.stage == 7:
                    assert text.count('root key=482') == 2
                    self.diaries.append(self._diary_body(text))
                    boundary.append(('before_open', self.owner._frozen_state(
                        holder['session'])))
                    self.stage = 8
                    return 'open\n'
                if self.stage == 8:
                    assert ('Refused: path produced neither D_Say nor close '
                            'request; state unchanged.' in text)
                    boundary.append(('after_open', self.owner._frozen_state(
                        holder['session'])))
                    self.stage = 9
                    return 'diary\n'
                if self.stage == 9:
                    self.diaries.append(self._diary_body(text))
                    assert len(self.diaries) == 3
                    self.stage = 10
                    return 'restart\n'
                if self.stage == 10:
                    assert 'Restarted at l1_3' in text
                    assert text.count('Page 16546') == 2
                    self.stage = 11
                    return 'diary\n'
                if self.stage == 11:
                    assert text.count('state: empty') == 2
                    self.fresh = self._choice(text, 'fresh')
                    return self.fresh
                if self.stage == 12:
                    assert text.count('Page 12711') == 2
                    self.stage = 13
                    return 'quit\n'
                raise AssertionError('driver stage overflow')

        def state_wrapper(terminal_session, out):
            driver = Driver(out)
            driver.owner = self
            holder['session'] = terminal_session
            holder['driver'] = driver
            return driver

        original_run = terminal.PlacedTerminalSession.run
        original_catalog = QuestCatalog.from_pak
        calls = []
        restored = []

        def observed_run(session, stdin=None, stdout=None):
            stdout = sys.stdout if stdout is None else stdout
            holder['session'] = session
            return original_run(session, stdin=state_wrapper(session, stdout),
                                stdout=stdout)

        def fail_once(pak):
            if not calls:
                calls.append(1)
                QuestCatalog.from_pak = original_catalog
                restored.append(QuestCatalog.from_pak is original_catalog)
                raise OSError('injected catalog source failure')
            return original_catalog(pak)

        out = io.StringIO()
        with mock.patch.object(terminal.PlacedTerminalSession, 'run', observed_run), \
                mock.patch.object(QuestCatalog, 'from_pak', side_effect=fail_once), \
                mock.patch.object(sys, 'stdin', io.StringIO('')), \
                mock.patch.object(sys, 'stdout', out):
            code = terminal.main(['--level', 'l1_3', '--x', '284', '--y', '68'])
        self.assertEqual(code, 0)
        self.assertEqual(restored, [True])
        self.assertEqual([label for label, _ in boundary],
                         ['before', 'after_catch', 'before_open', 'after_open'])
        self.assertEqual(boundary[0][1], boundary[1][1])
        self.assertEqual(boundary[2][1], boundary[3][1])
        self.assertEqual(set(boundary[0][1]), {
            'view', 'closed_view', 'last_reply', 'last_clear_header',
            'trade_preview', 'published', 'delivery', 'presentation',
            'committed', 'quest_requests', 'script_owners', 'owner',
            'calculated_quests', 'calculated_diary', 'calculated_diary_rows',
            'party', 'party_result', 'policy_state', 'policy_result',
            'identity', 'level', 'target', 'entry_point', 'resumed',
            'checkpoint_path'})
        self.assertEqual([key for _label, _ordinal, key in choices],
                         [13649, 15021, 13699, 13649])
        self.assertTrue(all(ordinal.isdigit()
                            for _label, ordinal, _key in choices))
        self.assertEqual(len(holder['installed'].roots), 1)
        self.assertEqual(holder['installed'].roots[0].children, (483,))
        self.assertEqual(holder['installed'].roots[0].completed_children, ())
        self.assertEqual(holder['installed_quests'].pending, ())
        text = out.getvalue()
        self.assertEqual(text.count('Refused: calculated diary preparation refused: '
                                    'injected catalog source failure; state unchanged.'), 1)
        self.assertEqual(text.count('Closed the conversation'), 1)
        self.assertEqual(text.count('root key=482'), 3)
        self.assertEqual(holder['driver'].diaries[0],
                         holder['driver'].diaries[1])
        self.assertEqual(holder['driver'].diaries[0],
                         holder['driver'].diaries[2])
        self.assertGreaterEqual(text.count('Page 16546'), 2)
        self.assertIn('Restarted at l1_3', text)
        self.assertEqual(text.count('state: empty'), 2)

    def test_group_key_and_child_are_identical_in_all_three_files(self):
        base = self._body(FILES['baseline'])
        for label in ('2005', '2006'):
            body = self._body(FILES[label])
            self.assertEqual(body[8:8 + 8], base[8:8 + 8])
            self.assertEqual(body[8 + STRIDE:8 + STRIDE + 8],
                             base[8 + STRIDE:8 + STRIDE + 8])
            self.assertEqual(body[-4:], base[-4:])


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
