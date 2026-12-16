"""C469: schema31 durable P344 continuation codec and fresh resume."""
import hashlib
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_checkpoint

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture

PENDING = os.path.join(ROOT, 'runs', 'iteration2615-c469', 'pending.journey')
OLD30 = os.path.join(ROOT, 'runs', 'iteration2610-c466', 'composed.journey')
OUT = os.path.join(ROOT, 'runs', 'iteration2615-c469', 'fresh3.json')


class C469CodecTest(unittest.TestCase):
    def test_continuation_and_refusals(self):
        payload = open(PENDING, 'rb').read()
        before = hashlib.sha256(payload).hexdigest()
        context = placed_checkpoint.read_l33_p333_continuation(payload)
        self.assertEqual(context, {
            'person_id': 'L3_2.P344_Marvian_Podstrekatel',
            'dialogue_member': 'scripts\\dialogs\\l3_1\\'
                               'l3_2.p344_marvian_podstrekatel.d344.age.cs',
            'position': [110, 85],
            'context': {'LastPhrase': 16871.0, 'LastAnswer': 2803.0,
                        'item': 1.0},
            'armed': True})
        self.assertIsNone(placed_checkpoint.read_l33_p333_continuation(
            open(OLD30, 'rb').read()))
        broken = json.loads(payload)
        broken['continuation']['person_id'] = 'L3_2.P7_Other'
        with self.assertRaisesRegex(
                placed_checkpoint.PlacedCheckpointError,
                'exact earned P344 context'):
            placed_checkpoint._l33_p333_document(
                json.dumps(broken, ensure_ascii=False).encode('utf-8'))
        self.assertEqual(
            hashlib.sha256(open(PENDING, 'rb').read()).hexdigest(), before)


class C469ResumeTest(unittest.TestCase):
    def test_fresh_resume_repeat(self):
        c470_fixture.skip_unless_operator_away(self)
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0',
                   ZLATO2RE_EXPECT_SESSION=json.load(open(os.path.join(ROOT, 'runs', 'opencode-control', 'owner.json'), encoding='utf-8'))['session_id'])
        broken = json.load(open(PENDING, encoding='utf-8'))
        broken['continuation']['person_id'] = 'L3_2.P7_Other'
        bad = os.path.join(ROOT, 'runs', 'iteration2615-c469',
                           'pending-bad.journey')
        with open(bad, 'w', encoding='utf-8') as stream:
            json.dump(broken, stream, ensure_ascii=False)
        child = subprocess.run(
            [sys.executable, os.path.join('tests', 'c469_resume_child.py'),
             PENDING, OUT, bad, OLD30], cwd=ROOT, env=env, capture_output=True,
            text=True, timeout=300)
        self.assertEqual(child.returncode, 0, child.stderr[-2000:])
        result = json.load(open(OUT, encoding='utf-8'))
        self.assertIsNone(result.get('error'))
        self.assertEqual(result['loaded']['xy'], [2094, 1408])  # native 8-dir approach, preserved
        self.assertEqual(result['loaded']['entry']['name'], 'L3_3_e_L3_1')
        self.assertEqual(result['loaded']['committed'], {
            'podstrekatel_povtor': 3.0, 'shantazhist_povtor': 3.0,
            'result': 0.0})
        self.assertTrue(result['loaded']['armed'])
        self.assertEqual(result['repeat_offer']['page'], 4714)
        self.assertEqual(result['repeat_offer']['keys'], [4456])
        self.assertEqual(result['closed']['page'], None)
        self.assertEqual(result['closed']['last_reply'], 4456)
        self.assertEqual(result['closed']['committed'], {
            'podstrekatel_povtor': 4.0, 'shantazhist_povtor': 3.0,
            'result': 0.0})
        self.assertFalse(result['closed']['armed'])
        self.assertTrue(result['document_unchanged'])
        self.assertEqual(result['result'], 'admitted')


if __name__ == '__main__':
    unittest.main()
