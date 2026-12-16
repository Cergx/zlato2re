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

FIXTURE = os.path.join(ROOT, 'evidence', 'scenarios',
                       'native-l13-route-controls.json')
SETTLE_ANOMALY = {('run2', 'corner-trek-267-88'),
                  ('run2', 'door-trek-267-88')}
DIAGONAL_CONTROLS = {
    ('run1', 'exact-diagonal'), ('run2', 'exact-diagonal'),
    ('run1', 'diag-nw-back'), ('run2', 'corner-one-orth'),
    ('run2', 'corner-one-back'),
}


class NativeL13FixturesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(FIXTURE, encoding='utf-8') as f:
            cls.controls = json.load(f)['controls']
        cls.layer = DoorLayer('l1_3')
        cls.by_key = {(c['run'], c['label']): c for c in cls.controls}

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
        # Native hero occupied (255,90) and (251,93) although the MHDR
        # static bit marks them blocked (2 of 71 distinct sampled cells;
        # identity alignment beats every shift/transpose). Port planner
        # detours around them; endpoints still agree. Pinned explicitly
        # so the MHDR incompleteness cannot silently grow.
        occupied = set()
        for c in self.controls:
            for t in (c['native_trajectory'] or []):
                occupied.add(tuple(t))
            if c['native_settled']:
                occupied.add(tuple(c['native_settled']))
        violations = {cell for cell in occupied
                      if self.layer.blocked(*cell)}
        self.assertEqual(violations, {(255, 90), (251, 93)})

    def test_diagonal_single_steps_native_and_port(self):
        for key in DIAGONAL_CONTROLS:
            c = self.by_key[key]
            self.assertEqual(c['native_status'], 'accepted', key)
            self.assertEqual(c['native_trajectory'],
                             [c['start'], c['dest']], key)
            dx = c['dest'][0] - c['start'][0]
            dy = c['dest'][1] - c['start'][1]
            self.assertEqual((abs(dx), abs(dy)), (1, 1), key)
            self.assertEqual(c['port']['raw_cells'],
                             [c['start'], c['dest']], key)
            self.assertEqual(c['port']['port_steps'], 1, key)

    def test_blocked_destination_rejected_both(self):
        for key in (('run1', 'unreachable-blocked'),
                    ('run2', 'unreachable-blocked'),
                    ('run1', 'diag-se')):
            c = self.by_key[key]
            self.assertEqual(c['native_status'],
                             'rejected_no_destination', key)
            self.assertFalse(c['port']['found'], key)
            self.assertTrue(self.layer.blocked(*c['dest']), key)

    def test_npc_click_is_talk_not_move(self):
        c = self.by_key[('run1', 'npc-kotar-click')]
        self.assertEqual(c['native_status'], 'rejected_no_destination')
        self.assertEqual(c['native_settled'], c['start'])
        # Port move-planner (occupant admitted) would walk there; native
        # opened dialogue instead (run1 save-menu.png shows the page).
        self.assertTrue(c['port']['found'])

    def test_run1_post_dialogue_controls_excluded(self):
        blocked = [c for c in self.controls if self._dialogue_blocked(c)]
        self.assertGreaterEqual(len(blocked), 3)
        for c in blocked:
            self.assertEqual(c['native_status'],
                             'rejected_no_destination', c['label'])


if __name__ == '__main__':
    unittest.main()
