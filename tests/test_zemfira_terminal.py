import io
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from replay.zemfira_terminal import ZemfiraTerminalSession


def _run_terminal(commands):
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    return subprocess.run(
        [sys.executable, '-B', '-m', 'replay.zemfira_terminal'],
        input=commands, cwd=ROOT, env=environment,
        capture_output=True, text=True, encoding='utf-8', timeout=120)


class ZemfiraTerminalTests(unittest.TestCase):
    def test_actual_process_runs_supported_party_reentry_without_duplicate(self):
        completed = _run_terminal(
            'inspect\n1\ninspect\n2\n1\ninspect\n1\nreenter\n'
            'inspect\n1\ndismiss\nreenter\ninspect\ndismiss\nquit\n')
        self.assertEqual(completed.returncode, 0,
                         completed.stdout + completed.stderr)
        self.assertEqual(completed.stderr, '')
        output = completed.stdout
        self.assertIn('Phrase 0x376: О чем ты хотел поговорить?', output)
        self.assertIn('reply 0x19F5', output)
        self.assertIn('Как скажешь, Cergx . Только возвращайся, ладно?', output)
        self.assertNotIn('%%HeroName', output)
        self.assertIn("Session overrides: {'L23_zevfira_povtor': 4.0}.", output)
        self.assertIn('Admitted party roster: empty (companion count 0).', output)
        self.assertIn('Delivery: active=False generation=3; presentation closed=True',
                      output)
        self.assertIn('Current page: none; offered keys: none.', output)
        self.assertEqual(output.count('Phrase 0x3AF2:'), 2)
        self.assertIn('Session L23_zevfira_povtor=4.0; HeroHasParty=2.0.',
                      output)
        self.assertEqual(
            output.count('Admitted party roster: L2_1.P143_Zemfira '
                         '(companion count 1).'), 4)
        self.assertIn('reply 0x3AF0] [not offered:', output)
        self.assertIn('Page dismissed by explicit PORT_ONLY policy', output)

    def test_unoffered_and_closed_choices_preserve_live_state(self):
        session = ZemfiraTerminalSession()
        stream = io.StringIO()

        before = session.snapshot()
        session._choose(1, stream)  # Authored 892 is not in this bounded route.
        self.assertEqual(session.snapshot(), before)
        session._choose(0, stream)
        self.assertEqual(session.snapshot(), before)

        session._choose(2, stream)  # 6645 -> 899.
        self.assertEqual(session.snapshot()['page_keys'], (899, 900))
        self.assertEqual(
            session.page['source_lines'][0],
            'Как скажешь, %%HeroName . Только возвращайся, ладно?')
        self.assertEqual(
            session.page['lines'][0],
            'Как скажешь, Cergx . Только возвращайся, ладно?')
        self.assertEqual(
            session.page['hero_name_source'],
            'evidence/rl5-hero-name-capture.json#admitted_capture')
        session._choose(1, stream)  # 900 -> remove/write/close.
        closed = session.snapshot()
        self.assertFalse(closed['delivery']['active'])
        self.assertTrue(closed['presentation']['closed'])
        self.assertEqual(closed['party_members'], ())
        self.assertEqual(
            closed['session_state']['L23_zevfira_povtor'], 4.0)
        session._choose(1, stream)  # Closed pages have no selectable rows.
        self.assertEqual(session.snapshot(), closed)

        session._enter(stream=stream)
        reentry = session.snapshot()
        self.assertEqual(reentry['page_keys'], (15090, 15088))
        self.assertEqual(reentry['offered_keys'], ())
        session._choose(1, stream)  # 15088 remains outside the bounded route.
        self.assertEqual(session.snapshot(), reentry)


if __name__ == '__main__':
    unittest.main()
