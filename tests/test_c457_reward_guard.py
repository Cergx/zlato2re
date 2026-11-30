"""C457: bind the authored Commander reward and discriminate the guard."""
import hashlib
import io
import json
import os
import sys
import unittest
import unittest.mock
CANDIDATE = {'phrase_key': 8390, 'dialogue_member':
             'scripts\\dialogs\\l10_1\\'
             'l10.p540_turbernian_commander.d540.age.cs'}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay'), os.path.join(ROOT, 'tests')):
    if path not in sys.path:
        sys.path.insert(0, path)

from test_post_8390_checkpoint import PAID_PATH, ROUTE  # noqa: E402
from placed_terminal import PlacedTerminalSession  # noqa: E402
from placed_session import PlacedSession  # noqa: E402

SECOND = ('runs/iteration2585-c456/branch7634-writer/'
          'saved-as-second.journey')
MEMBER = r'scripts\dialogs\l10_1\l10.p540_turbernian_commander.d540.age.cs'
EXPECTED = ({'command_id': 83886084, 'person': 'Hero',
             'reference': 'SWR_1_02_1', 'amount': 1.0,
             'direction': 'in'},)


def _owner_rows(owner):
    return sorted((item.item_reference, item.amount)
                  for item in owner.current_owner.items)


class TestC457RewardGuard(unittest.TestCase):
    def test_bound_authored_reward_tuple(self):
        captured = []
        original = PlacedSession._owners_after_item_commands

        def capture(self, candidate):
            if candidate.get('item_commands'):
                captured.append((self.view.get('dialogue_member'),
                                 tuple(candidate['item_commands']),
                                 hashlib.sha256(self.scripts.read(
                                     self.view['dialogue_member'])).hexdigest()))
            return original(self, candidate)

        session = PlacedTerminalSession('l10_1', (210, 125), allow_tk=True)
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(PAID_PATH)
        with unittest.mock.patch.object(PlacedSession,
                                        '_owners_after_item_commands', capture):
            session.run(io.StringIO('\n'.join(ROUTE + ['choose 2', 'quit'])
                                    + '\n'), io.StringIO())
        self.assertEqual(len(captured), 1)
        member, commands, digest = captured[0]
        self.assertEqual(member, MEMBER)
        self.assertEqual(commands, EXPECTED)
        self.assertEqual(digest,
                         '84abe1c3af09de0fbbe529d3976a6dd5ebd156a382f6e23b877353c01ca402c8')

    def _resumed(self):
        session = PlacedTerminalSession('l10_1', (14, 142), allow_tk=True)
        session.walk_enable()
        session.walk_load_post_8390_position(os.path.join(ROOT, SECOND))
        return session

    def test_exact_reward_suppressed_but_unrelated_grants_survive(self):
        from inventory import technical_item_references
        session = self._resumed()
        before = _owner_rows(session.hero_owner)
        exact = session._owners_after_item_commands(
            {'item_commands': EXPECTED, **CANDIDATE})[0]
        self.assertEqual(_owner_rows(exact), before)

        mon = technical_item_references(session.sdb.read(
            r'sdb\items\tech_names.sdb'))['MON_1_0_1']
        unrelated = dict(EXPECTED[0], reference='MON_1_0_1')
        after = session._owners_after_item_commands(
            {'item_commands': (unrelated,), **CANDIDATE})[0]
        self.assertEqual(_owner_rows(after), sorted(
            [(ref, amount + (1 if ref == mon else 0))
             for ref, amount in before]))

        larger = dict(EXPECTED[0], amount=2.0)
        after_amount = session._owners_after_item_commands(
            {'item_commands': (larger,), **CANDIDATE})[0]
        self.assertEqual(_owner_rows(after_amount), sorted(
            [(ref, amount + (2 if ref == 532 else 0))
             for ref, amount in before]))


if __name__ == '__main__':
    unittest.main()
