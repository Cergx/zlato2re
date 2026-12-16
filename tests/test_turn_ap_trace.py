"""Saved-window AP episode analysis (native-l13-diff registry timelines).

The fixture is the recorded trace (ids 1-3 only): a slice is
[t, gate_605c, rows] and a row is [id, ap, acc_614, mode_5a8, cell, dest].
These tests re-derive the episode facts from the data so a later
re-interpretation has to confront the trace, not just a summary:

- with the second SPACE the +0x605c gate goes 1 -> 0 once and every
  actor's AP is refilled (hero to the load maximum 38, companions to
  27 and 12);
- without the second SPACE the gate never changes, no companion AP is
  zeroed and the hero stays below his maximum - the SPACE is the cause;
- the run35 window shows Zemfira draining AP while she walks, then the
  same refill;
- the charge remainder acc_614 stays in 0..7 and the hero's AP never
  rises while the gate is 1.

run37 adds input markers in the same monotonic clock as the slices, so
the position of the FIRST slice relative to the presses is checkable:
before Space#1 the gate is 0 and turns on only after it; after Space#2
the companions spend down to 0, then the gate clears and all AP is
refilled; afterwards the charge accumulator keeps growing with no AP
drain (the charge is not gated, the drain is).
"""
import json
import os
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FIXTURE = os.path.join(_ROOT, 'tests', 'fixtures', 'turn_ap_timelines.json')


def timelines():
    with open(_FIXTURE, encoding='utf-8') as fh:
        return json.load(fh)


def row(slice_, ident):
    for r in slice_[2]:
        if r[0] == ident:
            return r
    return None


def ap(slice_, ident):
    return row(slice_, ident)[1]


def gate_transitions(timeline):
    out, prev = [], None
    for s in timeline:
        if prev is not None and s[1] != prev:
            out.append((prev, s[1], s[0]))
        prev = s[1]
    return out


class TestTurnApTimeline(unittest.TestCase):
    def test_second_space_ends_the_gate_and_refills_all_ap(self):
        tl = timelines()['run36_space2']
        trans = gate_transitions(tl)
        self.assertEqual([(old, new) for old, new, _t in trans], [(1, 0)])
        first = tl[0]
        self.assertEqual(first[1], 1)
        self.assertEqual([ap(first, i) for i in (1, 2, 3)], [38, 27, 12])
        after = next(s for s in tl if s[1] == 0)
        self.assertEqual([ap(after, i) for i in (1, 2, 3)], [38, 27, 12])
        pre = [s for s in tl if s[1] == 1]
        self.assertTrue(any(ap(s, 2) == 0 and ap(s, 3) == 0 for s in pre))
        self.assertTrue(any(ap(s, 1) < 38 for s in pre))
        self.assertEqual(ap(after, 1), 38)  # equals the load maximum

    def test_without_the_second_space_nothing_turns_off_or_refills(self):
        tl = timelines()['run36_control_no_space2']
        self.assertEqual(gate_transitions(tl), [])
        self.assertTrue(all(s[1] == 1 for s in tl))
        self.assertFalse(any(ap(s, i) == 0 for s in tl for i in (2, 3)))
        self.assertLess(ap(tl[-1], 1), 38)

    def test_run35_zemfira_drains_while_walking_then_all_restore(self):
        tl = timelines()['run35_space_after_click']
        self.assertEqual(ap(tl[0], 3), 0)  # already zeroed before the window
        restore = next(s for s in tl
                       if [ap(s, i) for i in (1, 2, 3)] == [38, 27, 12])
        before = [s for s in tl if s[0] < restore[0]]
        zaps = [ap(s, 2) for s in before]
        self.assertEqual(zaps, sorted(zaps, reverse=True))  # monotone drain
        self.assertIn(0, zaps)
        self.assertTrue(any(0 < v < 27 for v in zaps))
        moved = {tuple(row(s, 2)[4]) for s in before
                 if 0 < ap(s, 2) < 27}
        self.assertGreater(len(moved), 5)  # she was walking, not idle
        self.assertEqual(ap(before[-1], 1), 20)
        self.assertEqual(ap(restore, 1), 38)

    def test_charge_remainder_bounded_and_no_mode_two(self):
        tl = timelines()['run36_space2']
        accs = [row(s, i)[2] for s in tl for i in (1, 2, 3)]
        self.assertTrue(accs and min(accs) >= 0 and max(accs) <= 7)
        modes = {row(s, i)[3] for s in tl for i in (1, 2, 3)}
        self.assertEqual(modes, {0, 1})  # never the battle mode 2
        hero = [ap(s, 1) for s in tl if s[1] == 1]
        self.assertEqual(hero, sorted(hero, reverse=True))


