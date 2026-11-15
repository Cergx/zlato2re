"""RE-C246: spatial fresh Kotar farewell continuity."""
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

import placed_checkpoint  # noqa: E402
import quest_registration  # noqa: E402
from scene_render import Player  # noqa: E402
from replay.placed_terminal import (PlacedTerminalSession,  # noqa: E402
                                    PlacedSessionRefused)


class TestFarewellWalkCheckpoint(unittest.TestCase):

    def test_ordinary_walk_earn_save_move_load_restart_and_fresh_play(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        choices = []

        class Driver:
            def __init__(self, out):
                self.out = out
                self.stage = 0
                self.fresh = None

            def _choice(self, text):
                line = [row for row in text.splitlines()
                        if row.startswith('Choices:')][-1]
                ordinal, key = re.findall(r'choose (\d+)=(\d+)', line)[0]
                choices.append(int(key))
                return 'choose %s\n' % ordinal

            def readline(self):
                text = self.out.getvalue()
                if self.stage == 0:
                    assert 'nearest=L1_3.P1_Kotar@284,68' in text
                    self.stage = 1
                    return 'open\n'
                if self.stage == 1:
                    assert 'Page 16546' in text
                    self.stage = 2
                    return self._choice(text)
                if self.stage == 2:
                    assert 'Page 12711' in text
                    self.stage = 3
                    return self._choice(text)
                if self.stage == 3:
                    assert 'Page 15151' in text
                    self.stage = 4
                    return self._choice(text)
                if self.stage == 4:
                    assert 'Closed the conversation' in text
                    self.stage = 5
                    return 'walk 1 0 5\n'
                if self.stage == 5:
                    assert 'x=3414 y=643' in text
                    self.stage = 6
                    return 'save %s\n' % target
                if self.stage == 6:
                    assert 'Saved 2183 bytes' in text
                    self.stage = 7
                    return 'walk -1 0 3\n'
                if self.stage == 7:
                    assert 'x=3378 y=643' in text
                    self.stage = 8
                    return 'load %s\n' % target
                if self.stage == 8:
                    assert 'Resumed committed: Kotar_povtor=1, ' \
                           'L1_Svetlograd_s1_MainQuest=1.' in text
                    self.stage = 9
                    return 'status\n'
                if self.stage == 9:
                    assert 'x=3414 y=643' in text
                    self.stage = 10
                    return 'diary\n'
                if self.stage == 10:
                    assert 'root key=482' in text
                    self.stage = 11
                    return 'open\n'
                if self.stage == 11:
                    assert 'speaker transition refused: path produced neither ' \
                           'D_Say nor close request; state unchanged.' in text
                    self.stage = 12
                    return 'diary\n'
                if self.stage == 12:
                    assert text.count('root key=482') == 2
                    self.stage = 13
                    return 'restart\n'
                if self.stage == 13:
                    assert 'Restarted at the declared outside walk start' in text
                    self.stage = 14
                    return 'diary\n'
                if self.stage == 14:
                    assert 'state: empty' in text
                    self.stage = 15
                    return 'status\n'
                if self.stage == 15:
                    assert 'x=3354 y=643' in text
                    self.stage = 16
                    return 'open\n'
                if self.stage == 16:
                    assert 'Page 16546' in text
                    self.fresh = self._choice(text)
                    self.stage = 17
                    return self.fresh
                if self.stage == 17:
                    assert 'Page 12711' in text
                    self.stage = 18
                    return 'quit\n'
                raise AssertionError('driver stage overflow')

        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            target = os.path.join(directory, 'walk.sav')
            out = io.StringIO()
            code = session.run(stdin=Driver(out), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertEqual(choices, [13649, 15021, 13699, 13649])
        self.assertEqual((session.walker.x, session.walker.y), (3354, 643))
        self.assertIsNone(session.calculated_diary)
        self.assertIsNone(session.hero_owner)
        self.assertIn('Page 12711', text)
        self.assertEqual(text.count('state: empty'), 1)

    def test_distinct_walk_process_passive_startup_and_parsed_fresh_play(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.walk_open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        session.walk_run(1, 0, 5)
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            target = os.path.join(directory, 'walk.sav')
            session.walk_save_position(target)
            env = {**os.environ, 'PYTHONPATH': os.path.join(ROOT, 'replay')}
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', target],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, bufsize=1,
                cwd=ROOT, env=env)
            proc.stdin.write('inspect\nstatus\ndiary\nopen\ndiary\nrestart\n'
                             'status\nopen\n')
            proc.stdin.flush()
            lines = []
            fresh = None
            while True:
                line = proc.stdout.readline()
                if not line:
                    break
                lines.append(line)
                if line.startswith('Choices:'):
                    fresh = re.findall(r'choose (\d+)=(\d+)', line)[0]
                    proc.stdin.write('choose %s\n' % fresh[0])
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
        self.assertIsNotNone(fresh)
        self.assertEqual(fresh[1], '13649')
        inspect = json.loads(text[text.index('{"identity"'):].splitlines()[0])
        self.assertTrue(inspect['resumed'])
        self.assertIsNone(inspect['page'])
        self.assertEqual(inspect['walker'], {
            'level': 'l1_3', 'x': 3414, 'y': 643,
            'start': [3354, 643], 'step': 12})
        self.assertIn('x=3414 y=643', text)
        self.assertEqual(text.count('root key=482'), 2)
        self.assertIn('Restarted at the declared outside walk start', text)
        self.assertIn('x=3354 y=643', text)
        self.assertIn('Page 12711', text)
        self.assertNotIn('Traceback', err)

    def test_spatial_load_source_fault_preserves_state_bytes_and_retries(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.walk_open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        session.walk_run(1, 0, 5)
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            target = os.path.join(directory, 'walk.sav')
            session.walk_save_position(target)
            before_bytes = Path(target).read_bytes()
            session.walk_run(-1, 0, 3)
            before = (session.walker.x, session.walker.y, session.walk_start,
                      session.walk_origin_scene is session.walk_scene,
                      session.identity(), session.committed,
                      session.quest_requests, session.calculated_diary,
                      session.hero_owner, session.checkpoint_path)
            original = quest_registration.QuestCatalog.from_pak
            calls = []
            restored = []

            def fail_once(pak):
                if not calls:
                    calls.append(1)
                    quest_registration.QuestCatalog.from_pak = original
                    restored.append(quest_registration.QuestCatalog.from_pak
                                    is original)
                    raise OSError('injected catalog source failure')
                return original(pak)

            with mock.patch.object(quest_registration.QuestCatalog, 'from_pak',
                                   side_effect=fail_once):
                with self.assertRaises(PlacedSessionRefused):
                    session.walk_load_position(target)
            self.assertEqual(restored, [True])
            after = (session.walker.x, session.walker.y, session.walk_start,
                     session.walk_origin_scene is session.walk_scene,
                     session.identity(), session.committed,
                     session.quest_requests, session.calculated_diary,
                     session.hero_owner, session.checkpoint_path)
            self.assertEqual(before, after)
            self.assertEqual(Path(target).read_bytes(), before_bytes)
            session.walk_load_position(target)
            self.assertEqual((session.walker.x, session.walker.y), (3414, 643))
            self.assertEqual(len(session.calculated_diary.roots), 1)

    def test_spatial_save_refuses_open_page_and_non_walk_profile_load(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.walk_open()
        with self.assertRaisesRegex(PlacedSessionRefused,
                                    'cannot save while a page is open'):
            session.walk_save_position(os.path.join(ROOT, 'runs', 'unused.sav'))
        session.dismiss()
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            target = os.path.join(directory, 'direct.sav')
            session.walk_open()
            session.choose(13649)
            session.choose(15021)
            session.choose(13699)
            # Direct schema14 is deliberately not a spatial document.
            direct = PlacedTerminalSession(level='l1_3', target=(284, 68))
            direct.open()
            direct.choose(13649)
            direct.choose(15021)
            direct.choose(13699)
            direct.save(target)
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'not a walker owner checkpoint'):
                session.walk_load_position(target)


if __name__ == '__main__':
    unittest.main()
