import copy
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from replay.dialogue_entry import zemfira_target_marker
from replay.zemfira_terminal import ZemfiraTerminalSession
import replay.zemfira_terminal as terminal
from ground_movement import CELL_SIZE


def _run_terminal(commands, *arguments):
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    return subprocess.run(
        [sys.executable, '-B', '-m', 'replay.zemfira_terminal', *arguments],
        input=commands, cwd=ROOT, env=environment,
        capture_output=True, text=True, encoding='utf-8', timeout=120)


def _current_talk_command(session):
    x, y = zemfira_target_marker(session.movement.camera)['screen_point']
    return 'talk %d %d' % (x, y)


class ZemfiraTerminalTests(unittest.TestCase):
    def test_actual_process_talks_to_party_repeat_without_duplicate(self):
        talk = _current_talk_command(ZemfiraTerminalSession())
        commands = (
            'inspect\n1\ninspect\n2\n1\ninspect\n1\n%s\n'
            'inspect\ndismiss\n%s\ninspect\ndismiss\nquit\n'
        ) % (talk, talk)
        completed = _run_terminal(commands)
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
        self.assertIn('reply 0x3AF0] [calculated PORT_ONLY choice]', output)
        self.assertIn('Page dismissed by explicit PORT_ONLY policy', output)

    def test_actual_process_runs_order_and_party_continuity_via_talk(self):
        talk = _current_talk_command(ZemfiraTerminalSession())
        commands = (
            'inspect\n3\ninspect\n1\ninspect\n1\n%s\ninspect\n'
            '2\ninspect\n1\ninspect\n%s\ninspect\n1\ndismiss\n'
            '%s\ninspect\nquit\n'
        ) % (talk, talk, talk)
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
        self.assertIn('Phrase 0x383: Как скажешь, Cergx . Только возвращайся, ладно?',
                      output)
        self.assertEqual(output.count('Phrase 0x376:'), 3)
        self.assertEqual(output.count('Phrase 0x3AF2:'), 1)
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
        self.assertEqual(page_records[7]['keys'], [886, 892, 6645, 4391])

    def test_actual_process_orders_cancel_and_party_continuity_after_movement(self):
        probe = ZemfiraTerminalSession()
        stream = io.StringIO()
        for row in (3, 1, 1):
            probe._choose(row, stream)
        probe._walk('walk 514 331', stream)
        probe._camera_command('pan -20 0', stream)
        talk = _current_talk_command(probe)
        commands = (
            '3\n1\n1\nwalk 514 331\npan -20 0\ninspect\n%s\n'
            '3\n2\ninspect\n1\ninspect\n%s\n3\n3\ninspect\n'
            '%s\n3\n1\ninspect\n1\ninspect\n%s\n2\n1\ninspect\n'
            '%s\ninspect\ndismiss\n%s\ninspect\ndismiss\ninspect\nquit\n'
        ) % (talk, talk, talk, talk, talk, talk)
        completed = _run_terminal(commands)
        self.assertEqual(completed.returncode, 0,
                         completed.stdout + completed.stderr)
        self.assertEqual(completed.stderr, '')
        self.assertIn('Walk settled arrival (PORT_ONLY): ', completed.stdout)
        self.assertIn('Applied generated reply 0x116E', completed.stdout)
        self.assertIn('Applied generated reply 0x1196', completed.stdout)
        self.assertIn('Applied generated reply 0x115B', completed.stdout)

        def records(label, trailing_period=False):
            result = []
            for line in completed.stdout.splitlines():
                if label not in line:
                    continue
                payload = line.split(label, 1)[1]
                if trailing_period:
                    self.assertTrue(payload.endswith('.'), payload)
                    payload = payload[:-1]
                result.append(json.loads(payload))
            return result

        policies = records('Stored policy/readback: ', True)
        pages = records('Current page payload: ')
        movement = records('Movement (read-only): ', True)
        self.assertEqual([len(policies), len(pages), len(movement)], [10, 10, 10])
        self.assertIsNone(pages[0])
        self.assertEqual(pages[1]['keys'], [4512, 568])
        self.assertIsNone(pages[2])
        self.assertIsNone(pages[3])
        self.assertEqual(pages[4]['keys'], [9741, 568])
        self.assertIsNone(pages[5])
        self.assertIsNone(pages[6])
        self.assertEqual(pages[7]['keys'], [15090, 15088])
        self.assertEqual(pages[8]['keys'], [15090, 15088])
        self.assertIsNone(pages[9])
        self.assertEqual(policies[1]['policy_code'], 0)
        self.assertEqual(policies[1]['state_flag'], 1)
        self.assertEqual(policies[1]['readback']['readback'], 'NO_POLICY')
        self.assertEqual(policies[1]['readback']['decision'], 'FLEE')
        self.assertEqual(policies[3]['policy_code'], 0)
        self.assertEqual(policies[3]['state_flag'], 1)
        self.assertEqual(policies[4]['policy_code'], 1)
        self.assertEqual(policies[4]['state_flag'], 1)
        self.assertEqual(policies[4]['readback']['readback'], 'POLICY_SET')
        self.assertFalse(policies[4]['readback']['decision_supported'])
        self.assertEqual(policies[6]['active_in_roster'], False)
        self.assertTrue(policies[7]['active_in_roster'])
        self.assertEqual(policies[7]['state_flag'], 1)
        self.assertTrue(policies[8]['active_in_roster'])
        self.assertEqual(policies[8]['state_flag'], 1)
        self.assertEqual(movement[0]['current_cell'], [57, 69])
        self.assertEqual(movement[0]['camera'], [156, 294])
        self.assertFalse(movement[0]['moving'])

    def test_talk_requires_current_marker_and_refuses_atomically(self):
        session = ZemfiraTerminalSession()
        stream = io.StringIO()

        active = session.snapshot()
        session._talk(_current_talk_command(session), stream)
        self.assertEqual(session.snapshot(), active)
        session._talk('talk 598 nope', stream)
        self.assertEqual(session.snapshot(), active)
        session._talk('talk 1024 502', stream)
        self.assertEqual(session.snapshot(), active)

        session._choose(2, stream)
        session._choose(1, stream)
        closed = session.snapshot()
        camera_before_pan = tuple(session.movement.camera)
        original_marker = zemfira_target_marker(session.movement.camera)
        session._print_inspection(stream)
        self.assertEqual(session.snapshot(), closed)
        self.assertIn(
            'Target marker (PORT_ONLY; derived from current camera): %s.' %
            json.dumps(original_marker, ensure_ascii=False, sort_keys=True),
            stream.getvalue())

        session._camera_command('pan -20 0', stream)
        self.assertNotEqual(tuple(session.movement.camera), camera_before_pan)
        current_marker = zemfira_target_marker(session.movement.camera)
        self.assertNotEqual(original_marker['screen_point'],
                            current_marker['screen_point'])
        before_stale = session.snapshot()
        old_x, old_y = original_marker['screen_point']
        session._talk('talk %d %d' % (old_x, old_y), stream)
        self.assertEqual(session.snapshot(), before_stale)

        session.movement.moving = True
        unsettled = session.snapshot()
        x, y = current_marker['screen_point']
        session._talk('talk %d %d' % (x, y), stream)
        self.assertEqual(session.snapshot(), unsettled)
        session.movement.moving = False

        before_entry = session.snapshot()
        session._talk('talk %d %d' % (x, y), stream)
        entered = session.snapshot()
        self.assertEqual(entered['page_keys'], (15090, 15088))
        self.assertEqual(entered['party_members'],
                         ('L2_1.P143_Zemfira',))
        self.assertEqual(entered['movement'], before_entry['movement'])
        output = stream.getvalue()
        self.assertIn('talk coordinates must be signed decimal integers',
                      output)
        self.assertIn('coordinates outside the captured 1024x720 viewport',
                      output)
        self.assertIn('talk requires a closed, settled supported boundary',
                      output)
        self.assertIn('point misses the current target marker; state unchanged.',
                      output)

    def test_target_hit_disconnect_preserves_boundary_and_retries_same_talk(self):
        session = ZemfiraTerminalSession()
        stream = io.StringIO()
        session._choose(3, stream)
        session._choose(1, stream)
        session._choose(1, stream)
        session._talk(_current_talk_command(session), stream)
        session._choose(2, stream)
        session._choose(1, stream)
        session._talk(_current_talk_command(session), stream)
        session._dismiss(stream)

        before = session.snapshot()
        talk = _current_talk_command(session)
        x, y = zemfira_target_marker(session.movement.camera)['screen_point']
        self.assertIsNone(before['page'])
        self.assertFalse(before['delivery']['active'])
        self.assertTrue(before['presentation']['closed'])
        self.assertEqual(before['reentry_kind'], 'party_repeat')
        self.assertEqual(before['party_members'], ('L2_1.P143_Zemfira',))
        self.assertEqual(before['session_state'], {
            'L23_zevfira_povtor': 4.0,
            'HeroHasParty': 2.0,
        })

        original = terminal.zemfira_target_hit
        injected = []
        commands = []

        def disconnected(x_value, y_value, camera):
            injected.append((x_value, y_value, tuple(camera)))
            self.assertIs(terminal.zemfira_target_hit, disconnected)
            terminal.zemfira_target_hit = original
            raise OSError('test-only Zemfira target-hit connection disconnect')

        try:
            terminal.zemfira_target_hit = disconnected
            commands.append(talk)
            session._talk(commands[-1], stream)
            self.assertEqual(session.snapshot(), before)
            self.assertIs(terminal.zemfira_target_hit, original)

            commands.append(talk)
            session._talk(commands[-1], stream)
        finally:
            terminal.zemfira_target_hit = original

        self.assertEqual(commands, [talk, talk])
        self.assertEqual(injected, [(x, y, tuple(session.movement.camera))])
        self.assertEqual(session.snapshot()['page_keys'], (15090, 15088))
        self.assertEqual(session.snapshot()['party_members'],
                         ('L2_1.P143_Zemfira',))
        self.assertEqual(session.snapshot()['session_state'], {
            'L23_zevfira_povtor': 4.0,
            'HeroHasParty': 2.0,
        })
        self.assertIs(terminal.zemfira_target_hit, original)

    def test_actual_process_uses_marker_after_camera_pan(self):
        probe = ZemfiraTerminalSession()
        probe._choose(2, io.StringIO())
        probe._choose(1, io.StringIO())
        old_x, old_y = zemfira_target_marker(
            probe.movement.camera)['screen_point']
        probe._camera_command('pan -20 0', io.StringIO())
        current = _current_talk_command(probe)
        current_x, current_y = zemfira_target_marker(
            probe.movement.camera)['screen_point']
        self.assertNotEqual((old_x, old_y), (current_x, current_y))

        commands = (
            '2\n1\ninspect\npan -20 0\ninspect\n'
            'talk %d %d\ninspect\n%s\ninspect\nquit\n'
        ) % (old_x, old_y, current)
        completed = _run_terminal(commands)
        self.assertEqual(completed.returncode, 0,
                         completed.stdout + completed.stderr)
        self.assertEqual(completed.stderr, '')
        output = completed.stdout
        self.assertIn('Refused: point misses the current target marker; '
                      'state unchanged.', output)
        self.assertEqual(output.count('Phrase 0x3AF2:'), 1)

        marker_json = json.dumps(
            zemfira_target_marker(probe.movement.camera),
            ensure_ascii=False, sort_keys=True)
        self.assertIn('Target marker (PORT_ONLY; derived from current camera): '
                      '%s.' % marker_json, output)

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

    def test_do_not_fight_effect_ablation_is_atomic_and_retryable(self):
        session = ZemfiraTerminalSession()
        stream = io.StringIO()
        session._choose(3, stream)
        before = session.snapshot()
        original = terminal.apply_zemfira_branch
        disconnected = []

        def without_policy_effect(candidate, calculated):
            if calculated.get('policy_commands'):
                disconnected.append(calculated)
                return None
            return original(candidate, calculated)

        terminal.apply_zemfira_branch = without_policy_effect
        try:
            session._choose(2, stream)
            self.assertEqual(session.snapshot(), before)
            self.assertEqual(len(disconnected), 1)
            self.assertEqual(
                disconnected[0]['policy_commands'][0]['policy'],
                'CMD_ALLY_DO_NOT_FIGHT')
        finally:
            terminal.apply_zemfira_branch = original
        self.assertIs(terminal.apply_zemfira_branch, original)

        session._choose(2, stream)
        after_retry = session.snapshot()
        self.assertEqual(after_retry['page_keys'], (4512, 568))
        self.assertEqual(after_retry['policy_state']['policy_code'], 0)
        self.assertEqual(after_retry['policy_state']['state_flag'], 1)
        self.assertEqual(after_retry['decisions'],
                         {'L2_1.P143_Zemfira': 'FLEE'})

    def test_authored_order_rows_switch_and_cancel_preserve_state(self):
        session = ZemfiraTerminalSession()
        stream = io.StringIO()

        def retained(snapshot):
            return {key: snapshot[key] for key in (
                'session_state', 'party_members', 'policy_state',
                'policy_result', 'decisions', 'movement', 'save_inputs')}

        session._choose(3, stream)
        self.assertEqual(session.snapshot()['page_keys'],
                         (4394, 4443, 4462, 4502))
        self.assertEqual(session.offered_keys, (4443, 4462, 4502))
        session._choose(2, stream)
        zero_page = session.snapshot()
        self.assertEqual(zero_page['page_keys'], (4512, 568))
        self.assertEqual(zero_page['offered_keys'], (568,))
        self.assertEqual(zero_page['policy_state']['policy_code'], 0)
        self.assertEqual(zero_page['policy_state']['state_flag'], 1)
        self.assertEqual(
            zero_page['policy_state']['readback']['readback'], 'NO_POLICY')
        self.assertEqual(
            zero_page['policy_state']['readback']['decision'], 'FLEE')
        self.assertEqual(
            zero_page['decisions'], {'L2_1.P143_Zemfira': 'FLEE'})

        before_invalid = session.snapshot()
        session._choose(2, stream)
        self.assertEqual(session.snapshot(), before_invalid)
        session._choose(1, stream)
        acknowledged = session.snapshot()
        self.assertIsNone(acknowledged['page'])
        self.assertFalse(acknowledged['delivery']['active'])
        self.assertTrue(acknowledged['presentation']['closed'])
        self.assertEqual(retained(acknowledged), retained(zero_page))

        session._enter(stream=stream)
        session._choose(3, stream)
        before_cancel = session.snapshot()
        session._choose(3, stream)
        cancelled = session.snapshot()
        self.assertIsNone(cancelled['page'])
        self.assertFalse(cancelled['delivery']['active'])
        self.assertTrue(cancelled['presentation']['closed'])
        self.assertEqual(retained(cancelled), retained(before_cancel))

        session._enter(stream=stream)
        session._choose(3, stream)
        session._choose(1, stream)
        retained_order = session.snapshot()
        self.assertEqual(retained_order['page_keys'], (9741, 568))
        self.assertEqual(retained_order['policy_state']['policy_code'], 1)
        self.assertEqual(retained_order['policy_state']['state_flag'], 1)
        self.assertEqual(
            retained_order['policy_state']['readback']['readback'],
            'POLICY_SET')
        self.assertFalse(
            retained_order['policy_state']['readback']['decision_supported'])
        self.assertEqual(retained_order['decisions'], {})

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

        session._talk(_current_talk_command(session), stream)
        reentry = session.snapshot()
        self.assertEqual(reentry['page_keys'], (15090, 15088))
        self.assertEqual(reentry['offered_keys'], (15088,))
        session._choose(1, stream)  # 15088 reunion write/close.
        reunited = session.snapshot()
        self.assertIsNone(reunited['page'])
        self.assertEqual(reunited['session_state'],
                         {'HeroHasParty': 2.0, 'L23_zevfira_povtor': 10.0})
        self.assertEqual(reunited['party_members'], ('L2_1.P143_Zemfira',))


    def test_actual_process_walks_and_preserves_mover_across_dialogue_changes(self):
        talk = _current_talk_command(ZemfiraTerminalSession())
        commands = (
            'inspect\nwalk 514 331\ninspect\n'
            '3\n1\n1\ninspect\n'
            'walk 514 nope\nwalk 1024 331\nwalk 586 349\nwalk 0 0\n'
            'inspect\nwalk 514 331\ninspect\n%s\ninspect\n'
            '2\n1\ninspect\n%s\ninspect\n'
            'dismiss\nwalk 538 340\ninspect\n%s\ninspect\nquit\n'
        ) % (talk, talk, talk)
        completed = _run_terminal(commands)
        self.assertEqual(completed.returncode, 0,
                         completed.stdout + completed.stderr)
        self.assertEqual(completed.stderr, '')
        output = completed.stdout

        for refusal in (
                'movement requires a closed dialogue page',
                'walk coordinates must be signed decimal integers',
                'coordinates outside the captured 1024x720 viewport',
                'Native terrain marks this destination blocked',
                'Target lies outside the captured terrain patch'):
            self.assertIn(refusal, output)

        def json_records(prefix, trailing_period=False):
            records = []
            for line in output.splitlines():
                if prefix in line:
                    payload = line.split(prefix, 1)[1]
                    if trailing_period:
                        self.assertTrue(payload.endswith('.'), payload)
                        payload = payload[:-1]
                    records.append(json.loads(payload))
            return records

        movement_records = json_records('Movement (read-only): ',
                                        trailing_period=True)
        policy_records = json_records('Stored policy/readback: ',
                                      trailing_period=True)
        page_records = json_records('Current page payload: ')
        intermediate_records = json_records(
            'Walk intermediate state (PORT_ONLY): ')
        arrival_records = json_records('Walk settled arrival (PORT_ONLY): ')
        roster_records = [
            line.split('Admitted party roster: ', 1)[1][:-1]
            for line in output.splitlines()
            if 'Admitted party roster: ' in line]

        self.assertEqual(len(movement_records), 10)
        self.assertEqual(len(policy_records), 10)
        self.assertEqual(len(page_records), 10)
        self.assertEqual(len(roster_records), 10)
        self.assertEqual(len(intermediate_records), 2)
        self.assertEqual(len(arrival_records), 2)

        self.assertEqual(movement_records[0]['current_cell'], [73, 81])
        self.assertEqual(movement_records[0], movement_records[1])
        self.assertEqual(movement_records[2], movement_records[3])
        self.assertEqual(movement_records[4]['current_cell'], [57, 69])
        for index in (5, 6, 7):
            self.assertEqual(movement_records[index], movement_records[4])
        self.assertEqual(movement_records[8]['current_cell'], [59, 70])
        self.assertEqual(movement_records[8], movement_records[9])
        self.assertEqual(movement_records[4]['snapshot_id'],
                         'movement759-distinct-detour-command')

        first_intermediate, second_intermediate = intermediate_records
        self.assertTrue(first_intermediate['moving'])
        self.assertNotEqual(first_intermediate['float_world'], [882.0, 733.0])
        self.assertEqual(first_intermediate['route'],
                         [[63, 77], [57, 69], [57, 69]])
        self.assertTrue(second_intermediate['moving'])
        self.assertNotEqual(second_intermediate['float_world'],
                            arrival_records[0]['float_world'])
        self.assertEqual(arrival_records[0]['current_cell'], [57, 69])
        self.assertEqual(arrival_records[0]['route'],
                         [[63, 77], [57, 69], [57, 69]])
        self.assertEqual(arrival_records[1]['current_cell'], [59, 70])
        self.assertEqual(arrival_records[1]['route'], [[59, 70], [59, 70]])

        self.assertEqual(
            [record['status'] for record in policy_records[:2]],
            ['unknown', 'unknown'])
        self.assertEqual(
            [record['active_in_roster'] for record in policy_records],
            [True, True, True, True, True, True, False, True, True, True])
        self.assertEqual(roster_records[6], 'empty (companion count 0)')
        self.assertEqual(roster_records[7],
                         'L2_1.P143_Zemfira (companion count 1)')
        for record in policy_records[2:]:
            self.assertEqual(record['policy_code'], 1)
            self.assertEqual(record['readback']['readback'], 'POLICY_SET')
            self.assertFalse(record['readback']['decision_supported'])

        self.assertEqual(page_records[2], None)
        self.assertEqual(page_records[3], None)
        self.assertEqual(page_records[4], None)
        self.assertEqual(page_records[5]['keys'], [886, 892, 6645, 4391])
        self.assertEqual(page_records[6], None)
        self.assertEqual(page_records[7]['keys'], [15090, 15088])
        self.assertEqual(page_records[8], None)
        self.assertEqual(page_records[9]['keys'], [15090, 15088])

    def test_movement_refusals_disconnect_and_retry_preserve_same_mover(self):
        session = ZemfiraTerminalSession()
        mover = session.movement
        stream = io.StringIO()

        active_page = session.snapshot()
        session._walk('walk 514 331', stream)
        self.assertEqual(session.snapshot(), active_page)

        session._choose(3, stream)
        session._choose(1, stream)
        session._choose(1, stream)
        self.assertIsNone(session.page)
        closed = session.snapshot()
        for command in ('walk 514 nope', 'walk 1024 331',
                        'walk 586 349', 'walk 0 0'):
            session._walk(command, stream)
            self.assertEqual(session.snapshot(), closed)

        original_edge = mover.command_screen
        disconnected_calls = []

        def disconnected_edge(x, y, now_ms):
            disconnected_calls.append((x, y, now_ms))
            raise OSError('test-only shared movement edge disconnect')

        mover.command_screen = disconnected_edge
        try:
            session._walk('walk 514 331', stream)
            self.assertEqual(session.snapshot(), closed)
        finally:
            mover.command_screen = original_edge

        self.assertIs(mover.command_screen, original_edge)
        self.assertEqual(disconnected_calls, [(514, 331, 0)])
        session._walk('walk 514 331', stream)
        moved = session.snapshot()['movement']
        self.assertIs(session.movement, mover)
        self.assertEqual(moved['current_cell'], (57, 69))
        self.assertEqual(moved['destination'], (57, 69))
        self.assertFalse(moved['moving'])
        self.assertEqual(session.snapshot()['policy_state']['policy_code'], 1)
        self.assertEqual(tuple(session.hero_party_members),
                         ('L2_1.P143_Zemfira',))

        session._talk(_current_talk_command(session), stream)
        self.assertIs(session.movement, mover)
        self.assertEqual(session.snapshot()['movement'], moved)
        session._choose(2, stream)
        session._choose(1, stream)
        self.assertEqual(tuple(session.hero_party_members), ())
        self.assertEqual(session.snapshot()['movement'], moved)
        self.assertEqual(session.snapshot()['policy_state']['policy_code'], 1)
        session._talk(_current_talk_command(session), stream)
        self.assertIs(session.movement, mover)
        self.assertEqual(tuple(session.hero_party_members),
                         ('L2_1.P143_Zemfira',))
        self.assertEqual(session.snapshot()['movement'], moved)

        transcript = stream.getvalue()
        self.assertIn('movement requires a closed dialogue page', transcript)
        self.assertIn('movement command failed (test-only shared movement edge '
                      'disconnect); state unchanged.', transcript)


    def test_terminal_camera_controls_preserve_session_and_walk_in_current_view(self):
        session = ZemfiraTerminalSession()
        mover = session.movement
        stream = io.StringIO()

        def non_camera_state(snapshot):
            copied = copy.deepcopy(snapshot)
            copied['movement'].pop('camera')
            copied['movement'].pop('camera_follow_enabled')
            return copied

        def target_cell(camera, viewport):
            return tuple((viewport[index] + camera[index]) // CELL_SIZE[index]
                         for index in range(2))

        active = session.snapshot()
        for command in ('pan -60 -18', 'follow on'):
            session._camera_command(command, stream)
            self.assertEqual(session.snapshot(), active)
        self.assertIs(session.movement, mover)

        session._choose(3, stream)
        session._choose(1, stream)
        session._choose(1, stream)
        self.assertIsNone(session.page)
        closed = session.snapshot()
        for command in ('pan nope 1', 'follow maybe'):
            session._camera_command(command, stream)
            self.assertEqual(session.snapshot(), closed)

        session._camera_command('follow on', stream)
        followed = session.snapshot()
        scene = mover.scenario['scene_size']
        viewport_extent = mover.scenario['viewport_extent']
        max_camera = (scene[0] - viewport_extent[0],
                      scene[1] - viewport_extent[1])
        self.assertEqual(followed['movement']['camera'], max_camera)
        self.assertTrue(followed['movement']['camera_follow_enabled'])
        self.assertEqual(non_camera_state(followed),
                         non_camera_state(closed))

        exact_pan = mover.pan_camera
        disconnected_calls = []

        def disconnected_pan(dx, dy):
            disconnected_calls.append((dx, dy))
            raise OSError('test-only shared camera command edge disconnect')

        mover.pan_camera = disconnected_pan
        try:
            session._camera_command('pan -60 -18', stream)
            self.assertEqual(session.snapshot(), followed)
        finally:
            mover.pan_camera = exact_pan
        self.assertIs(mover.pan_camera, exact_pan)
        self.assertEqual(disconnected_calls, [(-60, -18)])

        session._camera_command('pan -60 -18', stream)
        manually_panned = session.snapshot()
        self.assertEqual(manually_panned['movement']['camera'],
                         (max_camera[0] - 60, max_camera[1] - 18))
        self.assertFalse(manually_panned['movement']['camera_follow_enabled'])
        self.assertEqual(non_camera_state(manually_panned),
                         non_camera_state(followed))
        session._camera_command('pan 99999 99999', stream)
        self.assertEqual(session.snapshot()['movement']['camera'], max_camera)
        session._camera_command('pan -60 -18', stream)
        manually_panned = session.snapshot()

        first_viewport = (574, 301)
        first_camera = manually_panned['movement']['camera']
        first_target = target_cell(first_camera, first_viewport)
        stale_target = target_cell(max_camera, first_viewport)
        self.assertNotEqual(first_target, stale_target)
        self.assertIn(first_target, mover.supported_cells)
        session._walk('walk 574 301', stream)
        first_arrival = session.snapshot()
        self.assertEqual(first_arrival['movement']['current_cell'], first_target)
        self.assertEqual(first_arrival['movement']['destination'], first_target)
        self.assertFalse(first_arrival['movement']['moving'])
        self.assertEqual(first_arrival['movement']['camera'], first_camera)

        before_follow = session.snapshot()
        session._camera_command('follow on', stream)
        following = session.snapshot()
        self.assertEqual(non_camera_state(following),
                         non_camera_state(before_follow))
        self.assertTrue(following['movement']['camera_follow_enabled'])
        self.assertNotEqual(following['movement']['camera'], first_camera)

        second_viewport = (538, 324)
        second_camera = following['movement']['camera']
        second_target = target_cell(second_camera, second_viewport)
        second_stale_target = target_cell(first_camera, second_viewport)
        self.assertNotEqual(second_target, second_stale_target)
        self.assertIn(second_target, mover.supported_cells)
        session._walk('walk 538 324', stream)
        second_arrival = session.snapshot()
        self.assertEqual(second_arrival['movement']['current_cell'], second_target)
        self.assertEqual(second_arrival['movement']['destination'], second_target)
        self.assertFalse(second_arrival['movement']['moving'])
        intermediate = [
            json.loads(line.split(
                'Walk intermediate state (PORT_ONLY): ', 1)[1])
            for line in stream.getvalue().splitlines()
            if 'Walk intermediate state (PORT_ONLY): ' in line
        ]
        arrivals = [
            json.loads(line.split(
                'Walk settled arrival (PORT_ONLY): ', 1)[1])
            for line in stream.getvalue().splitlines()
            if 'Walk settled arrival (PORT_ONLY): ' in line
        ]
        self.assertEqual(len(intermediate), 2)
        self.assertEqual(len(arrivals), 2)
        self.assertTrue(intermediate[1]['moving'])
        self.assertNotEqual(intermediate[1]['camera'], second_camera)
        self.assertNotEqual(arrivals[1]['camera'], second_camera)
        for record in (intermediate[1], arrivals[1]):
            camera = record['camera']
            self.assertTrue(0 <= camera[0] <= max_camera[0])
            self.assertTrue(0 <= camera[1] <= max_camera[1])

        before_follow_off = session.snapshot()
        session._camera_command('follow off', stream)
        follow_off = session.snapshot()
        self.assertEqual(follow_off['movement']['camera'],
                         before_follow_off['movement']['camera'])
        self.assertFalse(follow_off['movement']['camera_follow_enabled'])
        self.assertEqual(non_camera_state(follow_off),
                         non_camera_state(before_follow_off))

        retained_movement = follow_off['movement']
        session._talk(_current_talk_command(session), stream)
        self.assertEqual(session.snapshot()['movement'], retained_movement)
        session._choose(2, stream)
        session._choose(1, stream)
        self.assertEqual(tuple(session.hero_party_members), ())
        self.assertEqual(session.snapshot()['movement'], retained_movement)
        session._talk(_current_talk_command(session), stream)
        self.assertEqual(tuple(session.hero_party_members),
                         ('L2_1.P143_Zemfira',))
        self.assertEqual(session.snapshot()['movement'], retained_movement)
        session._dismiss(stream)
        self.assertEqual(session.snapshot()['movement'], retained_movement)

        stale_camera = tuple(mover.camera)
        session._camera_command('pan -10 0', stream)
        current_camera = tuple(mover.camera)
        self.assertEqual(current_camera, (stale_camera[0] - 10,
                                          stale_camera[1]))
        self.assertFalse(mover.camera_follow_enabled)
        final_viewport = (548, 333)
        final_target = target_cell(current_camera, final_viewport)
        final_stale_target = target_cell(stale_camera, final_viewport)
        self.assertNotEqual(final_target, final_stale_target)
        self.assertNotEqual(final_target, mover.current_cell)
        self.assertIn(final_target, mover.supported_cells)
        session._walk('walk 548 333', stream)
        final = session.snapshot()
        self.assertEqual(final['movement']['current_cell'], final_target)
        self.assertEqual(final['movement']['destination'], final_target)
        self.assertFalse(final['movement']['moving'])
        self.assertIs(session.movement, mover)
        self.assertEqual(final['party_members'], ('L2_1.P143_Zemfira',))
        self.assertEqual(final['policy_state']['policy_code'], 1)
        transcript = stream.getvalue()
        self.assertIn('camera command requires a closed dialogue page; '
                      'state unchanged.', transcript)
        self.assertIn('pan deltas must be signed decimal integers; '
                      'state unchanged.', transcript)
        self.assertIn('use "follow on" or "follow off"; state unchanged.',
                      transcript)
        self.assertIn('camera command failed (test-only shared camera command '
                      'edge disconnect); state unchanged.', transcript)


    def test_checkpoint_save_resume_boundaries_and_failure_retry(self):
        import rl5_checkpoint

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'zemfira-rl5.json')
            corrupt_path = os.path.join(directory, 'corrupt.json')
            output = io.StringIO()

            def checkpoint_bytes():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            initial = session.snapshot()
            self.assertEqual(session.run(io.StringIO('quit\n'), output), 0)
            self.assertEqual(session.snapshot(), initial)
            self.assertFalse(os.path.exists(checkpoint_path))
            self.assertFalse(session._save_checkpoint(output))
            self.assertEqual(session.snapshot(), initial)
            self.assertEqual(session.run(io.StringIO(''), output), 0)
            self.assertEqual(session.snapshot(), initial)
            self.assertFalse(os.path.exists(checkpoint_path))

            for row in (3, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            first_checkpoint = checkpoint_bytes()

            session._talk(_current_talk_command(session), output)
            active = session.snapshot()
            self.assertFalse(session._save_checkpoint(output))
            self.assertEqual(session.snapshot(), active)
            self.assertEqual(checkpoint_bytes(), first_checkpoint)
            for row in (3, 1, 1):
                session._choose(row, output)
            session._camera_command('pan -1 0', output)

            session.movement.moving = True
            unsettled = session.snapshot()
            self.assertFalse(session._save_checkpoint(output))
            self.assertEqual(session.snapshot(), unsettled)
            self.assertEqual(checkpoint_bytes(), first_checkpoint)
            session.movement.moving = False

            admitted_members = session.hero_party_members
            session.hero_party_members = ('L2_1.P143_Other',)
            unsupported = session.snapshot()
            self.assertFalse(session._save_checkpoint(output))
            self.assertEqual(session.snapshot(), unsupported)
            self.assertEqual(checkpoint_bytes(), first_checkpoint)
            session.hero_party_members = admitted_members

            before_failure = session.snapshot()
            real_save = rl5_checkpoint.save_checkpoint
            failure_calls = []

            def fail_once(path, saved_session, resource_blobs):
                failure_calls.append((path, saved_session, resource_blobs))
                raise OSError('test-only one-shot checkpoint writer failure')

            rl5_checkpoint.save_checkpoint = fail_once
            try:
                self.assertFalse(session._save_checkpoint(output))
                self.assertEqual(session.snapshot(), before_failure)
                self.assertEqual(checkpoint_bytes(), first_checkpoint)
            finally:
                rl5_checkpoint.save_checkpoint = real_save
            self.assertIs(rl5_checkpoint.save_checkpoint, real_save)
            self.assertEqual(len(failure_calls), 1)
            self.assertTrue(session._save_checkpoint(output))

            writer = session.snapshot()
            reader = ZemfiraTerminalSession(
                resume_checkpoint_path=checkpoint_path)
            restored = reader.snapshot()
            for field in ('world_position', 'float_world', 'current_cell',
                          'heading', 'camera', 'camera_follow_enabled'):
                self.assertEqual(restored['movement'][field],
                                 writer['movement'][field])
            self.assertEqual(restored['party_members'], writer['party_members'])
            self.assertEqual(restored['session_state'] or {},
                             writer['session_state'] or {})
            self.assertEqual(restored['policy_state']['policy_code'], 1)
            self.assertIsNone(restored['policy_state']['state_flag'])
            self.assertEqual(restored['delivery'],
                             {'generation': 0, 'active': False})
            self.assertEqual(restored['entry_count'], 0)
            self.assertIsNone(reader.movement.tick_clock)
            self.assertEqual(restored['movement']['route'], ())
            self.assertEqual(restored['movement']['route_index'], 0)
            self.assertEqual(restored['movement']['route_retry'], 0)
            self.assertEqual(restored['movement']['driver_clock_ms'], 0)
            self.assertFalse(reader.movement.moving)
            self.assertFalse(reader.movement.turning)
            self.assertIsNone(reader.movement.route_error)
            reader._talk(_current_talk_command(reader), output)
            self.assertEqual(reader.snapshot()['page_keys'],
                             (886, 892, 6645, 4391))
            self.assertEqual(reader.snapshot()['party_members'],
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(reader.snapshot()['policy_state']['policy_code'], 1)
            reader._choose(2, output)
            reader._choose(1, output)
            self.assertEqual(reader.snapshot()['session_state'],
                             {'L23_zevfira_povtor': 4.0})
            reader._talk(_current_talk_command(reader), output)
            self.assertEqual(reader.snapshot()['page_keys'], (15090, 15088))
            self.assertEqual(reader.snapshot()['party_members'],
                             ('L2_1.P143_Zemfira',))
            reader._dismiss(output)
            party_writer = reader.snapshot()
            self.assertEqual(party_writer['session_state'], {
                'L23_zevfira_povtor': 4.0,
                'HeroHasParty': 2.0,
            })
            self.assertTrue(reader._save_checkpoint(output))
            party_checkpoint = checkpoint_bytes()
            self.assertNotEqual(party_checkpoint, first_checkpoint)

            party_reader = ZemfiraTerminalSession(
                resume_checkpoint_path=checkpoint_path)
            party_restored = party_reader.snapshot()
            for field in ('world_position', 'float_world', 'current_cell',
                          'heading', 'camera', 'camera_follow_enabled'):
                self.assertEqual(party_restored['movement'][field],
                                 party_writer['movement'][field])
            self.assertEqual(party_restored['party_members'],
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(party_restored['session_state'],
                             party_writer['session_state'])
            self.assertEqual(party_restored['policy_state']['policy_code'], 1)
            self.assertIsNone(party_restored['policy_state']['state_flag'])
            party_reader._talk(_current_talk_command(party_reader), output)
            repeat_page = party_reader.snapshot()
            self.assertEqual(repeat_page['page_keys'], (15090, 15088))
            self.assertEqual(repeat_page['party_members'],
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(repeat_page['session_state'],
                             party_writer['session_state'])
            before_unoffered_repeat = party_reader.snapshot()
            party_reader._choose(1, output)
            reunited = party_reader.snapshot()
            self.assertIsNone(reunited['page'])
            self.assertEqual(reunited['session_state'],
                             {'HeroHasParty': 2.0, 'L23_zevfira_povtor': 10.0})
            self.assertEqual(reunited['party_members'], ('L2_1.P143_Zemfira',))

            corrupt_bytes = b'{"format":'
            with open(corrupt_path, 'wb') as stream:
                stream.write(corrupt_bytes)
            with self.assertRaises(ValueError):
                ZemfiraTerminalSession(
                    resume_checkpoint_path=corrupt_path)

            refused = _run_terminal(
                'quit\n', '--resume-checkpoint', corrupt_path)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(refused.stdout, '')
            self.assertIn('Zemfira terminal refused:', refused.stderr)
            with open(corrupt_path, 'rb') as stream:
                self.assertEqual(stream.read(), corrupt_bytes)

    def test_post_reunion_state_is_a_savable_round_trip_boundary(self):
        person = 'L2_1.P143_Zemfira'
        self.assertEqual(
            ZemfiraTerminalSession._checkpoint_reentry_kind(
                (person,),
                {'L23_zevfira_povtor': 10.0, 'HeroHasParty': 2.0},
                {person: 1}, {}),
            'reunion')
        with tempfile.TemporaryDirectory(
                dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'reunion.json')
            output = io.StringIO()
            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            for row in (3, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint_path, 'rb') as stream:
                first_checkpoint = stream.read()

            session._talk(_current_talk_command(session), output)
            session._choose(2, output)
            session._choose(1, output)
            session._talk(_current_talk_command(session), output)
            self.assertEqual(session.snapshot()['page_keys'], (15090, 15088))
            session._choose(1, output)
            reunited = session.snapshot()
            self.assertEqual(reunited['session_state'], {
                'HeroHasParty': 2.0, 'L23_zevfira_povtor': 10.0})
            self.assertEqual(reunited['party_members'], (person,))

            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint_path, 'rb') as stream:
                second_checkpoint = stream.read()
            self.assertNotEqual(second_checkpoint, first_checkpoint)

            reader = ZemfiraTerminalSession(
                resume_checkpoint_path=checkpoint_path)
            restored = reader.snapshot()
            self.assertEqual(restored['session_state'],
                             reunited['session_state'])
            self.assertEqual(restored['party_members'], (person,))
            self.assertEqual(restored['policy_state']['policy_code'], 1)
            self.assertEqual(restored['entry_count'], 0)
            reader._talk(_current_talk_command(reader), output)
            self.assertEqual(reader.snapshot()['page_keys'],
                             (886, 892, 6645, 4391))
            self.assertEqual(reader.snapshot()['session_state'],
                             reunited['session_state'])
            self.assertEqual(reader.snapshot()['party_members'], (person,))

    def test_actual_process_checkpoint_resume_uses_restored_camera_target(self):
        with tempfile.TemporaryDirectory(
                dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'settled.json')
            writer_commands = (
                '3\n1\n1\nwalk 514 331\npan -20 0\n'
                'inspect\nsave\ninspect\nquit\n')
            writer = _run_terminal(
                writer_commands, '--checkpoint-path', checkpoint_path)
            self.assertEqual(writer.returncode, 0,
                             writer.stdout + writer.stderr)
            self.assertEqual(writer.stderr, '')
            self.assertIn('Walk intermediate state (PORT_ONLY): ', writer.stdout)
            self.assertIn('Walk settled arrival (PORT_ONLY): ', writer.stdout)
            for reply in ('0x1127', '0x115B', '0x238'):
                self.assertIn('Applied generated reply ' + reply, writer.stdout)

            with open(checkpoint_path, 'rb') as stream:
                checkpoint_bytes = stream.read()
            document = json.loads(checkpoint_bytes.decode('utf-8'))
            self.assertEqual(document['format'], 'zlato2re-port-rl5-checkpoint')
            self.assertEqual(document['schema'], 2)
            self.assertEqual(document['profile'],
                             'calculated-rl5-settled-session-v2')
            self.assertEqual(document['scene'], 'RL_5')
            self.assertEqual(document['party_members'],
                             ['L2_1.P143_Zemfira'])
            self.assertEqual(document['session_overrides'], {})
            self.assertEqual(document['policies'], {'L2_1.P143_Zemfira': 1})
            self.assertEqual(document['policy_flags'], {})

            def json_records(output, label, trailing_period=False):
                result = []
                for line in output.splitlines():
                    if label not in line:
                        continue
                    payload = line.split(label, 1)[1]
                    if trailing_period:
                        self.assertTrue(payload.endswith('.'), payload)
                        payload = payload[:-1]
                    result.append(json.loads(payload))
                return result

            writer_movement = json_records(
                writer.stdout, 'Movement (read-only): ', True)
            writer_markers = json_records(
                writer.stdout,
                'Target marker (PORT_ONLY; derived from current camera): ',
                True)
            writer_policy = json_records(
                writer.stdout, 'Stored policy/readback: ', True)
            writer_pages = json_records(
                writer.stdout, 'Current page payload: ')
            self.assertEqual(len(writer_movement), 2)
            self.assertEqual(len(writer_markers), 2)
            self.assertEqual(len(writer_policy), 2)
            self.assertEqual(len(writer_pages), 2)
            self.assertEqual(writer_movement[0], writer_movement[1])
            self.assertEqual(writer_markers[0], writer_markers[1])
            self.assertEqual(writer_policy[0], writer_policy[1])
            self.assertEqual(writer_pages, [None, None])
            self.assertEqual(writer_movement[0]['camera'], document['camera'])
            self.assertEqual(writer_movement[0]['world_position'],
                             document['world_position'])
            self.assertEqual(writer_movement[0]['float_world'],
                             document['float_world'])
            self.assertEqual(writer_movement[0]['current_cell'], document['cell'])
            self.assertEqual(writer_movement[0]['heading'], document['heading'])
            self.assertEqual(writer_movement[0]['camera_follow_enabled'],
                             document['camera_follow_enabled'])
            self.assertEqual(writer_movement[0]['current_cell'], [57, 69])
            self.assertEqual(writer_movement[0]['camera'], [156, 294])
            self.assertFalse(writer_movement[0]['moving'])
            self.assertFalse(writer_movement[0]['turning'])
            self.assertEqual(writer_markers[0]['screen_point'], [618, 502])
            self.assertTrue(all(row['policy_code'] == 1
                                and row['state_flag'] is None
                                for row in writer_policy))
            self.assertEqual(writer.stdout.count('Session overrides: {}.'), 2)
            self.assertEqual(
                writer.stdout.count(
                    'Admitted party roster: L2_1.P143_Zemfira '
                    '(companion count 1).'), 2)

            saved_point = tuple(zemfira_target_marker(
                tuple(document['camera']))['screen_point'])
            self.assertEqual(saved_point, tuple(writer_markers[0]['screen_point']))
            restored_camera_after_pan = (
                document['camera'][0] + 20, document['camera'][1])
            current_point = tuple(zemfira_target_marker(
                restored_camera_after_pan)['screen_point'])
            self.assertNotEqual(saved_point, current_point)
            reader_commands = (
                'inspect\ninspect\npan 20 0\ninspect\n'
                'talk %d %d\ninspect\ntalk %d %d\ninspect\n'
                '3\ninspect\n1\ninspect\n1\ninspect\nquit\n'
            ) % (saved_point[0], saved_point[1],
                 current_point[0], current_point[1])
            reader = _run_terminal(
                reader_commands, '--resume-checkpoint', checkpoint_path)
            self.assertEqual(reader.returncode, 0,
                             reader.stdout + reader.stderr)
            self.assertEqual(reader.stderr, '')
            self.assertIn('Checkpoint resumed at a fresh closed boundary',
                          reader.stdout)

            reader_movement = json_records(
                reader.stdout, 'Movement (read-only): ', True)
            reader_markers = json_records(
                reader.stdout,
                'Target marker (PORT_ONLY; derived from current camera): ',
                True)
            reader_policy = json_records(
                reader.stdout, 'Stored policy/readback: ', True)
            reader_pages = json_records(
                reader.stdout, 'Current page payload: ')
            self.assertEqual(
                [len(reader_movement), len(reader_markers), len(reader_policy),
                 len(reader_pages)], [8, 8, 8, 8])
            self.assertEqual(reader_movement[0], reader_movement[1])
            self.assertEqual(reader_markers[0], reader_markers[1])
            self.assertEqual(reader_policy[0], reader_policy[1])
            self.assertEqual(reader_pages[0], reader_pages[1])
            restored = reader_movement[0]
            for output_key, document_key in (
                    ('camera', 'camera'), ('world_position', 'world_position'),
                    ('float_world', 'float_world'), ('current_cell', 'cell'),
                    ('heading', 'heading'),
                    ('camera_follow_enabled', 'camera_follow_enabled')):
                self.assertEqual(restored[output_key], document[document_key])
            self.assertIsNone(restored['tick_clock'])
            self.assertEqual(restored['driver_clock_ms'], 0)
            self.assertEqual(restored['route'], [])
            self.assertEqual(restored['route_index'], 0)
            self.assertEqual(restored['route_retry'], 0)
            self.assertEqual(reader_markers[0], writer_markers[0])
            self.assertIn(
                'Delivery: active=False generation=0; presentation closed=True '
                'cached_id=None mirror_id=None.', reader.stdout)
            self.assertEqual(reader.stdout.count('Session overrides: {}.'), 8)
            self.assertEqual(
                reader.stdout.count(
                    'Admitted party roster: L2_1.P143_Zemfira '
                    '(companion count 1).'), 8)
            self.assertEqual(reader.stdout.count(
                'Delivery: active=False generation=0; presentation closed=True '
                'cached_id=None mirror_id=None.'), 4)
            self.assertTrue(all(row['policy_code'] == 1
                                and row['state_flag'] is None
                                for row in reader_policy))
            self.assertEqual(reader_movement[2]['camera'],
                             list(restored_camera_after_pan))
            self.assertEqual(reader_markers[2]['screen_point'],
                             list(current_point))
            self.assertIn(
                'Refused: point misses the current target marker; state unchanged.',
                reader.stdout)
            for before, after in (
                    (reader_movement[2], reader_movement[3]),
                    (reader_markers[2], reader_markers[3]),
                    (reader_policy[2], reader_policy[3]),
                    (reader_pages[2], reader_pages[3])):
                self.assertEqual(before, after)
            self.assertEqual(reader_pages[4]['keys'], [886, 892, 6645, 4391])
            self.assertEqual(reader_pages[5]['keys'],
                             [4394, 4443, 4462, 4502])
            self.assertEqual(reader_pages[6]['keys'], [9741, 568])
            self.assertIsNone(reader_pages[7])
            for reply in ('0x1127', '0x115B', '0x238'):
                self.assertIn('Applied generated reply ' + reply, reader.stdout)
            self.assertEqual(reader_movement[4], reader_movement[3])
            self.assertEqual(reader_markers[4], reader_markers[3])
            with open(checkpoint_path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)

    def test_actual_process_checkpoint_restores_zero_flag_and_retained_order(self):
        person = 'L2_1.P143_Zemfira'
        talk = _current_talk_command(ZemfiraTerminalSession())
        with tempfile.TemporaryDirectory(
                dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'order-state.json')

            def records(output, label, trailing_period=False):
                result = []
                for line in output.splitlines():
                    if label not in line:
                        continue
                    payload = line.split(label, 1)[1]
                    if trailing_period:
                        self.assertTrue(payload.endswith('.'), payload)
                        payload = payload[:-1]
                    result.append(json.loads(payload))
                return result

            def assert_reentry_refused(document, filename, expected_error):
                invalid_path = os.path.join(directory, filename)
                with open(invalid_path, 'w', encoding='utf-8') as stream:
                    json.dump(document, stream, sort_keys=True)
                refused = _run_terminal(
                    'quit\n', '--resume-checkpoint', invalid_path)
                self.assertEqual(
                    refused.returncode, 2, refused.stdout + refused.stderr)
                self.assertEqual(refused.stdout, '')
                self.assertIn(expected_error, refused.stderr)

            writer = _run_terminal(
                '3\n2\ninspect\n1\ninspect\nsave\ninspect\nquit\n',
                '--checkpoint-path', checkpoint_path)
            self.assertEqual(writer.returncode, 0, writer.stdout + writer.stderr)
            self.assertEqual(writer.stderr, '')
            self.assertIn('Applied generated reply 0x116E', writer.stdout)
            writer_policies = records(
                writer.stdout, 'Stored policy/readback: ', True)
            writer_pages = records(writer.stdout, 'Current page payload: ')
            self.assertEqual(len(writer_policies), 3)
            self.assertEqual(len(writer_pages), 3)
            self.assertEqual(writer_pages[0]['keys'], [4512, 568])
            self.assertEqual(writer_pages[1:], [None, None])
            self.assertTrue(all(
                row['policy_code'] == 0 and row['state_flag'] == 1
                and row['readback']['decision'] == 'FLEE'
                for row in writer_policies))
            with open(checkpoint_path, 'rb') as stream:
                zero_bytes = stream.read()
            zero_document = json.loads(zero_bytes.decode('utf-8'))

            invalid_zero = dict(zero_document)
            invalid_zero['policy_flags'] = {}
            assert_reentry_refused(
                invalid_zero, 'code0-without-flag.json',
                'code-0 checkpoint must retain its supported flag 1')

            self.assertEqual(zero_document['policies'], {person: 0})
            self.assertEqual(zero_document['policy_flags'], {person: 1})

            reader_commands = (
                'inspect\n%s\n3\n1\ninspect\n1\ninspect\nsave\n'
                'inspect\nquit\n') % talk
            reader = _run_terminal(
                reader_commands, '--resume-checkpoint', checkpoint_path)
            self.assertEqual(reader.returncode, 0,
                             reader.stdout + reader.stderr)
            self.assertEqual(reader.stderr, '')
            self.assertIn('Checkpoint resumed at a fresh closed boundary',
                          reader.stdout)
            self.assertIn('Applied generated reply 0x115B', reader.stdout)
            reader_policies = records(
                reader.stdout, 'Stored policy/readback: ', True)
            reader_pages = records(reader.stdout, 'Current page payload: ')
            self.assertEqual(len(reader_policies), 4)
            self.assertEqual(reader_pages[0], None)
            self.assertEqual(reader_pages[1]['keys'], [9741, 568])
            self.assertEqual(reader_pages[2:], [None, None])
            self.assertEqual(reader_policies[0]['policy_code'], 0)
            self.assertEqual(reader_policies[0]['state_flag'], 1)
            self.assertTrue(all(
                row['policy_code'] == 1 and row['state_flag'] == 1
                and row['readback']['readback'] == 'POLICY_SET'
                for row in reader_policies[1:]))
            with open(checkpoint_path, 'rb') as stream:
                one_bytes = stream.read()
            one_document = json.loads(one_bytes.decode('utf-8'))
            self.assertEqual(one_document['policies'], {person: 1})
            self.assertEqual(one_document['policy_flags'], {person: 1})
            self.assertNotEqual(one_bytes, zero_bytes)

            invalid_one = dict(one_document)
            invalid_one['policy_flags'] = {person: 2}
            assert_reentry_refused(
                invalid_one, 'code1-with-flag2.json',
                'code-1 checkpoint may retain only supported flag 1')

            restored = _run_terminal(
                'inspect\n%s\n3\n3\ninspect\nquit\n' % talk,
                '--resume-checkpoint', checkpoint_path)
            self.assertEqual(restored.returncode, 0,
                             restored.stdout + restored.stderr)
            self.assertEqual(restored.stderr, '')
            self.assertIn('Applied generated reply 0x1196', restored.stdout)
            restored_policies = records(
                restored.stdout, 'Stored policy/readback: ', True)
            restored_pages = records(
                restored.stdout, 'Current page payload: ')
            self.assertEqual(len(restored_policies), 2)
            self.assertEqual(restored_pages, [None, None])
            self.assertTrue(all(
                row['policy_code'] == 1 and row['state_flag'] == 1
                for row in restored_policies))
            with open(checkpoint_path, 'rb') as stream:
                self.assertEqual(stream.read(), one_bytes)

    def test_actual_process_saves_absent_companion_and_reunites_once(self):
        person = 'L2_1.P143_Zemfira'
        talk = _current_talk_command(ZemfiraTerminalSession())
        with tempfile.TemporaryDirectory(
                dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'absent.json')

            def records(output, label, trailing_period=False):
                result = []
                for line in output.splitlines():
                    if label not in line:
                        continue
                    payload = line.split(label, 1)[1]
                    if trailing_period:
                        self.assertTrue(payload.endswith('.'), payload)
                        payload = payload[:-1]
                    result.append(json.loads(payload))
                return result

            writer = _run_terminal(
                '3\n2\n1\n%s\n2\n1\ninspect\nsave\ninspect\nquit\n' % talk,
                '--checkpoint-path', checkpoint_path)
            self.assertEqual(writer.returncode, 0, writer.stdout + writer.stderr)
            self.assertEqual(writer.stderr, '')
            self.assertIn('Applied generated reply 0x116E', writer.stdout)
            self.assertIn('Applied generated reply 0x384', writer.stdout)
            self.assertIn('Admitted party roster: empty (companion count 0).',
                          writer.stdout)
            self.assertIn('Saved ', writer.stdout)
            writer_policies = records(
                writer.stdout, 'Stored policy/readback: ', True)
            self.assertTrue(all(
                row['policy_code'] == 0 and row['state_flag'] == 1
                and row['active_in_roster'] is False
                for row in writer_policies[-2:]))
            with open(checkpoint_path, 'rb') as stream:
                absent_bytes = stream.read()
            absent_document = json.loads(absent_bytes.decode('utf-8'))
            self.assertEqual(absent_document['party_members'], [])
            self.assertEqual(absent_document['session_overrides'],
                             {'L23_zevfira_povtor': 4.0})
            self.assertEqual(absent_document['policies'], {person: 0})
            self.assertEqual(absent_document['policy_flags'], {person: 1})

            reader = _run_terminal(
                'inspect\n%s\ninspect\ndismiss\n%s\ninspect\nquit\n'
                % (talk, talk),
                '--resume-checkpoint', checkpoint_path)
            self.assertEqual(reader.returncode, 0,
                             reader.stdout + reader.stderr)
            self.assertEqual(reader.stderr, '')
            self.assertIn('Checkpoint resumed at a fresh closed boundary',
                          reader.stdout)
            reader_policies = records(
                reader.stdout, 'Stored policy/readback: ', True)
            reader_pages = records(reader.stdout, 'Current page payload: ')
            self.assertEqual(len(reader_pages), 3)
            self.assertEqual(reader_pages[0], None)
            self.assertEqual(reader_pages[1]['keys'], [15090, 15088])
            self.assertEqual(reader_pages[2]['keys'], [15090, 15088])
            self.assertEqual(reader_policies[0]['policy_code'], 0)
            self.assertEqual(reader_policies[0]['state_flag'], 1)
            self.assertFalse(reader_policies[0]['active_in_roster'])
            self.assertTrue(all(
                row['active_in_roster'] for row in reader_policies[1:]))
            self.assertIn('Admitted party roster: empty (companion count 0).',
                          reader.stdout)
            self.assertIn(
                'Admitted party roster: L2_1.P143_Zemfira (companion count 1).',
                reader.stdout)
            with open(checkpoint_path, 'rb') as stream:
                self.assertEqual(stream.read(), absent_bytes)

    def test_actual_process_saves_code1_retained_absence(self):
        person = 'L2_1.P143_Zemfira'
        talk = _current_talk_command(ZemfiraTerminalSession())
        with tempfile.TemporaryDirectory(
                dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'absent-retained.json')
            writer = _run_terminal(
                '3\n2\n1\n%s\n3\n1\n1\n%s\n2\n1\ninspect\nsave\ninspect\nquit\n'
                % (talk, talk),
                '--checkpoint-path', checkpoint_path)
            self.assertEqual(writer.returncode, 0,
                             writer.stdout + writer.stderr)
            self.assertEqual(writer.stderr, '')
            self.assertIn('Applied generated reply 0x116E', writer.stdout)
            self.assertIn('Applied generated reply 0x115B', writer.stdout)
            self.assertIn('Applied generated reply 0x384', writer.stdout)
            with open(checkpoint_path, 'rb') as stream:
                document = json.loads(stream.read().decode('utf-8'))
            self.assertEqual(document['party_members'], [])
            self.assertEqual(document['session_overrides'],
                             {'L23_zevfira_povtor': 4.0})
            self.assertEqual(document['policies'], {person: 1})
            self.assertEqual(document['policy_flags'], {person: 1})
            reader = _run_terminal(
                'inspect\ntalk 598 502\ninspect\nquit\n',
                '--resume-checkpoint', checkpoint_path)
            self.assertEqual(reader.returncode, 0,
                             reader.stdout + reader.stderr)
            self.assertEqual(reader.stderr, '')
            self.assertIn('Admitted party roster: empty (companion count 0).',
                          reader.stdout)
            self.assertIn(
                'Admitted party roster: L2_1.P143_Zemfira (companion count 1).',
                reader.stdout)

    def test_absent_resume_refuses_stale_talk_then_reunites(self):
        probe = ZemfiraTerminalSession()
        probe._choose(2, io.StringIO())
        probe._choose(1, io.StringIO())
        stale = zemfira_target_marker(
            probe.movement.camera)['screen_point']
        probe._camera_command('pan -20 0', io.StringIO())
        current = _current_talk_command(probe)
        self.assertNotEqual(tuple(stale), tuple(
            zemfira_target_marker(
                probe.movement.camera)['screen_point']))
        talk = _current_talk_command(ZemfiraTerminalSession())
        with tempfile.TemporaryDirectory(
                dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'absent.json')
            writer = _run_terminal(
                '3\n2\n1\n%s\n2\n1\ninspect\nsave\ninspect\nquit\n' % talk,
                '--checkpoint-path', checkpoint_path)
            self.assertEqual(writer.returncode, 0,
                             writer.stdout + writer.stderr)
            with open(checkpoint_path, 'rb') as stream:
                absent_bytes = stream.read()

            def payloads(output, label, trailing_period=False):
                result = []
                for line in output.splitlines():
                    if label not in line:
                        continue
                    payload = line.split(label, 1)[1]
                    if trailing_period:
                        self.assertTrue(payload.endswith('.'), payload)
                        payload = payload[:-1]
                    result.append(json.loads(payload))
                return result

            reader = _run_terminal(
                '3\n2\n1\ninspect\npan -20 0\ninspect\n'
                'talk %d %d\ninspect\n%s\ninspect\nquit\n'
                % (stale[0], stale[1], current),
                '--resume-checkpoint', checkpoint_path)
            self.assertEqual(reader.returncode, 0,
                             reader.stdout + reader.stderr)
            self.assertEqual(reader.stderr, '')
            self.assertIn('Refused: point misses the current target marker; '
                          'state unchanged.', reader.stdout)
            movements = payloads(
                reader.stdout, 'Movement (read-only): ', True)
            pages = payloads(reader.stdout, 'Current page payload: ')
            self.assertEqual(pages[0], None)
            self.assertEqual(pages[1], None)
            self.assertEqual(pages[2], None)
            self.assertEqual(movements[2], movements[3])
            self.assertEqual(pages[-1]['keys'], [15090, 15088])
            with open(checkpoint_path, 'rb') as stream:
                self.assertEqual(stream.read(), absent_bytes)

    def test_absent_checkpoint_invalid_boundaries_refuse(self):
        person = 'L2_1.P143_Zemfira'
        with tempfile.TemporaryDirectory(
                dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'member.json')
            writer = _run_terminal(
                '3\n1\n1\nwalk 514 331\npan -20 0\ninspect\nsave\ninspect\nquit\n',
                '--checkpoint-path', checkpoint_path)
            self.assertEqual(writer.returncode, 0,
                             writer.stdout + writer.stderr)
            with open(checkpoint_path, 'rb') as stream:
                document = json.loads(stream.read().decode('utf-8'))
            cases = [
                ({'party_members': [], 'session_overrides': {},
                  'policies': {person: 1}, 'policy_flags': {}},
                 'checkpoint roster is outside the supported boundary'),
                ({'session_overrides': {'L23_zevfira_povtor': 3.0}},
                 'checkpoint overrides are outside the supported close '
                 'boundaries'),
                ({'session_overrides': {'L23_zevfira_povtor': 4.0}},
                 'checkpoint roster is outside the supported boundary'),
                ({'policies': {'L2_1.P143_Other': 1}},
                 'a stored policy names a member outside the roster'),
            ]
            for index, (mutate, expected) in enumerate(cases):
                bad = dict(document)
                bad.update(mutate)
                invalid_path = os.path.join(
                    directory, 'invalid-%d.json' % index)
                with open(invalid_path, 'w', encoding='utf-8') as stream:
                    json.dump(bad, stream, sort_keys=True)
                refused = _run_terminal(
                    'quit\n', '--resume-checkpoint', invalid_path)
                self.assertEqual(refused.returncode, 2,
                                 refused.stdout + refused.stderr)
                self.assertEqual(refused.stdout, '')
                self.assertIn(expected, refused.stderr)

    def test_restore_application_failure_refuses_then_retries_same_process(self):
        import rl5_checkpoint

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'restore-edge.json')
            output = io.StringIO()
            writer = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            for row in (3, 1, 1):
                writer._choose(row, output)
            self.assertTrue(writer._save_checkpoint(output))
            def read_checkpoint():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            checkpoint_bytes = read_checkpoint()
            document = json.loads(checkpoint_bytes.decode('utf-8'))

            original_init = terminal.ZemfiraTerminalSession.__init__
            original_restore = terminal.GroundMovement.restore_position
            original_loader = rl5_checkpoint.load_checkpoint
            instances = []
            failures = []

            def capture_init(session, *args, **kwargs):
                instances.append(session)
                return original_init(session, *args, **kwargs)

            def fail_restore(movement, world_position, float_world, camera,
                             heading, camera_follow_enabled):
                failures.append({
                    'world_position': list(world_position),
                    'float_world': list(float_world),
                    'camera': list(camera),
                    'heading': heading,
                    'camera_follow_enabled': camera_follow_enabled,
                    'snapshot': instances[-1].snapshot(),
                })
                raise OSError('test-only restore application edge failure')

            def invoke(commands):
                old = (sys.argv, sys.stdin, sys.stdout, sys.stderr)
                stdout, stderr = io.StringIO(), io.StringIO()
                sys.argv = [
                    'replay.zemfira_terminal', '--resume-checkpoint',
                    checkpoint_path]
                sys.stdin, sys.stdout, sys.stderr = (
                    io.StringIO(commands), stdout, stderr)
                try:
                    status = terminal.main()
                finally:
                    sys.argv, sys.stdin, sys.stdout, sys.stderr = old
                return {'returncode': status, 'stdout': stdout.getvalue(),
                        'stderr': stderr.getvalue()}

            terminal.ZemfiraTerminalSession.__init__ = capture_init
            terminal.GroundMovement.restore_position = fail_restore
            try:
                refused = invoke('')
                self.assertEqual(refused['returncode'], 2)
                self.assertEqual(refused['stdout'], '')
                self.assertIn('Zemfira terminal refused:', refused['stderr'])
                self.assertEqual(len(failures), 1)
                self.assertEqual(failures[0]['snapshot'], instances[-1].snapshot())
                for field in ('world_position', 'float_world', 'camera',
                              'heading', 'camera_follow_enabled'):
                    self.assertEqual(failures[0][field], document[field])
                self.assertIs(rl5_checkpoint.load_checkpoint, original_loader)
                self.assertEqual(read_checkpoint(), checkpoint_bytes)

                terminal.GroundMovement.restore_position = original_restore
                self.assertIs(terminal.GroundMovement.restore_position,
                              original_restore)
                resumed = invoke('inspect\\nquit\\n')
                self.assertEqual(resumed['returncode'], 0,
                                 resumed['stdout'] + resumed['stderr'])
                self.assertEqual(resumed['stderr'], '')
                self.assertIn('Admission: configured RL_5 save',
                              resumed['stdout'])
                self.assertIn('Checkpoint resumed at a fresh closed boundary',
                              resumed['stdout'])
                restored = instances[-1].snapshot()
                self.assertEqual(
                    restored['movement']['world_position'],
                    tuple(document['world_position']))
                self.assertEqual(restored['party_members'],
                                 tuple(document['party_members']))
                self.assertEqual(restored['policy_state']['policy_code'], 1)
                self.assertIsNone(restored['policy_state']['state_flag'])
                self.assertIs(rl5_checkpoint.load_checkpoint, original_loader)
                self.assertEqual(read_checkpoint(), checkpoint_bytes)
            finally:
                terminal.GroundMovement.restore_position = original_restore
                terminal.ZemfiraTerminalSession.__init__ = original_init
    def test_in_process_load_returns_progressed_session_to_saved_boundary(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'inprocess.json')
            output = io.StringIO()

            def read_checkpoint():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            live_movement = session.movement
            for row in (3, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            saved_bytes = read_checkpoint()
            saved_document = json.loads(saved_bytes.decode('utf-8'))
            saved = session.snapshot()
            saved_movement = saved['movement']
            self.assertIs(session.movement, live_movement)
            for output_key, document_key in (
                    ('camera', 'camera'),
                    ('world_position', 'world_position'),
                    ('float_world', 'float_world'),
                    ('current_cell', 'cell')):
                self.assertEqual(list(saved_movement[output_key]),
                                 list(saved_document[document_key]))
            self.assertEqual(saved_movement['heading'],
                             saved_document['heading'])
            self.assertIs(saved_movement['camera_follow_enabled'],
                          saved_document['camera_follow_enabled'])

            session._camera_command('pan -20 0', output)
            moved = session.snapshot()
            self.assertIs(session.movement, live_movement)
            self.assertEqual(tuple(moved['movement']['camera']),
                             (saved_movement['camera'][0] - 20,
                              saved_movement['camera'][1]))
            self.assertNotEqual(moved['movement'], saved_movement)
            before_load = session.snapshot()

            self.assertTrue(session._load_checkpoint('load', output))
            loaded_movement = session.movement
            self.assertIsNot(loaded_movement, live_movement)
            loaded = session.snapshot()
            self.assertNotEqual(loaded['movement'], moved['movement'])
            self.assertEqual(loaded['party_members'], saved['party_members'])
            self.assertEqual(loaded['session_state'], saved['session_state'])
            self.assertEqual(loaded['policy_state'], saved['policy_state'])
            self.assertEqual(loaded['movement']['world_position'],
                             saved_movement['world_position'])
            self.assertEqual(loaded['movement']['float_world'],
                             saved_movement['float_world'])
            self.assertEqual(loaded['movement']['current_cell'],
                             saved_movement['current_cell'])
            self.assertEqual(loaded['movement']['camera'],
                             saved_movement['camera'])
            self.assertEqual(loaded['movement']['heading'],
                             saved_movement['heading'])
            self.assertEqual(loaded['movement']['camera_follow_enabled'],
                             saved_movement['camera_follow_enabled'])
            self.assertEqual(loaded['delivery'],
                             {'generation': 0, 'active': False})
            self.assertEqual(loaded['entry_count'], 0)
            self.assertIsNone(loaded['page'])
            self.assertEqual(read_checkpoint(), saved_bytes)
            self.assertIn('Loaded calculated RL_5 session from', output.getvalue())

            session._talk(_current_talk_command(session), output)
            self.assertIs(session.movement, loaded_movement)
            self.assertEqual(session.snapshot()['page_keys'],
                             (886, 892, 6645, 4391))
            for row in (2, 1):
                session._choose(row, output)
                self.assertIs(session.movement, loaded_movement)
            self.assertEqual(tuple(session.hero_party_members), ())

            self.assertFalse(session._load_checkpoint('load extra', output))
            self.assertEqual(session.snapshot()['party_members'], ())
            self.assertEqual(read_checkpoint(), saved_bytes)

            session._talk(_current_talk_command(session), output)
            active = session.snapshot()
            self.assertFalse(session._load_checkpoint('load', output))
            self.assertEqual(session.snapshot(), active)
            self.assertEqual(read_checkpoint(), saved_bytes)

    def test_in_process_load_disconnect_preserves_live_state_and_retries(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'inprocess-edge.json')
            output = io.StringIO()

            def read_checkpoint():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            live_movement = session.movement
            for row in (3, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            saved_bytes = read_checkpoint()
            saved = session.snapshot()
            session._camera_command('pan -20 0', output)
            progressed = session.snapshot()
            self.assertNotEqual(progressed['movement'], saved['movement'])
            self.assertIs(session.movement, live_movement)

            original_restore = terminal.GroundMovement.restore_position
            failures = []

            def fail_restore(movement, world_position, float_world, camera,
                             heading, camera_follow_enabled):
                failures.append({
                    'movement': movement,
                    'snapshot': session.snapshot(),
                })
                raise OSError('test-only in-process load disconnect')

            terminal.GroundMovement.restore_position = fail_restore
            try:
                self.assertFalse(session._load_checkpoint('load', output))
                self.assertIs(session.movement, live_movement)
                self.assertEqual(session.snapshot(), progressed)
                self.assertEqual(read_checkpoint(), saved_bytes)
            finally:
                terminal.GroundMovement.restore_position = original_restore
            self.assertIs(terminal.GroundMovement.restore_position,
                          original_restore)
            self.assertEqual(len(failures), 1)
            self.assertIsNot(failures[0]['movement'], live_movement)
            self.assertEqual(failures[0]['snapshot'], progressed)

            self.assertTrue(session._load_checkpoint('load', output))
            retry_movement = session.movement
            self.assertIsNot(retry_movement, live_movement)
            loaded = session.snapshot()
            self.assertEqual(loaded['movement']['camera'],
                             saved['movement']['camera'])
            self.assertEqual(loaded['movement']['world_position'],
                             saved['movement']['world_position'])
            self.assertEqual(loaded['party_members'], saved['party_members'])
            self.assertEqual(read_checkpoint(), saved_bytes)
            session._talk(_current_talk_command(session), output)
            self.assertIs(session.movement, retry_movement)
            self.assertEqual(session.snapshot()['page_keys'],
                             (886, 892, 6645, 4391))
    def test_in_process_load_restores_absence_and_reunites_once(self):
        person = 'L2_1.P143_Zemfira'
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'inprocess-absent.json')
            output = io.StringIO()

            def read_checkpoint():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            for row in (3, 2, 1):
                session._choose(row, output)
            session._talk(_current_talk_command(session), output)
            self.assertEqual(session.snapshot()['page_keys'],
                             (886, 892, 6645, 4391))
            for row in (2, 1):
                session._choose(row, output)
            absent = session.snapshot()
            self.assertEqual(absent['party_members'], ())
            self.assertEqual(absent['policy_state']['policy_code'], 0)
            self.assertEqual(absent['policy_state']['state_flag'], 1)
            self.assertTrue(session._save_checkpoint(output))
            absent_bytes = read_checkpoint()
            absent_document = json.loads(absent_bytes.decode('utf-8'))
            self.assertEqual(absent_document['party_members'], [])
            self.assertEqual(absent_document['policies'], {person: 0})
            self.assertEqual(absent_document['policy_flags'], {person: 1})

            session._talk(_current_talk_command(session), output)
            self.assertEqual(session.snapshot()['page_keys'], (15090, 15088))
            reunited = session.snapshot()
            self.assertEqual(reunited['party_members'], (person,))
            self.assertNotEqual(reunited['party_members'],
                                absent['party_members'])
            session._dismiss(output)
            self.assertIsNone(session.snapshot()['page'])

            self.assertTrue(session._load_checkpoint('load', output))
            loaded = session.snapshot()
            self.assertEqual(loaded['party_members'], ())
            self.assertEqual(loaded['session_state'], absent['session_state'])
            self.assertEqual(loaded['policy_state'], absent['policy_state'])
            self.assertEqual(loaded['movement']['camera'],
                             absent['movement']['camera'])
            self.assertEqual(loaded['movement']['world_position'],
                             absent['movement']['world_position'])
            self.assertEqual(loaded['delivery'],
                             {'generation': 0, 'active': False})
            self.assertEqual(loaded['entry_count'], 0)
            self.assertIsNone(loaded['page'])
            self.assertEqual(read_checkpoint(), absent_bytes)

            session._talk(_current_talk_command(session), output)
            self.assertEqual(session.snapshot()['page_keys'], (15090, 15088))
            again = session.snapshot()
            self.assertEqual(again['party_members'], (person,))
            self.assertEqual(again['policy_state']['policy_code'], 0)
            self.assertEqual(again['policy_state']['state_flag'], 1)
            session._dismiss(output)
            self.assertEqual(session.snapshot()['party_members'], (person,))
            session._talk(_current_talk_command(session), output)
            self.assertEqual(session.snapshot()['page_keys'], (15090, 15088))
            self.assertEqual(session.snapshot()['party_members'], (person,))
            session._dismiss(output)
            session._camera_command('pan -20 0', output)
            moved = session.snapshot()['movement']
            self.assertNotEqual(moved['camera'], loaded['movement']['camera'])
            self.assertEqual(session.snapshot()['policy_state']['policy_code'],
                             0)

    def test_in_process_load_refuses_missing_source_then_retries_same_session(self):
        import hashlib
        import shutil
        from unittest.mock import patch
        from automation.host_paths import assert_writable_target, resolve_host_path

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'inprocess-guarded.json')
            guarded_root = os.path.join(directory, 'guarded-authoritative')
            guarded_data = os.path.join(guarded_root, 'Data')
            guarded_saves = os.path.join(guarded_root, 'Saves')
            for path in (guarded_root, guarded_data, guarded_saves):
                assert_writable_target(path, label='guarded input copy')
                os.mkdir(path)
            source_data = resolve_host_path('pak_data_dir', must_exist=True)
            source_saves = (
                resolve_host_path('authoritative_zlato2', must_exist=True) / 'Saves')
            copied = {}
            for source in (
                    [source_data / name for name in
                     ('levels.pak', 'scripts.pak', 'sdb.pak')]
                    + sorted(path for path in source_saves.iterdir()
                             if path.is_file() and path.suffix.lower() == '.sav')):
                target_dir = (guarded_data if source.suffix.lower() == '.pak'
                              else guarded_saves)
                target = os.path.join(target_dir, source.name)
                assert_writable_target(target, label='guarded input file')
                shutil.copy2(source, target)
                with open(target, 'rb') as stream:
                    digest = hashlib.sha256(stream.read()).hexdigest()
                with open(source, 'rb') as stream:
                    self.assertEqual(
                        digest, hashlib.sha256(stream.read()).hexdigest())
                copied[source.name] = {'path': target, 'sha256': digest}
            scripts_copy = os.path.join(guarded_data, 'scripts.pak')
            with open(scripts_copy, 'rb') as stream:
                scripts_bytes = stream.read()

            output = io.StringIO()

            def read_checkpoint():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            # Asserted BEFORE the env patch below: once the authoritative root
            # is redirected at the guarded copy, the guard cannot distinguish
            # the copy from immutable inputs. The raw unlink/rewrite inside the
            # patched env acts only on this project-local copy path.
            assert_writable_target(scripts_copy, label='guarded source removal')
            assert_writable_target(scripts_copy, label='guarded source restore')
            with patch.dict(os.environ, {'ZLATO2RE_AUTHORITATIVE_ZLATO2':
                                         guarded_root}):
                session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
                for row in (3, 1, 1):
                    session._choose(row, output)
                self.assertTrue(session._save_checkpoint(output))
                saved_bytes = read_checkpoint()
                saved = session.snapshot()
                session._camera_command('pan -20 0', output)
                progressed = session.snapshot()
                self.assertNotEqual(progressed['movement'], saved['movement'])

                os.unlink(scripts_copy)
                try:
                    self.assertFalse(session._load_checkpoint('load', output))
                    self.assertEqual(session.snapshot(), progressed)
                    self.assertEqual(read_checkpoint(), saved_bytes)
                finally:
                    with open(scripts_copy, 'wb') as stream:
                        stream.write(scripts_bytes)
                with open(scripts_copy, 'rb') as stream:
                    self.assertEqual(
                        hashlib.sha256(stream.read()).hexdigest(),
                        copied['scripts.pak']['sha256'])

                self.assertTrue(session._load_checkpoint('load', output))
                loaded = session.snapshot()
                self.assertEqual(loaded['movement']['camera'],
                                 saved['movement']['camera'])
                self.assertEqual(loaded['movement']['world_position'],
                                 saved['movement']['world_position'])
                self.assertEqual(loaded['party_members'], saved['party_members'])
                self.assertEqual(loaded['policy_state'], saved['policy_state'])
                self.assertEqual(read_checkpoint(), saved_bytes)
                session._talk(_current_talk_command(session), output)
                self.assertEqual(session.snapshot()['page_keys'],
                                 (886, 892, 6645, 4391))
            transcript = output.getvalue()
            self.assertIn('Checkpoint load refused: not loaded', transcript)
            self.assertIn('Loaded calculated RL_5 session from', transcript)

    def test_in_process_load_while_absent_repairs_admission_and_clears_residue(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'absent-repair.json')
            output = io.StringIO()

            def read_checkpoint():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            for row in (3, 2, 1):
                session._choose(row, output)
            session._talk(_current_talk_command(session), output)
            for row in (2, 1):
                session._choose(row, output)
            self.assertEqual(session.snapshot()['party_members'], ())
            self.assertTrue(session._save_checkpoint(output))
            saved_bytes = read_checkpoint()

            # Progress while absent: reunion leaves live-only derivations and
            # a walk advances the movement driver clock.
            session._talk(_current_talk_command(session), output)
            session._dismiss(output)
            self.assertIsNotNone(session.snapshot()['policy_result'])
            session._walk('walk 514 331', output)
            self.assertGreater(
                session.snapshot()['movement']['driver_clock_ms'], 0)

            # Valid load while currently absent: configured admission (not the
            # empty live roster) admits the checkpoint; publication clears
            # live-only residue and rebases the driver clock.
            self.assertTrue(session._load_checkpoint('load', output))
            loaded = session.snapshot()
            self.assertEqual(loaded['party_members'], ())
            self.assertEqual(loaded['policy_state']['policy_code'], 0)
            self.assertEqual(loaded['policy_state']['state_flag'], 1)
            self.assertIsNone(loaded['policy_result'])
            self.assertEqual(loaded['decisions'], {})
            self.assertEqual(loaded['movement']['driver_clock_ms'], 0)
            self.assertEqual(read_checkpoint(), saved_bytes)

            # Immediate repeated absent load is accepted on the same contract.
            self.assertTrue(session._load_checkpoint('load', output))
            self.assertEqual(session.snapshot()['party_members'], ())
            self.assertIsNone(session.snapshot()['policy_result'])
            self.assertEqual(read_checkpoint(), saved_bytes)

            # Ordinary walking continues after repeated load.
            session._walk('walk 514 331', output)
            moved = session.snapshot()['movement']
            self.assertEqual(moved['current_cell'], (57, 69))
            self.assertFalse(moved['moving'])

    def test_in_process_one_member_load_over_absence_uses_configured_roster(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'member.json')
            output = io.StringIO()

            def read_checkpoint():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            for row in (3, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            member_bytes = read_checkpoint()
            member = session.snapshot()
            self.assertEqual(member['party_members'], ('L2_1.P143_Zemfira',))

            # Progress to absence without saving: the live roster empties
            # while the checkpoint keeps the one-member boundary.
            session._talk(_current_talk_command(session), output)
            for row in (2, 1):
                session._choose(row, output)
            self.assertEqual(session.snapshot()['party_members'], ())
            self.assertEqual(read_checkpoint(), member_bytes)

            # Loading the one-member checkpoint over live absence resolves
            # admission from configured sources and restores the member with
            # a fresh boundary and no residue.
            self.assertTrue(session._load_checkpoint('load', output))
            loaded = session.snapshot()
            self.assertEqual(loaded['party_members'], ('L2_1.P143_Zemfira',))
            self.assertEqual(loaded['policy_state'], member['policy_state'])
            self.assertIsNone(loaded['policy_result'])
            self.assertEqual(loaded['movement']['driver_clock_ms'], 0)
            self.assertEqual(loaded['delivery'],
                             {'generation': 0, 'active': False})
            self.assertEqual(read_checkpoint(), member_bytes)
            session._talk(_current_talk_command(session), output)
            self.assertEqual(session.snapshot()['page_keys'],
                             (886, 892, 6645, 4391))

    def test_actual_process_code1_absence_loop_load_and_reunion(self):
        person = 'L2_1.P143_Zemfira'
        talk = _current_talk_command(ZemfiraTerminalSession())
        with tempfile.TemporaryDirectory(
                dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'code1-loop.json')
            # One ordinary stdin/stdout loop: earn code1 absence, save,
            # reunite, dismiss, pan away, load back to absence, reunite again.
            child = _run_terminal(
                '3\n2\n1\n%s\n3\n1\n1\n%s\n2\n1\nsave\n'
                '%s\ndismiss\npan -20 0\nload\n'
                '%s\ndismiss\nquit\n'
                % (talk, talk, talk, talk),
                '--checkpoint-path', checkpoint_path)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            self.assertIn('Applied generated reply 0x116E', child.stdout)
            self.assertIn('Applied generated reply 0x115B', child.stdout)
            self.assertIn('Loaded calculated RL_5 session from', child.stdout)
            self.assertNotIn('Refused', child.stdout)
            with open(checkpoint_path, 'rb') as stream:
                document = json.loads(stream.read().decode('utf-8'))
            self.assertEqual(document['party_members'], [])
            self.assertEqual(document['policies'], {person: 1})
            self.assertEqual(document['policy_flags'], {person: 1})
            # No inspect was requested, so the loop proves itself through the
            # two dismissals (reunion then re-reunion) with no refusal.
            self.assertEqual(
                child.stdout.count(
                    'Page dismissed by explicit PORT_ONLY policy'), 2)

    def test_load_refuses_unsettled_movement_then_settles_and_retries(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'unsettled.json')
            output = io.StringIO()

            def read_checkpoint():
                with open(checkpoint_path, 'rb') as stream:
                    return stream.read()

            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            for row in (3, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            saved_bytes = read_checkpoint()
            saved = session.snapshot()

            # Stage genuinely unsettled movement through the public mover API.
            self.assertTrue(session.movement.command_screen(514, 331, 0))
            self.assertTrue(session.movement.moving)
            unsettled = session.snapshot()
            self.assertFalse(session._load_checkpoint('load', output))
            self.assertEqual(session.snapshot(), unsettled)
            self.assertEqual(read_checkpoint(), saved_bytes)
            self.assertIn('Refused: load requires settled movement',
                          output.getvalue())

            # Settle through the public mover advance path, then retry load.
            now_ms = 0
            for _ in range(10000):
                now_ms += 16
                session.movement.advance(now_ms)
                if not session.movement.moving and not session.movement.turning:
                    break
            self.assertFalse(session.movement.moving)
            self.assertTrue(session._load_checkpoint('load', output))
            loaded = session.snapshot()
            self.assertEqual(loaded['movement']['camera'],
                             saved['movement']['camera'])
            self.assertEqual(loaded['party_members'], saved['party_members'])
            self.assertEqual(read_checkpoint(), saved_bytes)

    def test_actual_process_restart_replaces_stored_order_with_fresh_initial(self):
        commands = ('inspect\n3\ninspect\n1\ninspect\n1\ndismiss\n'
                    'inspect\nrestart\ninspect\nquit\n')
        completed = _run_terminal(commands)
        self.assertEqual(completed.returncode, 0,
                         completed.stdout + completed.stderr)
        self.assertEqual(completed.stderr, '')
        output = completed.stdout
        self.assertIn('Applied generated reply 0x1127', output)
        self.assertIn('Applied generated reply 0x115B', output)
        self.assertIn('Applied generated reply 0x238', output)
        self.assertIn('Restarted the configured calculated RL_5 session '
                      '(PORT_ONLY; not a native New Game).', output)
        self.assertIn('Phrase 0x376: О чем ты хотел поговорить?', output)
        policy_records = []
        for line in output.splitlines():
            if 'Stored policy/readback: ' in line:
                encoded = line.split('Stored policy/readback: ', 1)[1]
                policy_records.append(json.loads(encoded.rstrip('.')))
        self.assertEqual([record['status'] for record in policy_records],
                         ['unknown', 'unknown', 'stored',
                          'stored', 'unknown'])
        self.assertIsNone(policy_records[-1]['policy_code'])
        self.assertEqual(policy_records[-1]['readback']['readback'], 'NO_POLICY')
        self.assertTrue(policy_records[-1]['active_in_roster'])
        self.assertIn("Session overrides: {}.", output)
        self.assertIn('Admitted party roster: L2_1.P143_Zemfira '
                      '(companion count 1).', output)
        self.assertIn('Current page keys: (886, 892, 6645, 4391); '
                      'calculated selectable keys: (892, 6645, 4391); '
                      'offered keys: (6645, 4391).', output)

    def test_restart_refusals_preserve_live_session(self):
        session = ZemfiraTerminalSession()
        output = io.StringIO()
        initial = session.snapshot()
        self.assertFalse(session._restart_session('restart', output))
        self.assertEqual(session.snapshot(), initial)
        self.assertIn('Refused: restart requires a closed dialogue page',
                      output.getvalue())
        session._dismiss(output)
        closed = session.snapshot()
        self.assertFalse(session._restart_session('restart extra', output))
        self.assertEqual(session.snapshot(), closed)
        self.assertIn('Refused: restart takes no argument', output.getvalue())
        session.movement.moving = True
        unsettled = session.snapshot()
        self.assertFalse(session._restart_session('restart', output))
        self.assertEqual(session.snapshot(), unsettled)
        self.assertIn('Refused: restart requires settled movement',
                      output.getvalue())
        session.movement.moving = False
        self.assertEqual(session.snapshot(), closed)
        self.assertTrue(session._restart_session('restart', output))
        restarted = session.snapshot()
        self.assertEqual(restarted['page_keys'], (886, 892, 6645, 4391))
        self.assertEqual(restarted['offered_keys'], (6645, 4391))
        self.assertEqual(restarted['party_members'], ('L2_1.P143_Zemfira',))
        self.assertEqual(restarted['session_state'], {})
        self.assertEqual(restarted['entry_count'], 1)
        self.assertIsNone(restarted['reentry_kind'])

    def test_restart_fresh_preparation_failure_preserves_live_session_and_retries(self):
        import input_play

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            checkpoint_path = os.path.join(directory, 'restart-edge.json')
            output = io.StringIO()
            session = ZemfiraTerminalSession(checkpoint_path=checkpoint_path)
            for row in (3, 1, 1):
                session._choose(row, output)
            session._dismiss(output)
            progressed = session.snapshot()
            live_movement = session.movement
            live_delivery = session.delivery
            live_presentation = session.presentation

            real_data = input_play._rl5_fresh_restart_data
            failure_calls = []

            def fail_once(*arguments, **keywords):
                failure_calls.append((arguments, keywords))
                raise OSError('test-only one-shot fresh restart failure')

            input_play._rl5_fresh_restart_data = fail_once
            try:
                self.assertFalse(session._restart_session('restart', output))
                self.assertEqual(session.snapshot(), progressed)
                self.assertIs(session.movement, live_movement)
                self.assertIs(session.delivery, live_delivery)
                self.assertIs(session.presentation, live_presentation)
                self.assertFalse(os.path.exists(checkpoint_path))
            finally:
                input_play._rl5_fresh_restart_data = real_data
            self.assertIs(input_play._rl5_fresh_restart_data, real_data)
            self.assertEqual(len(failure_calls), 1)
            self.assertIn('Restart refused: fresh session not prepared',
                          output.getvalue())
            # Same ordinary command in the same process succeeds after restore.
            self.assertTrue(session._restart_session('restart', output))
            restarted = session.snapshot()
            self.assertEqual(restarted['page_keys'], (886, 892, 6645, 4391))
            self.assertEqual(restarted['policy_state']['status'], 'unknown')
            self.assertIsNone(restarted['policy_state']['policy_code'])
            self.assertFalse(os.path.exists(checkpoint_path))

    def test_actual_process_selects_reunion_reply_15088(self):
        talk = _current_talk_command(ZemfiraTerminalSession())
        commands = ('dismiss\n3\n1\n1\nrestart\n2\n1\n%s\n1\n'
                    'inspect\nquit\n' % talk)
        completed = _run_terminal(commands)
        self.assertEqual(completed.returncode, 0,
                         completed.stdout + completed.stderr)
        self.assertEqual(completed.stderr, '')
        output = completed.stdout
        self.assertIn('reply 0x3AF0] [calculated PORT_ONLY choice]', output)
        self.assertIn('Applied generated reply 0x3AF0', output)
        self.assertIn('Phrase 0x3AF2: Рада тебя видеть', output)
        self.assertIn("Session overrides: {'HeroHasParty': 2.0, "
                      "'L23_zevfira_povtor': 10.0}.", output)
        self.assertIn('Admitted party roster: L2_1.P143_Zemfira '
                      '(companion count 1).', output)
        self.assertIn('Current page: none; offered keys: none.', output)

    def test_reunion_effect_edge_failure_preserves_state_and_retries(self):
        import input_play

        session = ZemfiraTerminalSession()
        output = io.StringIO()
        for row in (2, 1):
            session._choose(row, output)
        session._talk(_current_talk_command(session), output)
        before = session.snapshot()
        live_movement = session.movement
        live_delivery = session.delivery
        live_presentation = session.presentation
        real_apply = input_play.apply_zemfira_branch
        failure_calls = []

        def fail_once(state, calculated):
            failure_calls.append(dict(calculated))
            raise OSError('test-only one-shot reunion effect failure')

        import replay.zemfira_terminal as terminal
        real_terminal_apply = terminal.apply_zemfira_branch
        terminal.apply_zemfira_branch = fail_once
        try:
            session._choose(1, output)
            self.assertEqual(session.snapshot(), before)
            self.assertIs(session.movement, live_movement)
            self.assertIs(session.delivery, live_delivery)
            self.assertIs(session.presentation, live_presentation)
        finally:
            terminal.apply_zemfira_branch = real_terminal_apply
        self.assertIs(terminal.apply_zemfira_branch, real_terminal_apply)
        self.assertEqual(len(failure_calls), 1)
        self.assertIn('Refused: test-only one-shot reunion effect failure',
                      output.getvalue())
        session._choose(1, output)
        applied = session.snapshot()
        self.assertEqual(applied['session_state'],
                         {'HeroHasParty': 2.0, 'L23_zevfira_povtor': 10.0})
        self.assertEqual(applied['party_members'], ('L2_1.P143_Zemfira',))
        self.assertIsNone(applied['page'])

if __name__ == '__main__':
    unittest.main()
