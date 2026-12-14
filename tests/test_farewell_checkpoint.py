"""RE-C245: durable ordinary Kotar farewell save/load/startup continuity."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

import placed_checkpoint  # noqa: E402
from cs_dialogue import NoDialoguePage  # noqa: E402
from replay.placed_terminal import (PlacedTerminalSession,  # noqa: E402
                                    PlacedSessionRefused)


def earn(session=None):
    session = session or PlacedTerminalSession(level='l1_3', target=(284, 68))
    session.open()
    session.choose(13649)
    session.choose(15021)
    session.choose(13699)
    return session


class TestFarewellCheckpoint(unittest.TestCase):

    def test_save_and_decoded_load_restore_exact_earned_close(self):
        session = earn()
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            path = os.path.join(directory, 'farewell.sav')
            result = session.save(path)
            self.assertEqual(result['profile'], 'farewell')
            fresh = PlacedTerminalSession(level='l93_4', target=(103, 122))
            fresh.resume(path)
            self.assertEqual(fresh.identity(), {
                'level': 'l1_3', 'target': [284, 68], 'area_key': 'RL_5',
                'seed': 12345})
            self.assertTrue(fresh.resumed)
            self.assertIsNone(fresh.closed_view)
            self.assertEqual(fresh.committed, {
                'Kotar_povtor': 1.0,
                'L1_Svetlograd_s1_MainQuest': 1.0})
            self.assertEqual(
                [(item.kind, item.item_reference, item.amount)
                 for item in fresh.hero_owner.current_owner.items],
                [(18, 812, 1000), (25, 1019, 1)])
            self.assertEqual(fresh.quest_requests, [
                {'command_id': 117440516, 'reference': 'road'},
                {'command_id': 117440513, 'reference': 'road',
                 'stage_reference': 'road_1'}])
            self.assertEqual(fresh.calculated_quests.pending, ())
            self.assertEqual(len(fresh.calculated_diary.roots), 1)
            root = fresh.calculated_diary.roots[0]
            self.assertEqual((root.key, root.value_word, root.flag_word,
                              root.selector, root.date_words, root.children,
                              root.completed_children),
                             (482, 0, 1, 255, (1124, 5, 11), (483,), ()))
            first = io.StringIO()
            second = io.StringIO()
            fresh.print_calculated_diary(first)
            fresh.print_calculated_diary(second)
            self.assertEqual(first.getvalue(), second.getvalue())
            self.assertIn('title=Дорога в Марвию', first.getvalue())
            with self.assertRaises(NoDialoguePage):
                fresh.open()
            self.assertEqual(fresh.calculated_diary.roots, (root,))
            # Production checkpoint-only startup adopts the resumed identity
            # before any optional page; explicit in-session Load does not.
            fresh.adopt_resumed_invocation()
            fresh.restart()
            self.assertIsNotNone(fresh.view)
            self.assertIsNone(fresh.calculated_diary)
            self.assertEqual(fresh.view['phrase_key'], 16546)

    def test_distinct_process_resume_preserves_closed_state_before_open(self):
        session = earn()
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            path = os.path.join(directory, 'farewell.sav')
            session.save(path)
            env = {**os.environ,
                   'PYTHONPATH': os.path.join(ROOT, 'replay')}
            result = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', path],
                input='diary\ndiary\nopen\ndiary\nrestart\ndiary\nchoose 1\nquit\n',
                text=True, capture_output=True, cwd=ROOT, env=env, timeout=90)
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout
        self.assertIn('Resumed closed calculated diary; no page auto-opened.',
                      text)
        self.assertEqual(text.count('root key=482'), 3)
        self.assertIn('Refused: path produced neither D_Say nor close request; '
                      'state unchanged.', text)
        self.assertIn('Restarted at l1_3', text)
        self.assertEqual(text.count('state: empty'), 1)
        self.assertIn('Page 16546', text)
        self.assertIn('Page 12711', text)
        self.assertNotIn('Traceback', result.stderr)

    def test_terminal_load_restores_and_preserves_until_open_refusal(self):
        session = earn()
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            path = os.path.join(directory, 'farewell.sav')
            session.save(path)
            env = {**os.environ,
                   'PYTHONPATH': os.path.join(ROOT, 'replay')}
            result = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal'],
                input='dismiss\nload %s\ndiary\nopen\ndiary\nquit\n' % path,
                text=True, capture_output=True, cwd=ROOT, env=env, timeout=90)
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout
        self.assertIn('Resumed committed: Kotar_povtor=1, '
                      'L1_Svetlograd_s1_MainQuest=1.', text)
        self.assertEqual(text.count('root key=482'), 2)
        self.assertIn('Refused: path produced neither D_Say nor close request; '
                      'state unchanged.', text)
        self.assertNotIn('Traceback', result.stderr)

    def test_terminal_load_source_fault_is_atomic_and_retries_immediately(self):
        saved = earn()
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            path = os.path.join(directory, 'farewell.sav')
            saved.save(path)
            before_bytes = Path(path).read_bytes()
            session = PlacedTerminalSession(level='l93_4', target=(103, 122))
            original_catalog = __import__('quest_registration').QuestCatalog.from_pak
            calls = []
            restored = []
            boundary = []

            def frozen():
                return json.loads(json.dumps({
                    'view': session.view,
                    'closed_view': session.closed_view,
                    'last_reply': session.last_reply,
                    'last_clear_header': (None if session.last_clear_header is None
                                          else session.last_clear_header.hex()),
                    'trade_preview': session.trade_preview,
                    'published': session.published,
                    'committed': session.committed,
                    'quest_requests': session.quest_requests,
                    'owner': session._owner_json(),
                    'script_owners': session.script_owners,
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
                    'delivery': vars(session.delivery),
                    'presentation': vars(session.presentation),
                }, default=repr, sort_keys=True))

            class Driver:
                def __init__(self, out):
                    self.out = out
                    self.stage = 0

                def readline(self):
                    text = self.out.getvalue()
                    if self.stage == 0:
                        assert 'Page 10082' in text
                        self.stage = 1
                        return 'dismiss\n'
                    if self.stage == 1:
                        boundary.append(('before', frozen()))
                        self.stage = 2
                        return 'load %s\n' % path
                    if self.stage == 2:
                        assert ('Refused: farewell diary source refused: injected '
                                'catalog source failure; state unchanged.' in text)
                        assert Path(path).read_bytes() == before_bytes
                        boundary.append(('after', frozen()))
                        self.stage = 3
                        return 'load %s\n' % path
                    if self.stage == 3:
                        assert ('Resumed committed: Kotar_povtor=1, '
                                'L1_Svetlograd_s1_MainQuest=1.' in text)
                        self.stage = 4
                        return 'diary\n'
                    if self.stage == 4:
                        assert 'root key=482' in text
                        self.stage = 5
                        return 'open\n'
                    if self.stage == 5:
                        assert ('Refused: path produced neither D_Say nor close '
                                'request; state unchanged.' in text)
                        self.stage = 6
                        return 'diary\n'
                    if self.stage == 6:
                        assert text.count('root key=482') == 2
                        self.stage = 7
                        return 'quit\n'
                    raise AssertionError('driver stage overflow')

            def fail_once(pak):
                if not calls:
                    calls.append(1)
                    __import__('quest_registration').QuestCatalog.from_pak = original_catalog
                    restored.append(
                        __import__('quest_registration').QuestCatalog.from_pak
                        is original_catalog)
                    raise OSError('injected catalog source failure')
                return original_catalog(pak)

            out = io.StringIO()
            with mock.patch.object(
                    __import__('quest_registration').QuestCatalog,
                    'from_pak', side_effect=fail_once):
                code = session.run(stdin=Driver(out), stdout=out)
            self.assertEqual(code, 0)
            self.assertEqual(restored, [True])
            self.assertEqual([label for label, _ in boundary], ['before', 'after'])
            self.assertEqual(set(boundary[0][1]), {
                'view', 'closed_view', 'last_reply', 'last_clear_header',
                'trade_preview', 'published', 'committed', 'quest_requests',
                'owner', 'script_owners', 'calculated_quests',
                'calculated_diary', 'calculated_diary_rows', 'party',
                'party_result', 'policy_state', 'policy_result', 'identity',
                'level', 'target', 'entry_point', 'resumed',
                'checkpoint_path', 'delivery', 'presentation'})
            self.assertEqual(boundary[0][1], boundary[1][1])
            self.assertEqual(Path(path).read_bytes(), before_bytes)
            self.assertIsNotNone(session.calculated_diary)
            self.assertEqual(session.calculated_diary.roots[0].children, (483,))
            self.assertNotIn('Traceback', out.getvalue())

    def test_actual_main_writer_fault_and_distinct_process_passive_startup(self):
        import re
        import replay.placed_terminal as terminal
        holder = {}
        choice_rows = []
        writer_boundary = []
        reader_boundary = []
        old = {}
        armed = [False]

        class SaveDriver:
            def __init__(self, out):
                self.out = out
                self.stage = 0

            def _choice(self, text):
                line = [row for row in text.splitlines()
                        if row.startswith('Choices:')][-1]
                ordinal, key = re.findall(r'choose (\d+)=(\d+)', line)[0]
                choice_rows.append((ordinal, int(key)))
                return 'choose %s\n' % ordinal

            def _state(self):
                session = holder['session']
                return json.loads(json.dumps({
                    'view': session.view, 'closed_view': session.closed_view,
                    'committed': session.committed,
                    'quest_requests': session.quest_requests,
                    'owner': session._owner_json(),
                    'script_owners': session.script_owners,
                    'calculated_quests': repr(session.calculated_quests),
                    'calculated_diary': repr(session.calculated_diary),
                    'calculated_diary_rows': repr(session.calculated_diary_rows),
                    'party': session.party_json(),
                    'party_result': session.party_result,
                    'policy_state': session.policy_state.stored(),
                    'policy_result': session.policy_result,
                    'identity': session.identity(),
                    'resumed': session.resumed,
                    'checkpoint_path': session.checkpoint_path,
                }, default=repr, sort_keys=True))

            def readline(self):
                text = self.out.getvalue()
                if self.stage == 0:
                    assert 'Page 16546' in text
                    self.stage = 1
                    return self._choice(text)
                if self.stage == 1:
                    assert 'Page 12711' in text
                    self.stage = 2
                    return self._choice(text)
                if self.stage == 2:
                    assert 'Page 15151' in text
                    self.stage = 3
                    return self._choice(text)
                if self.stage == 3:
                    assert 'Closed the conversation' in text
                    writer_boundary.append(('before_first_save', self._state()))
                    self.stage = 4
                    return 'save %s\n' % target
                if self.stage == 4:
                    assert text.count('Saved ') == 1
                    old['bytes'] = Path(target).read_bytes()
                    old['path'] = holder['session'].checkpoint_path
                    writer_boundary.append(('before_fault', self._state()))
                    armed[0] = True
                    self.stage = 5
                    return 'save %s\n' % target
                if self.stage == 5:
                    assert 'Refused: injected replace; state unchanged.' in text
                    writer_boundary.append(('after_fault', self._state()))
                    assert Path(target).read_bytes() == old['bytes']
                    assert holder['session'].checkpoint_path == old['path']
                    self.stage = 6
                    return 'save %s\n' % target
                if self.stage == 6:
                    assert text.count('Saved ') == 2
                    self.stage = 7
                    return 'restart\n'
                if self.stage == 7:
                    assert text.count('Page 16546') == 2
                    self.stage = 8
                    return 'dismiss\n'
                if self.stage == 8:
                    assert 'Dismissed; the page is closed.' in text
                    self.stage = 9
                    return 'load %s\n' % target
                if self.stage == 9:
                    assert ('Resumed committed: Kotar_povtor=1, '
                            'L1_Svetlograd_s1_MainQuest=1.' in text)
                    holder['loaded_relevant'] = {
                        key: self._state()[key] for key in
                        ('committed', 'quest_requests', 'owner', 'script_owners',
                         'calculated_quests', 'calculated_diary',
                         'calculated_diary_rows', 'party', 'party_result',
                         'policy_state', 'policy_result', 'identity')}
                    reader_boundary.append(('before_diary', self._state()))
                    self.stage = 10
                    return 'diary\n'
                if self.stage == 10:
                    assert text.count('root key=482') == 1
                    reader_boundary.append(('after_first_diary', self._state()))
                    self.stage = 11
                    return 'open\n'
                if self.stage == 11:
                    assert ('Refused: path produced neither D_Say nor close '
                            'request; state unchanged.' in text)
                    reader_boundary.append(('after_open', self._state()))
                    self.stage = 12
                    return 'diary\n'
                if self.stage == 12:
                    assert text.count('root key=482') == 2
                    reader_boundary.append(('after_second_diary', self._state()))
                    self.stage = 13
                    return 'quit\n'
                raise AssertionError('driver stage overflow')

        original_replace = placed_checkpoint.os.replace
        original_run = terminal.PlacedTerminalSession.run

        def fail_replace(src, dst):
            if armed[0]:
                armed[0] = False
                placed_checkpoint.os.replace = original_replace
                raise OSError('injected replace')
            return original_replace(src, dst)

        def observed_run(session, stdin=None, stdout=None):
            stdout = sys.stdout if stdout is None else stdout
            holder['session'] = session
            return original_run(session, stdin=SaveDriver(stdout), stdout=stdout)

        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            target = os.path.join(directory, 'joined.sav')
            out = io.StringIO()
            with mock.patch.object(terminal.PlacedTerminalSession, 'run',
                                   observed_run), \
                    mock.patch.object(placed_checkpoint.os, 'replace',
                                      side_effect=fail_replace), \
                    mock.patch.object(sys, 'stdin', io.StringIO('')), \
                    mock.patch.object(sys, 'stdout', out):
                code = terminal.main(['--level', 'l1_3', '--x', '284',
                                      '--y', '68'])
            self.assertEqual(code, 0)
            self.assertEqual([key for _ordinal, key in choice_rows],
                             [13649, 15021, 13699])
            self.assertEqual(writer_boundary[1][1], writer_boundary[2][1])
            self.assertEqual(Path(target).read_bytes(), old['bytes'])
            writer_text = out.getvalue()
            self.assertIn('Resumed committed: Kotar_povtor=1, '
                          'L1_Svetlograd_s1_MainQuest=1.', writer_text)
            self.assertEqual(writer_text.count('root key=482'), 2)
            self.assertIn('Refused: path produced neither D_Say nor close '
                          'request; state unchanged.', writer_text)
            earned = writer_boundary[0][1]
            loaded = holder['loaded_relevant']
            for key in ('committed', 'quest_requests', 'owner',
                        'script_owners', 'calculated_quests',
                        'calculated_diary', 'calculated_diary_rows', 'party',
                        'party_result', 'policy_state', 'policy_result',
                        'identity'):
                self.assertEqual(loaded[key], earned[key])
            self.assertEqual(reader_boundary[0][1], reader_boundary[1][1])
            self.assertEqual(reader_boundary[1][1], reader_boundary[2][1])
            self.assertEqual(reader_boundary[2][1], reader_boundary[3][1])
            joined_bodies = [block.strip() for block in
                             re.findall(r'Diary \(PORT_ONLY.*?'
                                        r'(?=\nsession>|\nreply>)',
                                        writer_text, re.S)]
            self.assertEqual(len(joined_bodies), 2)
            self.assertEqual(joined_bodies[0], joined_bodies[1])
            document = json.loads(Path(target).read_text(encoding='utf-8'))
            self.assertEqual(document['profile'],
                             placed_checkpoint.FAREWELL_PROFILE)
            env = {**os.environ,
                   'PYTHONPATH': os.path.join(ROOT, 'replay')}
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', target],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, bufsize=1,
                cwd=ROOT, env=env)
            proc.stdin.write(
                'inspect\ndiary\ninspect\ndiary\ninspect\nopen\n'
                'inspect\ndiary\ninspect\nrestart\ninspect\ndiary\n'
                'inspect\n')
            proc.stdin.flush()
            lines = []
            fresh_choice = None
            while True:
                line = proc.stdout.readline()
                if not line:
                    break
                lines.append(line)
                if line.startswith('Choices:'):
                    fresh_choice = re.findall(r'choose (\d+)=(\d+)', line)[0]
                    proc.stdin.write('choose %s\n' % fresh_choice[0])
                    proc.stdin.flush()
                    break
            while True:
                line = proc.stdout.readline()
                if not line:
                    break
                lines.append(line)
                if 'Page 12711' in line:
                    break
            proc.stdin.write('quit\n')
            proc.stdin.flush()
            rest, err = proc.communicate(timeout=60)
            text = ''.join(lines) + rest
        self.assertEqual(proc.returncode, 0, err)
        self.assertIsNotNone(fresh_choice)
        self.assertEqual(fresh_choice[1], '13649')
        inspects = [json.loads(row[row.index('{'):])
                    for row in text.splitlines()
                    if '{"identity"' in row]
        self.assertEqual(len(inspects), 7)
        passive = inspects[0]
        for adjacent in inspects[:5]:
            self.assertEqual(adjacent, passive)
        self.assertNotEqual(inspects[5], inspects[4])
        self.assertEqual(inspects[5]['page'], 16546)
        self.assertIsNone(inspects[5]['calculated_diary'])
        self.assertEqual(inspects[5]['quest_requests'], [])
        self.assertEqual(inspects[6], inspects[5])
        self.assertTrue(passive['resumed'])
        self.assertIsNone(passive['page'])
        self.assertEqual(passive['checkpoint_identity'], {
            'level': 'l1_3', 'target': [284, 68], 'area_key': 'RL_5',
            'seed': 12345})
        self.assertEqual(passive['committed_overrides'], {
            'Kotar_povtor': 1.0, 'L1_Svetlograd_s1_MainQuest': 1.0})
        self.assertEqual(passive['quest_requests'], [
            {'command_id': 117440516, 'reference': 'road'},
            {'command_id': 117440513, 'reference': 'road',
             'stage_reference': 'road_1'}])
        self.assertEqual([(item['kind_u32'], item['item_reference'],
                           item['amount'])
                          for item in passive['current_owner']['items']],
                         [(18, 812, 1000), (25, 1019, 1)])
        self.assertEqual(passive['calculated_diary']['pending'], [])
        root = passive['calculated_diary']['roots'][0]
        self.assertEqual((root['key'], root['value_word'], root['flag_word'],
                          root['selector'], root['date_words'], root['children'],
                          root['completed_children']),
                         (482, 0, 1, 255, [1124, 5, 11], [483], []))
        self.assertEqual(len(passive['calculated_diary']['roots']), 1)
        row = passive['calculated_diary_rows'][0]
        self.assertEqual(row['title'], 'Дорога в Марвию')
        self.assertEqual(row['date_text'], '11.05.1124')
        self.assertEqual(row['partition_word'], 0)
        self.assertEqual(row['descriptions'], [
            'Шурба-Хал живет в Марвии. Чтобы попасть в Марвию, необходимо '
            'узнать, где находятся ворота, которые туда ведут. '])
        self.assertIn('title=Дорога в Марвию', text)
        self.assertEqual(text.count('root key=482'), 3)
        bodies = [block.strip() for block in
                  re.findall(r'Diary \(PORT_ONLY.*?(?=\nsession>|\nreply>)',
                             text, re.S)]
        rooted = [body for body in bodies if 'root key=482' in body]
        empty = [body for body in bodies if 'state: empty' in body]
        self.assertEqual(len(rooted), 3)
        self.assertEqual(len(empty), 1)
        self.assertEqual(rooted[0], rooted[1])
        self.assertEqual(rooted[0], rooted[2])
        self.assertIn('Restarted at l1_3', text)
        self.assertEqual(text.count('state: empty'), 1)
        self.assertIn('Page 12711', text)

    def test_wrong_profile_malformed_and_open_page_loads_refuse_without_change(self):
        saved = earn()
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            path = os.path.join(directory, 'farewell.sav')
            saved.save(path)
            original = json.loads(Path(path).read_text(encoding='utf-8'))
            wrong = os.path.join(directory, 'wrong.sav')
            wrong_doc = json.loads(json.dumps(original))
            wrong_doc['profile'] = placed_checkpoint.OWNER_PROFILE
            Path(wrong).write_text(json.dumps(wrong_doc, ensure_ascii=False),
                                   encoding='utf-8')
            malformed = os.path.join(directory, 'malformed.sav')
            Path(malformed).write_bytes(b'{not-json')
            resource = os.path.join(directory, 'resource.sav')
            changed = json.loads(json.dumps(original))
            first = sorted(changed['resource_sha256'])[0]
            digest = changed['resource_sha256'][first]
            changed['resource_sha256'][first] = (
                ('0' if digest[0] != '0' else '1') + digest[1:])
            Path(resource).write_text(json.dumps(changed, ensure_ascii=False),
                                      encoding='utf-8')

            def frozen():
                return json.loads(json.dumps({
                    'view': session.view, 'closed_view': session.closed_view,
                    'last_reply': session.last_reply,
                    'last_clear_header': session.last_clear_header,
                    'trade_preview': session.trade_preview,
                    'published': session.published,
                    'committed': session.committed,
                    'quest_requests': session.quest_requests,
                    'owner': session._owner_json(),
                    'script_owners': session.script_owners,
                    'calculated_quests': repr(session.calculated_quests),
                    'calculated_diary': repr(session.calculated_diary),
                    'calculated_diary_rows': repr(session.calculated_diary_rows),
                    'party': session.party_json(),
                    'party_result': session.party_result,
                    'policy_state': session.policy_state.stored(),
                    'policy_result': session.policy_result,
                    'identity': session.identity(), 'level': session.level,
                    'target': list(session.target),
                    'entry_point': session.entry_point,
                    'resumed': session.resumed,
                    'checkpoint_path': session.checkpoint_path,
                    'delivery': vars(session.delivery),
                    'presentation': vars(session.presentation),
                }, default=repr, sort_keys=True))

            session = PlacedTerminalSession(level='l93_4', target=(103, 122))
            session.open()
            before = frozen()
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'cannot load while a page is open'):
                session.resume(path)
            self.assertEqual(frozen(), before)
            session.dismiss()
            before = frozen()
            cases = (
                (wrong, PlacedSessionRefused,
                 'describes the l10_1 commander owner'),
                (malformed, placed_checkpoint.PlacedCheckpointError,
                 'not complete UTF-8 JSON'),
                # Codec-wide contract (commit 72b4b8234): identity
                # mismatch raises PlacedCheckpointError, not a session
                # refusal; the frozen-state assertions below still pin
                # that nothing changed.
                (resource, placed_checkpoint.PlacedCheckpointError,
                 'resource identity does not match'),
            )
            for bad, error, message in cases:
                with self.assertRaisesRegex(error, message):
                    session.resume(bad)
                self.assertEqual(frozen(), before)

    def test_save_refuses_open_page_and_write_fault_preserves_old_bytes(self):
        session = earn()
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            path = os.path.join(directory, 'farewell.sav')
            session.save(path)
            old = Path(path).read_bytes()
            active = PlacedTerminalSession(level='l1_3', target=(284, 68))
            active.open()
            with self.assertRaises(PlacedSessionRefused):
                active.save(path)
            self.assertEqual(Path(path).read_bytes(), old)
            # The closed saved document remains the adopted path.
            self.assertEqual(session.checkpoint_path, path)
            with mock.patch.object(placed_checkpoint.os, 'replace',
                                   side_effect=OSError('injected replace')):
                with self.assertRaises(OSError):
                    session.save(path)
            self.assertEqual(Path(path).read_bytes(), old)
            self.assertEqual(session.checkpoint_path, path)
            self.assertEqual(
                [name for name in os.listdir(directory)
                 if name.startswith('.placed-farewell-checkpoint-')], [])
            session.save(path)
            self.assertEqual(session.checkpoint_path, path)
            document = json.loads(Path(path).read_text(encoding='utf-8'))
            self.assertEqual(document['profile'],
                             placed_checkpoint.FAREWELL_PROFILE)


if __name__ == '__main__':
    unittest.main()
