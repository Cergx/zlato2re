import io
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from replay.zemfira_terminal import ZemfiraTerminalSession
import replay.zemfira_terminal as terminal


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

    def test_actual_process_runs_order_and_party_continuity(self):
        commands = (
            'inspect\n3\ninspect\n1\ninspect\n1\nreenter\ninspect\n'
            '2\ninspect\n1\ninspect\nreenter\ninspect\n1\ndismiss\n'
            'reenter\ninspect\nquit\n')
        completed = _run_terminal(commands)
        self.assertEqual(completed.returncode, 0,
                         completed.stdout + completed.stderr)
        self.assertEqual(completed.stderr, '')
        output = completed.stdout
        self.assertIn('Applied generated reply 0x1127', output)
        self.assertIn('Applied generated reply 0x115B', output)
        self.assertIn('Applied generated reply 0x238', output)
        self.assertIn('Phrase 0x112A: Конечно. Что ты хотел?', output)
        self.assertIn('Phrase 0x260D: Хорошо, я так и сделаю.', output)
        self.assertIn('reply 0x116E] [not offered:', output)
        self.assertIn('reply 0x1196] [not offered:', output)
        self.assertIn('Phrase 0x383: Как скажешь, Cergx . Только возвращайся, ладно?',
                      output)
        self.assertEqual(output.count('Phrase 0x376:'), 2)
        self.assertEqual(output.count('Phrase 0x3AF2:'), 2)
        self.assertEqual(
            output.count('Persisted RL_5 inputs: '
                         'L23_zevfira_povtor=10.0, HeroHasParty=2.0.'),
            8)
        self.assertIn('Admitted party roster: empty (companion count 0).',
                      output)

        policy_records = []
        page_records = []
        for line in output.splitlines():
            if 'Stored policy/readback: ' in line:
                encoded = line.split('Stored policy/readback: ', 1)[1]
                policy_records.append(json.loads(encoded.rstrip('.')))
            if 'Current page payload: ' in line:
                encoded = line.split('Current page payload: ', 1)[1]
                page_records.append(json.loads(encoded))
        self.assertEqual(len(policy_records), 8)
        self.assertEqual(len(page_records), 8)
        self.assertEqual(
            [record['status'] for record in policy_records],
            ['unknown', 'unknown'] + ['stored'] * 6)
        self.assertEqual(
            [record['active_in_roster'] for record in policy_records],
            [True, True, True, True, True, False, True, True])
        self.assertIsNone(policy_records[0]['policy_code'])
        self.assertIsNone(policy_records[1]['policy_code'])
        for record in policy_records[2:]:
            self.assertEqual(record['policy_code'], 1)
            self.assertEqual(record['policy_name'], 'CMD_ALLY_ALL_TARGET')
            self.assertEqual(record['readback']['readback'], 'POLICY_SET')
            self.assertFalse(record['readback']['decision_supported'])
            self.assertIsNone(record['state_flag'])
        self.assertEqual(page_records[1]['keys'], [4394, 4443, 4462, 4502])
        self.assertEqual(page_records[2]['keys'], [9741, 568])
        self.assertEqual(page_records[2]['source_lines'],
                         ['Хорошо, я так и сделаю.', '*уйти*'])
        self.assertEqual(page_records[2]['presented_lines'],
                         ['Хорошо, я так и сделаю.', '*уйти*'])
        self.assertEqual(page_records[3]['keys'], [886, 892, 6645, 4391])
        self.assertEqual(page_records[4]['keys'], [899, 900])
        self.assertEqual(
            page_records[4]['source_lines'][0],
            'Как скажешь, %%HeroName . Только возвращайся, ладно?')
        self.assertEqual(
            page_records[4]['presented_lines'][0],
            'Как скажешь, Cergx . Только возвращайся, ладно?')
        self.assertNotIn('%%HeroName', '\n'.join(
            line for record in page_records if record is not None
            for line in record['presented_lines']))
        self.assertIsNone(page_records[5])
        self.assertEqual(page_records[6]['keys'], [15090, 15088])
        self.assertEqual(page_records[7]['keys'], [15090, 15088])

    def test_target_policy_effect_ablation_is_atomic_and_retryable(self):
        session = ZemfiraTerminalSession()
        stream = io.StringIO()
        session._choose(3, stream)
        self.assertEqual(session.snapshot()['page_keys'],
                         (4394, 4443, 4462, 4502))
        before = session.snapshot()
        original = terminal.apply_zemfira_branch

        def disconnected_policy_edge(candidate, calculated):
            if calculated.get('policy_commands'):
                return None
            return original(candidate, calculated)

        terminal.apply_zemfira_branch = disconnected_policy_edge
        try:
            session._choose(1, stream)
            self.assertEqual(session.snapshot(), before)
            self.assertIn('Refused: shared ally-policy effect did not update '
                          'stored state', stream.getvalue())
            self.assertNotIn('Phrase 0x260D:', stream.getvalue())
        finally:
            terminal.apply_zemfira_branch = original

        session._choose(1, stream)
        after_retry = session.snapshot()
        self.assertEqual(after_retry['page_keys'], (9741, 568))
        self.assertEqual(after_retry['policy_state']['status'], 'stored')
        self.assertEqual(after_retry['policy_state']['policy_code'], 1)
        self.assertEqual(after_retry['policy_state']['readback']['readback'],
                         'POLICY_SET')
        self.assertFalse(
            after_retry['policy_state']['readback']['decision_supported'])

        read_only = session.snapshot()
        session._print_inspection(stream)
        session._print_help(stream)
        self.assertEqual(session.snapshot(), read_only)

    def test_other_authored_targeting_rows_remain_unoffered_atomically(self):
        session = ZemfiraTerminalSession()
        stream = io.StringIO()
        session._choose(3, stream)
        self.assertEqual(session.offered_keys, (4443,))
        before = session.snapshot()
        for row in (2, 3):  # 4462 and 4502 are visible, not offered.
            session._choose(row, stream)
            self.assertEqual(session.snapshot(), before)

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
