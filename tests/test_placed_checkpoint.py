"""The guardian progress checkpoint: explicit save, strict resume, refusals."""
import io
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

import placed_checkpoint  # noqa: E402
from placed_session import PlacedSessionRefused  # noqa: E402
from placed_terminal import PlacedTerminalSession  # noqa: E402


def _session():
    return PlacedTerminalSession()


def _run(session, script):
    out = io.StringIO()
    code = session.run(stdin=io.StringIO(script), stdout=out)
    return code, out.getvalue()


class PlacedCheckpointTest(unittest.TestCase):
    def setUp(self):
        # The checkpoint must live inside the project root (the writer refuses
        # anything else), so the temporary directory is project-local.
        import uuid
        base = os.path.join(ROOT, 'runs', 'tmp-checkpoint-tests', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        self._tmp = base
        self.path = os.path.join(base, 'guardian.json')

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmp, ignore_errors=True)

    def _committed_session(self):
        session = _session()
        session.open()
        session.choose(568)
        self.assertEqual(session.committed, {'soul_povtor': 2.0})
        return session

    def test_save_writes_a_closed_boundary_document_and_a_reader_resumes_it(self):
        writer = self._committed_session()
        writer.checkpoint_path = self.path
        saved = writer.save()
        self.assertEqual(saved['bytes'], os.path.getsize(self.path))
        with open(self.path, 'rb') as stream:
            payload = stream.read()
        import json
        document = json.loads(payload)
        self.assertEqual(document['profile'], placed_checkpoint.PROFILE)
        self.assertEqual(document['boundary'], 'closed')
        self.assertEqual(document['committed'], {'soul_povtor': 2.0})
        self.assertEqual(document['identity']['target'], [103, 122])
        self.assertNotIn('view', document)
        self.assertNotIn('last_reply', document)
        self.assertNotIn('delivery', document)

        reader = _session()
        committed = reader.resume(self.path)
        self.assertEqual(committed, {'soul_povtor': 2.0})
        page = reader.open()                     # evaluated from the override
        self.assertEqual(page['phrase_key'], 10090)
        self.assertEqual(list(page['reply_keys']), [568])

    def test_save_refuses_on_an_active_page_and_writes_nothing(self):
        session = _session()
        session.open()
        session.checkpoint_path = self.path
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.save()
        self.assertIn('cannot save while a page is open', str(caught.exception))
        self.assertFalse(os.path.exists(self.path))

    def test_save_refuses_without_a_selected_path(self):
        session = self._committed_session()
        with self.assertRaises(PlacedSessionRefused):
            session.save()

    def test_resume_refuses_corrupt_bytes(self):
        with open(self.path, 'wb') as stream:
            stream.write(b'{not json')
        with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
            _session().resume(self.path)

    def test_resume_refuses_a_foreign_profile(self):
        self._committed_session().save(self.path)
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        document['profile'] = 'calculated-kotar-closed-session-v1'
        open(self.path, 'w', encoding='utf-8').write(json.dumps(document))
        with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
            _session().resume(self.path)
        self.assertIn('profile', str(caught.exception))

    def test_resume_refuses_a_resource_mismatch(self):
        self._committed_session().save(self.path)
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        key = sorted(document['resource_sha256'])[0]
        document['resource_sha256'][key] = '0' * 64
        open(self.path, 'w', encoding='utf-8').write(json.dumps(document))
        with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
            _session().resume(self.path)
        self.assertIn('resource identity', str(caught.exception))

    def test_resume_refuses_an_identity_mismatch(self):
        self._committed_session().save(self.path)
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        document['identity']['target'] = [104, 122]
        open(self.path, 'w', encoding='utf-8').write(json.dumps(document))
        with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
            _session().resume(self.path)
        self.assertIn('does not match this target', str(caught.exception))

    def test_a_reader_lifecycle_never_rewrites_the_file(self):
        self._committed_session().save(self.path)
        before = open(self.path, 'rb').read()
        reader = _session()
        reader.resume(self.path)
        page = reader.open()
        self.assertEqual(page['phrase_key'], 10090)
        reader.dismiss()
        self.assertIsNone(reader.view)
        reader2 = _session()
        reader2.resume(self.path)
        self.assertEqual(reader2.open()['phrase_key'], 10090)
        self.assertEqual(open(self.path, 'rb').read(), before)

    def test_a_path_outside_the_project_is_refused(self):
        session = self._committed_session()
        outside = os.path.join(tempfile.gettempdir(), 'guardian-outside.json')
        if os.path.exists(outside):
            os.unlink(outside)
        with self.assertRaises(ValueError) as caught:
            session.save(outside)
        self.assertIn('project root', str(caught.exception))
        self.assertFalse(os.path.exists(outside))

    def test_a_missing_checkpoint_refuses_and_restoring_the_bytes_recovers(self):
        self._committed_session().save(self.path)
        payload = open(self.path, 'rb').read()
        os.unlink(self.path)
        with self.assertRaises(OSError):
            _session().resume(self.path)
        with open(self.path, 'wb') as stream:
            stream.write(payload)
        reader = _session()
        self.assertEqual(reader.resume(self.path), {'soul_povtor': 2.0})
        self.assertEqual(reader.open()['phrase_key'], 10090)

    def test_the_checkpoint_binds_the_configured_save(self):
        session = self._committed_session()
        blobs = session.resource_blobs()
        saves = [name for name in blobs if name.startswith('Saves')]
        self.assertEqual(len(saves), 1)
        self.assertTrue(saves[0].endswith('.sav'))
        session.checkpoint_path = self.path
        session.save()
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        self.assertIn(saves[0], document['resource_sha256'])

    def test_resume_refuses_a_save_mismatch(self):
        self._committed_session().save(self.path)
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        key = [name for name in document['resource_sha256']
               if name.startswith('Saves')][0]
        document['resource_sha256'][key] = '1' * 64
        open(self.path, 'w', encoding='utf-8').write(json.dumps(document))
        with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
            _session().resume(self.path)
        self.assertIn('resource identity', str(caught.exception))

    def test_a_refused_resume_leaves_no_partial_state(self):
        self._committed_session().save(self.path)
        with open(self.path, 'wb') as stream:
            stream.write(b'{"schema": 1')
        session = _session()
        with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
            session.resume(self.path)
        self.assertEqual(session.committed, {})
        self.assertFalse(session.resumed)
        self.assertIsNone(session.view)
        self.assertIsNone(session.checkpoint_path)

    def test_the_reader_reenters_successfully_after_a_dismissal(self):
        self._committed_session().save(self.path)
        reader = _session()
        reader.resume(self.path)
        self.assertEqual(reader.open()['phrase_key'], 10090)
        reader.dismiss()
        page = reader.open()                  # a SUCCESSFUL re-entry, not a refusal
        self.assertEqual(page['phrase_key'], 10090)
        self.assertEqual(list(page['reply_keys']), [568])

    def test_the_phrase_table_is_part_of_the_identity(self):
        session = self._committed_session()
        names = sorted(session.resource_blobs())
        self.assertIn('sdb\\dialogs\\dialogsphrases.sdb', names)
        session.checkpoint_path = self.path
        session.save()
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        self.assertIn('sdb\\dialogs\\dialogsphrases.sdb',
                      document['resource_sha256'])

    def test_the_session_values_are_part_of_the_identity(self):
        session = self._committed_session()
        session.checkpoint_path = self.path
        session.save()
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        self.assertEqual(document['schema'], 2)
        self.assertEqual(set(document['session']),
                         {'day_night', 'days_from_beginning',
                          'dialog_enabled', 'seed'})
        self.assertEqual(document['session']['seed'], float(session.seed))

    def test_resume_refuses_a_session_mismatch(self):
        self._committed_session().save(self.path)
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        document['session']['day_night'] = 0.5
        open(self.path, 'w', encoding='utf-8').write(json.dumps(document))
        with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
            _session().resume(self.path)
        self.assertIn('does not match this session', str(caught.exception))

    def test_only_the_guardian_target_may_use_the_checkpoint(self):
        other = PlacedTerminalSession('l93_4', (131, 115))
        other.open()
        other.choose(568)
        other.checkpoint_path = self.path
        with self.assertRaises(PlacedSessionRefused) as caught:
            other.save()
        self.assertIn('supports only', str(caught.exception))
        self.assertFalse(os.path.exists(self.path))

    def test_the_evaluation_snapshot_is_part_of_the_identity(self):
        session = self._committed_session()
        session.checkpoint_path = self.path
        session.save()
        import json
        document = json.loads(open(self.path, encoding='utf-8').read())
        self.assertEqual(len(document['evaluation_sha256']), 64)
        document['evaluation_sha256'] = '2' * 64
        open(self.path, 'w', encoding='utf-8').write(json.dumps(document))
        with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
            _session().resume(self.path)
        self.assertIn('evaluation snapshot', str(caught.exception))

    def test_an_outside_path_is_a_named_refusal_in_the_loop(self):
        session = self._committed_session()
        outside = os.path.join(tempfile.gettempdir(), 'guardian-loop.json')
        # The path MUST be selected, or the test would just save to self.path.
        session.checkpoint_path = outside
        # `run` opens the page first, so answer the closure, THEN save.
        code, text = _run(session, '568\nsave\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Refused: output must stay inside the resolved project root',
                      text)                       # the guard is a refusal, not a crash
        self.assertNotIn('Traceback', text)
        self.assertFalse(os.path.exists(outside))

    def test_the_module_itself_refuses_an_outside_path(self):
        # Calling the writer DIRECTLY, bypassing the terminal, still cannot write.
        outside = os.path.join(tempfile.gettempdir(), 'direct-guardian.json')
        session = self._committed_session()
        with self.assertRaises(ValueError) as caught:
            placed_checkpoint.save_checkpoint(
                outside, session.identity(), session.committed,
                session.resource_blobs(), session.session_values(),
                evaluation_digest=session.evaluation_digest())
        self.assertIn('project root', str(caught.exception))
        self.assertFalse(os.path.exists(outside))
        with self.assertRaises(ValueError):
            placed_checkpoint.read_checkpoint(
                outside, session.identity(), session.resource_blobs(),
                session.session_values(),
                evaluation_digest=session.evaluation_digest())

    def test_every_identity_dimension_refuses_on_its_own(self):
        # The matrix as a guard: each dimension is perturbed ALONE and must refuse.
        import copy
        import json
        session = self._committed_session()
        session.checkpoint_path = self.path
        session.save()
        base = json.loads(open(self.path, encoding='utf-8').read())
        identity, blobs = session.identity(), session.resource_blobs()
        values = session.session_values()
        digest = session.evaluation_digest()

        def refuses(mutate, label):
            document = copy.deepcopy(base)
            mutate(document)
            payload = json.dumps(document).encode('utf-8')
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError,
                                   msg=label):
                placed_checkpoint.decode_checkpoint(payload, identity, blobs,
                                                    values, digest)

        for member in sorted(base['resource_sha256']):
            refuses(lambda d, m=member: d['resource_sha256'].__setitem__(m, '3' * 64),
                    member)
        for key in ('level', 'target', 'area_key', 'seed'):
            def mutate(document, key=key):
                value = document['identity'][key]
                document['identity'][key] = ([value[0] + 1, value[1]]
                                             if isinstance(value, list)
                                             else (value + 1
                                                   if isinstance(value, (int, float))
                                                   else value + 'x'))
            refuses(mutate, key)
        refuses(lambda d: d.__setitem__('evaluation_sha256', '4' * 64), 'evaluation')
        refuses(lambda d: d.__setitem__('schema', 1), 'schema')

    def test_quit_never_writes_the_checkpoint(self):
        session = self._committed_session()
        session.checkpoint_path = self.path
        _run(session, 'quit\n')
        self.assertFalse(os.path.exists(self.path))

    def test_a_writer_edge_failure_preserves_the_previous_file(self):
        session = self._committed_session()
        session.checkpoint_path = self.path
        session.save()
        before = open(self.path, 'rb').read()
        real = placed_checkpoint.save_checkpoint
        calls = {'n': 0}

        def once(*args, **kwargs):
            calls['n'] += 1
            raise OSError('injected writer-edge failure')

        placed_checkpoint.save_checkpoint = once
        try:
            with self.assertRaises(OSError):
                session.save()
        finally:
            placed_checkpoint.save_checkpoint = real
        self.assertEqual(open(self.path, 'rb').read(), before)
        self.assertEqual(session.committed, {'soul_povtor': 2.0})
        # The same save, with the exact callable restored, still works.
        self.assertEqual(session.save()['bytes'], len(before))


if __name__ == '__main__':
    unittest.main(verbosity=2)
