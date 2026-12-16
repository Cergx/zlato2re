"""Native L1_3 route-control fixtures vs port 8-dir planner.

Source: live original-game runs (disposable slot0, read-only actor
sampling) in runs/native-l13-diff-20261216/live-run{,2}; fixture data in
evidence/scenarios/native-l13-route-controls.json. These are INDEPENDENT
native observations on an ordinary level (not RL_5): destination
acceptance readback + sampled current_cell trajectories at 50-60 ms.

Agreement contract (no silent mismatches):
- accepted move  -> port find_path_to_dest (MHDR+door collision, SEF 3x3
  occupancy, footprint [(0,0)]) finds a route; settled == dest except the
  one documented premature-settle anomaly; every sampled trajectory step
  is king-adjacent (diagonals included) through unblocked cells.
- rejected with MHDR-blocked dest -> port finds no route.
- npc-kotar-click: native treats the click as TALK (dialogue opens, hero
  does not walk); port move-planner with the Kotar occupant admitted
  finds a route. Documented divergence of command semantics, asserted
  as-is. All later run1 controls were dialogue-blocked (not movement
  evidence) and are excluded from move agreement.
"""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from door_layer import DoorLayer  # noqa: E402
from placed_session import PlacedSessionRefused  # noqa: E402
from placed_terminal import PlacedTerminalSession  # noqa: E402
from pathfind import find_path_to_dest  # noqa: E402
from los import los_clear  # noqa: E402

FIXTURE = os.path.join(ROOT, 'evidence', 'scenarios',
                       'native-l13-route-controls.json')
# The fixture stores the port result captured during the native run but
# does not record the door_sklad state at that moment. These entries are
# the controls whose stored result is reproduced by exactly one state
# (derived 2026-12-16 from the stored raw path plus the documented native
# door narrative in this fixture; the state itself is NOT a native
# observation). Every other control's stored result is state-independent.
RECOMPUTE_DOOR_STATE = {
    ('run4', 'door-click'): 'closed',
    ('run4', 'pass-inside'): 'open',
    ('run4', 'door-click-close'): 'open',
    ('run4', 'exit-attempt-closed'): 'open',
    ('run5', 'inside-deep-first'): 'closed',
    ('run5', 'door-click'): 'closed',
    ('run5', 'inside-deep-second'): 'open',
    ('run5', 'corner-cut-1'): 'closed',
    ('run5', 'reenter-inside'): 'open',
    ('run5', 'door-click-close'): 'open',
    ('run5', 'exit-attempt'): 'closed',
    ('run5', 'door-click-open2'): 'closed',
    ('run5', 'exit-again'): 'closed',
    ('run11', 'exit-to-front'): 'open',
    ('run11', 'door-click-close'): 'open',
    ('run11', 'door-click-open'): 'open',
    ('run11', 'pass-inside-again'): 'open',
}
# Stored port entries that no current production call reproduces. Pinned
# with their measured reason so they cannot silently grow: same-cell
# plans take an early return (stored was a direct find_path_to_dest call),
# and three routes differ in equal-cost choice or step count from the
# stored call shape (the native side of those controls still agrees).
RECOMPUTE_BOUNDARIES = {
    ('run2', 'door-trek-247-97'):
        'start==dest: exact planner returns the start cell early',
    ('run4', 'door-front-direct2'):
        'start==dest: exact planner returns the start cell early',
    ('run2', 'corner-trek-267-88'):
        'stored route differs from current equal-cost choice',
    ('run2', 'corner-trek-257-89'):
        'stored route has 13 steps, current planner 14',
    ('run2', 'door-trek-273-81'):
        'stored route differs from current equal-cost choice',
}
SETTLE_ANOMALY = {('run2', 'corner-trek-267-88'),
                  ('run2', 'door-trek-267-88')}
