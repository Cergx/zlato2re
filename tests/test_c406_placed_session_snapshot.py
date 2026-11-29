"""C406: one configured source snapshot through an ordinary PlacedSession."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)


class TestC406PlacedSessionSnapshot(unittest.TestCase):
    def test_p333_snapshot_open_reply_reopen(self):
        from dialogue_entry import configured_source_snapshot
        from placed_session import PlacedSession, PlacedSessionRefused

        source = configured_source_snapshot('L3_1')
        with self.assertRaisesRegex(PlacedSessionRefused, 'incomplete configured source snapshot'):
            PlacedSession(level='l3_3', target=(173, 152),
                          area_key='L3_1', source_snapshot={'identity': 'x'})
        session = PlacedSession(level='l3_3', target=(173, 152),
                                area_key='L3_1', source_snapshot=source)
        self.assertEqual(session.source_snapshot['identity'], source['identity'])
        page = session.open()
        self.assertEqual(page['person_id'], 'L3_1.P333_Shantagist1')
        self.assertEqual(page['phrase_key'], 1283)
        second = session.choose(10721)
        self.assertEqual(second['phrase_key'], 544)
        first_close = session.choose(10725)
        self.assertEqual(first_close['kind'], 'placed_close')
        self.assertEqual(session.committed['shantazhist_povtor'], 3.0)
        repeated = session.select_speaker(173, 152)
        self.assertEqual(repeated['phrase_key'], 4648)
        self.assertEqual(session.source_snapshot['identity'], source['identity'])
        final = session.choose(4649)
        self.assertEqual(final['kind'], 'placed_close')
        self.assertEqual(len(final['tribe_relations']), 1)
        self.assertEqual(final['tribe_relations'][0]['effect'],
                         'set-tribes-relation')
        self.assertEqual(session.source_snapshot['identity'], source['identity'])


if __name__ == '__main__':
    unittest.main()
