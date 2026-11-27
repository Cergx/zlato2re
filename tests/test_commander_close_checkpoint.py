"""C369: bounded post-7651 checkpoint codec from earned CLI-equivalent state."""
import json
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_checkpoint as pc  # noqa: E402
from placed_terminal import (PlacedTerminalSession,  # noqa: E402
                             PlacedSessionRefused)

PAID_PATH = ('runs/c255-acq-20261121T000948Z-13404-338000/'
             'c342-shots/c342-paid2.journey')
COMMANDS = [
    'travel l10_2 tg_exit_L10_2.scr',
    'exit-select tg_exit_L10_2_1.scr 426 472',
    'go L10_2_1.P251_King', 'open',
    'choose 1', 'choose 1', 'choose 2', 'choose 1',
    'choose 1', 'choose 2', 'choose 1', 'choose 1',
    'exit-go tg_exit_L21_2.scr',
    'exit-go tg_exit_L10_5.scr',
    'exit-go tg_exit_L10_1.scr',
    'go L10.P540_Turbernian_Commander', 'open', 'choose 2',
]


class TestCommanderCloseCheckpoint(unittest.TestCase):
    def _earned(self):
        session = PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(PAID_PATH)
        session.run(io.StringIO('\n'.join(COMMANDS) + '\n'), io.StringIO())
        self.assertEqual((session.walker.x, session.walker.y), (2454, 1186))
        self.assertEqual(session.committed, pc.COMMANDER_COMMITTED)
        self.assertEqual(len(session.quest_requests), 2)
        return session

    @staticmethod
    def _args(session):
        identity = dict(session.identity())
        identity['entry_point'] = dict(session.entry_point)
        identity['target'] = [session.entry_point['x'],
                              session.entry_point['y']]
        walker = {'level': session.level,
                  'target': list(identity['target']),
                  'start': list(session.walk_start),
                  'x': session.walker.x, 'y': session.walker.y, 'step': 12}
        items, sdb = session._owner_paks()
        blobs = session.paid_l10_resource_blobs(identity)
        return (identity, walker, items, sdb, blobs)

    def test_earned_boundary_round_trip(self):
        session = self._earned()
        identity, walker, items, sdb, blobs = self._args(session)
        payload = pc.encode_commander_close_checkpoint(
            identity, session.committed, session.hero_owner, walker,
            session.journey_walk_origin(), session.quest_requests, blobs,
            session.session_values(), session.owner_evaluation_digest(),
            items, sdb, session.script_owners)
        read = pc.read_commander_close_identity(payload)
        self.assertEqual(read['walker'], pc.COMMANDER_CLOSE_WALKER | {
            'level': 'l10_1', 'target': [14, 142]})
        decoded = pc.decode_commander_close_checkpoint(
            payload, identity, blobs, session.session_values(),
            session.owner_evaluation_digest(), items, sdb)
        self.assertEqual(decoded[0], session.committed)
        self.assertEqual(decoded[3], session.quest_requests)
        self.assertEqual(decoded[4], read['walker'])
        self.assertEqual(len(payload), 2333)

    def test_reordered_request_pair_is_refused(self):
        session = self._earned()
        identity, walker, items, sdb, blobs = self._args(session)
        payload = pc.encode_commander_close_checkpoint(
            identity, session.committed, session.hero_owner, walker,
            session.journey_walk_origin(), session.quest_requests, blobs,
            session.session_values(), session.owner_evaluation_digest(),
            items, sdb, session.script_owners)
        document = json.loads(payload)
        document['requests'].reverse()
        payload = json.dumps(document, sort_keys=True,
                             ensure_ascii=False).encode('utf-8')
        with self.assertRaises(pc.PlacedCheckpointError):
            pc.decode_commander_close_checkpoint(
                payload, identity, blobs, session.session_values(),
                session.owner_evaluation_digest(), items, sdb)


if __name__ == '__main__':
    unittest.main()
