"""C383: bounded schema27 post-second-audience palace-cave checkpoint codec."""
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_checkpoint as pc  # noqa: E402
from placed_terminal import PlacedTerminalSession  # noqa: E402

PAID_PATH = ('runs/c255-acq-20261121T000948Z-13404-338000/'
             'c342-shots/c342-paid2.journey')
ROUTE = [
    'travel l10_2 tg_exit_L10_2.scr',
    'exit-select tg_exit_L10_2_1.scr 426 472',
    'go L10_2_1.P251_King', 'open',
    'choose 1', 'choose 1', 'choose 2', 'choose 1',
    'choose 1', 'choose 2', 'choose 1', 'choose 1',
    'open', 'choose 1', 'choose 1', 'open', 'choose 2',
    'exit-go tg_exit_L21_2.scr', 'walk 0 1',
]


class TestPostAudienceCheckpoint(unittest.TestCase):
    def _earned(self):
        session = PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(PAID_PATH)
        session.run(io.StringIO('\n'.join(ROUTE) + '\n'), io.StringIO())
        self.assertEqual(session.level, 'l21_2')
        self.assertEqual(tuple(session.target), (325, 322))
        self.assertEqual(session.entry_point['name'], 'L21_2_e_L10_2_1')
        self.assertEqual((session.walker.x, session.walker.y), (3906, 2914))
        self.assertEqual(len(session.quest_requests), 2)
        return session

    def _args(self, session):
        identity = dict(session.identity())
        identity['target'] = [325, 322]
        identity['entry_point'] = dict(session.entry_point)
        origin = session.journey_walk_origin()
        walker = {'level': 'l21_2', 'target': [325, 322],
                  'start': list(origin['start']),
                  'x': session.walker.x, 'y': session.walker.y, 'step': 12}
        items, sdb = session._owner_paks()
        blobs = session.journey_walk_resource_blobs(identity)
        blobs.update(session.cave_return_paid_resource_blobs())
        return (identity, origin, walker, items, sdb, blobs)

    def test_c383_schema27_round_trip_and_schema23_refusal(self):
        session = self._earned()
        self.assertEqual(session.committed, pc.POST_AUDIENCE_COMMITTED)
        identity, origin, walker, items, sdb, blobs = self._args(session)
        common = (identity, session.committed, session.hero_owner, walker,
                  origin, session.quest_requests, blobs,
                  session.session_values(), session.owner_evaluation_digest(),
                  items, sdb)
        with self.assertRaisesRegex(pc.PlacedCheckpointError,
                                    'palace cave committed state'):
            pc.encode_palace_cave_walk_checkpoint(*common)
        payload = pc.encode_post_audience_checkpoint(
            *common, script_owners=session.script_owners)
        document = json.loads(payload)
        self.assertEqual(document['schema'], 27)
        self.assertEqual(document['profile'], pc.POST_AUDIENCE_PROFILE)
        self.assertEqual(document['boundary'], 'closed')
        self.assertEqual(document['committed'], pc.POST_AUDIENCE_COMMITTED)
        self.assertEqual(document['walker']['x'], 3906)
        self.assertEqual(document['walker']['y'], 2914)
        self.assertEqual(document['requests'], list(pc.PALACE_CAVE_REQUESTS))
        self.assertNotIn('LastAnswer', json.dumps(document))
        self.assertEqual(
            pc.encode_post_audience_checkpoint(
                *common, script_owners=session.script_owners),
            payload)
        self.assertEqual(
            pc.read_post_audience_identity(payload)['walker']['x'], 3906)
        decoded = pc.decode_post_audience_checkpoint(
            payload, identity, blobs, session.session_values(),
            session.owner_evaluation_digest(), items, sdb)
        committed, owner, script_owners, requests, got_walker, got_origin = (
            decoded)
        self.assertEqual(owner, session.hero_owner)
        self.assertEqual(script_owners, session.script_owners)
        self.assertEqual(requests, list(pc.PALACE_CAVE_REQUESTS))
        self.assertEqual((got_walker['x'], got_walker['y']), (3906, 2914))
        self.assertEqual(got_origin, origin)


    def test_c383_ordinary_save_held_and_fresh_resume_continuation(self):
        import hashlib
        import json as json_module
        import subprocess

        out_dir = os.path.join(ROOT, 'runs', 'iteration2364-c383')
        os.makedirs(out_dir, exist_ok=True)
        saved = os.path.join(out_dir, 'ordinary.journey')

        def run(checkpoint, commands):
            return subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', checkpoint],
                cwd=ROOT, input='\n'.join(commands) + '\n',
                capture_output=True, text=True, timeout=300)

        producer = run(PAID_PATH, ROUTE + ['save ' + saved, 'quit'])
        self.assertEqual(producer.returncode, 0, producer.stderr)
        self.assertNotIn('Refused:', producer.stdout)
        with open(saved, 'rb') as stream:
            payload = stream.read()
        document = json_module.loads(payload)
        self.assertEqual(document['profile'], pc.POST_AUDIENCE_PROFILE)
        self.assertEqual((document['walker']['x'], document['walker']['y']),
                         (3906, 2914))
        saved_hash = hashlib.sha256(payload).hexdigest()

        continuation = [
            'inspect', 'exit-go tg_exit_L10_5.scr',
            'exit-select tg_exit_L10_1.scr 1138 1179',
            'go L10.P540_Turbernian_Commander', 'open', 'choose 2',
            'inspect', 'quit',
        ]
        fresh = run(saved, continuation)
        self.assertEqual(fresh.returncode, 0, fresh.stderr)
        self.assertNotIn('Refused:', fresh.stdout)
        self.assertIn('Page 7649 (L10.P540_Turbernian_Commander)', fresh.stdout)
        self.assertIn('Choice 2 -> reply 7651.', fresh.stdout)
        self.assertIn('committed L12_Colonel_povtor=1.', fresh.stdout)
        fresh_rows = [json_module.loads(line[line.index('{"identity"'):])
                      for line in fresh.stdout.splitlines()
                      if '{"identity"' in line]
        final = fresh_rows[-1]
        self.assertEqual(final['committed_overrides'],
                         {**pc.POST_AUDIENCE_COMMITTED,
                          'L12_Colonel_povtor': 1.0})
        self.assertEqual(final['quest_requests'],
                         list(pc.PALACE_CAVE_REQUESTS))
        self.assertEqual(
            [(item['item_reference'], item['amount'])
             for item in final['current_owner']['items']],
            [(812, 995), (532, 1)])

        held = run(PAID_PATH, ROUTE[:-1] + [
            'walk 0 -1', 'load ' + saved, 'inspect', 'quit'])
        self.assertEqual(held.returncode, 0, held.stderr)
        self.assertNotIn('Refused:', held.stdout)
        held_rows = [json_module.loads(line[line.index('{"identity"'):])
                     for line in held.stdout.splitlines()
                     if '{"identity"' in line]
        restored = held_rows[-1]
        self.assertEqual((restored['walker']['x'], restored['walker']['y']),
                         (3906, 2914))
        self.assertEqual(restored['committed_overrides'],
                         pc.POST_AUDIENCE_COMMITTED)
        self.assertEqual(restored['quest_requests'],
                         list(pc.PALACE_CAVE_REQUESTS))
        with open(saved, 'rb') as stream:
            self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                             saved_hash)

    def test_c383_document_mutations_refuse_and_preserve_valid_document(self):
        import copy
        import json as json_module

        session = self._earned()
        identity, _, walker, items, sdb, blobs = self._args(session)
        payload = pc.encode_post_audience_checkpoint(
            identity, session.committed, session.hero_owner, walker,
            session.journey_walk_origin(), session.quest_requests, blobs,
            session.session_values(), session.owner_evaluation_digest(),
            items, sdb, script_owners=session.script_owners)
        original = json_module.loads(payload)

        def refuse(label, change):
            bad = copy.deepcopy(original)
            change(bad)
            with self.assertRaises(pc.PlacedCheckpointError, msg=label):
                pc.decode_post_audience_checkpoint(
                    json_module.dumps(bad, sort_keys=True,
                                      ensure_ascii=False).encode('utf-8'),
                    identity, blobs, session.session_values(),
                    session.owner_evaluation_digest(), items, sdb)

        refuse('altered L11', lambda doc: doc['committed'].update(
            {'L11_Turbern_King_povtor': 1.0}))
        refuse('reordered requests', lambda doc: doc['requests'].reverse())
        refuse('wrong owner', lambda doc: next(
            row for row in doc['owner']['items']
            if row['item_reference'] == 812).update({'amount': 994}))
        refuse('wrong entry', lambda doc: doc['identity']['entry_point'].update(
            {'name': 'L21_2_e_L10_2'}))
        self.assertEqual(pc.decode_post_audience_checkpoint(
            payload, identity, blobs, session.session_values(),
            session.owner_evaluation_digest(), items, sdb)[0],
            pc.POST_AUDIENCE_COMMITTED)

if __name__ == '__main__':
    unittest.main()
