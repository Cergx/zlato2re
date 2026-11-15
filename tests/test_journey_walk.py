"""RE-C251: durable earned L1_2 journey and fresh-process continuation."""
import io
import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

import placed_checkpoint  # noqa: E402
import scene_render  # noqa: E402
from replay.placed_terminal import PlacedTerminalSession  # noqa: E402
from tests.test_farewell_walk_checkpoint import FROZEN_KEYS, frozen  # noqa: E402

PROGRESS_KEYS = ('committed_overrides', 'quest_requests', 'current_owner',
                 'calculated_diary', 'calculated_diary_rows')


def inspect(session):
    buf = io.StringIO()
    session.print_inspect(buf)
    return json.loads(buf.getvalue())


def choice_from(segment, label, choices):
    line = [row for row in segment.splitlines()
            if row.startswith('Choices:')][-1]
    ordinal, key = re.findall(r'choose (\d+)=(\d+)', line)[0]
    choices.append((label, ordinal, int(key)))
    return 'choose %s\n' % ordinal


class WriterDriver:
    def __init__(self, session, out, path):
        self.session = session
        self.out = out
        self.path = path
        self.stage = 0
        self.mark = 0
        self.choices = []
        self.boundary = {}
        self.exit_line = None

    def _take(self):
        text = self.out.getvalue()
        segment = text[self.mark:]
        self.mark = len(text)
        return segment

    def readline(self):
        session = self.session
        seg = self._take()
        if self.stage == 0:
            self.stage = 1
            return 'open\n'
        if self.stage == 1:
            assert 'Page 16546' in seg
            self.stage = 2
            return choice_from(seg, 'farewell-1', self.choices)
        if self.stage == 2:
            assert 'Page 12711' in seg
            self.stage = 3
            return choice_from(seg, 'farewell-2', self.choices)
        if self.stage == 3:
            assert 'Page 15151' in seg
            self.stage = 4
            return choice_from(seg, 'farewell-3', self.choices)
        if self.stage == 4:
            assert 'Closed the conversation' in seg
            self.boundary['earned'] = inspect(session)
            self.boundary['earned_frozen'] = frozen(session)
            self.stage = 5
            return 'exits\n'
        if self.stage == 5:
            line = next(row.strip() for row in seg.splitlines()
                        if row.strip().startswith('exit-select '))
            parts = line.split()
            assert parts == ['exit-select', 'tg_exit_L1_2.scr', '28', '2935']
            self.exit_line = line
            self.stage = 6
            return line + '\n'
        if self.stage == 6:
            assert ('Exit handoff: L1_2 entry=L1_2_e_L1_3 x=309 y=51 '
                    'direction=3' in seg)
            self.boundary['installed'] = inspect(session)
            self.stage = 7
            return 'save %s\n' % self.path
        if self.stage == 7:
            assert ('Saved 2871 bytes to %s' % self.path) in seg
            self.boundary['saved_frozen'] = frozen(session)
            self.boundary['document_bytes'] = Path(self.path).read_bytes()
            self.stage = 8
            return 'restart\n'
        if self.stage == 8:
            assert ('Restarted at the declared outside walk start; no page '
                    'was published' in seg)
            self.boundary['restart'] = inspect(session)
            self.boundary['restart_frozen'] = frozen(session)
            self.stage = 9
            return 'open\n'
        if self.stage == 9:
            assert 'Page 16546 (L1_3.P1_Kotar)' in seg
            assert 'choose 1=13649' in seg
            self.stage = 10
            return 'dismiss\n'
        if self.stage == 10:
            self.stage = 11
            return 'load %s\n' % self.path
        if self.stage == 11:
            assert 'Resumed committed: Kotar_povtor=1, ' \
                   'L1_Svetlograd_s1_MainQuest=1' in seg
            self.boundary['loaded'] = inspect(session)
            self.boundary['loaded_frozen'] = frozen(session)
            self.stage = 12
            return 'inspect\n'
        if self.stage == 12:
            assert '{"identity"' in seg
            self.stage = 13
            return 'quit\n'
        raise AssertionError('writer stage overflow')


