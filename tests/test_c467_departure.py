"""C467: fresh composed resume departs L3_3 after 4649 and preserves state."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c470_fixture
SAVED = os.path.join(ROOT, 'runs', 'iteration2610-c466', 'composed.journey')
OUT = os.path.join(ROOT, 'runs', 'iteration2612-c467', 'departure.json')


class C467DepartureTest(unittest.TestCase):
    def test_departure_after_4649(self):
        c470_fixture.skip_unless_operator_away(self)
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0',
                   ZLATO2RE_EXPECT_SESSION=json.load(open(os.path.join(ROOT, 'runs', 'opencode-control', 'owner.json'), encoding='utf-8'))['session_id'])
        child = subprocess.run(
            [sys.executable, os.path.join('tests', 'c467_departure_child.py'),
             SAVED, OUT],
            cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
        self.assertEqual(child.returncode, 0, child.stderr[-2000:])
        with open(OUT, encoding='utf-8') as stream:
            result = json.load(stream)
        self.assertEqual(result.get('error'), None)
        self.assertEqual(result['after_4649']['last_reply'], 4649)
        self.assertEqual(result['after_4649']['committed'], {
            'podstrekatel_povtor': 3.0, 'shantazhist_povtor': 3.0,
            'result': 0.0})
        self.assertIn('use Approach', result['take_refused'])
        self.assertEqual(result['fault']['level'], 'l3_3')
        self.assertEqual(result['arrived']['level'], 'l3_1')
        self.assertEqual(result['arrived']['entry']['name'], 'L3_1_e_L3_3')
        self.assertEqual([result['arrived']['entry'][key]
                          for key in ('x', 'y', 'direction')], [246, 179, 2])
        self.assertEqual(result['arrived']['committed'], {
            'podstrekatel_povtor': 3.0, 'shantazhist_povtor': 3.0,
            'result': 0.0})
        self.assertEqual(result['step']['committed'], result['arrived']['committed'])
        self.assertTrue(result['document_unchanged'])
        self.assertEqual(result['result'], 'admitted')


if __name__ == '__main__':
    unittest.main()
