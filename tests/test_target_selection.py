"""AI target selection (FUN_1401ab74): filter, score, sort, pop head."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.target_selection import (SCRATCH_CAPACITY, HateEntry,
                                     MissingTargetInput, TargetContext,
                                     TargetRecord, score_entry,
                                     select_target)


def world(*records):
    return {r.key: r for r in records}


def ok(key, actor=None, x=0):
    return TargetRecord(key=key, actor=actor or key, flags_14=2,
                        field_150=0, field_14fc=10, field_150c=x)


class FilterTest(unittest.TestCase):
    def test_rejections_follow_the_native_order(self):
        table = world(ok(1), TargetRecord(2, flags_14=0x10),
                      TargetRecord(3, flags_14=2, field_150=1),
                      TargetRecord(4, flags_14=2, field_14fc=0))
        entries = [HateEntry(1), HateEntry(2), HateEntry(3), HateEntry(4),
                   HateEntry(9)]
        sel = select_target(entries, TargetContext(), table.get)
        self.assertEqual(sel.status, 'chosen')
        self.assertEqual(sel.chosen_key, 1)
        self.assertEqual(sel.rejected,
                         ((2, 'flags-14'), (3, 'field-150'),
                          (4, 'field-14fc'), (9, 'unresolved')))

    def test_statuses_distinguish_missing_empty_and_no_valid(self):
        self.assertEqual(select_target(None).status, 'missing-input')
        self.assertEqual(select_target([]).status, 'proven-empty')
        sel = select_target([HateEntry(7)], TargetContext(), world().get)
        self.assertEqual(sel.status, 'no-valid-target')
        self.assertIsNone(sel.chosen)

    def test_score_gate_rejects_at_two(self):
        table = world(ok(1), ok(2))
        sel = select_target([HateEntry(1, f0=1), HateEntry(2, f0=2)],
                            TargetContext(), table.get)
        self.assertEqual(sel.chosen_key, 1)
        self.assertEqual(sel.rejected, ((2, 'score'),))


class ScoreTest(unittest.TestCase):
    def test_nearest_and_most_prioritized_predict_different_targets(self):
        # A is nearest (distance 2), B is far (distance 6). Without a
        # current target the nearest wins; when B is the current target
        # (+0x6d4) its 0x1c - distance bonus outranks A. The expected
        # key is never an input: both outcomes come from the formula.
        a = HateEntry(key=0x10, f2=2, f0=0)
        b = HateEntry(key=0x20, f2=6, f0=0)
        table = world(ok(0x10, 'A'), ok(0x20, 'B'))
        nearest = select_target([a, b], TargetContext(), table.get)
        self.assertEqual(nearest.chosen.actor, 'A')
        self.assertEqual(dict(nearest.scored), {0x10: 5, 0x20: 3})
        prioritized = select_target([a, b], TargetContext(current=0x20),
                                    table.get)
        self.assertEqual(prioritized.chosen.actor, 'B')
        self.assertEqual(dict(prioritized.scored), {0x10: 5, 0x20: 25})
        # previous target (+0x6d8) adds 8
        prev = select_target([a, b], TargetContext(previous=0x20), table.get)
        self.assertEqual(prev.chosen_key, 0x20)

    def test_formula_terms(self):
        rec = ok(5)
        ctx = TargetContext(current=5, previous=5)
        entry = HateEntry(5, f3=1, f2=7, f0=1)
        # 0x1c-7 +8 -1 +2 -3 (7>>1) +0 = 27
        self.assertEqual(score_entry(entry, ctx, rec), 27)
        # f3 == 0 adds 4
        self.assertEqual(score_entry(HateEntry(5, f3=0, f2=7, f0=1),
                                     ctx, rec), 31)
        # arithmetic shift: -3 >> 1 == -2 (sarl), not -1
        self.assertEqual(score_entry(HateEntry(5, f2=-3, f0=0),
                                     TargetContext(), rec), 2 - (-2) + 4)

    def test_hero_query_grid_replaces_f0(self):
        rec = ok(5, x=3)
        seen = []

        def grid(x, y):
            seen.append((x, y))
            return 1

        sel = select_target([HateEntry(5, f0=0)],
                            TargetContext(hero_key=9, grid_score=grid),
                            world(rec).get)
        self.assertEqual(sel.chosen_key, 5)
        self.assertEqual(seen, [(3, 9)])
        # grid value >= 2 rejects
        sel = select_target([HateEntry(5, f0=0)],
                            TargetContext(hero_key=9,
                                          grid_score=lambda x, y: 2),
                            world(rec).get)
        self.assertEqual(sel.status, 'no-valid-target')
        # a hero key without the grid is a missing input, not f0
        with self.assertRaises(MissingTargetInput):
            select_target([HateEntry(5)], TargetContext(hero_key=9),
                          world(rec).get)

    def test_ties_keep_list_order(self):
        # qsort is not stable in the native; the port keeps list order
        # and says so - no universal tie rule is claimed.
        table = world(ok(1), ok(2))
        sel = select_target([HateEntry(1, f2=4), HateEntry(2, f2=4)],
                            TargetContext(), table.get)
        self.assertEqual(sel.chosen_key, 1)
        sel = select_target([HateEntry(2, f2=4), HateEntry(1, f2=4)],
                            TargetContext(), table.get)
        self.assertEqual(sel.chosen_key, 2)

    def test_scratch_capacity_drops_the_overflow(self):
        n = SCRATCH_CAPACITY + 1
        entries = [HateEntry(k) for k in range(n)]
        table = {k: ok(k) for k in range(n)}
        sel = select_target(entries, TargetContext(), table.get)
        self.assertEqual(sel.status, 'chosen')
        self.assertEqual(sel.rejected, ((SCRATCH_CAPACITY, 'full'),))
        # the overflow entry is not ranked even though it equals others
        entries = [HateEntry(k) for k in range(SCRATCH_CAPACITY)] + \
            [HateEntry(0x999, f2=-100)]
        table[0x999] = ok(0x999)
        sel = select_target(entries, TargetContext(), table.get)
        self.assertEqual(sel.chosen_key, 0)



class RecordedRunReplayTest(unittest.TestCase):
    """Replay the recorded picker decisions from their inputs alone.

    Sources: runs/picker-call-20261217/hwbp-turn3.json (NULL) and
    hwbp-admit1.json (chosen).  Entries are the recorded 0x10-byte rows
    (key, f3, f2, f0); the aux values 0/219/21 are the hero, L2_zemfira
    and L2_Ghost groups (ten packaged saves agree, runs/ai-turn-relations-
    20261217/tribe_ten_saves.py).  The grid holds only the cells the
    picker actually reads; a read outside them fails the test.  EAX and
    the native winner pairs are the reference, never inputs.
    """

    AUX = {1: 0, 2: 219, 3: 21}

    def replay(self, entries_by_actor, cells, hero_key=0):
        table = world(*[ok(k, x=aux) for k, aux in self.AUX.items()])
        out = {}
        for actor, rows in entries_by_actor.items():
            seen = set()

            def grid(a, b):
                seen.add((a, b))
                return cells[(a, b)]
            context = TargetContext(hero_key=hero_key, grid_score=grid)
            sel = select_target([HateEntry(*row) for row in rows],
                                context, table.get)
            out[actor] = (sel, seen)
        return out

    def test_null_control_every_entry_rejected(self):
        # hwbp-turn3: EAX = 0 for both actors, no scratch pairs.
        entries = {0x10374FB0: [[1, 1, 13, 2], [2, 1, 19, 2]],
                   0x1050A6E8: [[1, 1, 11, 2], [3, 1, 19, 2]]}
        cells = {(0, 0): 3, (219, 0): 2, (21, 0): 2}
        for actor, (sel, seen) in self.replay(entries, cells).items():
            self.assertEqual(sel.status, 'no-valid-target', actor)
            self.assertIsNone(sel.chosen)
            self.assertEqual([reason for _k, reason in sel.rejected],
                             ['score', 'score'])
            self.assertEqual(seen, {0x10374FB0: {(0, 0), (219, 0)},
                                    0x1050A6E8: {(0, 0), (21, 0)}}[actor])

    def test_chosen_control_reproduces_the_native_winners(self):
        # hwbp-admit1 (variant-admit.sav: matrix [21][0] and [219][0]
        # set to 0): Ilon -> Zemfira, Zemfira -> Ilon, winner pairs [3].
        entries = {0x10374FB0: [[1, 1, 10, 0], [2, 0, 7, 2]],
                   0x1050A6E8: [[1, 0, 11, 0], [3, 0, 7, 2]]}
        cells = {(0, 0): 3, (219, 0): 0, (21, 0): 0}
        expected = {0x10374FB0: 2, 0x1050A6E8: 3}
        for actor, (sel, seen) in self.replay(entries, cells).items():
            self.assertEqual(sel.status, 'chosen', actor)
            self.assertEqual(sel.chosen_key, expected[actor])
            self.assertEqual(sel.scored, ((expected[actor], 3),))
            self.assertEqual(len(sel.scored), 1)  # one passed: no ranking
            self.assertEqual(seen, {0x10374FB0: {(0, 0), (219, 0)},
                                    0x1050A6E8: {(0, 0), (21, 0)}}[actor])

    def test_f0_only_flips_the_winner(self):
        # Without the hero-query grid the base is f0.  For the chosen
        # control that rejects the winner (f0 = 2) and scores the hero
        # entry instead - a different answer, so the applied cell, not
        # f0, is what the native decision uses.
        entries = {0x10374FB0: [[1, 1, 10, 0], [2, 0, 7, 2]]}
        cells = {(0, 0): 3, (219, 0): 0, (21, 0): 0}
        (sel, seen), = self.replay(entries, cells, hero_key=-1).values()
        self.assertEqual(sel.chosen_key, 1)
        self.assertEqual(sel.scored, ((1, -3),))
        self.assertEqual(seen, set())

if __name__ == '__main__':
    unittest.main()
