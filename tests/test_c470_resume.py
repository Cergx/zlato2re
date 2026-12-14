"""C470: schema32 production and fresh resumed reverse travel."""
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
BAD31 = os.path.join(ROOT, 'runs', 'iteration2615-c469', 'pending-bad.journey')
OLD30 = os.path.join(ROOT, 'runs', 'iteration2610-c466', 'composed.journey')
SAVED = os.path.join(ROOT, 'runs', 'iteration2616-c470', 'closed-save.journey')
OUT = os.path.join(ROOT, 'runs', 'iteration2616-c470', 'fresh.json')


class C470CodecTest(unittest.TestCase):
    def test_schema32_and_legacy(self):
        c470_fixture.ensure_closed_save()
        payload = open(SAVED, 'rb').read()
        block = placed_checkpoint.read_p344_closed_identity(payload)
        self.assertEqual(block['identity']['target'], [110, 85])
        self.assertEqual(block['entry_point']['name'], 'L3_2_e_L3_1')
        self.assertEqual(block['walker'], {'x': 1254, 'y': 826, 'step': 12})
        broken = json.loads(payload)
        broken['committed']['podstrekatel_povtor'] = 3.0
        with self.assertRaisesRegex(
                placed_checkpoint.PlacedCheckpointError,
                'exact completed P344 map'):
            placed_checkpoint._p344_closed_document(
                json.dumps(broken).encode('utf-8'))
        self.assertIsNotNone(
            placed_checkpoint.read_l33_p333_continuation(
                open(PENDING, 'rb').read()))
        self.assertIsNone(
            placed_checkpoint.read_l33_p333_continuation(open(OLD30, 'rb').read()))


class C470ProducerTest(unittest.TestCase):
    def test_producer_saves_schema32(self):
        c470_fixture.skip_unless_operator_away(self)
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0',
                   ZLATO2RE_EXPECT_SESSION=json.load(open(os.path.join(ROOT, 'runs', 'opencode-control', 'owner.json'), encoding='utf-8'))['session_id'])
        # No pre-delete of SAVED: the child saves to a temp path and
        # atomically replaces the retained file, so consumers never
        # observe a missing checkpoint.
        out = os.path.join(ROOT, 'runs', 'iteration2616-c470', 'producer.json')
        child = subprocess.run(
            [sys.executable, os.path.join('tests', 'c469_resume_child.py'),
             PENDING, out, BAD31, OLD30], cwd=ROOT, env=env,
            capture_output=True, text=True, timeout=400)
        self.assertEqual(child.returncode, 0, child.stderr[-2000:])
        result = json.load(open(out, encoding='utf-8'))
        self.assertIsNone(result.get('error'))
        self.assertTrue(result['closed_save']['exists'])
        self.assertEqual(result['closed_save']['committed'], {
            'podstrekatel_povtor': 4.0, 'shantazhist_povtor': 3.0,
            'result': 0.0})
        payload = json.load(open(SAVED, encoding='utf-8'))
        self.assertEqual(payload['schema'], 32)
        self.assertEqual(payload['profile'],
                         'calculated-placed-closed-p344-l3-2-v1')


class C470ResumeTest(unittest.TestCase):
    def test_fresh_resume_reverse(self):
        c470_fixture.skip_unless_operator_away(self)
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0',
                   ZLATO2RE_EXPECT_SESSION=json.load(open(os.path.join(ROOT, 'runs', 'opencode-control', 'owner.json'), encoding='utf-8'))['session_id'])
        bad = os.path.join(ROOT, 'runs', 'iteration2616-c470',
                           'closed-bad.journey')
        payload = json.load(open(SAVED, encoding='utf-8'))
        payload['committed']['podstrekatel_povtor'] = 3.0
        with open(bad, 'w', encoding='utf-8') as stream:
            json.dump(payload, stream)
        before = hashlib.sha256(open(SAVED, 'rb').read()).hexdigest()
        child = subprocess.run(
            [sys.executable, os.path.join('tests', 'c470_resume_child.py'),
             SAVED, OUT, bad], cwd=ROOT, env=env, capture_output=True,
            text=True, timeout=300)
        self.assertEqual(child.returncode, 0, child.stderr[-2000:])
        result = json.load(open(OUT, encoding='utf-8'))
        self.assertIsNone(result.get('error'))
        self.assertEqual(result['loaded']['level'], 'l3_2')
        self.assertEqual(result['loaded']['target'], [110, 85])
        self.assertEqual(result['loaded']['xy'], [1254, 826])
        self.assertEqual(result['loaded']['entry']['name'], 'L3_2_e_L3_1')
        self.assertEqual(result['loaded']['committed'], {
            'podstrekatel_povtor': 4.0, 'shantazhist_povtor': 3.0,
            'result': 0.0})
        self.assertEqual(result['loaded']['owner'], None)
        self.assertEqual(result['loaded']['scripts'], {})
        self.assertEqual(result['loaded']['requests'], [])
        self.assertIsNone(result['loaded']['context'])
        self.assertFalse(result['loaded']['armed'])
        self.assertIn('schema32 committed state', result['bad_status'])
        self.assertEqual(result['arrived']['level'], 'l3_1')
        self.assertEqual(result['arrived']['entry']['name'], 'L3_1_e_L3_2')
        self.assertEqual([result['arrived']['entry'][k]
                          for k in ('x', 'y', 'direction')], [194, 64, 3])
        self.assertEqual(result['arrived']['committed'],
                         result['loaded']['committed'])
        self.assertNotEqual(result['step']['xy'], result['arrived']['xy'])
        self.assertEqual(result['step']['committed'], result['arrived']['committed'])
        self.assertTrue(result['no_dialogue'])
        self.assertTrue(result['document_unchanged'])
        self.assertEqual(result['result'], 'admitted')
        self.assertEqual(hashlib.sha256(open(SAVED, 'rb').read()).hexdigest(),
                         before)


if __name__ == '__main__':
    unittest.main()
