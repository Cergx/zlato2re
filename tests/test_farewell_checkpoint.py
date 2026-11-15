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
                input='diary\ndiary\nopen\ndiary\nrestart\ndiary\nquit\n',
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
