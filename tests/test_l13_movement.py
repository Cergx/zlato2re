"""Sampled-adjacency L1_3 mover with admitted command pairings (RE-C062 r2)."""
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, 'replay'))
from l13_movement import (ADMITTED_EDGES, L13Movement, PROVEN_CELLS,
                          PROVEN_EDGES, SAMPLED_EDGES)


def _run(m, limit_ms=120000, tick=53):
    now = 0
    while not m.settled and now < limit_ms:
        now += tick
        m.advance(now)
    return now


class TestL13Movement(unittest.TestCase):
    def test_sampled_edges_are_adjacent_traversals(self):
        # 22 directed legs from consecutive distinct native samples (1262/1263
        # plus 1270 rally-continuation transit and commanded returns); every
        # leg is 8-neighborhood adjacent.
        self.assertEqual(len(SAMPLED_EDGES), 22)
        for src, dst in SAMPLED_EDGES:
            self.assertLessEqual(abs(src[0] - dst[0]), 1)
            self.assertLessEqual(abs(src[1] - dst[1]), 1)
            self.assertNotEqual(src, dst)

    def test_admitted_edges_are_explicitly_labelled(self):
        # Only two commanded pairings with observed destination acceptance;
        # reverse legs and commanded-but-unrouted pairs are NOT admitted.
        self.assertEqual(ADMITTED_EDGES,
                         frozenset({((279, 71), (280, 71)),
                                    ((287, 80), (278, 71))}))
        self.assertEqual(PROVEN_EDGES, SAMPLED_EDGES | ADMITTED_EDGES)

    def test_pruned_pairs_fail_closed(self):
        m = L13Movement()
        # Commanded but never routed natively (dialogue-blocked in 1262).
        self.assertFalse(m.command((279, 72), 0))
        self.assertIn('edge', m.route_error)
        # Reverse legs were never sampled in that direction.
        back = L13Movement((280, 71))
        self.assertFalse(back.command((279, 71), 0))
        self.assertIn('edge', back.route_error)
        self.assertTrue(back.settled)

    def test_proven_cells_are_sampled_or_admitted_entries(self):
        for cell in ((282, 76), (287, 80), (278, 71), (280, 72)):
            self.assertIn(cell, PROVEN_CELLS)
        for cell in ((279, 71), (280, 71)):
            self.assertIn(cell, PROVEN_CELLS)
        for cell in ((291, 86), (294, 89), (293, 89), (292, 89)):
            self.assertIn(cell, PROVEN_CELLS)

    def test_extension_chain_is_connected(self):
        # The 1270 rally-continuation chain links without gaps from (291,86).
        chain = [(291, 86), (292, 86), (292, 87), (293, 88), (294, 88),
                 (294, 89), (293, 89), (292, 89)]
        for src, dst in zip(chain, chain[1:]):
            self.assertIn((src, dst), SAMPLED_EDGES)

    def test_return_legs_are_commanded_and_accepted(self):
        m = L13Movement((294, 89))
        self.assertTrue(m.command((293, 89), 0))
        m2 = L13Movement((293, 89))
        self.assertTrue(m2.command((292, 89), 0))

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
