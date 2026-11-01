"""The RL_5 checkpoint boundary classifier shared by the Tk viewer and terminal.

The viewer (`replay/input_play.py:_rl5_checkpoint_reentry_kind`) and the
terminal (`replay/zemfira_terminal.py:_checkpoint_reentry_kind`) must admit
the same bounded close boundaries: the authored return, the party repeat
after 900 removal, and the post-reunion close at 15088. A divergence here
means a session saved in one consumer cannot be loaded in the other.
"""
import sys
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if os.path.join(ROOT, 'replay') not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, 'replay'))

from replay.input_play import _rl5_checkpoint_reentry_kind
from replay.zemfira_terminal import ZemfiraTerminalSession
from replay.party import POLICY_CODES

PERSON = 'L2_1.P143_Zemfira'
FLAG = 'HeroHasParty'
CODE0 = POLICY_CODES['CMD_ALLY_DO_NOT_FIGHT']
CODE1 = POLICY_CODES['CMD_ALLY_ALL_TARGET']


class Rl5CheckpointBoundaryTests(unittest.TestCase):
    def classify(self, members, overrides, code=CODE1, flags=None):
        if flags is None:
            flags = {} if code == CODE1 else {PERSON: 1}
        return _rl5_checkpoint_reentry_kind(
            members, overrides, {PERSON: code}, flags)

    def test_viewer_admits_reunion_with_and_without_party_flag(self):
        self.assertEqual(
            self.classify((PERSON,), {'L23_zevfira_povtor': 10.0}),
            'reunion')
        self.assertEqual(
            self.classify((PERSON,),
                          {'L23_zevfira_povtor': 10.0, FLAG: 2.0}),
            'reunion')

    def test_viewer_rejects_reunion_without_member_or_with_foreign_key(self):
        with self.assertRaises(ValueError):
            self.classify((), {'L23_zevfira_povtor': 10.0})
        with self.assertRaises(ValueError):
            self.classify((PERSON,), {'L23_zevfira_povtor': 10.0,
                                      'HeroHasParty': 1.0})
        with self.assertRaises(ValueError):
            self.classify((PERSON,), {'L23_zevfira_povtor': 10.0,
                                      'L23_IvlisHome_HelpIvlis': 16.0})

    def test_viewer_keeps_the_two_pre_reunion_boundaries(self):
        self.assertEqual(
            self.classify((PERSON,), {}, code=CODE1), 'authored_return')
        self.assertEqual(
            self.classify((), {'L23_zevfira_povtor': 4.0}, code=CODE1),
            'party_repeat')
        self.assertEqual(
            self.classify((), {'L23_zevfira_povtor': 4.0, FLAG: 2.0},
                          code=CODE1),
            'party_repeat')

    def test_viewer_and_terminal_classifiers_agree_on_all_boundaries(self):
        cases = (
            (((PERSON,), {}), 'authored_return'),
            (((), {'L23_zevfira_povtor': 4.0}), 'party_repeat'),
            (((), {'L23_zevfira_povtor': 4.0, FLAG: 2.0}), 'party_repeat'),
            (((PERSON,), {'L23_zevfira_povtor': 10.0}), 'reunion'),
            (((PERSON,), {'L23_zevfira_povtor': 10.0, FLAG: 2.0}), 'reunion'),
        )
        flags = {}
        for (members, overrides), expected in cases:
            viewer = _rl5_checkpoint_reentry_kind(
                members, overrides, {PERSON: CODE1}, flags)
            terminal = ZemfiraTerminalSession._checkpoint_reentry_kind(
                members, overrides, {PERSON: CODE1}, flags)
            self.assertEqual(viewer, expected)
            self.assertEqual(terminal, expected)


if __name__ == '__main__':
    unittest.main()
