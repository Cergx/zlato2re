"""C384: bounded schema26 closed post-8390 Commander reward branches."""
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
    'exit-go tg_exit_L21_2.scr', 'exit-go tg_exit_L10_5.scr',
    'exit-go tg_exit_L10_1.scr',
    'go L10.P540_Turbernian_Commander', 'open', 'choose 2',
    'open', 'choose 2',
]


class TestPost8390Checkpoint(unittest.TestCase):
    def _earned(self, branch):
        choice = {7634: 1, 7635: 2}[branch]
        session = PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(PAID_PATH)
        session.run(io.StringIO(
            '\n'.join(ROUTE + ['choose %d' % choice]) + '\n'), io.StringIO())
        self.assertEqual(session.last_reply, branch)
        session.dismiss()
        self.assertIsNone(session.view)
        self.assertEqual(
            sorted((item.item_reference, item.amount)
                   for item in session.hero_owner.current_owner.items),
            [(532, 2), (812, 995)])
        return session

    def _args(self, session):
        identity = dict(session.identity())
        identity['entry_point'] = dict(session.entry_point)
        identity['target'] = [14, 142]
        origin = session.journey_walk_origin()
        walker = {'level': 'l10_1', 'target': [14, 142],
                  'start': list(origin['start']),
                  'x': session.walker.x, 'y': session.walker.y, 'step': 12}
        items, sdb = session._owner_paks()
        blobs = session.commander_reward_resource_blobs(identity)
        return identity, origin, walker, items, sdb, blobs

    def test_c384_both_branches_round_trip_and_schema25_refusal(self):
        for branch in pc.POST_8390_BRANCHES:
            with self.subTest(branch=branch):
                session = self._earned(branch)
                identity, origin, walker, items, sdb, blobs = self._args(
                    session)
                common = (session.committed, session.hero_owner,
                          walker, origin, session.quest_requests, blobs,
                          session.session_values(),
                          session.owner_evaluation_digest(), items, sdb)
                with self.assertRaisesRegex(pc.PlacedCheckpointError,
                                            'paid Hero owner'):
                    pc.encode_commander_close_checkpoint(
                        identity, *common,
                        script_owners=session.script_owners)
                payload = pc.encode_post_8390_checkpoint(
                    identity, branch, *common,
                    script_owners=session.script_owners)
                document = json.loads(payload)
                self.assertEqual(document['schema'], 26)
                self.assertEqual(document['profile'], pc.POST_8390_PROFILE)
                self.assertEqual(document['branch'], branch)
                self.assertEqual(document['boundary'], 'closed')
                self.assertEqual(
                    [(row['item_reference'], row['amount'])
                     for row in document['owner']['items']],
                    [(812, 995), (532, 2)])
                self.assertEqual(
                    pc.encode_post_8390_checkpoint(
                        identity, branch, *common,
                        script_owners=session.script_owners),
                    payload)
                self.assertEqual(
                    pc.read_post_8390_identity(payload)['branch'], branch)
                decoded = pc.decode_post_8390_checkpoint(
                    payload, identity, blobs, session.session_values(),
                    session.owner_evaluation_digest(), items, sdb)
                got_branch, committed, owner, ledger, requests, got_walker, \
                    got_origin = decoded
                self.assertEqual(got_branch, branch)
                self.assertEqual(committed, pc.COMMANDER_COMMITTED)
                self.assertEqual(owner, session.hero_owner)
                self.assertEqual(ledger, session.script_owners)
                self.assertEqual(requests, list(pc.PALACE_CAVE_REQUESTS))
                self.assertEqual((got_walker['x'], got_walker['y']),
                                 (2454, 1186))
                self.assertEqual(got_origin, origin)


if __name__ == '__main__':
    unittest.main()
