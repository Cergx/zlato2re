"""Bounded L1_3 mover on the native-proven traversed domain (RE-C062)."""
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, 'replay'))
from l13_movement import L13Movement, PROVEN_CELLS, PROVEN_EDGES


def _run(m, limit_ms=120000, tick=53):
    now = 0
    while not m.settled and now < limit_ms:
        now += tick
        m.advance(now)
    return now


class TestL13Movement(unittest.TestCase):
    def test_proven_cells_traversed_natively(self):
        # Every cell/edge below was traversed by actor 22 in the 1262/1263
        # bounded slot0 runs; the domain is the proof, not a model.
        for cell in ((279, 71), (280, 71), (278, 71), (287, 80), (282, 76)):
            self.assertIn(cell, PROVEN_CELLS)

    def test_accepted_command_arrives_and_settles(self):
        m = L13Movement()
        self.assertTrue(m.command((280, 71), 0))
        self.assertEqual(m.destination, (280, 71))
        _run(m)
        self.assertTrue(m.settled)
        self.assertEqual(m.current_cell, (280, 71))
        self.assertEqual(m.controlled.world_position, (280 * 12 + 6, 71 * 9 + 4))
        self.assertEqual(m.velocity, (0.0, 0.0))

    def test_accepted_long_leg_arrives(self):
        m = L13Movement((287, 80))
        self.assertTrue(m.command((278, 71), 0))
        _run(m)
        self.assertTrue(m.settled)
        self.assertEqual(m.current_cell, (278, 71))

    def test_outside_domain_fails_closed_without_mutation(self):
        m = L13Movement()
        before = (m.current_cell, m.destination, m.settled,
                  m.controlled.world_position)
        self.assertFalse(m.command((0, 0), 0))
        self.assertIn('domain', m.route_error)
        self.assertFalse(m.command((287, 80), 0))
        self.assertIn('edge', m.route_error)
        self.assertEqual((m.current_cell, m.destination, m.settled,
                          m.controlled.world_position), before)

    def test_same_cell_command_is_noop_success(self):
        m = L13Movement()
        self.assertTrue(m.command((279, 71), 0))
        self.assertTrue(m.settled)

    def test_start_outside_domain_refused(self):
        with self.assertRaises(ValueError):
            L13Movement((0, 0))

    def test_advance_without_command_is_idle(self):
        m = L13Movement()
        self.assertFalse(m.advance(1000))
        self.assertTrue(m.settled)


if __name__ == '__main__':
    unittest.main()
