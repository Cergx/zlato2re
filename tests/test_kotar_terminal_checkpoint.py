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
    original_restore = terminal.KotarTerminalSession._restore
    injected = []
    record = {}
    publication_fields = (
        'current_person_owner', 'clock', 'quests', 'diary', 'script_state',
        'delivery', 'phase', 'admission')

    def disconnect_once(candidate, restored):
        injected.append(True)
        owner = restored.current_person_owner
        current = owner.current_owner
        record.update({
            'decoded_phase': restored.admission_phase,
            'decoded_owner': owner.person_name,
            'decoded_money': current.money,
            'decoded_item1019': current.count_reference(1019),
            'candidate_publication_fields_present': {
                name: name in candidate.__dict__ for name in publication_fields
            },
        })
        terminal.KotarTerminalSession._restore = original_restore
        record['exact_callable_restored_before_error'] = (
            terminal.KotarTerminalSession._restore is original_restore)
        raise ConnectionError(
            'injected connection-only checkpoint application disconnect')

    first_stdout = io.StringIO()
    first_stderr = io.StringIO()
    terminal.KotarTerminalSession._restore = disconnect_once
    try:
        with (contextlib.redirect_stdout(first_stdout),
              contextlib.redirect_stderr(first_stderr),
              patch('sys.stdin', io.StringIO())):
            first_code = terminal.main([
                '--resume-checkpoint', os.fspath(checkpoint)])
    finally:
        terminal.KotarTerminalSession._restore = original_restore

    record.update({
        'injection_hits': len(injected),
        'first_returncode': first_code,
        'first_stdout': first_stdout.getvalue(),
        'first_stderr': first_stderr.getvalue(),
        'exact_callable_restored_after_error': (
            terminal.KotarTerminalSession._restore is original_restore),
        'checkpoint_sha256_before': checkpoint_hash,
        'checkpoint_sha256_after_failure': hashlib.sha256(
            _checkpoint_bytes(checkpoint)).hexdigest(),
    })

    retry_stdout = io.StringIO()
    retry_stderr = io.StringIO()
    record['retry_uses_original_callable'] = (
        terminal.KotarTerminalSession._restore is original_restore)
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

            repeat, failure = _launch_save_failure_child(
                checkpoint,
                'inspect\nrepeat\n1\nsave\nsave\ninspect\nquit\n')
            self.assertEqual(repeat.returncode, 0, repeat.stdout + repeat.stderr)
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
                result['candidate_publication_fields_present'],
                {name: False for name in (
                    'current_person_owner', 'clock', 'quests', 'diary',
                    'script_state', 'delivery', 'phase', 'admission')})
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

    def test_resume_outside_project_refuses_before_terminal_admission(self):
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
    else:
        unittest.main()
