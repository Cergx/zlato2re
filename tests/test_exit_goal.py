"""RE-C248: bounded source-exit goal derivation and refusal."""
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

from replay.placed_terminal import (PlacedTerminalSession,  # noqa: E402
                                    PlacedSessionRefused)
from tests.test_farewell_walk_checkpoint import FROZEN_KEYS, frozen  # noqa: E402
from travel import exit_source_goal, native_trigger_domain  # noqa: E402


class TestExitGoal(unittest.TestCase):

    def test_exact_l1_3_source_goal_and_port_footprint_blocker(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        goal = exit_source_goal(session.levels, 'l1_3', 'tg_exit_L1_2.scr')
        self.assertEqual(goal, {
            'script_name': 'tg_exit_L1_2.scr', 'position': [-1, 2933],
            'cell': [0, 326], 'map_size': [4176, 3132],
            'coordinate_source': 'SEF transition resource + BLK_TDSC',
            'extent': 'unbound; stored position only, no native radius'})
        self.assertTrue(session.walker.blocked(6, 2938))
        self.assertFalse(session.walker.blocked(*session.walk_start))
        self.assertEqual(session.walk_plan('L1_3.P1_Kotar')['steps'], 0)
        before = frozen(session)
        with self.assertRaisesRegex(
                PlacedSessionRefused,
                r'source exit goal cell \(0, 326\) \(stored \[-1, 2933\]\) is '
                r'blocked under the port footprint'):
            session.walk_exit_plan('tg_exit_L1_2.scr')
        self.assertEqual(set(before), FROZEN_KEYS)
        self.assertEqual(frozen(session), before)
        self.assertEqual(session.level, 'l1_3')

    def test_native_trigger_domain_is_cursor_mask_not_player_footprint(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        domain = native_trigger_domain(
            session.levels, 'l1_3', 'tg_exit_L1_2.scr')
        self.assertEqual(domain['asset_index'], 11)
        self.assertEqual(domain['stored_origin'], [-1, 2933])
        self.assertEqual(domain['rectangle'], [-1, 2933, 72, 97])
        self.assertEqual(domain['mask_size'], [72, 97])
        self.assertEqual(domain['fill_index'], 0)
        self.assertEqual(domain['active_pixels'], 4565)
        self.assertEqual(domain['active_bbox'], [0, 2935, 69, 3027])
        self.assertEqual(domain['point_space'], 'client-map-pixel')
        # Native activation consumes a mouse-derived map pixel through the
        # strict interior + mask predicate. Every active domain pixel is
        # blocked for the port Player footprint, so no movement endpoint is
        # substituted or snapped.
        for x in range(domain['active_bbox'][0], domain['active_bbox'][2] + 1):
            for y in range(domain['active_bbox'][1], domain['active_bbox'][3] + 1):
                if session.walker.blocked(x, y):
                    continue
                self.fail('active-domain pixel %d,%d is passable' % (x, y))
        self.assertTrue(session.walker.blocked(6, 2938))

    def test_ordinary_exit_go_refuses_without_handoff_or_partial_install(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.walk_open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        before = frozen(session)
        after = {}
        out = io.StringIO()

        class Driver:
            stage = 0

            def readline(self):
                if self.stage == 0:
                    self.stage = 1
                    return 'exit-go tg_exit_L1_2.scr\n'
                if self.stage == 1:
                    after['state'] = frozen(session)
                    self.stage = 2
                    return 'travel l1_2 tg_exit_L1_2.scr\n'
                assert 'Travelled to l1_2 entry=L1_2_e_L1_3 x=309 y=51' in \
                    out.getvalue()
                self.stage = 3
                return 'quit\n'

        code = session.run(stdin=Driver(), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn('Refused: source exit goal cell (0, 326) (stored '
                      '[-1, 2933]) is blocked under the port footprint; no '
                      'source approach or handoff; state unchanged.', text)
        self.assertEqual(set(after['state']), FROZEN_KEYS)
        self.assertEqual(after['state'], before)
        self.assertEqual(session.level, 'l1_2')
        self.assertEqual(session.entry_point['name'], 'L1_2_e_L1_3')
        self.assertEqual(len(session.quest_requests), 2)
        self.assertEqual(len(session.calculated_diary.roots), 1)
        self.assertEqual(
            [(item.kind, item.item_reference, item.amount)
             for item in session.hero_owner.current_owner.items],
            [(18, 812, 1000), (25, 1019, 1)])


if __name__ == '__main__':
    unittest.main()
