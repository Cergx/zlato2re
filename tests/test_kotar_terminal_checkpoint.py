import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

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


def _launch_save_failure_child(checkpoint, commands, cwd=ROOT):
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    completed = subprocess.run(
        [sys.executable, '-B', '-X', 'importtime', os.path.abspath(__file__),
         '--earned-save-failure-child', os.fspath(checkpoint)],
        input=commands, cwd=cwd, env=environment,
        capture_output=True, text=True, encoding='utf-8', timeout=120)
    if completed.returncode != 0:
        return completed, None
    console_stdout, marker, payload = completed.stdout.rpartition(
        '\n__KOTAR_SAVE_FAILURE_RECORD__=')
    if not marker:
        raise AssertionError('save-failure child omitted its observation record')
    record = json.loads(payload.rstrip('\r\n'))
    record['console_stdout'] = console_stdout
    completed.stdout = console_stdout
    return completed, record


def _launch_owned_inspection_child(
        checkpoint, commands, *, resume=False, disconnect_detail=False):
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    command = [
        sys.executable, '-B', os.path.abspath(__file__),
        '--owned-item-inspection-child', os.fspath(checkpoint)]
    if resume:
        command.append('--resume')
    if disconnect_detail:
        command.append('--disconnect-detail-once')
    completed = subprocess.run(
        command, input=commands, cwd=ROOT, env=environment,
        capture_output=True, text=True, encoding='utf-8', timeout=120)
    console_stderr, marker, payload = completed.stderr.rpartition(
        '\n__KOTAR_INSPECTION_RECORD__=')
    if not marker:
        return completed, None
    record = json.loads(payload.rstrip('\r\n'))
    record['console_stderr'] = console_stderr
    completed.stderr = console_stderr
    return completed, record


def _live_terminal_snapshot(session):
    import replay.kotar_terminal as terminal
    from kotar_checkpoint import encode_checkpoint

    checkpoint = terminal.KotarSessionCheckpoint(
        terminal._LEVEL, session.phase, session.current_person_owner,
        dict(session.script_state), session.quests, session.diary, session.clock,
        session.delivery, session.delivery.generation,
        session.delivery.generation)
    references = tuple(sorted({
        item.item_reference
        for item in session.current_person_owner.current_owner.items
    }))
    blobs = terminal._kotar_checkpoint_resource_blobs(
        session.levels, session.scripts, session.sdb, session.items, references)
    document = json.loads(encode_checkpoint(checkpoint, blobs).decode('utf-8'))
    return {
        'admission': session.admission,
        'phase': session.phase,
        'resumed': session.resumed,
        'page_active': session.page is not None,
        'session': document['session'],
        'resource_sha256': document['resource_sha256'],
    }

def _owned_inspection_state_snapshot(session):
    from dataclasses import asdict

    return {
        'admission': session.admission,
        'phase': session.phase,
        'resumed': session.resumed,
        'page': repr(session.page),
        'owner': asdict(session.current_person_owner),
        'script_state': dict(session.script_state),
        'quests': asdict(session.quests),
        'diary': asdict(session.diary),
        'clock': asdict(session.clock),
        'delivery': asdict(session.delivery),
    }


def _exercise_owned_inspection_child(checkpoint, *, resume, disconnect_detail):
    import replay.kotar_terminal as terminal
    import item_catalog

    original_detail = item_catalog.resolve_item_inspection_detail
    original_run = terminal.KotarTerminalSession.run
    record = {'injection_hits': 0, 'observations': []}

    def disconnect_once(*arguments, **keywords):
        record['injection_hits'] += 1
        item_catalog.resolve_item_inspection_detail = original_detail
        record['detail_callable_restored_before_exception'] = (
            item_catalog.resolve_item_inspection_detail is original_detail)
        raise ConnectionError(
            'injected connection-only detail-resolution failure')

    if disconnect_detail:
        item_catalog.resolve_item_inspection_detail = disconnect_once

    class ObservedInput:
        def __init__(self, source, session):
            self.source = source
            self.session = session
            self.pending = None

        def readline(self):
            if self.pending is not None:
                command, before = self.pending
                after = _owned_inspection_state_snapshot(self.session)
                record['observations'].append({
                    'command': command,
                    'before': before,
                    'after': after,
                    'unchanged': before == after,
                })
                if (record['injection_hits']
                        and 'exact_callable_restored_before_retry' not in record):
                    record['exact_callable_restored_before_retry'] = (
                        item_catalog.resolve_item_inspection_detail
                        is original_detail)
                self.pending = None

            line = self.source.readline()
            if line:
                command = line.strip()
                words = command.split()
                if words and words[0].casefold() == 'inspect':
                    self.pending = (
                        command, _owned_inspection_state_snapshot(self.session))
            return line

    def observe_run(session, stdin=None, stdout=None):
        source = sys.stdin if stdin is None else stdin
        output = sys.stdout if stdout is None else stdout
        return original_run(
            session, ObservedInput(source, session), output)

    terminal.KotarTerminalSession.run = observe_run
    arguments = (
        ['--resume-checkpoint', os.fspath(checkpoint)] if resume
        else ['--checkpoint-path', os.fspath(checkpoint)])
    try:
        returncode = terminal.main(arguments)
    finally:
        item_catalog.resolve_item_inspection_detail = original_detail
        terminal.KotarTerminalSession.run = original_run

    record.update({
        'returncode': returncode,
        'detail_callable_restored_after_consumer': (
            item_catalog.resolve_item_inspection_detail is original_detail),
        'run_callable_restored_after_consumer': (
            terminal.KotarTerminalSession.run is original_run),
        'tkinter_imported': 'tkinter' in sys.modules,
    })
    return record



def _exercise_save_failure_child(checkpoint):
    import replay.kotar_terminal as terminal
    from kotar_checkpoint import encode_checkpoint

    original_save = terminal.save_checkpoint
    original_save_method = terminal.KotarTerminalSession._save_checkpoint
    original_run = terminal.KotarTerminalSession.run
    prior_bytes = _checkpoint_bytes(checkpoint)
    record = {
        'injection_hits': 0,
        'good_checkpoint_sha256_before_failure': hashlib.sha256(
            prior_bytes).hexdigest(),
        'good_checkpoint_session_before_failure': _checkpoint_session(checkpoint),
    }

    def fail_save_once(path, session_checkpoint, resource_blobs):
        record['injection_hits'] += 1
        candidate = encode_checkpoint(session_checkpoint, resource_blobs)
        record['candidate_document'] = json.loads(candidate.decode('utf-8'))
        terminal.save_checkpoint = original_save
        record['save_callable_restored_before_exception'] = (
            terminal.save_checkpoint is original_save)
        raise ConnectionError('injected connection-only save disconnect')

    def observe_save(session, stream):
        live_before = _live_terminal_snapshot(session)
        bytes_before = _checkpoint_bytes(session.checkpoint_path)
        record['live_before_failure'] = live_before
        record['checkpoint_sha256_immediately_before_failure'] = (
            hashlib.sha256(bytes_before).hexdigest())
        result = original_save_method(session, stream)
        bytes_after = _checkpoint_bytes(session.checkpoint_path)
        record.update({
            'first_save_result': result,
            'live_after_failure': _live_terminal_snapshot(session),
            'checkpoint_sha256_immediately_after_failure': (
                hashlib.sha256(bytes_after).hexdigest()),
            'checkpoint_bytes_unchanged_after_failure': (
                bytes_after == bytes_before),
        })
        terminal.KotarTerminalSession._save_checkpoint = original_save_method
        record.update({
            'exact_save_callable_restored_before_retry': (
                terminal.save_checkpoint is original_save),
            'exact_save_method_restored_before_retry': (
                terminal.KotarTerminalSession._save_checkpoint
                is original_save_method),
        })
        return result

    def observe_run(session, stdin=None, stdout=None):
        record['resume_snapshot'] = _live_terminal_snapshot(session)
        try:
            return original_run(session, stdin, stdout)
        finally:
            record['live_after_consumer'] = _live_terminal_snapshot(session)
            terminal.KotarTerminalSession.run = original_run

    terminal.save_checkpoint = fail_save_once
    terminal.KotarTerminalSession._save_checkpoint = observe_save
    terminal.KotarTerminalSession.run = observe_run
    try:
        returncode = terminal.main([
            '--resume-checkpoint', os.fspath(checkpoint)])
    finally:
        terminal.save_checkpoint = original_save
        terminal.KotarTerminalSession._save_checkpoint = original_save_method
        terminal.KotarTerminalSession.run = original_run

    final_bytes = _checkpoint_bytes(checkpoint)
    record.update({
        'terminal_returncode': returncode,
        'final_checkpoint_sha256': hashlib.sha256(final_bytes).hexdigest(),
        'final_checkpoint_session': _checkpoint_session(checkpoint),
        'exact_save_callable_restored_after_consumer': (
            terminal.save_checkpoint is original_save),
        'exact_save_method_restored_after_consumer': (
            terminal.KotarTerminalSession._save_checkpoint
            is original_save_method),
        'tkinter_imported': 'tkinter' in sys.modules,
    })
    return record


def _exercise_restore_application_edge(checkpoint):
    import replay.kotar_terminal as terminal

    with open(checkpoint, 'rb') as stream:
        checkpoint_bytes = stream.read()
    checkpoint_hash = hashlib.sha256(checkpoint_bytes).hexdigest()
    original_apply = terminal.KotarTerminalSession._apply_checkpoint
    injected = []
    record = {}
    publication_fields = (
        'owner', 'clock', 'quests', 'diary', 'script_state', 'delivery',
        'presentation_cached_id', 'presentation_mirror_id', 'phase',
        'admission')
    def disconnect_once(self, restored):
        injected.append(True)
        owner = restored.current_person_owner
        current = owner.current_owner
        prepared = terminal.kotar_checkpoint.prepare_live_fields(restored)
        record.update({
            'decoded_phase': restored.admission_phase,
            'decoded_owner': owner.person_name,
            'decoded_money': current.money,
            'decoded_item1019': current.count_reference(1019),
            'prepared_publication_fields_present': {
                name: name in prepared for name in publication_fields
            },
        })
        terminal.KotarTerminalSession._apply_checkpoint = original_apply
        record['exact_callable_restored_before_error'] = (
            terminal.KotarTerminalSession._apply_checkpoint is original_apply)
        raise ConnectionError(
            'injected connection-only checkpoint application disconnect')

    first_stdout = io.StringIO()
    first_stderr = io.StringIO()
    terminal.KotarTerminalSession._apply_checkpoint = disconnect_once
    try:
        with (contextlib.redirect_stdout(first_stdout),
              contextlib.redirect_stderr(first_stderr),
              patch('sys.stdin', io.StringIO())):
            first_code = terminal.main([
                '--resume-checkpoint', os.fspath(checkpoint)])
    finally:
        terminal.KotarTerminalSession._apply_checkpoint = original_apply

    record.update({
        'injection_hits': len(injected),
        'first_returncode': first_code,
        'first_stdout': first_stdout.getvalue(),
        'first_stderr': first_stderr.getvalue(),
        'exact_callable_restored_after_error': (
            terminal.KotarTerminalSession._apply_checkpoint is original_apply),
        'checkpoint_sha256_before': checkpoint_hash,
        'checkpoint_sha256_after_failure': hashlib.sha256(
            _checkpoint_bytes(checkpoint)).hexdigest(),
    })

    retry_stdout = io.StringIO()
    retry_stderr = io.StringIO()
    record['retry_uses_original_callable'] = (
        terminal.KotarTerminalSession._apply_checkpoint is original_apply)
    with (contextlib.redirect_stdout(retry_stdout),
          contextlib.redirect_stderr(retry_stderr),
          patch('sys.stdin', io.StringIO('inspect\nquit\n'))):
        retry_code = terminal.main([
            '--resume-checkpoint', os.fspath(checkpoint)])
    record.update({
        'retry_returncode': retry_code,
        'retry_stdout': retry_stdout.getvalue(),
        'retry_stderr': retry_stderr.getvalue(),
        'checkpoint_sha256_after_retry': hashlib.sha256(
            _checkpoint_bytes(checkpoint)).hexdigest(),
        'checkpoint_bytes_unchanged': (
            _checkpoint_bytes(checkpoint) == checkpoint_bytes),
        'tkinter_imported': 'tkinter' in sys.modules,
    })
    return record