# Door-interact clicks are command semantics, not move routes: the
# generic move-agreement sweep excludes them (asserted separately in
# test_door_mechanism). corner-cut-1's long trek is excluded for a
# different documented reason (SEF-stamp occupancy over-blocks a
# corridor the native hero walked; pinned in test_corner_cut).
MECHANISM_LABELS = {'inside-deep-first', 'exit-again',
                    'exit-attempt-closed', 'exit-to-front',
                    'corner-cut-1'}


def _is_mechanism(control):
    return (control['label'].startswith('door-')
            or control['label'] in MECHANISM_LABELS)
DIAGONAL_CONTROLS = {
    ('run1', 'exact-diagonal'), ('run2', 'exact-diagonal'),
    ('run1', 'diag-nw-back'), ('run2', 'corner-one-orth'),
    ('run2', 'corner-one-back'),
}


class NativeL13FixturesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(FIXTURE, encoding='utf-8') as f:
            cls.doc = json.load(f)
        cls.controls = cls.doc['controls']
        cls.layer = DoorLayer('l1_3')
        cls.by_key = {(c['run'], c['label']): c for c in cls.controls}
        cls.session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        cls.session.walk_enable()

    def _recompute(self, control, door_open):
        """Current production plan for one stored control's inputs."""
        session = self.session
        layer = session.walk_scene.door_layer
        layer.set_state('door_sklad', 1 if door_open else 0)
        walker = session.walker
        walker.x = control['start'][0] * 12 + 6
        walker.y = control['start'][1] * 9 + 4
        try:
            plan = session._walk_plan_goal_exact(
                tuple(control['dest']), 'recompute', None, walker.x, walker.y)
        except PlacedSessionRefused:
            return False, [], 0
        cells = [[plan['source'][0] // 12, plan['source'][1] // 9]]
        for dx, dy, count in plan['runs']:
            for _ in range(count):
                cells.append([cells[-1][0] + dx, cells[-1][1] + dy])
        return True, cells, plan['steps']

    def _route_shapes(self, control):
        """Current raw route vs the LOS-smoothed route the twin also returns.

        The placed terminal discards the smoothed list (los is not bound
        there); this measures whether the sampled native trajectory is
        better explained by the raw cells or by the smoothed waypoints
        actually interpolated cell by cell.
        """
        session = self.session
        layer = session.walk_scene.door_layer
        door_open = (RECOMPUTE_DOOR_STATE.get((control['run'],
                                              control['label'])) == 'open')
        layer.set_state('door_sklad', 1 if door_open else 0)
        try:
            walker = session.walker
            walker.x = control['start'][0] * 12 + 6
            walker.y = control['start'][1] * 9 + 4
            w, h = session._native_dims()
            occ_dict, _stamps = session._walk_occ()
            occ = [-1] * (w * h)
            for (x, y), sid in occ_dict.items():
                if 0 <= x < w and 0 <= y < h:
                    occ[y * w + x] = sid
            admitted = session._native_first_occupant(
                tuple(control['dest']), occ_dict)
            if admitted is None:
                admitted = -1
            footprint = list(session._FOOTPRINT_3X3)

            def collision(cx, cy):
                return walker.blocked(cx * 12 + 6, cy * 9 + 4)

            def los(a, b):
                return a == b or los_clear(
                    a, b, width=w, height=h, pass_grid=occ,
                    collision=collision, mgr_w=w, mgr_h=h,
                    footprint=footprint, blocked_id=admitted)
            found, smoothed, raw = find_path_to_dest(
                w, h, occ, collision, w, h, tuple(control['start']),
                tuple(control['dest']), footprint, blocked_id=admitted,
                los=los)
        finally:
            layer.set_state('door_sklad', 0)
        if not found:
            return None
        executed = [tuple(smoothed[0])]
        for a, b in zip(list(smoothed) + [tuple(control['dest'])],
                        list(smoothed)[1:] + [tuple(control['dest'])]):
            cx, cy = a
            while (cx, cy) != b:
                cx += max(-1, min(1, b[0] - cx))
                cy += max(-1, min(1, b[1] - cy))
                executed.append((cx, cy))
        return {tuple(c) for c in raw}, set(executed), len(smoothed)

    def test_stored_port_results_recomputed_by_current_planner(self):
        # Native observations stay the independent reference; the port
        # column is re-derived here by the current production planner
        # instead of trusting the JSON's snapshot of it.
        checked = 0
        for control in self.controls:
            key = (control['run'], control['label'])
            stored = (bool(control['port']['found']),
                      control['port'].get('raw_cells') or [],
                      control['port'].get('port_steps'))
            closed = self._recompute(control, False)
            opened = self._recompute(control, True)
            if key in RECOMPUTE_BOUNDARIES:
                self.assertNotIn(stored, (closed, opened), key)
                continue
            expected = RECOMPUTE_DOOR_STATE.get(key)
            if expected is None:
                self.assertEqual(closed, stored, key)
                self.assertEqual(opened, stored, key)
            else:
                match = opened if expected == 'open' else closed
                other = closed if expected == 'open' else opened
                self.assertEqual(match, stored, key)
                self.assertNotEqual(other, stored, key)
            checked += 1
        self.assertEqual(checked, len(self.controls) - len(RECOMPUTE_BOUNDARIES))

    def _dialogue_blocked(self, control):
        if control['run'] != 'run1':
            return False
        npc = self.by_key[('run1', 'npc-kotar-click')]
        idx = self.controls.index(control)
        return self.controls.index(npc) < idx

    def test_fixture_present_and_king_controls_exist(self):
        self.assertGreaterEqual(len(self.controls), 15)
        for key in DIAGONAL_CONTROLS:
            self.assertIn(key, self.by_key)

    def test_accepted_moves_agree_with_port(self):
        checked = 0
        for c in self.controls:
            if c['native_status'] != 'accepted':
                continue
            if _is_mechanism(c):
                continue
            if c.get('start') == c.get('dest'):
                continue  # trivial no-op clicks carry no route evidence
            self.assertTrue(c['port']['found'], c['label'])
            if (c['run'], c['label']) not in SETTLE_ANOMALY:
                self.assertEqual(c['native_settled'], c['dest'], c['label'])
            traj = c['native_trajectory'] or []
            self.assertGreaterEqual(len(traj), 2, c['label'])
            self.assertEqual(traj[0], c['start'], c['label'])
            for a, b in zip(traj, traj[1:]):
                self.assertLessEqual(abs(a[0] - b[0]), 1, (c['label'], a, b))
                self.assertLessEqual(abs(a[1] - b[1]), 1, (c['label'], a, b))
            checked += 1
        self.assertGreaterEqual(checked, 10)

    def test_mhdr_anomaly_cells_pinned(self):
        # Native hero occupied a few cells although the MHDR static bit
        # marks them blocked (5 of 184 distinct sampled non-door cells;
        # identity alignment beats every shift/transpose). Port planner
        # detours around them; endpoints still agree. Door CG cells
        # are excluded (occupied legitimately while the door is open).
        # Pinned explicitly so MHDR incompleteness cannot silently grow.
        occupied = set()
        for c in self.controls:
            if _is_mechanism(c):
                continue
            for t in (c['native_trajectory'] or []):
                occupied.add(tuple(t))
            if c['native_settled']:
                occupied.add(tuple(c['native_settled']))
        cg = self.layer.doors['door_sklad']['cg']
        violations = {cell for cell in occupied
                      if cell not in cg and self.layer.blocked(*cell)}
        self.assertEqual(violations, {(255, 90), (251, 93), (202, 160),
                                      (211, 141), (212, 140)})

    def test_diagonal_single_steps_native_and_port(self):
        for key in DIAGONAL_CONTROLS:
            c = self.by_key[key]
            self.assertEqual(c['native_status'], 'accepted', key)
            self.assertEqual(c['native_trajectory'],
                             [c['start'], c['dest']], key)
            dx = c['dest'][0] - c['start'][0]
            dy = c['dest'][1] - c['start'][1]
            self.assertEqual((abs(dx), abs(dy)), (1, 1), key)
            for door_open in (False, True):
                found, cells, steps = self._recompute(c, door_open)
                self.assertTrue(found, key)
                self.assertEqual(cells, [c['start'], c['dest']], key)
                self.assertEqual(steps, 1, key)

    def test_blocked_destination_rejected_both(self):
        for key in (('run1', 'unreachable-blocked'),
                    ('run2', 'unreachable-blocked'),
                    ('run1', 'diag-se')):
            c = self.by_key[key]
            self.assertEqual(c['native_status'],
                             'rejected_no_destination', key)
            self.assertTrue(self.layer.blocked(*c['dest']), key)
            for door_open in (False, True):
                found, cells, steps = self._recompute(c, door_open)
                self.assertFalse(found, key)
                self.assertEqual((cells, steps), ([], 0), key)

    def test_npc_click_is_talk_not_move(self):
        c = self.by_key[('run1', 'npc-kotar-click')]
        self.assertEqual(c['native_status'], 'rejected_no_destination')
        self.assertEqual(c['native_settled'], c['start'])
        # Port move-planner (occupant admitted) would walk there; native
        # opened dialogue instead (run1 save-menu.png shows the page).
        self.assertTrue(c['port']['found'])

    def test_corner_cut_both_orthogonals_blocked(self):
        # (179,155)->(180,156): destination free, BOTH orthogonal
        # neighbours MHDR-blocked. Native hero steps diagonally
        # directly (no corner rule); port raw route ends with the
        # same diagonal step.
        c = self.by_key[('run5', 'corner-cut-2')]
        self.assertEqual(c['native_status'], 'accepted')
        self.assertEqual(c['native_trajectory'], [[179, 155], [180, 156]])
        self.assertTrue(self.layer.blocked(180, 155))
        self.assertTrue(self.layer.blocked(179, 156))
        self.assertFalse(self.layer.blocked(180, 156))
        found, cells, _steps = self._recompute(c, False)
        self.assertTrue(found)
        self.assertEqual(cells[-2:], [[179, 155], [180, 156]])
        # Long trek into the corner: native accepted; port SEF-stamp
        # occupancy over-blocks some corridor (documented divergence,
        # endpoint still reached natively).
        c1 = self.by_key[('run5', 'corner-cut-1')]
        self.assertEqual(c1['native_status'], 'accepted')
        found, _cells, _steps = self._recompute(c1, False)
        self.assertFalse(found)

    def test_door_mechanism(self):
        # Approach alone does not open: dest registered, hero stays.
        c = self.by_key[('run5', 'inside-deep-first')]
        self.assertEqual(c['native_destination'], [260, 120])
        self.assertEqual(c['native_settled'], [253, 112])
        self.assertFalse(c['port']['found'])
        # Click the door cell: rejected as a move, hero steps to the
        # adjacent interaction cell (253,111); door toggles open.
        c = self.by_key[('run5', 'door-click')]
        self.assertEqual(c['native_status'], 'rejected_no_destination')
        self.assertEqual(c['native_settled'], [253, 111])
        # Next inside click passes through the doorway CG cells.
        c = self.by_key[('run5', 'inside-deep-second')]
        self.assertEqual(c['native_status'], 'accepted')
        self.assertEqual(c['native_settled'], [260, 120])
        traj = {tuple(t) for t in c['native_trajectory']}
        self.assertTrue(traj & self.layer.doors['door_sklad']['cg'])
        self.assertTrue(c['port']['found'])
        self.assertTrue({tuple(t) for t in c['port']['raw_cells']}
                        & self.layer.doors['door_sklad']['cg'])
        # Resume (run11): saved inside at (257,113) with door open;
        # clicking the front cell interacts (steps to (257,114),
        # toggles closed) instead of walking out, although the port
        # move-planner with the door open finds the exit route
        # (documented command-semantics divergence).
        c = self.by_key[('run11', 'exit-to-front')]
        self.assertEqual(c['native_status'], 'rejected_no_destination')
        self.assertEqual(c['native_settled'], [257, 114])
        self.assertTrue(c['port']['found'])
        # After re-open interact, clicking the doorway walks through.
        c = self.by_key[('run11', 'door-click-open')]
        self.assertEqual(c['native_status'], 'accepted')
        self.assertEqual(c['native_settled'], [254, 112])
        self.assertTrue(c['port']['found'])

    def test_combat_move_ap_debits_measured(self):
        # Slot1 RL_5 combat (BT_INFO flag=1; Space scan-hold entry):
        # diagonal step debits 1 AP (internal cost 14); a 17-transition
        # route (16E+1D, internal 174) debits 22 AP. Ordinary movement
        # on the same save debited 0. Internal 10/14 cost is therefore
        # NOT equal to AP by any established identity (ratio ~7.9,
        # rounding unresolved) -- pinned as measured, not fitted.
        combat = {c['label']: c
                  for c in self.doc['combat_controls']['controls']}
        diag = combat['combat-diagonal']
        self.assertEqual(diag['trajectory'], [[73, 81], [74, 82]])
        self.assertEqual(diag['internal_cost_10_14'], 14)
        self.assertEqual(diag['ap_debit'], 1)
        far = combat['combat-far-east']
        self.assertEqual(far['clicked'], [91, 81])
        self.assertEqual(far['native_destination'], [91, 81])
        self.assertEqual(far['transitions']['E'], 16)
        self.assertEqual(far['transitions']['diag'], 1)
        self.assertEqual(far['internal_cost_10_14'], 174)
        self.assertEqual(far['ap_debit'], 22)
        over = combat['combat-over-budget']
        self.assertEqual(over['clicked'], [61, 81])
        self.assertEqual(over['native_destination'], [80, 81])
        self.assertEqual(over['ap_before'], 15)
        self.assertEqual(over['ap_after_refresh'], 38)

    def test_native_trajectory_follows_raw_not_smoothed_route(self):
        # The placed terminal passes los=lambda a,b: True and executes the
        # raw cells. That is not a claim that the native engine never
        # smooths: it is the measured bound. Sampling at 50-60 ms cannot
        # prove trajectory equality, so compare set membership of the
        # sampled cells against both candidate shapes.
        raw_total = smooth_total = native_total = 0
        compared = 0
        for control in self.controls:
            traj = [tuple(t) for t in (control['native_trajectory'] or [])]
            if control['native_status'] != 'accepted' or len(traj) < 2:
                continue
            shapes = self._route_shapes(control)
            if shapes is None:
                continue
            raw, executed, _waypoints = shapes
            raw_hits = sum(1 for cell in traj if cell in raw)
            smooth_hits = sum(1 for cell in traj if cell in executed)
            key = (control['run'], control['label'])
            self.assertGreaterEqual(raw_hits, smooth_hits, key)
            if raw_hits == len(traj):
                # Fully covered by the raw route: the smoothed shape must
                # still fail to explain the observed samples.
                self.assertLess(smooth_hits, len(traj), key)
            raw_total += raw_hits
            smooth_total += smooth_hits
            native_total += len(traj)
            compared += 1
        self.assertGreaterEqual(compared, 15)
        # Aggregate pin (2026-12-16): raw explains every discriminating
        # control better; totals keep a regression from drifting silently.
        self.assertEqual((raw_total, smooth_total, native_total),
                         (233, 116, 532))

    def test_run1_post_dialogue_controls_excluded(self):
        blocked = [c for c in self.controls if self._dialogue_blocked(c)]
        self.assertGreaterEqual(len(blocked), 3)
        for c in blocked:
            self.assertEqual(c['native_status'],
                             'rejected_no_destination', c['label'])


if __name__ == '__main__':
    unittest.main()
