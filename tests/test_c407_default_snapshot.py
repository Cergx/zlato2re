"""C407: immutable configured snapshot is the ordinary L3_3 contract."""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)


class TestC407DefaultSnapshot(unittest.TestCase):
    def test_default_contract_and_source_isolation(self):
        import dialogue_entry
        from placed_session import PlacedSession, PlacedSessionRefused

        session = PlacedSession(level='l3_3', target=(173, 152),
                                area_key='L3_1')
        identity = session.source_snapshot['identity']
        self.assertEqual(len(identity), 64)
        with mock.patch.object(dialogue_entry, 'configured_area_save_inputs',
                               side_effect=RuntimeError('source changed')), \
             mock.patch.object(dialogue_entry, 'configured_session_inputs',
                               side_effect=RuntimeError('source changed')):
            session.open()
            session.choose(10721)
            session.choose(10725)
            session.select_speaker(173, 152)
            final = session.choose(4649)
        self.assertEqual(final['tribe_relations'][0]['effect'],
                         'set-tribes-relation')
        self.assertEqual(session.source_snapshot['identity'], identity)
        with mock.patch.object(dialogue_entry, 'configured_source_snapshot',
                               side_effect=OSError('missing configured save')):
            with self.assertRaisesRegex(
                    PlacedSessionRefused, 'configured source snapshot unavailable'):
                PlacedSession(level='l3_3', target=(173, 152), area_key='L3_1')


if __name__ == '__main__':
    unittest.main()