class KotarTerminalCheckpointProcessTests(unittest.TestCase):
    def test_delivery_and_presentation_generations_stay_joined(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-generation-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            session = terminal.KotarTerminalSession(
                checkpoint_path=checkpoint)
            output = io.StringIO()
            observed = []

            def record_generation():
                generation = session.delivery.generation
                self.assertEqual(session.presentation_cached_id, generation)
                self.assertEqual(session.presentation_mirror_id, generation)
                observed.append(generation)

            record_generation()
            for _ in range(2):
                self.assertTrue(session._dismiss(output))
                record_generation()
                self.assertTrue(session._reenter(output))
                record_generation()
            for _ in range(3):
                session._choose(1, output)
                record_generation()
            self.assertEqual(session.phase, 'closed_initial')

            session._start_repeat(output)
            record_generation()
            session._choose(1, output)
            record_generation()

            self.assertEqual(session.phase, 'closed_repeat')
            self.assertEqual(observed, [1, 2, 3, 4, 5, 6, 7, 8, 1, 2])

    def test_earned_state_resumes_and_repeat_survives_fresh_processes(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-checkpoint-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            from replay.kotar_terminal import KotarTerminalSession
            probe = KotarTerminalSession(checkpoint_path=checkpoint)
            self.assertEqual(
                probe.page['source_lines'][0],
                'Доброе утро, %%HeroName . Слушай меня внимательно. '
                'То, что я тебе сейчас сообщу, полностью изменит твою жизнь. ')
            self.assertEqual(
                probe.page['lines'][0],
                'Доброе утро, Вертас . Слушай меня внимательно. '
                'То, что я тебе сейчас сообщу, полностью изменит твою жизнь. ')
            self.assertEqual(probe.current_person_owner.person_name, 'Hero')
            first = _run_terminal(
                'unknown\n0\n1\n1\n1\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            self.assertIn(
                'Верховный Жрец Котар: Доброе утро, Вертас .', first.stdout)
            self.assertNotIn('%%HeroName', first.stdout)
            self.assertNotIn('Cergx', first.stdout)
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

            repeat, failure = _launch_save_failure_child(
                checkpoint,
                'inspect\nrepeat\n1\nsave\nsave\ninspect\nquit\n')
            self.assertEqual(repeat.returncode, 0, repeat.stdout + repeat.stderr)
            self.assertNotIn('%%HeroName', repeat.stdout)
            self.assertNotIn('Cergx', repeat.stdout)
            self.assertIsNotNone(failure)
            self.assertEqual(failure['terminal_returncode'], 0)
            self.assertEqual(failure['injection_hits'], 1)
            self.assertTrue(failure['save_callable_restored_before_exception'])
            self.assertFalse(failure['first_save_result'])
            self.assertTrue(failure['exact_save_callable_restored_before_retry'])
            self.assertTrue(failure['exact_save_method_restored_before_retry'])
            self.assertTrue(failure['checkpoint_bytes_unchanged_after_failure'])
            self.assertEqual(
                failure['good_checkpoint_sha256_before_failure'],
                hashlib.sha256(good_bytes).hexdigest())
            self.assertEqual(
                failure['checkpoint_sha256_immediately_before_failure'],
                failure['checkpoint_sha256_immediately_after_failure'])
            self.assertEqual(
                failure['resume_snapshot']['session'], earned)
            self.assertEqual(
                failure['good_checkpoint_session_before_failure'], earned)
            self.assertEqual(
                failure['live_before_failure'], failure['live_after_failure'])
            self.assertEqual(failure['live_before_failure']['phase'],
                             'closed_repeat')
            self.assertEqual(
                failure['candidate_document']['session']['admission_phase'],
                'closed_repeat')
            for key in ('scene', 'admission_phase', 'owner', 'script_state',
                        'quests', 'diary', 'delivery', 'presentation'):
                self.assertEqual(
                    failure['candidate_document']['session'][key],
                    failure['live_before_failure']['session'][key])
            self.assertEqual(
                failure['live_after_consumer']['session'],
                failure['final_checkpoint_session'])
            self.assertEqual(
                failure['final_checkpoint_session'],
                _checkpoint_session(checkpoint))
            self.assertNotEqual(
                failure['final_checkpoint_sha256'],
                hashlib.sha256(good_bytes).hexdigest())
            self.assertEqual(failure['console_stdout'].count(
                'Refused: checkpoint not saved ('), 1)
            self.assertEqual(failure['console_stdout'].count('Saved '), 1)
            self.assertTrue(
                failure['exact_save_callable_restored_after_consumer'])
            self.assertTrue(
                failure['exact_save_method_restored_after_consumer'])
            self.assertFalse(failure['tkinter_imported'])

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

    def test_restore_application_edge_withholds_state_then_exact_retry(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-restore-edge-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            earned = _run_terminal(
                '1\n1\n1\nsave\nquit\n', '--checkpoint-path', checkpoint)
            self.assertEqual(earned.returncode, 0, earned.stdout + earned.stderr)
            good_bytes_hash = hashlib.sha256(_checkpoint_bytes(checkpoint)).hexdigest()

            result = _exercise_restore_application_edge(checkpoint)
            self.assertEqual(result['checkpoint_sha256_before'], good_bytes_hash)

            self.assertEqual(result['injection_hits'], 1)
            self.assertEqual(result['decoded_phase'], 'closed_initial')
            self.assertEqual(result['decoded_owner'], 'Hero')
            self.assertEqual(result['decoded_money'], 1000)
            self.assertEqual(result['decoded_item1019'], 1)
            self.assertTrue(result['exact_callable_restored_before_error'])
            self.assertTrue(result['exact_callable_restored_after_error'])
            self.assertTrue(result['retry_uses_original_callable'])
            self.assertEqual(result['first_returncode'], 2)
            self.assertEqual(result['first_stdout'], '')
            self.assertIn('Kotar terminal refused: injected connection-only',
                          result['first_stderr'])
            self.assertEqual(
                result['prepared_publication_fields_present'],
                {name: True for name in (
                    'owner', 'clock', 'quests', 'diary', 'script_state',
                    'delivery', 'presentation_cached_id',
                    'presentation_mirror_id', 'phase', 'admission')})
            self.assertEqual(
                result['checkpoint_sha256_before'],
                result['checkpoint_sha256_after_failure'])
            self.assertEqual(result['retry_returncode'], 0,
                             result['retry_stdout'] + result['retry_stderr'])
            self.assertEqual(result['retry_stderr'], '')
            self.assertIn('Current owner: Hero', result['retry_stdout'])
            self.assertIn('Money: 1000', result['retry_stdout'])
            self.assertIn('Item reference 1019 count: 1', result['retry_stdout'])
            self.assertEqual(
                result['retry_stdout'].count('key 482 | 11.05.1124'), 1)
            self.assertTrue(result['checkpoint_bytes_unchanged'])
            self.assertEqual(
                result['checkpoint_sha256_after_retry'],
                result['checkpoint_sha256_before'])
            self.assertFalse(result['tkinter_imported'])


    def test_owned_item_inspection_is_guarded_read_only_and_retryable(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-owned-inspection-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            commands = (
                'inspect 1019\ninspect 812\ninspect 999999\ninspect nope\n'
                'inspect 1019 extra\ninspect 4294967296\n1\n1\n1\n'
                'inspect 1019\ninspect 1019\ninspect\nsave\nquit\n')
            first, first_record = _launch_owned_inspection_child(
                checkpoint, commands, resume=False, disconnect_detail=False)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            self.assertIsNotNone(first_record)
            self.assertEqual(first_record['returncode'], 0)
            self.assertEqual(first_record['injection_hits'], 0)
            self.assertTrue(first_record['tkinter_imported'] is False)
            self.assertTrue(all(
                row['unchanged'] for row in first_record['observations']))
            self.assertEqual(len(first_record['observations']), 9)
            self.assertIn(
                'Refused: item reference 1019 is not present in the current owner',
                first.stdout)
            self.assertIn(
                'Owned item (kind/reference/amount): 18 / 812 / 1000',
                first.stdout)
            self.assertIn('Name: Деньги', first.stdout)
            self.assertIn('Refused: owned-reference is outside the supported',
                          first.stdout)
            self.assertEqual(first.stdout.count('Refused: use inspect alone'), 2)
            self.assertEqual(first.stdout.count('Name: Браслет Алдана'), 2)
            self.assertEqual(first.stdout.count('Description: '), 2)
            self.assertEqual(first.stdout.count('Вес: 0.1 кг'), 2)
            self.assertEqual(first.stdout.count('key 482 | 11.05.1124'), 1)

            earned = _checkpoint_session(checkpoint)
            self.assertEqual(earned['admission_phase'], 'closed_initial')
            initial_items = {
                row['item_reference']: row
                for row in earned['owner']['current_owner']['items']}
            self.assertEqual(initial_items[812]['amount'], 1000)
            self.assertEqual(initial_items[1019]['amount'], 1)
            self.assertEqual(len(earned['diary']['roots']), 1)
            self.assertEqual(earned['diary']['roots'][0]['key'], 482)
            self.assertEqual(earned['diary']['roots'][0]['children'], [483])

            import replay.kotar_terminal as terminal
            data = terminal.pak_data_dir()
            sdb = terminal.Pak(os.path.join(data, 'sdb.pak'))
            items = terminal.Pak(os.path.join(data, 'items.pak'))
            expected_detail = terminal.item_catalog.resolve_item_inspection_detail(
                sdb, 0x19, 1019).description
            expected_weight = terminal.item_catalog.resolve_item_weight(items, 1019)
            expected_weight_line = terminal.item_catalog.resolve_item_weight_line(
                sdb, expected_weight)
            self.assertEqual(
                first.stdout.count('Description: ' + expected_detail), 2)
            self.assertEqual(first.stdout.count(expected_weight_line), 2)

            saved_bytes = _checkpoint_bytes(checkpoint)
            injected, injection_record = _launch_owned_inspection_child(
                checkpoint, 'inspect 1019\ninspect 1019\nquit\n',
                resume=True, disconnect_detail=True)
            self.assertEqual(
                injected.returncode, 0, injected.stdout + injected.stderr)
            self.assertIsNotNone(injection_record)
            self.assertEqual(injection_record['injection_hits'], 1)
            self.assertTrue(
                injection_record['detail_callable_restored_before_exception'])
            self.assertTrue(
                injection_record['exact_callable_restored_before_retry'])
            self.assertTrue(
                injection_record['detail_callable_restored_after_consumer'])
            self.assertTrue(
                injection_record['run_callable_restored_after_consumer'])
            self.assertEqual(len(injection_record['observations']), 2)
            self.assertTrue(all(
                row['unchanged'] for row in injection_record['observations']))
            self.assertIn(
                'Description unavailable: source/read failure: injected '
                'connection-only detail-resolution failure.',
                injected.stdout)
            self.assertEqual(
                injected.stdout.count('Description: ' + expected_detail), 1)
            self.assertEqual(_checkpoint_bytes(checkpoint), saved_bytes)

            repeated, repeat_record = _launch_owned_inspection_child(
                checkpoint,
                'inspect\ninspect 1019\nrepeat\n1\ninspect 1019\nsave\nquit\n',
                resume=True, disconnect_detail=False)
            self.assertEqual(
                repeated.returncode, 0, repeated.stdout + repeated.stderr)
            self.assertIsNotNone(repeat_record)
            self.assertEqual(len(repeat_record['observations']), 3)
            self.assertTrue(all(
                row['unchanged'] for row in repeat_record['observations']))
            self.assertIn('Selected generated reply 0x321A', repeated.stdout)
            self.assertIn('Session settled: closed_repeat', repeated.stdout)
            self.assertEqual(
                repeated.stdout.count('key 482 | 11.05.1124'), 1)
            self.assertEqual(
                repeated.stdout.count('Description: ' + expected_detail), 2)
            closed_repeat = _checkpoint_session(checkpoint)
            self.assertEqual(closed_repeat['admission_phase'], 'closed_repeat')
            self.assertEqual(closed_repeat['owner'], earned['owner'])
            self.assertEqual(closed_repeat['quests'], earned['quests'])
            self.assertEqual(closed_repeat['diary'], earned['diary'])
            self.assertEqual(
                closed_repeat['script_state']['Kotar_povtor'], 2.0)

            repeat_bytes = _checkpoint_bytes(checkpoint)
            resumed, resumed_record = _launch_owned_inspection_child(
                checkpoint, 'inspect 1019\ninspect\nquit\n',
                resume=True, disconnect_detail=False)
            self.assertEqual(
                resumed.returncode, 0, resumed.stdout + resumed.stderr)
            self.assertIsNotNone(resumed_record)
            self.assertEqual(len(resumed_record['observations']), 2)
            self.assertTrue(all(
                row['unchanged'] for row in resumed_record['observations']))
            self.assertEqual(
                resumed.stdout.count('Description: ' + expected_detail), 1)
            self.assertEqual(
                resumed.stdout.count('key 482 | 11.05.1124'), 1)
            self.assertEqual(_checkpoint_bytes(checkpoint), repeat_bytes)

    def test_in_process_load_replaces_repeat_with_initial_and_continues(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-inprocess-load-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            child = _run_terminal(
                '1\n1\n1\nsave\nrepeat\n1\nload\ninspect\nrepeat\n1\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            self.assertNotIn('Refused', child.stdout)
            self.assertEqual(
                child.stdout.count('Loaded calculated Kotar session from'), 1)
            self.assertEqual(
                child.stdout.count('Item reference 1019 count: 1'), 1)
            self.assertEqual(
                child.stdout.count('key 482 | 11.05.1124'), 1)
            final = _checkpoint_session(checkpoint)
            self.assertEqual(final['admission_phase'], 'closed_repeat')
            self.assertEqual(final['script_state']['Kotar_povtor'], 2.0)
            items = {row['item_reference']: row
                     for row in final['owner']['current_owner']['items']}
            self.assertEqual(items[1019]['amount'], 1)

    def test_loaded_initial_boundary_joins_saved_document(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-document-join-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            child = _run_terminal(
                '1\n1\n1\nsave\nrepeat\n1\nload\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            self.assertEqual(
                child.stdout.count('Loaded calculated Kotar session from'), 1)
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_initial')
            self.assertEqual(document['script_state']['Kotar_povtor'], 1.0)
            self.assertEqual(document['owner']['person_name'], 'Hero')
            self.assertEqual(
                {row['item_reference']: row['amount']
                 for row in document['owner']['current_owner']['items']
                 if row['item_reference'] == 1019},
                {1019: 1})
            self.assertEqual(
                [root['key'] for root in document['quests']['roots']], [482])
            self.assertEqual(
                [root['key'] for root in document['diary']['roots']], [482])
            self.assertEqual(
                document['delivery']['generation'],
                document['presentation']['cached_id'])
            self.assertEqual(
                document['delivery']['generation'],
                document['presentation']['mirror_id'])

    def test_loaded_live_state_joins_saved_document(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-live-join-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            session._start_repeat(output)
            session._choose(1, output)
            self.assertEqual(session.phase, 'closed_repeat')
            # The ordinary load replaces the progressed live session; join
            # the LOADED LIVE snapshot to the saved document field by field.
            self.assertTrue(session._load_checkpoint('load', output))
            with open(checkpoint, 'r', encoding='utf-8') as stream:
                document = json.load(stream)['session']
            owner = session.current_person_owner
            current = owner.current_owner
            self.assertEqual(session.phase, document['admission_phase'])
            self.assertEqual(owner.person_name,
                             document['owner']['person_name'])
            self.assertEqual(
                {row['item_reference']: row['amount']
                 for row in document['owner']['current_owner']['items']
                 if row['item_reference'] == 1019},
                {1019: current.count_reference(1019)})
            self.assertEqual(current.count_reference(1019), 1)
            self.assertEqual(
                dict(session.script_state).get('Kotar_povtor'),
                document['script_state'].get('Kotar_povtor'))
            self.assertEqual(
                [root.key for root in session.quests.roots],
                [root['key'] for root in document['quests']['roots']])
            self.assertEqual(
                [(root.key, list(root.children))
                 for root in session.diary.roots],
                [(root['key'], list(root['children']))
                 for root in document['diary']['roots']])
            self.assertEqual(
                [session.delivery.generation, session.delivery.active],
                [document['delivery']['generation'],
                 document['delivery']['active']])
            self.assertEqual(
                [session.presentation_cached_id,
                 session.presentation_mirror_id],
                [document['presentation']['cached_id'],
                 document['presentation']['mirror_id']])
            self.assertEqual(
                list(session.clock.snapshot())[:8],
                [document['clock'][key]
                 for key in ('year', 'month', 'day', 'weekday', 'hour',
                             'minute', 'second', 'millisecond')])

    def test_decodable_contradictory_candidate_refuses_then_retries(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-contradictory-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'rb') as stream:
                good_bytes = stream.read()
            progressed = (session.phase,
                          session.current_person_owner.person_name)
            document = json.loads(good_bytes.decode('utf-8'))
            # Decodable but self-contradictory: the replay value disagrees
            # with the settled admission phase it is stored under.
            staged = json.loads(json.dumps(document))
            staged['session']['script_state']['Kotar_povtor'] = 2.0
            aside = checkpoint + '.good'
            os.rename(checkpoint, aside)
            try:
                with open(checkpoint, 'wb') as stream:
                    stream.write(json.dumps(staged, sort_keys=True)
                                 .encode('utf-8'))
                self.assertFalse(session._load_checkpoint('load', output))
                self.assertEqual(
                    (session.phase,
                     session.current_person_owner.person_name),
                    progressed)
            finally:
                os.unlink(checkpoint)
                os.rename(aside, checkpoint)
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), good_bytes)
            self.assertTrue(session._load_checkpoint('load', output))
            self.assertEqual(session.phase, 'closed_initial')
            self.assertIn('script state is not at a supported closed Kotar '
                          'boundary', output.getvalue())
    def test_repeat_save_load_refuses_further_repeat_unchanged(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-repeat-refusal-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            session._start_repeat(output)
            session._choose(1, output)
            self.assertEqual(session.phase, 'closed_repeat')
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'rb') as stream:
                good_bytes = stream.read()
            # Loading a saved closed_repeat restores that settled boundary,
            # but a further repeat is unsupported and changes nothing.
            self.assertTrue(session._load_checkpoint('load', output))
            self.assertEqual(session.phase, 'closed_repeat')
            before = (session.phase,
                      session.current_person_owner.person_name,
                      session.current_person_owner.current_owner
                      .count_reference(1019))
            session._start_repeat(output)
            after = (session.phase,
                     session.current_person_owner.person_name,
                     session.current_person_owner.current_owner
                     .count_reference(1019))
            self.assertEqual(before, after)
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), good_bytes)
            self.assertIn('Loaded calculated Kotar session from',
                          output.getvalue())
            self.assertIn('Refused: the supported settled repeat is '
                          'unavailable; state unchanged.', output.getvalue())
    def test_in_process_load_preparation_edge_withholds_then_retries(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-preparation-edge-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'rb') as stream:
                good_bytes = stream.read()
            progressed = (session.phase,
                          session.current_person_owner.person_name)

            original_prepared = (
                terminal.kotar_checkpoint.prepare_live_fields)
            hits = []

            def fail_once(restored):
                hits.append(True)
                terminal.kotar_checkpoint.prepare_live_fields = (
                    original_prepared)
                raise ConnectionError(
                    'test-only one-shot candidate preparation disconnect')

            terminal.kotar_checkpoint.prepare_live_fields = fail_once
            try:
                self.assertFalse(session._load_checkpoint('load', output))
                self.assertEqual(
                    (session.phase, session.current_person_owner.person_name),
                    progressed)
                with open(checkpoint, 'rb') as stream:
                    self.assertEqual(stream.read(), good_bytes)
            finally:
                terminal.kotar_checkpoint.prepare_live_fields = (
                    original_prepared)
            self.assertIs(
                terminal.kotar_checkpoint.prepare_live_fields,
                original_prepared)
            self.assertEqual(hits, [True])
            # Immediate same-loop retry after the exact function restore.
            self.assertTrue(session._load_checkpoint('load', output))
            self.assertEqual(session.phase, 'closed_initial')
            self.assertEqual(session.current_person_owner.person_name, 'Hero')
            self.assertIn('Checkpoint load refused: not loaded', output.getvalue())
            self.assertIn('Loaded calculated Kotar session from',
                          output.getvalue())
    def test_clock_hold_resume_preserves_state_without_charging_held(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-clock-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            child = _run_terminal(
                'clock\nclock hold\nclock hold\nclock\n'
                'clock resume\nclock resume\nclock\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            held_lines = [line[line.index('Clock:'):]
                          for line in child.stdout.splitlines()
                          if 'Clock:' in line]
            self.assertEqual(len(held_lines), 5)
            self.assertIn('running', held_lines[0])
            self.assertIn('held', held_lines[1])
            # Held boundaries are separated and stable across the duplicate.
            self.assertEqual(held_lines[1], held_lines[2])
            self.assertIn('Refused: the calculated clock is already held; '
                          'state unchanged.', child.stdout)
            self.assertIn('running', held_lines[3])
            self.assertIn('Refused: the calculated clock is already running; '
                          'state unchanged.', child.stdout)
            # Resume does not charge held elapsed: the running boundary
            # matches the held one, and quit never autosaves.
            self.assertEqual(held_lines[3], held_lines[4])
            self.assertFalse(os.path.exists(checkpoint))

    def test_rest_admission_choices_and_fresh_checkpoint_round_trip(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-rest-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            with patch.object(terminal, '_tick_ms', return_value=100):
                session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
                result = session.run(io.StringIO(
                    'clock\nrest 24\nclock\n1\n1\n1\n'
                    'clock hold\nrest 3\nclock\nclock resume\nrest 2\nrest\n'
                    'rest 1\nrest 3\nrest 6\nrest 12\nrest 24\nsave\nquit\n'),
                    output)
            self.assertEqual(result, 0)
            text = output.getvalue()
            clocks = [line[line.index('Clock:'):] for line in text.splitlines()
                      if 'Clock:' in line]
            self.assertIn('rest requires a settled dialogue close', text)
            self.assertIn('resume the calculated clock before resting', text)
            self.assertEqual(text.count('Refused: use rest <1|3|6|12|24>'), 2)
            self.assertEqual(clocks[0], clocks[1])
            self.assertEqual(clocks[2], clocks[3])
            self.assertEqual([line.split()[1:3] for line in clocks[5:]], [
                ['1124-05-11', '07:12:00.000'], ['1124-05-11', '10:12:00.000'],
                ['1124-05-11', '16:12:00.000'], ['1124-05-12', '04:12:00.000'],
                ['1124-05-13', '04:12:00.000']])
            saved = _checkpoint_session(checkpoint)
            self.assertEqual(saved['diary']['roots'][0]['date_words'], [1124, 5, 11])
            resumed = _run_terminal('clock\nrest 24\nsave\nquit\n',
                                    '--resume-checkpoint', checkpoint)
            self.assertEqual(resumed.returncode, 0, resumed.stdout + resumed.stderr)
            self.assertEqual(resumed.stderr, '')
            self.assertIn(clocks[-1], resumed.stdout)
            after = _checkpoint_session(checkpoint)
            self.assertEqual((after['clock']['year'], after['clock']['month'],
                              after['clock']['day']), (1124, 5, 14))
            self.assertEqual(after['diary'], saved['diary'])
            self.assertEqual(after['owner'], saved['owner'])

    def test_held_earn_refuses_save_resumes_uncharged_and_repeats(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-held-earn-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            self.assertTrue(session._clock_hold(output))
            held_clock = list(session.clock.snapshot())
            self.assertFalse(session.clock.active)
            # Earn the full initial boundary while the clock is held: the
            # modeled date stays frozen at the held boundary.
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertEqual(session.phase, 'closed_initial')
            self.assertEqual(list(session.clock.snapshot()), held_clock)
            # Held save refuses under the strict active-clock contract and
            # leaves no checkpoint bytes behind.
            self.assertFalse(session._save_checkpoint(output))
            self.assertFalse(os.path.exists(checkpoint))
            self.assertIn('checkpoint requires the active calculated game '
                          'clock', output.getvalue())
            # Resume does not charge held elapsed; the retained repeat then
            # progresses and saves with the earned dated Journal intact.
            self.assertTrue(session._clock_resume(output))
            self.assertTrue(session.clock.active)
            self.assertEqual(list(session.clock.snapshot()), held_clock)
            session._start_repeat(output)
            session._choose(1, output)
            self.assertEqual(session.phase, 'closed_repeat')
            self.assertTrue(session._save_checkpoint(output))
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_repeat')
            self.assertEqual(
                {row['item_reference']: row['amount']
                 for row in document['owner']['current_owner']['items']
                 if row['item_reference'] == 1019},
                {1019: 1})
            self.assertEqual(
                [root['key'] for root in document['quests']['roots']], [482])
            self.assertEqual(
                [root['key'] for root in document['diary']['roots']], [482])
    def test_stdin_held_route_earns_resumes_and_repeats(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-stdin-held-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            # The whole held route runs through the ordinary run()/stdin
            # loop: hold, earn, held observation, resume, resumed
            # observation, retained repeat, inspection, Journal, save.
            code = session.run(
                stdin=io.StringIO(
                    'clock hold\n1\n1\n1\nclock\nclock resume\nclock\n'
                    'repeat\n1\ninspect\njournal\nsave\nquit\n'),
                stdout=output)
            self.assertEqual(code, 0)
            transcript = output.getvalue()
            clocks = [line[line.index('Clock:'):]
                      for line in transcript.splitlines() if 'Clock:' in line]
            self.assertEqual(len(clocks), 4)
            # The held boundary is frozen across the earn; resume restarts
            # from exactly that boundary instead of charging held elapsed.
            self.assertIn('held', clocks[0])
            self.assertEqual(clocks[0], clocks[1])
            self.assertIn('running', clocks[2])
            self.assertEqual(clocks[1].rsplit(' ', 2)[0],
                             clocks[2].rsplit(' ', 2)[0])
            self.assertEqual(clocks[2], clocks[3])
            self.assertNotIn('Refused', transcript)
            self.assertEqual(transcript.count('Saved '), 1)
            self.assertEqual(
                transcript.count('Item reference 1019 count: 1'), 1)
            self.assertEqual(
                transcript.count('key 482 | 11.05.1124'), 2)
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_repeat')
            self.assertEqual(document['script_state']['Kotar_povtor'], 2.0)
            self.assertEqual(
                {row['item_reference']: row['amount']
                 for row in document['owner']['current_owner']['items']
                 if row['item_reference'] == 1019},
                {1019: 1})
    def test_stdin_held_route_is_measured_and_preserves_live_state(self):
        import time

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-stdin-timed-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            script = ('clock hold\n1\n1\n1\nclock\nclock resume\nclock\n'
                      'repeat\n1\ninspect\njournal\nsave\nquit\n')
            environment = os.environ.copy()
            environment['PYTHONIOENCODING'] = 'utf-8'
            started = time.monotonic()
            child = subprocess.run(
                [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                 '--checkpoint-path', checkpoint],
                input=script, capture_output=True, text=True,
                encoding='utf-8', timeout=180, cwd=ROOT, env=environment)
            wall_ms = int((time.monotonic() - started) * 1000)
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertEqual(child.stderr, '')
            # The whole ordinary stdin route completes promptly; the
            # modeled held/resumed boundaries, not wall time, carry time.
            self.assertLess(wall_ms, 120000)
            clocks = [line[line.index('Clock:'):]
                      for line in child.stdout.splitlines()
                      if 'Clock:' in line]
            self.assertEqual(len(clocks), 4)
            self.assertEqual(clocks[0], clocks[1])
            self.assertEqual(clocks[1].rsplit(' ', 2)[0],
                             clocks[2].rsplit(' ', 2)[0])
            self.assertEqual(clocks[2], clocks[3])
            self.assertNotIn('Refused', child.stdout)
            # Full live preservation: owner, Journal, script, delivery,
            # and presentation survive the route into the saved document.
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_repeat')
            self.assertEqual(document['script_state']['Kotar_povtor'], 2.0)
            self.assertEqual(document['owner']['person_name'], 'Hero')
            self.assertEqual(
                [root['key'] for root in document['quests']['roots']], [482])
            self.assertEqual(
                [(root['key'], list(root['children']))
                 for root in document['diary']['roots']], [(482, [483])])
            self.assertEqual(
                document['delivery']['generation'],
                document['presentation']['cached_id'])
            self.assertEqual(
                document['delivery']['generation'],
                document['presentation']['mirror_id'])
    def test_inspect_overview_names_rows_beside_raw_identity(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-named-overview-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            child = _run_terminal(
                'inspect\n1\n1\n1\ninspect\ninspect 1019\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            # Money-only owner first, then the earned bracelet beside raw rows.
            self.assertEqual(
                child.stdout.count('18 / 812 / 1000 '
                                   '[Деньги (STRONG_INFERENCE; native lookup '
                                   'unproven)]'), 2)
            self.assertEqual(
                child.stdout.count('25 / 1019 / 1 '
                                   '[Браслет Алдана (STRONG_INFERENCE; native '
                                   'lookup unproven)]'), 1)
            # The existing detail command still resolves the same name.
            self.assertIn('Name: Браслет Алдана (STRONG_INFERENCE; native '
                          'lookup unproven).', child.stdout)
            # No reward duplication and no checkpoint write from inspection.
            # (The count line prints once: only the post-earn inspect owns it.)
            self.assertEqual(
                child.stdout.count('Item reference 1019 count: 1'), 1)
            self.assertFalse(os.path.exists(checkpoint))
    def test_naming_fault_withholds_rows_then_exact_retry(self):
        import replay.kotar_terminal as terminal
        import item_catalog

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-naming-edge-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            original_naming = item_catalog.resolve_item_display_name
            hits = []

            def fail_twice(sdb_pak, kind, reference):
                hits.append(reference)
                if len(hits) <= 2:
                    if len(hits) == 2:
                        item_catalog.resolve_item_display_name = (
                            original_naming)
                    raise ConnectionError('test-only naming disconnect')
                return original_naming(sdb_pak, kind, reference)

            item_catalog.resolve_item_display_name = fail_twice
            try:
                session._print_owner(output)
            finally:
                item_catalog.resolve_item_display_name = original_naming
            # Both rows stay raw with explicit unavailable names; the live
            # owner and session are untouched by the read-only fault.
            self.assertEqual(
                output.getvalue().count('[name unavailable]'), 2)
            self.assertEqual(
                output.getvalue().count('18 / 812 / 1000'), 1)
            self.assertEqual(
                output.getvalue().count('25 / 1019 / 1'), 1)
            self.assertIs(item_catalog.resolve_item_display_name,
                          original_naming)
            self.assertEqual(hits, [812, 1019])
            self.assertEqual(
                session.current_person_owner.current_owner
                .count_reference(1019), 1)
            # Identical ordinary inspect retries with correct names.
            retry = io.StringIO()
            session._print_owner(retry)
            self.assertIn('Деньги (STRONG_INFERENCE; native lookup '
                          'unproven)', retry.getvalue())
            self.assertIn('Браслет Алдана (STRONG_INFERENCE; native lookup '
                          'unproven)', retry.getvalue())
    def test_guarded_sdb_refuses_named_route_then_exact_restore(self):
        import shutil

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-named-guarded-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            guarded = os.path.join(directory, 'guarded')
            data = os.path.join(guarded, 'Data')
            saves = os.path.join(guarded, 'Saves')
            for path in (guarded, data, saves):
                assert_writable_target(path, label='guarded input copy')
                os.mkdir(path)
            source_data = resolve_host_path('pak_data_dir', must_exist=True)
            source_saves = (
                resolve_host_path('authoritative_zlato2', must_exist=True)
                / 'Saves')
            for source in (
                    [source_data / name for name in
                     ('levels.pak', 'scripts.pak', 'sdb.pak', 'items.pak')]
                    + sorted(path for path in source_saves.iterdir()
                             if path.is_file()
                             and path.suffix.lower() == '.sav')):
                target = os.path.join(
                    data if source.suffix.lower() == '.pak' else saves,
                    source.name)
                assert_writable_target(target, label='guarded input file')
                shutil.copy2(source, target)
            sdb_copy = os.path.join(data, 'sdb.pak')
            with open(sdb_copy, 'rb') as stream:
                sdb_hash = hashlib.sha256(stream.read()).hexdigest()
            environment = os.environ.copy()
            environment['PYTHONIOENCODING'] = 'utf-8'
            environment['ZLATO2RE_AUTHORITATIVE_ZLATO2'] = guarded
            os.unlink(sdb_copy)
            try:
                refused = subprocess.run(
                    [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                     '--checkpoint-path', checkpoint],
                    input='inspect\nquit\n', capture_output=True, text=True,
                    encoding='utf-8', timeout=120, cwd=ROOT, env=environment)
            finally:
                shutil.copy2(source_data / 'sdb.pak', sdb_copy)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(refused.stdout, '')
            self.assertIn('Kotar terminal refused:', refused.stderr)
            self.assertIn('sdb.pak', refused.stderr)
            with open(sdb_copy, 'rb') as stream:
                self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                                 sdb_hash)
            # After byte-exact restore the named overview/earn route runs.
            restored = subprocess.run(
                [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                 '--checkpoint-path', checkpoint],
                input='inspect\n1\n1\n1\ninspect\nquit\n',
                capture_output=True, text=True, encoding='utf-8',
                timeout=120, cwd=ROOT, env=environment)
            self.assertEqual(restored.returncode, 0, restored.stderr)
            self.assertEqual(restored.stderr, '')
            self.assertIn('18 / 812 / 1000 [Деньги', restored.stdout)
            self.assertIn('25 / 1019 / 1 [Браслет Алдана', restored.stdout)
    def test_named_rows_join_across_boundaries_and_saved_owner(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-named-joins-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            # Per-boundary output: money-only fresh, money plus bracelet
            # after the earn, same rows after the retained repeat.
            session._print_owner(output)
            fresh = [line for line in output.getvalue().splitlines()
                     if '/ 812 /' in line or '/ 1019 /' in line]
            self.assertEqual(len(fresh), 1)
            self.assertIn('[Деньги', fresh[0])
            for row in (1, 1, 1):
                session._choose(row, output)
            session._print_owner(output)
            earned = [line for line in output.getvalue().splitlines()
                      if '/ 812 /' in line or '/ 1019 /' in line]
            self.assertEqual(len(earned) - len(fresh), 2)
            self.assertIn('[Браслет Алдана', earned[-1])
            session._start_repeat(output)
            session._choose(1, output)
            self.assertEqual(session.phase, 'closed_repeat')
            session._print_owner(output)
            repeated = [line for line in output.getvalue().splitlines()
                        if '/ 812 /' in line or '/ 1019 /' in line]
            self.assertEqual(len(repeated) - len(earned), 2)
            self.assertIn('[Браслет Алдана', repeated[-1])
            # Saved-owner join: the live rows equal the saved document rows.
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'r', encoding='utf-8') as stream:
                document = json.load(stream)['session']
            live_rows = sorted(
                (item.kind, item.item_reference, item.amount)
                for item in session.current_person_owner.current_owner.items)
            self.assertEqual(
                sorted((row['kind'], row['item_reference'], row['amount'])
                       for row in document['owner']['current_owner']
                       ['items']),
                live_rows)
            self.assertEqual(live_rows, [(18, 812, 1000), (25, 1019, 1)])
    def test_shared_resolver_fault_withholds_then_ordinary_retry(self):
        import replay.kotar_terminal as terminal
        import item_catalog

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-resolver-edge-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            original_naming = item_catalog.resolve_item_display_name
            hits = []

            def fail_twice(sdb_pak, kind, reference):
                hits.append(reference)
                if len(hits) <= 2:
                    if len(hits) == 2:
                        item_catalog.resolve_item_display_name = (
                            original_naming)
                    raise ConnectionError(
                        'test-only shared resolver disconnect')
                return original_naming(sdb_pak, kind, reference)

            item_catalog.resolve_item_display_name = fail_twice
            try:
                # The fault runs through the ordinary run()/stdin loop:
                # first inspect withholds both rows, second names them.
                code = session.run(stdin=io.StringIO('inspect\ninspect\n'),
                                   stdout=output)
            finally:
                item_catalog.resolve_item_display_name = original_naming
            self.assertEqual(code, 0)
            self.assertIs(item_catalog.resolve_item_display_name,
                          original_naming)
            self.assertEqual(hits, [812, 1019])
            transcript = output.getvalue()
            self.assertEqual(transcript.count('[name unavailable]'), 2)
            self.assertEqual(
                transcript.count('18 / 812 / 1000 [Деньги'), 1)
            self.assertEqual(
                transcript.count('25 / 1019 / 1 [Браслет Алдана'), 1)
            self.assertEqual(
                session.current_person_owner.current_owner
                .count_reference(1019), 1)
    def test_read_only_inspection_preserves_live_state_and_file(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-preservation-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))

            def snapshot_live():
                owner = session.current_person_owner
                current = owner.current_owner
                return {
                    'phase': session.phase,
                    'owner': owner.person_name,
                    'money': current.money,
                    'items': sorted(
                        (item.kind, item.item_reference, item.amount)
                        for item in current.items),
                    'script': dict(session.script_state),
                    'quests': [root.key for root in session.quests.roots],
                    'diary': [(root.key, list(root.children))
                              for root in session.diary.roots],
                    'clock': list(session.clock.snapshot()),
                    'delivery': [session.delivery.generation,
                                 session.delivery.active],
                }

            with open(checkpoint, 'rb') as stream:
                file_before = hashlib.sha256(stream.read()).hexdigest()
            live_before = snapshot_live()
            # Every read-only inspection route leaves live state and file
            # bytes exactly unchanged.
            session._print_owner(output)
            session._print_owned_item(812, output)
            session._print_owned_item(1019, output)
            session._print_owned_item(999999, output)
            self.assertEqual(snapshot_live(), live_before)
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(
                    hashlib.sha256(stream.read()).hexdigest(), file_before)
            self.assertIn('Деньги (STRONG_INFERENCE; native lookup '
                          'unproven)', output.getvalue())
            self.assertIn('Браслет Алдана (STRONG_INFERENCE; native lookup '
                          'unproven)', output.getvalue())
            self.assertIn('is not present in the current owner',
                          output.getvalue())
    def test_fresh_reader_joins_names_rows_and_journal(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-semantic-final-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            # Writer earns, repeats, saves, and closes in its own process.
            writer = _run_terminal(
                'inspect\n1\n1\n1\ninspect\nrepeat\n1\ninspect\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(writer.returncode, 0,
                             writer.stdout + writer.stderr)
            self.assertEqual(writer.stderr, '')
            self.assertEqual(writer.stdout.count('Saved '), 1)
            # A separate fresh reader with no shared process state joins
            # names, rows, detail, and dated Journal from the document.
            reader = _run_terminal(
                'inspect\ninspect 812\ninspect 1019\njournal\nquit\n',
                '--resume-checkpoint', checkpoint)
            self.assertEqual(reader.returncode, 0,
                             reader.stdout + reader.stderr)
            self.assertEqual(reader.stderr, '')
            self.assertIn('Restored settled phase: closed_repeat.',
                          reader.stdout)
            self.assertEqual(
                reader.stdout.count('18 / 812 / 1000 [Деньги'), 1)
            self.assertEqual(
                reader.stdout.count('25 / 1019 / 1 [Браслет Алдана'), 1)
            self.assertEqual(
                reader.stdout.count('Name: Браслет Алдана'), 1)
            self.assertEqual(
                reader.stdout.count('key 482 | 11.05.1124'), 2)
            self.assertEqual(
                reader.stdout.count('Item reference 1019 count: 1'), 1)
    def test_earn_save_restart_and_reearn_fresh(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-restart-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            child = _run_terminal(
                '1\n1\n1\ninspect\nsave\nrestart\ninspect\n'
                '1\n1\n1\ninspect\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            self.assertEqual(
                child.stdout.count('Restarted fresh calculated scenario '
                                   '(PORT_ONLY); the configured checkpoint '
                                   'path is unchanged and unwritten.'), 1)
            # Exactly one bracelet per earn leg: no old-session accumulation.
            self.assertEqual(
                child.stdout.count('25 / 1019 / 1 [Браслет Алдана'), 2)
            self.assertEqual(
                child.stdout.count('Item reference 1019 count: 1'), 2)
            self.assertEqual(child.stdout.count('Saved '), 2)
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_initial')
            self.assertEqual(
                {row['item_reference']: row['amount']
                 for row in document['owner']['current_owner']['items']
                 if row['item_reference'] == 1019},
                {1019: 1})

    def test_restart_refuses_on_active_page_without_mutation(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-restart-refusal-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            session._choose(1, output)
            before = (session.phase,
                      session.current_person_owner.person_name,
                      session.current_person_owner.current_owner
                      .count_reference(1019))
            self.assertFalse(session._restart(output))
            after = (session.phase,
                     session.current_person_owner.person_name,
                     session.current_person_owner.current_owner
                     .count_reference(1019))
            self.assertEqual(before, after)
            self.assertIn('restart requires a settled closed boundary',
                          output.getvalue())
            self.assertFalse(os.path.exists(checkpoint))
    def test_restart_preparation_edge_withholds_then_retries(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-restart-edge-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'rb') as stream:
                good_bytes = stream.read()
            progressed = (session.phase,
                          session.current_person_owner.person_name,
                          session.current_person_owner.current_owner
                          .count_reference(1019))
            original_candidate = terminal.KotarTerminalSession._fresh_candidate
            hits = []

            def fail_once(self):
                hits.append(True)
                terminal.KotarTerminalSession._fresh_candidate = (
                    original_candidate)
                raise ConnectionError(
                    'test-only one-shot restart preparation disconnect')

            terminal.KotarTerminalSession._fresh_candidate = fail_once
            try:
                self.assertFalse(session._restart(output))
                self.assertEqual(
                    (session.phase,
                     session.current_person_owner.person_name,
                     session.current_person_owner.current_owner
                     .count_reference(1019)),
                    progressed)
                with open(checkpoint, 'rb') as stream:
                    self.assertEqual(stream.read(), good_bytes)
            finally:
                terminal.KotarTerminalSession._fresh_candidate = (
                    original_candidate)
            self.assertIs(terminal.KotarTerminalSession._fresh_candidate,
                          original_candidate)
            self.assertEqual(hits, [True])
            # Identical ordinary restart retries in the SAME loop and starts
            # the fresh scenario without touching the checkpoint.
            self.assertTrue(session._restart(output))
            self.assertEqual(session.phase, 'initial')
            self.assertEqual(
                session.current_person_owner.current_owner
                .count_reference(1019), 0)
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), good_bytes)
            self.assertIn('fresh scenario failed', output.getvalue())
            self.assertIn('Restarted fresh calculated scenario',
                          output.getvalue())
    def test_guarded_source_refuses_restart_then_exact_restore(self):
        import shutil

        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-restart-guarded-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            guarded = os.path.join(directory, 'guarded')
            data = os.path.join(guarded, 'Data')
            saves = os.path.join(guarded, 'Saves')
            for path in (guarded, data, saves):
                assert_writable_target(path, label='guarded input copy')
                os.mkdir(path)
            source_data = resolve_host_path('pak_data_dir', must_exist=True)
            source_saves = (
                resolve_host_path('authoritative_zlato2', must_exist=True)
                / 'Saves')
            for source in (
                    [source_data / name for name in
                     ('levels.pak', 'scripts.pak', 'sdb.pak', 'items.pak')]
                    + sorted(path for path in source_saves.iterdir()
                             if path.is_file()
                             and path.suffix.lower() == '.sav')):
                target = os.path.join(
                    data if source.suffix.lower() == '.pak' else saves,
                    source.name)
                assert_writable_target(target, label='guarded input file')
                shutil.copy2(source, target)
            levels_copy = os.path.join(data, 'levels.pak')
            with open(levels_copy, 'rb') as stream:
                levels_hash = hashlib.sha256(stream.read()).hexdigest()

            output = io.StringIO()
            with patch.dict(os.environ, {'ZLATO2RE_AUTHORITATIVE_ZLATO2':
                                         guarded}):
                session = terminal.KotarTerminalSession(
                    checkpoint_path=checkpoint)
                for row in (1, 1, 1):
                    session._choose(row, output)
                self.assertTrue(session._save_checkpoint(output))
                with open(checkpoint, 'rb') as stream:
                    good_bytes = stream.read()
                progressed = (session.phase,
                              session.current_person_owner.person_name)

                os.unlink(levels_copy)
                try:
                    self.assertFalse(session._restart(output))
                    self.assertEqual(
                        (session.phase,
                         session.current_person_owner.person_name),
                        progressed)
                    with open(checkpoint, 'rb') as stream:
                        self.assertEqual(stream.read(), good_bytes)
                finally:
                    shutil.copy2(source_data / 'levels.pak', levels_copy)
                with open(levels_copy, 'rb') as stream:
                    self.assertEqual(
                        hashlib.sha256(stream.read()).hexdigest(), levels_hash)
                self.assertTrue(session._restart(output))
                self.assertEqual(session.phase, 'initial')
            self.assertIn('Refused', output.getvalue())
            self.assertIn('Restarted fresh calculated scenario',
                          output.getvalue())
    def test_restart_preserves_nothing_old_and_reearn_matches(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-restart-preservation-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'rb') as stream:
                earned_bytes = stream.read()

            def snapshot_live():
                owner = session.current_person_owner
                current = owner.current_owner
                return {
                    'phase': session.phase,
                    'owner': owner.person_name,
                    'money': current.money,
                    'items': sorted(
                        (item.kind, item.item_reference, item.amount)
                        for item in current.items),
                    'script': dict(session.script_state),
                    'quests': [root.key for root in session.quests.roots],
                    'diary': [(root.key, list(root.children))
                              for root in session.diary.roots],
                    'clock': list(session.clock.snapshot()),
                    'delivery': [session.delivery.generation,
                                 session.delivery.active],
                    'admission': session.admission,
                    'page_open': session.page is not None,
                }

            earned = snapshot_live()
            # Restart publishes a fully fresh live state: no earned item,
            # quest, diary row, or retained repeat survives; the fresh
            # presentation matches the fresh delivery generation.
            self.assertTrue(session._restart(output))
            fresh = snapshot_live()
            self.assertEqual(
                (fresh['phase'], fresh['admission']), ('initial', 'initial'))
            self.assertTrue(fresh['page_open'])
            self.assertEqual(
                [row for row in fresh['items'] if row[1] == 1019], [])
            self.assertEqual(fresh['quests'], [])
            self.assertEqual(fresh['diary'], [])
            self.assertEqual(
                [session.presentation_cached_id,
                 session.presentation_mirror_id],
                [fresh['delivery'][0], fresh['delivery'][0]])
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), earned_bytes)
            # Re-earn reproduces the earned rows/quests exactly.
            for row in (1, 1, 1):
                session._choose(row, output)
            reearned = snapshot_live()
            self.assertEqual(reearned['items'], earned['items'])
            self.assertEqual(reearned['quests'], earned['quests'])
            self.assertEqual(reearned['phase'], 'closed_initial')
    def test_restart_from_closed_repeat_removes_old_capability(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-repeat-restart-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            session._start_repeat(output)
            session._choose(1, output)
            self.assertEqual(session.phase, 'closed_repeat')
            # Restart from closed_repeat starts fresh and removes the old
            # retained-repeat capability: repeat on the fresh run refuses.
            self.assertTrue(session._restart(output))
            self.assertEqual(
                (session.phase, session.admission), ('initial', 'initial'))
            self.assertEqual(
                session.current_person_owner.current_owner
                .count_reference(1019), 0)
            session._start_repeat(output)
            self.assertEqual(session.phase, 'initial')
            self.assertIn('Restarted fresh calculated scenario',
                          output.getvalue())
            self.assertIn('the supported settled repeat is unavailable',
                          output.getvalue())

    def test_restart_after_loaded_history_reearns_fresh(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-loaded-restart-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            earned = _run_terminal(
                '1\n1\n1\nsave\nquit\n', '--checkpoint-path', checkpoint)
            self.assertEqual(earned.returncode, 0,
                             earned.stdout + earned.stderr)
            # Restart after a supported resume/load history: fresh state,
            # genuine re-earn with one new bracelet, second save.
            child = _run_terminal(
                'inspect\nrestart\ninspect\n1\n1\n1\ninspect\nsave\nquit\n',
                '--resume-checkpoint', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            self.assertIn('Restored settled phase: closed_initial.',
                          child.stdout)
            self.assertEqual(
                child.stdout.count('Restarted fresh calculated scenario'), 1)
            self.assertEqual(
                child.stdout.count('25 / 1019 / 1 [Браслет Алдана'), 2)
            self.assertEqual(child.stdout.count('Saved '), 1)
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_initial')
            self.assertEqual(
                {row['item_reference']: row['amount']
                 for row in document['owner']['current_owner']['items']
                 if row['item_reference'] == 1019},
                {1019: 1})
    def test_restart_joins_whole_command_snapshots_to_output(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-restart-snapshots-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))

            def snapshot_live():
                owner = session.current_person_owner
                current = owner.current_owner
                return {
                    'phase': session.phase,
                    'owner': owner.person_name,
                    'money': current.money,
                    'items': sorted(
                        (item.kind, item.item_reference, item.amount)
                        for item in current.items),
                    'quests': [root.key for root in session.quests.roots],
                    'diary': [(root.key, list(root.children))
                              for root in session.diary.roots],
                    'delivery': [session.delivery.generation,
                                 session.delivery.active],
                    'presentation': [
                        getattr(session, 'presentation_cached_id', None),
                        getattr(session, 'presentation_mirror_id', None)],
                    'admission': session.admission,
                    'page_open': session.page is not None,
                }

            # Wrap the ordinary command passively: before/after live
            # snapshots joined to the printed fresh output.
            calls = []
            original_restart = terminal.KotarTerminalSession._restart

            def observing_restart(self, stream):
                before = snapshot_live()
                result = original_restart(self, stream)
                calls.append({'returned': result, 'before': before,
                              'after': snapshot_live()})
                return result

            terminal.KotarTerminalSession._restart = observing_restart
            printed = io.StringIO()
            try:
                self.assertTrue(session._restart(printed))
            finally:
                terminal.KotarTerminalSession._restart = original_restart
            self.assertIs(terminal.KotarTerminalSession._restart,
                          original_restart)
            self.assertEqual(len(calls), 1)
            call = calls[0]
            self.assertTrue(call['returned'])
            self.assertEqual(call['before']['phase'], 'closed_initial')
            self.assertEqual(
                call['before']['items'], [(18, 812, 1000), (25, 1019, 1)])
            self.assertEqual(
                (call['after']['phase'], call['after']['admission']),
                ('initial', 'initial'))
            self.assertEqual(
                call['after']['items'], [(18, 812, 1000)])
            self.assertEqual(call['after']['quests'], [])
            self.assertEqual(
                call['after']['presentation'],
                [call['after']['delivery'][0], call['after']['delivery'][0]])
            # The printed fresh page joins the after snapshot: the fresh
            # speaker page with no earned bracelet row.
            self.assertIn('Верховный Жрец Котар', printed.getvalue())
            self.assertNotIn('25 / 1019 / 1', printed.getvalue())
    def test_ordinary_loop_repeat_restart_reearns_without_accumulation(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-loop-restart-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            # The whole closed-repeat restart route runs through ordinary
            # run()/stdin commands: earn, repeat, inspect, restart, inspect,
            # re-earn, inspect, save.
            child = _run_terminal(
                '1\n1\n1\nrepeat\n1\ninspect\nrestart\ninspect\n'
                '1\n1\n1\ninspect\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            self.assertNotIn('Refused', child.stdout)
            self.assertEqual(
                child.stdout.count('Restarted fresh calculated scenario'), 1)
            # One bracelet per leg: the repeated leg and the re-earned leg,
            # with no old-session accumulation.
            self.assertEqual(
                child.stdout.count('25 / 1019 / 1 [Браслет Алдана'), 2)
            self.assertEqual(child.stdout.count('Saved '), 1)
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_initial')
            self.assertEqual(document['script_state']['Kotar_povtor'], 1.0)
            self.assertEqual(
                {row['item_reference']: row['amount']
                 for row in document['owner']['current_owner']['items']
                 if row['item_reference'] == 1019},
                {1019: 1})
    def test_inspect_shows_carried_total_from_live_rows(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-carried-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            child = _run_terminal(
                'inspect\n1\n1\n1\ninspect\nrepeat\n1\ninspect\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            # Money-only owner carries 0.0kg; the one-bracelet owner 0.1kg;
            # the retained repeat does not accumulate weight.
            self.assertEqual(
                child.stdout.count('Carried weight: 0.0 kg '
                                   '(maximum unsupported).'), 1)
            self.assertEqual(
                child.stdout.count('Carried weight: 0.1 kg '
                                   '(maximum unsupported).'), 2)
            self.assertNotIn('unknown', child.stdout)
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_repeat')
    def test_carried_weight_fault_withholds_then_retries(self):
        import replay.kotar_terminal as terminal
        import inventory

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-weight-edge-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            original_weight = inventory.carried_weight
            hits = []

            def fail_once(current_owner, items_pak):
                hits.append(True)
                inventory.carried_weight = original_weight
                raise ConnectionError(
                    'test-only one-shot aggregate disconnect')

            inventory.carried_weight = fail_once
            try:
                session._print_owner(output)
            finally:
                inventory.carried_weight = original_weight
            # The numeric total is withheld with raw rows retained; the live
            # owner is untouched by the read-only fault.
            self.assertEqual(
                output.getvalue().count('Carried weight: unknown '
                                        '(weight source unavailable).'), 1)
            self.assertEqual(
                output.getvalue().count('25 / 1019 / 1 [Браслет Алдана'), 1)
            self.assertIs(inventory.carried_weight, original_weight)
            self.assertEqual(hits, [True])
            self.assertEqual(
                session.current_person_owner.current_owner
                .count_reference(1019), 1)
            # Identical ordinary inspect retries with the correct total.
            retry = io.StringIO()
            session._print_owner(retry)
            self.assertIn('Carried weight: 0.1 kg (maximum unsupported).',
                          retry.getvalue())
    def test_guarded_items_pak_refuses_weight_route_then_restore(self):
        import shutil

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-weight-guarded-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            guarded = os.path.join(directory, 'guarded')
            data = os.path.join(guarded, 'Data')
            saves = os.path.join(guarded, 'Saves')
            for path in (guarded, data, saves):
                assert_writable_target(path, label='guarded input copy')
                os.mkdir(path)
            source_data = resolve_host_path('pak_data_dir', must_exist=True)
            source_saves = (
                resolve_host_path('authoritative_zlato2', must_exist=True)
                / 'Saves')
            for source in (
                    [source_data / name for name in
                     ('levels.pak', 'scripts.pak', 'sdb.pak', 'items.pak')]
                    + sorted(path for path in source_saves.iterdir()
                             if path.is_file()
                             and path.suffix.lower() == '.sav')):
                target = os.path.join(
                    data if source.suffix.lower() == '.pak' else saves,
                    source.name)
                assert_writable_target(target, label='guarded input file')
                shutil.copy2(source, target)
            items_copy = os.path.join(data, 'items.pak')
            with open(items_copy, 'rb') as stream:
                items_hash = hashlib.sha256(stream.read()).hexdigest()
            environment = os.environ.copy()
            environment['PYTHONIOENCODING'] = 'utf-8'
            environment['ZLATO2RE_AUTHORITATIVE_ZLATO2'] = guarded
            os.unlink(items_copy)
            try:
                refused = subprocess.run(
                    [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                     '--checkpoint-path', checkpoint],
                    input='inspect\nquit\n', capture_output=True, text=True,
                    encoding='utf-8', timeout=120, cwd=ROOT, env=environment)
            finally:
                shutil.copy2(source_data / 'items.pak', items_copy)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(refused.stdout, '')
            self.assertIn('Kotar terminal refused:', refused.stderr)
            normalized_stderr = refused.stderr.replace(os.sep, '/')
            while '//' in normalized_stderr:
                normalized_stderr = normalized_stderr.replace('//', '/')
            self.assertIn(items_copy.replace(os.sep, '/'), normalized_stderr)
            with open(items_copy, 'rb') as stream:
                self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                                 items_hash)
            restored = subprocess.run(
                [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                 '--checkpoint-path', checkpoint],
                input='inspect\n1\n1\n1\ninspect\nquit\n',
                capture_output=True, text=True, encoding='utf-8',
                timeout=120, cwd=ROOT, env=environment)
            self.assertEqual(restored.returncode, 0, restored.stderr)
            self.assertEqual(restored.stderr, '')
            self.assertIn('Carried weight: 0.0 kg', restored.stdout)
            self.assertIn('Carried weight: 0.1 kg', restored.stdout)
    def test_ordinary_inspect_fault_recovers_with_file_kept(self):
        import replay.kotar_terminal as terminal
        import inventory

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-weight-loop-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'rb') as stream:
                good_bytes = stream.read()
            original_weight = inventory.carried_weight
            hits = []

            def fail_once(current_owner, items_pak):
                hits.append(True)
                inventory.carried_weight = original_weight
                raise ConnectionError(
                    'test-only one-shot aggregate disconnect')

            inventory.carried_weight = fail_once
            try:
                # The fault runs through ordinary run()/stdin commands:
                # first inspect withholds the total, second shows it, and
                # the good checkpoint is preserved throughout.
                code = session.run(stdin=io.StringIO('inspect\ninspect\n'),
                                   stdout=output)
            finally:
                inventory.carried_weight = original_weight
            self.assertEqual(code, 0)
            self.assertIs(inventory.carried_weight, original_weight)
            self.assertEqual(hits, [True])
            transcript = output.getvalue()
            self.assertEqual(
                transcript.count('Carried weight: unknown '
                                 '(weight source unavailable).'), 1)
            self.assertEqual(
                transcript.count('Carried weight: 0.1 kg '
                                 '(maximum unsupported).'), 1)
            self.assertEqual(
                transcript.count('25 / 1019 / 1 [Браслет Алдана'), 2)
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), good_bytes)
    def test_weight_inspections_preserve_bytes_and_reader_joins(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-weight-preserve-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            writer = _run_terminal(
                'inspect\n1\n1\n1\ninspect\nrepeat\n1\ninspect\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(writer.returncode, 0,
                             writer.stdout + writer.stderr)
            self.assertEqual(writer.stderr, '')
            with open(checkpoint, 'rb') as stream:
                saved_bytes = stream.read()
            # Repeated read-only inspections in a fresh reader keep the
            # checkpoint bytes identical while joining totals and names.
            reader = _run_terminal(
                'inspect\ninspect\ninspect\nquit\n',
                '--resume-checkpoint', checkpoint)
            self.assertEqual(reader.returncode, 0,
                             reader.stdout + reader.stderr)
            self.assertEqual(reader.stderr, '')
            self.assertEqual(
                reader.stdout.count('Carried weight: 0.1 kg '
                                    '(maximum unsupported).'), 3)
            self.assertEqual(
                reader.stdout.count('25 / 1019 / 1 [Браслет Алдана'), 3)
            self.assertEqual(
                reader.stdout.count('Item reference 1019 count: 1'), 3)
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), saved_bytes)
    def test_faulted_inspect_preserves_full_live_state_immediately(self):
        import replay.kotar_terminal as terminal
        import inventory

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-immediate-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)

            def snapshot_live():
                owner = session.current_person_owner
                current = owner.current_owner
                return {
                    'phase': session.phase,
                    'owner': owner.person_name,
                    'money': current.money,
                    'items': sorted(
                        (item.kind, item.item_reference, item.amount)
                        for item in current.items),
                    'script': dict(session.script_state),
                    'quests': [root.key for root in session.quests.roots],
                    'diary': [(root.key, list(root.children))
                              for root in session.diary.roots],
                    'clock': list(session.clock.snapshot()),
                    'delivery': [session.delivery.generation,
                                 session.delivery.active],
                    'admission': session.admission,
                    'page_open': session.page is not None,
                }

            original_weight = inventory.carried_weight

            def fail_once(current_owner, items_pak):
                inventory.carried_weight = original_weight
                raise ConnectionError(
                    'test-only one-shot aggregate disconnect')

            inventory.carried_weight = fail_once
            before = snapshot_live()
            session._print_owner(output)
            # Immediate full-state equality around the faulted inspect:
            # no field moves while the total is withheld.
            self.assertEqual(snapshot_live(), before)
            inventory.carried_weight = original_weight
            self.assertEqual(
                output.getvalue().count('Carried weight: unknown '
                                        '(weight source unavailable).'), 1)
            self.assertEqual(
                output.getvalue().count('25 / 1019 / 1 [Браслет Алдана'), 1)
    def test_carried_total_joins_raw_packaged_records(self):
        import replay.kotar_terminal as terminal
        from pak_reader import Pak
        from host_data import pak_data_dir
        from item_catalog import (
            parse_tag4_item_record, resolve_item_weight)

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-semantic-join-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            # Independently recompute from raw packaged records: template
            # metadata must match each live row, and the summed packaged
            # units must equal the producer total behind the output.
            data = pak_data_dir()
            items_pak = Pak(os.path.join(data, 'items.pak'))
            live_items = (
                session.current_person_owner.current_owner.items)
            independent_total = 0
            for item in live_items:
                raw = items_pak.read(
                    'items\\data\\%d.itm' % item.item_reference)
                template = parse_tag4_item_record(raw)
                kind, flags, stack_limit = template['unresolved_header']
                self.assertEqual(template['template_id'],
                                 item.item_reference)
                self.assertEqual(
                    (kind, flags, stack_limit),
                    (item.kind, item.raw_flags, item.stack_limit))
                weight = resolve_item_weight(
                    items_pak, item.item_reference)
                independent_total += weight.raw_units * item.amount
            from inventory import carried_weight
            self.assertEqual(
                carried_weight(
                    session.current_person_owner.current_owner, items_pak),
                independent_total)
            self.assertEqual(independent_total, 1)
            session._print_owner(output)
            self.assertIn('Carried weight: 0.1 kg (maximum unsupported).',
                          output.getvalue())
    def test_ordinary_child_fault_keeps_live_and_file(self):
        import replay.kotar_terminal as terminal
        import inventory

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-ordinary-preserve-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            earned = _run_terminal(
                '1\n1\n1\nsave\nquit\n', '--checkpoint-path', checkpoint)
            self.assertEqual(earned.returncode, 0,
                             earned.stdout + earned.stderr)
            with open(checkpoint, 'rb') as stream:
                good_bytes = stream.read()
            # A second ordinary child resumes the earned file, faults one
            # aggregate computation via run()/stdin, and proves immediate
            # live-state plus file preservation with raw rows kept.
            output = io.StringIO()
            session = terminal.KotarTerminalSession(
                checkpoint_path=checkpoint,
                resume_checkpoint_path=checkpoint)
            self.assertEqual(session.phase, 'closed_initial')
            original_weight = inventory.carried_weight
            hits = []

            def fail_once(current_owner, items_pak):
                hits.append(True)
                inventory.carried_weight = original_weight
                raise ConnectionError(
                    'test-only one-shot aggregate disconnect')

            def snapshot_live():
                owner = session.current_person_owner
                current = owner.current_owner
                return {
                    'phase': session.phase,
                    'owner': owner.person_name,
                    'money': current.money,
                    'items': sorted(
                        (item.kind, item.item_reference, item.amount)
                        for item in current.items),
                    'script': dict(session.script_state),
                    'quests': [root.key for root in session.quests.roots],
                    'diary': [(root.key, list(root.children))
                              for root in session.diary.roots],
                    'clock': list(session.clock.snapshot()),
                    'delivery': [session.delivery.generation,
                                 session.delivery.active],
                    'admission': session.admission,
                }

            before = snapshot_live()
            inventory.carried_weight = fail_once
            try:
                code = session.run(stdin=io.StringIO('inspect\nquit\n'),
                                   stdout=output)
            finally:
                inventory.carried_weight = original_weight
            self.assertEqual(code, 0)
            self.assertEqual(hits, [True])
            self.assertEqual(snapshot_live(), before)
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), good_bytes)
            transcript = output.getvalue()
            self.assertIn('Restored settled phase: closed_initial.',
                          transcript)
            self.assertEqual(
                transcript.count('Carried weight: unknown '
                                 '(weight source unavailable).'), 1)
            self.assertEqual(
                transcript.count('25 / 1019 / 1 [Браслет Алдана'), 1)
    def test_named_overview_survives_repeat_and_fresh_reader(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-named-repeat-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            earned = _run_terminal(
                'inspect\n1\n1\n1\ninspect\nrepeat\n1\ninspect\nsave\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(earned.returncode, 0,
                             earned.stdout + earned.stderr)
            self.assertEqual(earned.stderr, '')
            money_name = ('18 / 812 / 1000 [Деньги (STRONG_INFERENCE; native '
                          'lookup unproven)]')
            bracelet_name = ('25 / 1019 / 1 [Браслет Алдана '
                             '(STRONG_INFERENCE; native lookup unproven)]')
            # Money-only first, then money plus bracelet after the earn and
            # again after the retained repeat: names track the live rows.
            self.assertEqual(earned.stdout.count(money_name), 3)
            self.assertEqual(earned.stdout.count(bracelet_name), 2)
            self.assertEqual(
                earned.stdout.count('Item reference 1019 count: 1'), 2)
            # A distinct fresh reader renders names from its restored live
            # rows, not stale labels or a new fixture.
            reader = _run_terminal(
                'inspect\nquit\n', '--resume-checkpoint', checkpoint)
            self.assertEqual(reader.returncode, 0,
                             reader.stdout + reader.stderr)
            self.assertEqual(reader.stderr, '')
            self.assertIn('Restored settled phase: closed_repeat.',
                          reader.stdout)
            self.assertEqual(reader.stdout.count(money_name), 1)
            self.assertEqual(reader.stdout.count(bracelet_name), 1)
            self.assertEqual(
                reader.stdout.count('Item reference 1019 count: 1'), 1)
    def test_clock_hold_computation_edge_withholds_then_retries(self):
        import replay.kotar_terminal as terminal
        from game_clock import GameClock

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-hold-edge-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            running_clock = list(session.clock.snapshot())
            original_hold = GameClock.hold_at
            hits = []

            def fail_once(self, tick_ms):
                hits.append(True)
                GameClock.hold_at = original_hold
                raise ConnectionError(
                    'test-only one-shot hold computation disconnect')

            GameClock.hold_at = fail_once
            try:
                self.assertFalse(session._clock_hold(output))
                self.assertTrue(session.clock.active)
                self.assertEqual(list(session.clock.snapshot()),
                                 running_clock)
            finally:
                GameClock.hold_at = original_hold
            self.assertIs(GameClock.hold_at, original_hold)
            self.assertEqual(hits, [True])
            # Identical ordinary hold retries in the SAME loop and holds.
            self.assertTrue(session._clock_hold(output))
            self.assertFalse(session.clock.active)
            self.assertIn('clock hold failed', output.getvalue())
            self.assertIn('(weekday 0) held.', output.getvalue())
    def test_clock_resume_rebases_tick_without_charging_held(self):
        import time

        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-rebasing-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            self.assertTrue(session._clock_hold(output))
            held_snapshot = list(session.clock.snapshot())
            held_tick = session.clock.last_tick
            # A measured held interval passes with the modeled date frozen.
            time.sleep(2.0)
            self.assertEqual(list(session.clock.snapshot()), held_snapshot)
            self.assertTrue(session._clock_resume(output))
            # Resume refreshes the tick baseline across the held interval
            # (about 2000ms) while the modeled snapshot is unchanged.
            elapsed = (session.clock.last_tick - held_tick) & 0xffffffff
            self.assertGreaterEqual(elapsed, 1500)
            self.assertLess(elapsed, 30000)
            self.assertEqual(list(session.clock.snapshot()), held_snapshot)
            self.assertTrue(session.clock.active)
    def test_guarded_source_refuses_held_route_then_exact_restore(self):
        import shutil

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-held-guarded-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            guarded = os.path.join(directory, 'guarded')
            data = os.path.join(guarded, 'Data')
            saves = os.path.join(guarded, 'Saves')
            for path in (guarded, data, saves):
                assert_writable_target(path, label='guarded input copy')
                os.mkdir(path)
            source_data = resolve_host_path('pak_data_dir', must_exist=True)
            source_saves = (
                resolve_host_path('authoritative_zlato2', must_exist=True)
                / 'Saves')
            for source in (
                    [source_data / name for name in
                     ('levels.pak', 'scripts.pak', 'sdb.pak', 'items.pak')]
                    + sorted(path for path in source_saves.iterdir()
                             if path.is_file()
                             and path.suffix.lower() == '.sav')):
                target = os.path.join(
                    data if source.suffix.lower() == '.pak' else saves,
                    source.name)
                assert_writable_target(target, label='guarded input file')
                shutil.copy2(source, target)
            scripts_copy = os.path.join(data, 'scripts.pak')
            with open(scripts_copy, 'rb') as stream:
                scripts_hash = hashlib.sha256(stream.read()).hexdigest()
            environment = os.environ.copy()
            environment['PYTHONIOENCODING'] = 'utf-8'
            environment['ZLATO2RE_AUTHORITATIVE_ZLATO2'] = guarded
            os.unlink(scripts_copy)
            try:
                refused = subprocess.run(
                    [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                     '--checkpoint-path', checkpoint],
                    input='clock hold\nquit\n', capture_output=True, text=True,
                    encoding='utf-8', timeout=120, cwd=ROOT, env=environment)
            finally:
                shutil.copy2(source_data / 'scripts.pak', scripts_copy)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(refused.stdout, '')
            self.assertIn('Kotar terminal refused:', refused.stderr)
            self.assertIn('scripts.pak', refused.stderr)
            with open(scripts_copy, 'rb') as stream:
                self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                                 scripts_hash)
            restored = subprocess.run(
                [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                 '--checkpoint-path', checkpoint],
                input='clock hold\nclock\nclock resume\nquit\n',
                capture_output=True, text=True, encoding='utf-8',
                timeout=120, cwd=ROOT, env=environment)
            self.assertEqual(restored.returncode, 0, restored.stderr)
            self.assertIn('(weekday 0) held.', restored.stdout)
            self.assertIn('(weekday 0) running.', restored.stdout)
    def test_startup_source_refusal_restores_held_earn(self):
        import shutil

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-startup-held-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            guarded = os.path.join(directory, 'guarded')
            data = os.path.join(guarded, 'Data')
            saves = os.path.join(guarded, 'Saves')
            for path in (guarded, data, saves):
                assert_writable_target(path, label='guarded input copy')
                os.mkdir(path)
            source_data = resolve_host_path('pak_data_dir', must_exist=True)
            source_saves = (
                resolve_host_path('authoritative_zlato2', must_exist=True)
                / 'Saves')
            for source in (
                    [source_data / name for name in
                     ('levels.pak', 'scripts.pak', 'sdb.pak', 'items.pak')]
                    + sorted(path for path in source_saves.iterdir()
                             if path.is_file()
                             and path.suffix.lower() == '.sav')):
                target = os.path.join(
                    data if source.suffix.lower() == '.pak' else saves,
                    source.name)
                assert_writable_target(target, label='guarded input file')
                shutil.copy2(source, target)
            scripts_copy = os.path.join(data, 'scripts.pak')
            with open(scripts_copy, 'rb') as stream:
                scripts_hash = hashlib.sha256(stream.read()).hexdigest()
            environment = os.environ.copy()
            environment['PYTHONIOENCODING'] = 'utf-8'
            environment['ZLATO2RE_AUTHORITATIVE_ZLATO2'] = guarded
            os.unlink(scripts_copy)
            try:
                refused = subprocess.run(
                    [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                     '--checkpoint-path', checkpoint],
                    input='clock hold\n1\n1\n1\nclock resume\nsave\nquit\n',
                    capture_output=True, text=True, encoding='utf-8',
                    timeout=120, cwd=ROOT, env=environment)
            finally:
                shutil.copy2(source_data / 'scripts.pak', scripts_copy)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(refused.stdout, '')
            self.assertIn('Kotar terminal refused:', refused.stderr)
            self.assertIn('scripts.pak', refused.stderr)
            self.assertFalse(os.path.exists(checkpoint))
            with open(scripts_copy, 'rb') as stream:
                self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                                 scripts_hash)
            # After byte-exact restore, the full held-earn route runs freshly:
            # hold, earn, resume, retained repeat, owner/Journal, save.
            restored = subprocess.run(
                [sys.executable, '-B', '-m', 'replay.kotar_terminal',
                 '--checkpoint-path', checkpoint],
                input='clock hold\n1\n1\n1\nclock resume\n'
                      'repeat\n1\ninspect\njournal\nsave\nquit\n',
                capture_output=True, text=True, encoding='utf-8',
                timeout=120, cwd=ROOT, env=environment)
            self.assertEqual(restored.returncode, 0, restored.stderr)
            self.assertEqual(restored.stderr, '')
            clocks = [line[line.index('Clock:'):]
                      for line in restored.stdout.splitlines()
                      if 'Clock:' in line]
            self.assertEqual(len(clocks), 2)
            self.assertIn('held', clocks[0])
            self.assertIn('running', clocks[1])
            self.assertEqual(restored.stdout.count('Saved '), 1)
            self.assertEqual(
                restored.stdout.count('Item reference 1019 count: 1'), 1)
            document = _checkpoint_session(checkpoint)
            self.assertEqual(document['admission_phase'], 'closed_repeat')
    def test_load_replaces_held_session_and_resume_retains_rows(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-held-interactions-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'r', encoding='utf-8') as stream:
                saved_clock = json.load(stream)['session']['clock']
            # Hold, then let the explicit load replace the held live session
            # with the checkpoint's active clock (documented replacement).
            self.assertTrue(session._clock_hold(output))
            self.assertFalse(session.clock.active)
            self.assertTrue(session._load_checkpoint('load', output))
            self.assertTrue(session.clock.active)
            self.assertEqual(session.phase, 'closed_initial')
            self.assertEqual(
                [session.clock.year, session.clock.month, session.clock.day],
                [saved_clock['year'], saved_clock['month'],
                 saved_clock['day']])
            self.assertEqual(
                session.current_person_owner.current_owner
                .count_reference(1019), 1)
            # Resume the saved boundary in a fresh process: the earned dated
            # rows survive with the represented calendar intact.
            child = _run_terminal(
                'inspect\njournal\nquit\n',
                '--resume-checkpoint', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            self.assertIn('Restored settled phase: closed_initial.',
                          child.stdout)
            self.assertEqual(
                child.stdout.count('Item reference 1019 count: 1'), 1)
            self.assertEqual(
                child.stdout.count('key 482 | 11.05.1124'), 2)
    def test_in_process_load_refusals_preserve_live_session(self):
        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-inprocess-refusals-',
                dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            child = _run_terminal(
                '1\n1\n1\nsave\nrepeat\nload\n1\nload extra\nquit\n',
                '--checkpoint-path', checkpoint)
            self.assertEqual(child.returncode, 0,
                             child.stdout + child.stderr)
            self.assertEqual(child.stderr, '')
            self.assertIn(
                'Refused: load requires a closed dialogue page; '
                'state unchanged.', child.stdout)
            self.assertIn(
                'Refused: load takes no path argument; it reloads the '
                'configured checkpoint path; state unchanged.', child.stdout)
            saved = _checkpoint_session(checkpoint)
            self.assertEqual(saved['admission_phase'], 'closed_initial')

    def test_in_process_load_publication_edge_withholds_then_retries(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-load-edge-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'rb') as stream:
                good_bytes = stream.read()
            progressed = (session.phase, session.current_person_owner.person_name)

            original_apply = terminal.KotarTerminalSession._apply_checkpoint
            hits = []

            def fail_once(self, candidate):
                hits.append(True)
                terminal.KotarTerminalSession._apply_checkpoint = original_apply
                raise ConnectionError(
                    'test-only one-shot load publication disconnect')

            terminal.KotarTerminalSession._apply_checkpoint = fail_once
            try:
                self.assertFalse(session._load_checkpoint('load', output))
                self.assertEqual(
                    (session.phase, session.current_person_owner.person_name),
                    progressed)
                with open(checkpoint, 'rb') as stream:
                    self.assertEqual(stream.read(), good_bytes)
            finally:
                terminal.KotarTerminalSession._apply_checkpoint = original_apply
            self.assertIs(terminal.KotarTerminalSession._apply_checkpoint,
                          original_apply)
            self.assertEqual(hits, [True])
            self.assertTrue(session._load_checkpoint('load', output))
            self.assertEqual(session.phase, 'closed_initial')
            self.assertEqual(session.current_person_owner.person_name, 'Hero')
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), good_bytes)
            self.assertIn('Checkpoint load refused: not loaded', output.getvalue())
            self.assertIn('Loaded calculated Kotar session from',
                          output.getvalue())

    def test_in_process_load_invalid_file_refuses_then_exact_retry(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-load-invalid-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            output = io.StringIO()
            session = terminal.KotarTerminalSession(checkpoint_path=checkpoint)
            for row in (1, 1, 1):
                session._choose(row, output)
            self.assertTrue(session._save_checkpoint(output))
            with open(checkpoint, 'rb') as stream:
                good_bytes = stream.read()
            progressed = (session.phase, session.current_person_owner.person_name)

            aside = checkpoint + '.good'
            os.rename(checkpoint, aside)
            try:
                with open(aside, 'rb') as stream:
                    staged_good = stream.read()
                corrupt_document = json.loads(staged_good.decode('utf-8'))
                modes = {
                    'truncated': staged_good[:50],
                    'foreign': json.dumps(
                        {**corrupt_document,
                         'session': {**corrupt_document['session'],
                                     'owner': {**corrupt_document['session']
                                               ['owner'],
                                               'person_name': 'Foreign'}}},
                        sort_keys=True).encode('utf-8'),
                    'contradictory': json.dumps(
                        {**corrupt_document,
                         'session': {**corrupt_document['session'],
                                     'admission_phase': 'bogus_phase'}},
                        sort_keys=True).encode('utf-8'),
                    'resources': json.dumps(
                        {**corrupt_document, 'resource_sha256': {}},
                        sort_keys=True).encode('utf-8'),
                }
                for mode, payload in modes.items():
                    with open(checkpoint, 'wb') as stream:
                        stream.write(payload)
                    self.assertFalse(
                        session._load_checkpoint('load', output),
                        'mode %s must refuse' % mode)
                    self.assertEqual(
                        (session.phase,
                         session.current_person_owner.person_name),
                        progressed,
                        'mode %s must preserve live state' % mode)
                    # Restore the exact good bytes, then prove the SAME
                    # ordinary load retries successfully after EACH mode.
                    with open(checkpoint, 'wb') as stream:
                        stream.write(staged_good)
                    with open(checkpoint, 'rb') as stream:
                        self.assertEqual(stream.read(), good_bytes)
                    self.assertTrue(
                        session._load_checkpoint('load', output),
                        'retry after %s must load' % mode)
                    self.assertEqual(session.phase, 'closed_initial')
            finally:
                if os.path.exists(checkpoint):
                    os.unlink(checkpoint)
                os.rename(aside, checkpoint)
            with open(checkpoint, 'rb') as stream:
                self.assertEqual(stream.read(), good_bytes)
            self.assertEqual(session.phase, 'closed_initial')

    def test_in_process_load_missing_source_refuses_then_exact_retry(self):
        import replay.kotar_terminal as terminal

        runs = assert_writable_target(resolve_host_path('project_root') / 'runs')
        with tempfile.TemporaryDirectory(
                prefix='kotar-terminal-load-guarded-', dir=runs) as directory:
            checkpoint = os.path.join(directory, 'session.json')
            guarded = os.path.join(directory, 'guarded')
            data = os.path.join(guarded, 'Data')
            saves = os.path.join(guarded, 'Saves')
            for path in (guarded, data, saves):
                assert_writable_target(path, label='guarded input copy')
                os.mkdir(path)
            import shutil
            source_data = resolve_host_path('pak_data_dir', must_exist=True)
            source_saves = (
                resolve_host_path('authoritative_zlato2', must_exist=True)
                / 'Saves')
            for source in (
                    [source_data / name for name in
                     ('levels.pak', 'scripts.pak', 'sdb.pak', 'items.pak')]
                    + sorted(path for path in source_saves.iterdir()
                             if path.is_file() and path.suffix.lower() == '.sav')):
                target = os.path.join(
                    data if source.suffix.lower() == '.pak' else saves,
                    source.name)
                assert_writable_target(target, label='guarded input file')
                shutil.copy2(source, target)
            scripts_copy = os.path.join(data, 'scripts.pak')
            with open(scripts_copy, 'rb') as stream:
                scripts_bytes = stream.read()
            scripts_hash = hashlib.sha256(scripts_bytes).hexdigest()
            assert_writable_target(scripts_copy, label='guarded source check')

            output = io.StringIO()
            with patch.dict(os.environ, {'ZLATO2RE_AUTHORITATIVE_ZLATO2':
                                         guarded}):
                session = terminal.KotarTerminalSession(
                    checkpoint_path=checkpoint)
                for row in (1, 1, 1):
                    session._choose(row, output)
                self.assertTrue(session._save_checkpoint(output))
                with open(checkpoint, 'rb') as stream:
                    good_bytes = stream.read()
                progressed = (session.phase,
                              session.current_person_owner.person_name)

                os.unlink(scripts_copy)
                try:
                    self.assertFalse(session._load_checkpoint('load', output))
                    self.assertEqual(
                        (session.phase,
                         session.current_person_owner.person_name),
                        progressed)
                    with open(checkpoint, 'rb') as stream:
                        self.assertEqual(stream.read(), good_bytes)
                finally:
                    with open(scripts_copy, 'wb') as stream:
                        stream.write(scripts_bytes)
                with open(scripts_copy, 'rb') as stream:
                    self.assertEqual(
                        hashlib.sha256(stream.read()).hexdigest(), scripts_hash)
                self.assertTrue(session._load_checkpoint('load', output))
                self.assertEqual(session.phase, 'closed_initial')
                self.assertEqual(session.current_person_owner.person_name, 'Hero')
            self.assertIn('Checkpoint load refused: not loaded',
                          output.getvalue())
        outside = os.path.join(
            os.path.dirname(ROOT), 'zlato2re-outside-terminal-checkpoint.json')
        self.assertNotEqual(os.path.commonpath((ROOT, outside)), ROOT)
        result = _run_terminal('', '--resume-checkpoint', outside)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    if (len(sys.argv) == 3
            and sys.argv[1] == '--earned-save-failure-child'):
        record = _exercise_save_failure_child(sys.argv[2])
        sys.stdout.write(
            '\n__KOTAR_SAVE_FAILURE_RECORD__='
            + json.dumps(record, ensure_ascii=False, sort_keys=True) + '\n')
    elif (len(sys.argv) >= 3
            and sys.argv[1] == '--owned-item-inspection-child'):
        checkpoint = sys.argv[2]
        options = sys.argv[3:]
        if any(option not in ('--resume', '--disconnect-detail-once')
               for option in options):
            raise SystemExit('unknown owned-item-inspection-child option')
        record = _exercise_owned_inspection_child(
            checkpoint, resume='--resume' in options,
            disconnect_detail='--disconnect-detail-once' in options)
        sys.stderr.write(
            '\n__KOTAR_INSPECTION_RECORD__='
            + json.dumps(record, ensure_ascii=False, sort_keys=True) + '\n')
        raise SystemExit(record['returncode'])
    else:
        unittest.main()
