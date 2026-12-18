"""Tests for tools/wear_frame_order_probe.py.

Pure decision-rule tests plus one data-backed check of the save fixture.
The frame sweep is NOT exercised here: its input is a retained run artifact,
and the rule it feeds is tested directly.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from wear_frame_order_probe import (ORDER_A, ORDER_B, classify_registration,
                                    decide_order, dedupe_by_sha,
                                    matching_copies)


class DecideOrderTest(unittest.TestCase):
    def test_armor_above_wins(self):
        self.assertEqual(decide_order(7, 1), ORDER_A)

    def test_elbarms_above_wins(self):
        self.assertEqual(decide_order(1, 7), ORDER_B)

    def test_close_votes_are_ambiguous(self):
        self.assertEqual(decide_order(6, 5), 'AMBIGUOUS')
        self.assertEqual(decide_order(5, 5), 'AMBIGUOUS')

    def test_no_discriminating_points(self):
        self.assertEqual(decide_order(0, 0, excluded=40),
                         'NO_DISCRIMINATING_POINTS')
        self.assertEqual(decide_order(2, 1, min_votes=3),
                         'NO_DISCRIMINATING_POINTS')

    def test_min_votes_boundary_is_decisive(self):
        # exactly min_votes on one side and zero on the other is a decision
        self.assertEqual(decide_order(3, 0), ORDER_A)
        self.assertEqual(decide_order(0, 3), ORDER_B)
        # ... but a 3:2 split is still inside the ambiguity band
        self.assertEqual(decide_order(3, 2), 'AMBIGUOUS')


class RegistrationVerdictTest(unittest.TestCase):
    def test_registered_requires_score_and_margin(self):
        self.assertEqual(classify_registration(0.81, 0.55), 'REGISTERED')

    def test_high_score_without_margin_is_ambiguous(self):
        self.assertEqual(classify_registration(0.81, 0.79),
                         'AMBIGUOUS_MARGIN')

    def test_low_score_is_ambiguous(self):
        self.assertEqual(classify_registration(0.56, 0.10),
                         'AMBIGUOUS_LOW_SCORE')


class SaveCopyControlTest(unittest.TestCase):
    def test_content_not_name(self):
        entries = [('runs/a/Saves/slot1.sav', 'aaa'),
                   ('runs/b/Saves/slot10.sav', 'aaa'),
                   ('runs/c/Saves/slot1.sav', 'bbb')]
        matches, others = matching_copies(entries, 'aaa')
        self.assertEqual(matches, ['runs/a/Saves/slot1.sav',
                                   'runs/b/Saves/slot10.sav'])
        self.assertEqual(others, ['runs/c/Saves/slot1.sav'])

    def test_duplicate_frames_collapse_by_sha_only(self):
        groups = dedupe_by_sha([
            ('full-5s', 'x/full5.png', 'h1'),
            ('panel-5s', 'x/panel5.png', 'h1'),
            ('full-15s', 'x/full15.png', 'h2')])
        self.assertEqual(sorted(groups), ['h1', 'h2'])
        self.assertEqual(groups['h1']['labels'], ['full-5s', 'panel-5s'])


class SaveFixtureJoinTest(unittest.TestCase):
    def test_root_cell_and_pools(self):
        from save_reader import (load_hero_root_pools,
                                 load_hero_root_position, load_world)
        path = ROOT / 'tests' / 'fixtures' / 'skirmish' / 'rl5-viewer-slot1.sav'
        world = load_world(path.read_bytes())[1]
        # the values the movement run's sampled hero state joins against
        self.assertEqual(load_hero_root_position(world), (73, 81))
        self.assertEqual(load_hero_root_pools(world), (80, 50, 38))


if __name__ == '__main__':
    unittest.main()
