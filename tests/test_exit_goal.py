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
from unittest.mock import patch

from travel import exit_source_goal, native_trigger_domain, entry_point  # noqa: E402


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
        # Stored cell (0,326) is admission-blocked; the PORT approach
        # rule plans to a free neighbor cell instead of refusing.
        plan = session.walk_exit_plan('tg_exit_L1_2.scr')
        self.assertIn('approach_cells', plan)
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        self.assertIn(endpoint_cell, plan['approach_cells'])
        # RE-C654 bound rule (2969 native feet entry + transition): the
        # ordinary walk goals a native-admission-free cell INSIDE the
        # trigger_11 mask, not the approach cell north of its frame.
        domain = native_trigger_domain(
            session.levels, 'l1_3', 'tg_exit_L1_2.scr')
        mask_cells = {(x // 12, y // 9) for x, y in domain['active_points']}
        self.assertIn(endpoint_cell, mask_cells)
        self.assertIn(endpoint_cell, plan['feet_entry_cells'])
        self.assertEqual(set(before), FROZEN_KEYS)
        self.assertEqual(frozen(session), before)
        self.assertEqual(session.level, 'l1_3')

    def test_exact_l1_2_trigger42_feet_goal_through_open_door(self):
        # RE-C659 (2976): trigger_42 mask cells sit behind the closed
        # door_durazky CG passage. Natively a door-point click
        # (3409,1289) opened the door (no transition), then on-foot
        # entry into active mask cell (290,153) fired the transition
        # to the packaged L1_2_8 entry (45,84). The ordinary walk for
        # this edge applies the opened-door state and goals a
        # native-free cell INSIDE the trigger_42 mask.
        session = PlacedTerminalSession(level='l1_2', target=(309, 51))
        ep = entry_point(session.levels, 'l1_2', 'L1_2_e_L1_3')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        before = frozen(session)
        plan = session.walk_exit_plan('tg_exit_L1_2_8.scr')
        self.assertIn('approach_cells', plan)
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        self.assertIn(endpoint_cell, plan['approach_cells'])
        domain = native_trigger_domain(
            session.levels, 'l1_2', 'tg_exit_L1_2_8.scr')
        self.assertEqual(domain['asset_index'], 42)
        mask_cells = {(x // 12, y // 9) for x, y in domain['active_points']}
        self.assertIn(endpoint_cell, mask_cells)
        self.assertIn(endpoint_cell, plan['feet_entry_cells'])
        self.assertEqual(set(before), FROZEN_KEYS)
        self.assertEqual(frozen(session), before)
        self.assertEqual(session.level, 'l1_2')

    def test_exact_l1_2_trigger39_feet_goal_through_open_door(self):
        # RE-C660 (2977): trigger_39 mask cells sit behind the closed
        # door_market CG passage (CG_market). Natively hover at the
        # asserted stand (2814,1642) no-fire, rep-click walk no
        # transition, feet click into active mask cell (235,180)
        # fired the transition to the packaged L1_2_4 entry (32,56)
        # under an owned continuous sampler. The ordinary walk for
        # this edge applies the opened-door state and goals a
        # native-free cell INSIDE the trigger_39 mask.
        session = PlacedTerminalSession(level='l1_2', target=(309, 51))
        ep = entry_point(session.levels, 'l1_2', 'L1_2_e_L1_3')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        before = frozen(session)
        plan = session.walk_exit_plan('tg_exit_L1_2_4.scr')
        self.assertIn('approach_cells', plan)
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        self.assertIn(endpoint_cell, plan['approach_cells'])
        domain = native_trigger_domain(
            session.levels, 'l1_2', 'tg_exit_L1_2_4.scr')
        self.assertEqual(domain['asset_index'], 39)
        mask_cells = {(x // 12, y // 9) for x, y in domain['active_points']}
        self.assertIn(endpoint_cell, mask_cells)
        self.assertIn(endpoint_cell, plan['feet_entry_cells'])
        self.assertEqual(set(before), FROZEN_KEYS)
        self.assertEqual(frozen(session), before)
        self.assertEqual(session.level, 'l1_2')

    def test_exact_l1_2_trigger51_feet_goal(self):
        # RE-C661 (2978): trigger_51 feet entry bound natively with
        # no door/CG precondition (none decoded) - hover at the
        # asserted stand (4014,2641) no-fire, rep-click walk through
        # active mask pixel (4000,2651) fired the transition to the
        # packaged L1_1 entry (36,60). The ordinary walk for this
        # edge goals a native-free cell INSIDE the trigger_51 mask.
        session = PlacedTerminalSession(level='l1_2', target=(309, 51))
        ep = entry_point(session.levels, 'l1_2', 'L1_2_e_L1_3')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        before = frozen(session)
        plan = session.walk_exit_plan('tg_exit_L1_1.scr')
        self.assertIn('approach_cells', plan)
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        self.assertIn(endpoint_cell, plan['approach_cells'])
        domain = native_trigger_domain(
            session.levels, 'l1_2', 'tg_exit_L1_1.scr')
        self.assertEqual(domain['asset_index'], 51)
        mask_cells = {(x // 12, y // 9) for x, y in domain['active_points']}
        self.assertIn(endpoint_cell, mask_cells)
        self.assertIn(endpoint_cell, plan['feet_entry_cells'])
        self.assertEqual(set(before), FROZEN_KEYS)
        self.assertEqual(frozen(session), before)
        self.assertEqual(session.level, 'l1_2')

    def test_exact_l1_2_trigger49_feet_goal_through_open_door(self):
        # RE-C662 (2979): trigger_49 mask cells sit behind the closed
        # door_kuzna CG passage (CG_kuzna). Natively hover at the
        # asserted stand (3150,2272) no-fire, closed-door feet
        # control no entry, rep/door-area clicks no transition, then
        # feet click into active mask cell (263,250) fired the
        # transition to the packaged L1_2_5 entry (49,64). The
        # ordinary walk for this edge applies the opened-door state
        # and goals a native-free cell INSIDE the trigger_49 mask.
        session = PlacedTerminalSession(level='l1_2', target=(309, 51))
        ep = entry_point(session.levels, 'l1_2', 'L1_2_e_L1_3')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        before = frozen(session)
        plan = session.walk_exit_plan('tg_exit_L1_2_5.scr')
        self.assertIn('approach_cells', plan)
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        self.assertIn(endpoint_cell, plan['approach_cells'])
        domain = native_trigger_domain(
            session.levels, 'l1_2', 'tg_exit_L1_2_5.scr')
        self.assertEqual(domain['asset_index'], 49)
        mask_cells = {(x // 12, y // 9) for x, y in domain['active_points']}
        self.assertIn(endpoint_cell, mask_cells)
        self.assertIn(endpoint_cell, plan['feet_entry_cells'])
        self.assertEqual(set(before), FROZEN_KEYS)
        self.assertEqual(frozen(session), before)
        self.assertEqual(session.level, 'l1_2')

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
        # blocked for the VOID Player footprint (sprite box over the void
        # surround), so no movement endpoint is substituted or snapped
        # under the old contract. Under the native center-cell admission
        # some mask pixels ARE passable (MHDR-free cells inside the mask
        # rectangle); exit-go still goals mask anchors explicitly.
        from scene_render import Player
        void_walker = Player(session.walk_scene, 0, 0)
        for x in range(domain['active_bbox'][0], domain['active_bbox'][2] + 1):
            for y in range(domain['active_bbox'][1], domain['active_bbox'][3] + 1):
                if void_walker.blocked(x, y):
                    continue
                self.fail('active-domain pixel %d,%d is passable' % (x, y))
        self.assertTrue(void_walker.blocked(6, 2938))
        self.assertTrue(any(
            not session.walker.blocked(x, y)
            for x in range(domain['active_bbox'][0],
                           domain['active_bbox'][2] + 1, 12)
            for y in range(domain['active_bbox'][1],
                           domain['active_bbox'][3] + 1, 9)))

    def test_ordinary_exit_go_drives_via_approach_and_handoffs(self):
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
                assert 'Exit handoff: L1_2 entry=L1_2_e_L1_3 x=309 y=51' in \
                    out.getvalue()
                self.stage = 2
                return 'quit\n'

        code = session.run(stdin=Driver(), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn('PORT approach source-position gate', text)
        self.assertEqual(session.level, 'l1_2')
        self.assertEqual(session.entry_point['name'], 'L1_2_e_L1_3')
        self.assertEqual(len(session.quest_requests), 2)
        self.assertEqual(len(session.calculated_diary.roots), 1)
        self.assertEqual(
            [(item.kind, item.item_reference, item.amount)
             for item in session.hero_owner.current_owner.items],
            [(18, 812, 1000), (25, 1019, 1)])


    def test_l25_2_feet_entry_goal_inside_t23_mask(self):
        # RE-C655 (2970): native feet entry into T23 mask cells fired
        # the transition (arrival grid (39,41) == packaged entry);
        # the ordinary walk must goal a native-free ACTIVE mask cell,
        # not the stored frame cell (162,399) with no active pixel.
        from travel import entry_point
        session = PlacedTerminalSession(level='l25_2', target=(309, 274))
        ep = entry_point(session.levels, 'l25_2', 'L25_2_e_L25_1')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        plan = session.walk_exit_plan('tg_exit_L25_1.scr')
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        domain = native_trigger_domain(
            session.levels, 'l25_2', 'tg_exit_L25_1.scr')
        self.assertEqual(domain['asset_index'], 23)
        mask_cells = {(x // 12, y // 9) for x, y in domain['active_points']}
        self.assertIn(endpoint_cell, mask_cells)
        self.assertIn(endpoint_cell, plan['feet_entry_cells'])
        self.assertIn(endpoint_cell, plan['approach_cells'])

    def test_l25_1_worldmap_hook_goals_t23_arrival_mask(self):
        # RE-C656 r2 (2972): the GM firing predicate stayed tied
        # (Step I shallow and Step II deep clicks from inside stands
        # did not fire; the 2971 single fire unreproduced) -> boundary
        # (d): the l25_1 allowance landed in 2971 is withdrawn; the
        # hook refuses L25_1 again (l10_1/trigger_3 only).
        from travel import entry_point
        session = PlacedTerminalSession(level='l25_1', target=(39, 41))
        ep = entry_point(session.levels, 'l25_1', 'L25_1_e_L25_2')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        with self.assertRaisesRegex(
                PlacedSessionRefused, 'exact bound GM level'):
            session.walk_globalmap_plan('tg_exit_GM.scr')

    def test_l25_1_reverse_feet_entry_goals_active_mask(self):
        # RE-C657 (2973): native feet entry into the trigger_1 active
        # mask fired the reverse transition to L25_2 entry (173,389);
        # the ordinary walk must goal a native-free ACTIVE mask cell,
        # not approach cell (32,39) which holds zero active pixels.
        from travel import entry_point
        session = PlacedTerminalSession(level='l25_1', target=(39, 41))
        ep = entry_point(session.levels, 'l25_1', 'L25_1_e_L25_2')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        plan = session.walk_exit_plan('tg_exit_L25_2.scr')
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        domain = native_trigger_domain(
            session.levels, 'l25_1', 'tg_exit_L25_2.scr')
        self.assertEqual(domain['asset_index'], 1)
        mask_cells = {(x // 12, y // 9) for x, y in domain['active_points']}
        self.assertIn(endpoint_cell, mask_cells)
        self.assertIn(endpoint_cell, plan['feet_entry_cells'])
        self.assertIn(endpoint_cell, plan['approach_cells'])

    def test_l1_2_reverse_feet_entry_goals_active_mask(self):
        # RE-C658 (2974): native feet entry into the trigger_57 active
        # mask fired the reverse transition to L1_3 entry (8,324);
        # the ordinary walk must goal a native-free ACTIVE mask cell,
        # not approach cell (310,44) which holds zero active pixels.
        from travel import entry_point
        session = PlacedTerminalSession(level='l1_2', target=(309, 51))
        ep = entry_point(session.levels, 'l1_2', 'L1_2_e_L1_3')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        plan = session.walk_exit_plan('tg_exit_L1_3.scr')
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        domain = native_trigger_domain(
            session.levels, 'l1_2', 'tg_exit_L1_3.scr')
        self.assertEqual(domain['asset_index'], 57)
        mask_cells = {(x // 12, y // 9) for x, y in domain['active_points']}
        self.assertIn(endpoint_cell, mask_cells)
        self.assertIn(endpoint_cell, plan['feet_entry_cells'])
        self.assertIn(endpoint_cell, plan['approach_cells'])

    def test_no_free_approach_cell_refuses_and_preserves_state(self):
        # Corpus-wide every blocked stored cell has a ring<=2 approach
        # cell (scan 2026-12-16: zero true refusal legs), so the
        # refusal branch is covered synthetically: an empty approach
        # candidate set must refuse with state unchanged. RE-C654:
        # emptiness now spans the feet-entry candidates too (all mask
        # centres blocked), so the refusal still triggers only when
        # no free cell exists anywhere.
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        before = frozen(session)
        original = session._exit_approach_candidates
        session._exit_approach_candidates = lambda *a, **k: ([], set())
        orig_blocked = session.walker.blocked
        session.walker.blocked = lambda x, y: True
        try:
            with self.assertRaisesRegex(
                    PlacedSessionRefused, 'no free approach cell'):
                session.walk_exit_plan('tg_exit_L1_2.scr')
        finally:
            session._exit_approach_candidates = original
            session.walker.blocked = orig_blocked
        self.assertEqual(frozen(session), before)
        self.assertEqual(session.level, 'l1_3')

    # RE-C664 corrective (2981): real door-state purity probes. The
    # shared frozen() helper has no door keys (local helper here, per
    # review correction - shared FROZEN_KEYS untouched).
    DOOR_EDGES = (
        ('tg_exit_L1_2_8.scr', 'door_durazky'),
        ('tg_exit_L1_2_4.scr', 'door_market'),
        ('tg_exit_L1_2_5.scr', 'door_kuzna'),
    )

    def _l1_2_session(self):
        session = PlacedTerminalSession(level='l1_2', target=(309, 51))
        ep = entry_point(session.levels, 'l1_2', 'L1_2_e_L1_3')
        session.resumed = True
        session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                               'direction': ep.direction}
        session.walk_enable()
        return session

    def _door_state(self, session, name):
        layer = getattr(session.walk_scene, 'door_layer', None)
        self.assertIsNotNone(layer)
        return layer.doors[name]['state']

    def test_exit_plan_is_pure_for_door_edges(self):
        for script, door in self.DOOR_EDGES:
            session = self._l1_2_session()
            self.assertEqual(self._door_state(session, door), 0)
            self.assertEqual(session._walker_doors_field(), {})
            before = frozen(session)
            plan = session.walk_exit_plan(script)
            self.assertEqual(plan.get('door_open'), door)
            self.assertEqual(self._door_state(session, door), 0)
            self.assertEqual(session._walker_doors_field(), {})
            self.assertEqual(frozen(session), before)
            plan2 = session.walk_exit_plan(script)
            self.assertEqual(plan2.get('door_open'), door)
            self.assertEqual(self._door_state(session, door), 0)

    def test_exit_plan_refusal_preserves_door_state(self):
        session = self._l1_2_session()
        self.assertEqual(self._door_state(session, 'door_durazky'), 0)
        session._exit_approach_candidates = lambda *a, **k: ([], set())
        orig_blocked = session.walker.blocked
        session.walker.blocked = lambda x, y: True
        try:
            with self.assertRaisesRegex(
                    PlacedSessionRefused, 'no free approach cell'):
                session.walk_exit_plan('tg_exit_L1_2_8.scr')
        finally:
            session.walker.blocked = orig_blocked
        self.assertEqual(self._door_state(session, 'door_durazky'), 0)
        self.assertEqual(session._walker_doors_field(), {})

    def test_walk_exit_go_all_eight_feet_routes_handoff(self):
        from travel import exits_from, load_exits
        routes = (
            ('l1_3', (284, 68), None, 'tg_exit_L1_2.scr'),
            ('l25_2', (309, 274), 'L25_2_e_L25_1', 'tg_exit_L25_1.scr'),
            ('l25_1', (39, 41), 'L25_1_e_L25_2', 'tg_exit_L25_2.scr'),
            ('l1_2', (309, 51), 'L1_2_e_L1_3', 'tg_exit_L1_3.scr'),
            ('l1_2', (309, 51), 'L1_2_e_L1_3', 'tg_exit_L1_2_8.scr'),
            ('l1_2', (309, 51), 'L1_2_e_L1_3', 'tg_exit_L1_2_4.scr'),
            ('l1_2', (309, 51), 'L1_2_e_L1_3', 'tg_exit_L1_1.scr'),
            ('l1_2', (309, 51), 'L1_2_e_L1_3', 'tg_exit_L1_2_5.scr'),
        )
        for level, target, token, script in routes:
            session = PlacedTerminalSession(level=level, target=target)
            if token:
                ep = entry_point(session.levels, level, token)
                session.resumed = True
                session.entry_point = {'name': ep.name, 'x': ep.x, 'y': ep.y,
                                       'direction': ep.direction}
            session.walk_enable()
            edge = next(e for e in exits_from(
                level, load_exits(session.levels)[0])
                if e.script_name == script)
            entry = session.walk_exit_go(script, io.StringIO())
            self.assertEqual(entry['name'], edge.entry)
            self.assertEqual(session.level, edge.target_level.casefold())
            self.assertEqual(session.entry_point['name'], edge.entry)

    def test_walk_exit_go_unsupported_refuses_before_walking(self):
        session = self._l1_2_session()
        pos_before = (session.walker.x, session.walker.y)
        with self.assertRaisesRegex(
                PlacedSessionRefused, 'exact admitted edges'):
            session.walk_exit_go('tg_exit_L1_2_3.scr', io.StringIO())
        self.assertEqual((session.walker.x, session.walker.y), pos_before)
        self.assertEqual(session.level, 'l1_2')
        self.assertEqual(session._walker_doors_field(), {})

    def test_blocked_mask_falls_back_to_approach_plan(self):
        session = self._l1_2_session()
        domain = native_trigger_domain(
            session.levels, 'l1_2', 'tg_exit_L1_3.scr')
        mask_centres = {(x // 12 * 12 + 6, y // 9 * 9 + 4)
                        for x, y in domain['active_points']}
        orig_blocked = session.walker.blocked
        session.walker.blocked = (
            lambda x, y: (x, y) in mask_centres or orig_blocked(x, y))
        try:
            plan = session.walk_exit_plan('tg_exit_L1_3.scr')
        finally:
            session.walker.blocked = orig_blocked
        self.assertNotIn('feet_entry_cells', plan)
        self.assertIn('approach_cells', plan)
        endpoint_cell = (plan['endpoint'][0] // 12, plan['endpoint'][1] // 9)
        self.assertIn(endpoint_cell, plan['approach_cells'])


class TestStrictReturnExitGo(unittest.TestCase):
    """RE-C666 r2 (2996): ordinary walk_exit_go returns from the
    natively captured interiors must reach an actual active mask
    pixel (strict tuple-selected rule); removing a tuple reverts
    that edge to the generic stored-goal walk with inactive
    endpoints; interior 6 stays generic PORT_ONLY."""

    CASES = {
        '10': (5, (203, 313), (2442, 2821)),
        '1': (4, (101, 68), (1218, 616)),
        '2': (0, (89, 196), (1074, 1768)),
    }

    def _round_trip(self, tail):
        session = PlacedTerminalSession(level='l1_2', target=(309, 51))
        ep = entry_point(session.levels, 'l1_2', 'L1_2_e_L1_3')
        session.resumed = True
        session.entry_point = dict(name=ep.name, x=ep.x, y=ep.y,
                                   direction=ep.direction)
        session.walk_enable()
        session.walk_exit_go('tg_exit_L1_2_' + tail + '.scr',
                             io.StringIO())
        self.assertEqual(session.level, 'l1_2_' + tail)
        points = [(session.walker.x, session.walker.y)]
        original = session.walk_run

        def trace(dx, dy, count):
            result = original(dx, dy, count)
            points.append((session.walker.x, session.walker.y))
            return result

        mask = set(native_trigger_domain(
            session.levels, session.level,
            'tg_exit_L1_2.scr')['active_points'])
        stream = io.StringIO()
        with patch.object(session, 'walk_run', trace):
            session.walk_exit_go('tg_exit_L1_2.scr', stream)
        return session, points, mask, stream.getvalue()

    def test_strict_returns_hit_active_and_arrive_native(self):
        for tail, (asset, cell, pos) in self.CASES.items():
            with self.subTest(tail=tail):
                session, points, mask, out = self._round_trip(tail)
                domain = native_trigger_domain(
                    session.levels, 'l1_2_' + tail, 'tg_exit_L1_2.scr')
                self.assertEqual(domain['asset_index'], asset)
                self.assertIn(points[-1], mask)
                self.assertGreater(
                    sum(p in mask for p in points), 0)
                self.assertIn('mask=hit', out)
                self.assertEqual(session.level, 'l1_2')
                self.assertEqual((session.walker.x, session.walker.y), pos)
                self.assertEqual(
                    (session.walker.x // 12, session.walker.y // 9), cell)

    def test_removing_tuple_loses_strict_departure(self):
        from replay import placed_terminal as terminal
        full = terminal.WALK_EDGE_DESTINATIONS
        for tail in self.CASES:
            with self.subTest(tail=tail):
                removed = {('l1_2_' + tail, 'tg_exit_L1_2.scr', 'l1_2')}
                with patch.object(terminal, 'WALK_EDGE_DESTINATIONS',
                                  set(full) - removed):
                    session, points, mask, _out = self._round_trip(tail)
                self.assertEqual(sum(p in mask for p in points), 0)
                self.assertNotIn(points[-1], mask)
                self.assertEqual(session.level, 'l1_2')

    def test_interior6_stays_generic_port_only(self):
        session, points, mask, _out = self._round_trip('6')
        self.assertEqual(points[-1], (954, 688))
        self.assertNotIn(points[-1], mask)
        self.assertEqual(session.level, 'l1_2')
        self.assertEqual((session.walker.x, session.walker.y), (1482, 2650))


if __name__ == '__main__':
    unittest.main()
