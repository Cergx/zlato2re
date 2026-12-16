"""C463: a distinct OS child resumes schema28 and closes 4648 via 4649 once."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture
SAVED = os.path.join(ROOT, 'runs', 'iteration2605-c463', 'earned.journey')
OUT = os.path.join(ROOT, 'runs', 'iteration2606-c463', 'fresh-child.json')


class C463FreshChildTest(unittest.TestCase):
    def test_fresh_os_child_page_4648_4649(self):
        c470_fixture.skip_unless_operator_away(self)
        # earned.journey is produced by test_c463_l33_persistence
        # (which deletes and re-earns it); install the checked-in
        # fixture deterministically instead of depending on suite
        # ordering or a leftover from a previous run.
        c470_fixture.ensure_earned_save()
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0',
                   ZLATO2RE_EXPECT_SESSION=json.load(open(os.path.join(ROOT, 'runs', 'opencode-control', 'owner.json'), encoding='utf-8'))['session_id'])
        child = subprocess.run(
            [sys.executable, os.path.join('tests', 'c463_fresh_child.py'),
             SAVED, OUT],
            cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
        self.assertEqual(child.returncode, 0, child.stderr[-2000:])
        with open(OUT, encoding='utf-8') as stream:
            result = json.load(stream)
        self.assertNotEqual(result['pid'], os.getpid())
        self.assertEqual(result['loaded']['level'], 'l3_3')
        self.assertIsNone(result['loaded']['page'])
        import placed_checkpoint as _pc_fc
        _doc_fc = _pc_fc._l33_p333_document(open(SAVED, 'rb').read())
        self.assertEqual(result['loaded']['xy'],
                         [_doc_fc['walker']['x'], _doc_fc['walker']['y']])
        self.assertEqual(result['opened']['page'], 4648)
        self.assertEqual(result['opened']['keys'], [4649, 4650])
        self.assertIsNone(result['closed']['page'])
        self.assertEqual(result['closed']['last_reply'], 4649)
        self.assertEqual(result['relation_records'], 1)
        self.assertTrue(result['document_unchanged'])
        self.assertEqual(result['closed']['committed'],
                         {'result': 0.0, 'shantazhist_povtor': 3.0})


if __name__ == '__main__':
    unittest.main()