class TestRun37InputOrder(unittest.TestCase):
    """First slice vs input markers, in one clock (run37_pre_space2)."""

    def setUp(self):
        data = timelines()
        self.tl = data['run37_pre_space2']
        self.mk = data['run37_markers']

    def test_first_slice_precedes_space1_and_gate_turns_on_after_it(self):
        first = self.tl[0]
        self.assertLessEqual(first[0], self.mk['space1'][0])
        self.assertEqual(first[1], 0)          # gate off before combat entry
        on = next(s for s in self.tl if s[1] == 1)
        self.assertGreater(on[0], self.mk['space1'][0])
        self.assertLessEqual(on[0], self.mk['space1'][1] + 1.0)

    def test_gate_clear_follows_space2_not_space1(self):
        trans = [(old, new, t) for old, new, t in gate_transitions(self.tl)]
        self.assertEqual([(o, n) for o, n, _ in trans], [(0, 1), (1, 0)])
        self.assertGreater(trans[0][2], self.mk['space1'][0])
        self.assertGreater(trans[1][2], self.mk['space2'][0])

    def test_spend_between_the_presses_and_refill_at_the_cycle_end(self):
        # between Space#1 and Space#2 the hero spends and never refills
        between = [s for s in self.tl if self.mk['space1'][1] < s[0] < self.mk['space2'][0]]
        hero = [ap(s, 1) for s in between]
        self.assertTrue(hero and hero == sorted(hero, reverse=True))
        self.assertLess(min(hero), 38)
        # after Space#2 a companion spends down to 0 BEFORE the gate clears
        clear = next(s for s in self.tl if s[1] == 0 and s[0] > self.mk['space2'][0])
        zero = [s for s in self.tl if s[0] < clear[0] and ap(s, 2) == 0]
        self.assertTrue(zero)
        # the clear slice already carries the full refill: their order inside
        # one 0.1 s slice is NOT resolvable from this data
        self.assertEqual([ap(clear, i) for i in (1, 2, 3)], [38, 27, 12])

    def test_charge_grows_after_the_cycle_without_ap_drain(self):
        clear_t = next(s[0] for s in self.tl if s[1] == 0 and s[0] > self.mk['space2'][0])
        after = [s for s in self.tl if s[0] > clear_t]
        zem_acc = [row(s, 2)[2] for s in after]
        self.assertGreater(max(zem_acc), 7)
        self.assertEqual({ap(s, 2) for s in after}, {27})
        moved = {tuple(row(s, 2)[4]) for s in after}
        self.assertGreater(len(moved), 5)      # she was walking, not idle


class TestRun36Provenance(unittest.TestCase):
    """The retracted 'before Space#1' attribution cannot come back silently."""

    def test_saved_script_reads_the_gate_only_after_space1(self):
        prov = timelines()['run36_provenance']
        self.assertLess(prov['space1_line'], prov['world_reader_line'])
        self.assertLess(prov['world_reader_line'], prov['thread_start_line'])
        self.assertTrue(all(k.startswith('l13diff27_')
                            for k in prov['gate_manifest_keys']))
        self.assertIn('0x1407FAFC+0x8C', prov['pre_space1_source'])
        self.assertIn('different object and field', prov['movement_mode_is_not_gate'])


if __name__ == '__main__':
    unittest.main()