class TestJourneyWalk(unittest.TestCase):

    def test_destination_save_restart_load_and_fresh_process_priest(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            path = os.path.join(directory, 'journey.json')
            session = PlacedTerminalSession(level='l1_3', target=(284, 68))
            session.walk_enable()
            out = io.StringIO()
            driver = WriterDriver(session, out, path)
            code = session.run(stdin=driver, stdout=out)
            self.assertEqual(code, 0)
            self.assertIn(driver.exit_line,
                          'exit-select tg_exit_L1_2.scr 28 2935')
            self.assertEqual([(label, key)
                              for label, _ordinal, key in driver.choices],
                             [('farewell-1', 13649), ('farewell-2', 15021),
                              ('farewell-3', 13699)])
            self.assertEqual(set(driver.boundary['earned_frozen']), FROZEN_KEYS)
            self.assertEqual(set(driver.boundary['saved_frozen']), FROZEN_KEYS)
            document = json.loads(driver.boundary['document_bytes'])
            self.assertEqual(document['schema'],
                             placed_checkpoint.JOURNEY_WALK_SCHEMA)
            self.assertEqual(document['profile'],
                             placed_checkpoint.JOURNEY_WALK_PROFILE)
            self.assertEqual(document['boundary'], 'closed')
            self.assertEqual(document['identity'], {
                'level': 'l1_2', 'target': [309, 51], 'area_key': 'RL_5',
                'seed': 12345,
                'entry_point': {
                    'name': 'L1_2_e_L1_3', 'x': 309, 'y': 51,
                    'direction': 3, 'source_level': 'l1_3',
                    'script_name': 'tg_exit_L1_2.scr',
                    'target_level': 'L1_2'}})
            self.assertEqual(document['origin'], {
                'level': 'l1_3', 'target': [284, 68], 'area_key': 'RL_5',
                'seed': 12345, 'start': [3354, 643]})
            self.assertEqual(document['walker'], {
                'level': 'l1_2', 'target': [309, 51],
                'start': [3354, 643], 'x': 3714, 'y': 463, 'step': 12})
            self.assertEqual(document['committed'],
                             {'Kotar_povtor': 1.0,
                              'L1_Svetlograd_s1_MainQuest': 1.0})
            self.assertEqual(document['diary']['pending'], [])
            self.assertEqual(document['requests'][0]['reference'], 'road')
            self.assertEqual(document['requests'][1]['stage_reference'],
                             'road_1')
            earned = {key: driver.boundary['earned'][key]
                      for key in PROGRESS_KEYS}
            loaded = {key: driver.boundary['loaded'][key]
                      for key in PROGRESS_KEYS}
            self.assertEqual(loaded, earned)
            self.assertEqual(driver.boundary['restart']['walker'], {
                'level': 'l1_3', 'x': 3354, 'y': 643,
                'start': [3354, 643], 'step': 12})
            self.assertIsNone(driver.boundary['restart']['current_owner'])
            self.assertEqual(driver.boundary['restart']['quest_requests'], [])
            self.assertIsNone(driver.boundary['restart']['calculated_diary'])
            self.assertEqual(driver.boundary['restart']['calculated_diary_rows'],
                             [])
            self.assertEqual(driver.boundary['loaded']['identity']['level'],
                             'l1_2')
            self.assertEqual(driver.boundary['loaded']['walker'], {
                'level': 'l1_2', 'x': 3714, 'y': 463,
                'start': [3354, 643], 'step': 12})
            self.assertEqual(Path(path).read_bytes(),
                             driver.boundary['document_bytes'])
            child = self._run_child(path)
            self.assertEqual(child['exit_code'], 0, child['stderr'])
            self.assertTrue(child['startup'])
            self.assertNotIn('Page ', child['startup'])
            self.assertEqual(child['speaker'], 'L0.P741_priest1')
            self.assertEqual(child['choice'], ('1', '568'))
            self.assertEqual(child['inspect']['committed_overrides'], {
                'Kotar_povtor': 1.0, 'L1_Svetlograd_s1_MainQuest': 1.0})
            self.assertEqual(len(child['inspect']['quest_requests']), 2)
            self.assertEqual(child['inspect']['walker'], {
                'level': 'l1_2', 'x': 3546, 'y': 487,
                'start': [3354, 643], 'step': 12})

    def _run_child(self, path):
        env = {**os.environ, 'PYTHONPATH': os.path.join(ROOT, 'replay')}
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', path],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, bufsize=1, cwd=ROOT, env=env)
        lines = []
        messages = queue.Queue()

        def reader():
            try:
                for line in proc.stdout:
                    messages.put(line)
            except Exception:
                pass

        threading.Thread(target=reader, daemon=True).start()

        def until(predicate, timeout=60):
            while True:
                line = messages.get(timeout=timeout)
                lines.append(line)
                if predicate(line):
                    return line

        try:
            until(lambda line: 'Walker: x=3714 y=463' in line)
            startup = ''.join(lines)
            proc.stdin.write('speakers\n')
            proc.stdin.flush()
            speaker_line = until(
                lambda line: 'person=L0.P741_priest1' in line)
            speaker = re.search(r'select=speaker (\S+)', speaker_line).group(1)
            proc.stdin.write('go %s\n' % speaker)
            proc.stdin.flush()
            until(lambda line: 'Arrived:' in line)
            proc.stdin.write('open\n')
            proc.stdin.flush()
            until(lambda line: 'Page 5224' in line)
            choice_line = until(lambda line: line.startswith('Choices:'))
            choice = re.findall(r'choose (\d+)=(\d+)', choice_line)[0]
            proc.stdin.write('choose %s\n' % choice[0])
            proc.stdin.flush()
            until(lambda line: 'Closed without a page' in line)
            proc.stdin.write('inspect\nquit\n')
            proc.stdin.flush()
            until(lambda line: 'Session closed' in line)
            proc.wait(timeout=60)
            stderr = proc.stderr.read()
            inspections = [json.loads(line[line.index('{'):])
                           for line in lines if '{"identity"' in line]
            self.assertTrue(inspections)
            return {'exit_code': proc.returncode, 'stderr': stderr,
                    'startup': startup, 'speaker': speaker,
                    'choice': choice, 'inspect': inspections[-1]}
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=30)
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                try:
                    stream.close()
                except Exception:
                    pass

    def test_post_decode_preinstall_load_fault_and_atomic_refusals(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            path = os.path.join(directory, 'journey.json')
            session = PlacedTerminalSession(level='l1_3', target=(284, 68))
            session.walk_enable()
            session.walk_open()
            session.choose(13649)
            session.choose(15021)
            session.choose(13699)
            session.walk_exit_select('tg_exit_L1_2.scr', 28, 2935, io.StringIO())
            session.walk_save_position(path)
            session.walk_restart()
            before = frozen(session)
            before_bytes = Path(path).read_bytes()
            real_player = scene_render.Player
            restored = []

            def fail_once(*args, **kwargs):
                scene_render.Player = real_player
                restored.append(scene_render.Player is real_player)
                raise OSError('injected destination preparation failure')

            out = io.StringIO()
            boundary = {}

            class Driver:
                stage = 0

                def readline(self):
                    if self.stage == 0:
                        boundary['before'] = frozen(session)
                        self.stage = 1
                        return 'load %s\n' % path
                    if self.stage == 1:
                        boundary['after_fault'] = frozen(session)
                        self.stage = 2
                        return 'load %s\n' % path
                    if self.stage == 2:
                        boundary['after_retry'] = frozen(session)
                        self.stage = 3
                        return 'quit\n'
                    raise AssertionError('driver stage overflow')

            with mock.patch.object(scene_render, 'Player', side_effect=fail_once):
                code = session.run(stdin=Driver(), stdout=out)
            self.assertEqual(code, 0)
            text = out.getvalue()
            self.assertEqual(restored, [True])
            self.assertIn('Refused: injected destination preparation failure; '
                          'state unchanged.', text)
            self.assertEqual(boundary['before'], boundary['after_fault'])
            self.assertEqual(boundary['after_retry']['identity']['level'], 'l1_2')
            self.assertEqual(Path(path).read_bytes(), before_bytes)
            self.assertEqual(session.level, 'l1_2')
            self.assertEqual((session.walker.x, session.walker.y), (3714, 463))
            # Open-page and malformed-document refusals stay atomic.
            session.walk_go('L0.P741_priest1', io.StringIO())
            session.walk_open()
            page_open = frozen(session)
            bad = os.path.join(directory, 'bad.json')
            Path(bad).write_text('{"schema":16}', encoding='utf-8')
            try:
                session.walk_load_journey_position(path)
            except Exception:
                pass
            else:
                self.fail('open-page journey load was admitted')
            self.assertEqual(frozen(session), page_open)
            with self.assertRaises(Exception):
                session.walk_load_journey_position(bad)
            self.assertEqual(frozen(session), page_open)


if __name__ == '__main__':
    unittest.main()
