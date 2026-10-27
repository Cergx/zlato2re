import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from automation.host_paths import assert_writable_target, resolve_host_path


def _run_terminal(commands, *arguments):
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    return subprocess.run(
        [sys.executable, '-m', 'replay.kotar_terminal', *arguments],
        input=commands, cwd=ROOT, env=environment,
        capture_output=True, text=True, encoding='utf-8', timeout=120)


def _checkpoint_session(path):
    with open(path, 'r', encoding='utf-8') as stream:
        document = json.load(stream)
    if (document.get('format') != 'zlato2re-port-kotar-checkpoint'
            or document.get('profile') != 'calculated-kotar-closed-session-v1'):
        raise AssertionError('terminal did not write the existing Kotar profile')
    return document['session']


def _checkpoint_bytes(path):
    with open(path, 'rb') as stream:
        return stream.read()


class KotarTerminalCheckpointProcessTests(unittest.TestCase):
    def test_earned_state_resumes_and_repeat_survives_fresh_processes(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-checkpoint-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            first = _run_terminal(
                'unknown\n0\n1\n1\n1\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            self.assertTrue(os.path.isfile(checkpoint))

            earned = _checkpoint_session(checkpoint)
            self.assertEqual(earned['scene'], 'l1_3')
            self.assertEqual(earned['admission_phase'], 'closed_initial')
            self.assertEqual(earned['script_state']['Kotar_povtor'], 1.0)
            items = {row['item_reference']: row
                     for row in earned['owner']['current_owner']['items']}
            self.assertEqual(items[812]['amount'], 1000)
            self.assertEqual(items[1019]['amount'], 1)
            roots = earned['diary']['roots']
            self.assertEqual(len(roots), 1)
            self.assertEqual(roots[0]['key'], 482)
            self.assertEqual(roots[0]['date_words'], [1124, 5, 11])
            self.assertEqual(roots[0]['children'], [483])
            self.assertEqual(earned['quests']['pending'], [])
            self.assertEqual(earned['quests']['roots'], roots)
            self.assertFalse(earned['delivery']['active'])
            self.assertTrue(earned['presentation']['closed'])
            self.assertEqual(earned['presentation']['cached_id'],
                             earned['delivery']['generation'])
            self.assertEqual(earned['presentation']['mirror_id'],
                             earned['delivery']['generation'])

            good_bytes = _checkpoint_bytes(checkpoint)
            refused_save = _run_terminal(
                'save\ninspect\nquit\n', '--checkpoint-path', checkpoint)
            self.assertEqual(refused_save.returncode, 0,
                             refused_save.stdout + refused_save.stderr)
            self.assertEqual(_checkpoint_bytes(checkpoint), good_bytes)
            self.assertIn('Item reference 1019 count: 0', refused_save.stdout)

            repeat = _run_terminal(
                'inspect\nrepeat\n1\nsave\nquit\n',
                '--resume-checkpoint', checkpoint)
            self.assertEqual(repeat.returncode, 0, repeat.stdout + repeat.stderr)
            closed_repeat = _checkpoint_session(checkpoint)
            self.assertEqual(closed_repeat['admission_phase'], 'closed_repeat')
            self.assertEqual(closed_repeat['script_state']['Kotar_povtor'], 2.0)
            self.assertEqual(closed_repeat['owner'], earned['owner'])
            self.assertEqual(closed_repeat['quests']['roots'], roots)
            self.assertEqual(closed_repeat['diary']['roots'], roots)
            self.assertEqual(closed_repeat['quests']['pending'], [])
            self.assertFalse(closed_repeat['delivery']['active'])
            self.assertTrue(closed_repeat['presentation']['closed'])
            self.assertEqual(closed_repeat['presentation']['cached_id'],
                             closed_repeat['delivery']['generation'])
            self.assertEqual(closed_repeat['presentation']['mirror_id'],
                             closed_repeat['delivery']['generation'])
            self.assertEqual(
                closed_repeat['clock']['year'], earned['clock']['year'])
            self.assertEqual(
                closed_repeat['clock']['month'], earned['clock']['month'])
            self.assertEqual(
                closed_repeat['clock']['day'], earned['clock']['day'])

            settled_bytes = _checkpoint_bytes(checkpoint)
            unsupported = _run_terminal(
                'inspect\nrepeat\n1\nquit\n', '--resume-checkpoint', checkpoint)
            self.assertEqual(unsupported.returncode, 0,
                             unsupported.stdout + unsupported.stderr)
            self.assertNotIn('Selected generated reply', unsupported.stdout)
            self.assertEqual(_checkpoint_bytes(checkpoint), settled_bytes)
            eof = _run_terminal('', '--resume-checkpoint', checkpoint)
            self.assertEqual(eof.returncode, 0, eof.stdout + eof.stderr)
            self.assertEqual(_checkpoint_bytes(checkpoint), settled_bytes)

    def test_corrupt_checkpoint_refuses_then_exact_restore_resumes(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-corrupt-checkpoint-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            earned = _run_terminal(
                '1\n1\n1\nsave\nquit\n', '--checkpoint-path', checkpoint)
            self.assertEqual(earned.returncode, 0, earned.stdout + earned.stderr)
            saved_bytes = _checkpoint_bytes(checkpoint)

            corrupt_bytes = b'{"format":'
            with open(checkpoint, 'wb') as stream:
                stream.write(corrupt_bytes)
            refused = _run_terminal('', '--resume-checkpoint', checkpoint)
            self.assertEqual(refused.returncode, 2, refused.stdout + refused.stderr)
            self.assertEqual(refused.stdout, '')
            self.assertIn('Kotar terminal refused:', refused.stderr)
            self.assertEqual(_checkpoint_bytes(checkpoint), corrupt_bytes)

            with open(checkpoint, 'wb') as stream:
                stream.write(saved_bytes)
            self.assertEqual(_checkpoint_bytes(checkpoint), saved_bytes)
            resumed = _run_terminal(
                'inspect\nquit\n', '--resume-checkpoint', checkpoint)
            self.assertEqual(resumed.returncode, 0, resumed.stdout + resumed.stderr)
            self.assertIn('Restored settled phase: closed_initial.', resumed.stdout)
            self.assertIn('Item reference 1019 count: 1', resumed.stdout)
            self.assertEqual(_checkpoint_bytes(checkpoint), saved_bytes)

    def test_resume_outside_project_refuses_before_terminal_admission(self):
        outside = os.path.join(
            os.path.dirname(ROOT), 'zlato2re-outside-terminal-checkpoint.json')
        self.assertNotEqual(os.path.commonpath((ROOT, outside)), ROOT)
        result = _run_terminal('', '--resume-checkpoint', outside)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main()
