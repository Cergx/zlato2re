import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from unittest import TestCase

from replay.calc_gate import (decide_call, dispatch_branch, observed_branch,
                              p_miss_event, p_roll, percent_to_prob,
                              precheck_base_percent, precheck_outcome,
                              precheck_percent, q_reject, resolve_mask,
                              ap_cost)


class CalcGateTests(TestCase):
    def test_resolve_mask(self):
        self.assertIsNone(resolve_mask(0x100, 0x40, True))
        self.assertIsNone(resolve_mask(0x100, 0x00, True))
        # Missing slice forces 0x40 outright.
        self.assertEqual(resolve_mask(0x100, 0x100, False), 0x40)
        # No dispatch bits refuses even with a slice.
        self.assertIsNone(resolve_mask(0x1, 0x1, True))
        self.assertEqual(resolve_mask(0x100, 0x100, True), 0x100)
        self.assertEqual(resolve_mask(0x40, 0x40, True), 0x40)
        # Priority 0x20 > 0x40 > 0x100 > 0x80.
        self.assertEqual(resolve_mask(0x120, 0x120, True), 0x20)
        self.assertEqual(resolve_mask(0x140, 0x140, True), 0x40)
        self.assertEqual(resolve_mask(0x180, 0x180, True), 0x100)
        self.assertEqual(resolve_mask(0xF0, 0xF0, True), 0x30)
        self.assertEqual(resolve_mask(0x1C0, 0x1C0, True), 0x40)
        # Non-dispatch bits pass through.
        self.assertEqual(resolve_mask(0x101, 0x101, True), 0x101)

    def test_ap_cost(self):
        def skills(overrides=None):
            out = {i: 0 for i in range(27)}
            out.update(overrides or {})
            return out

        self.assertEqual(ap_cost(skills(), None), 10)
        # Unarmed trained discount: 10 - round(30*10*0.01f)=10-3.
        self.assertEqual(ap_cost(skills({14: 15}), None), 7)
        row = (4, False, 12)
        self.assertEqual(ap_cost(skills(), row), 12)
        # Kind 4 uses skill9: 12 - round(30*12*0.01f)=12-4.
        self.assertEqual(ap_cost(skills({9: 15}), row), 8)
        # Flag-0x10 non-ranged rows use skill11 instead of the switch.
        self.assertEqual(ap_cost(skills({9: 15}), (0, True, 12)), 12)
        self.assertEqual(ap_cost(skills({11: 15}), (0, True, 12)), 8)
        # Skill26 branch: (min(99,10)*-0.05+1)*12 = 6.
        self.assertEqual(ap_cost(skills({26: 10}), row, 99), 6)
        # Add-on: flags 0x88 doubles non-kind-6, 0x10 adds 7, 0x20 +6.
        self.assertEqual(
            ap_cost(skills(), row, addon=True, slice_flags=0x88), 24)
        self.assertEqual(
            ap_cost(skills(), (6, False, 12), addon=True, slice_flags=0x88),
            12)
        self.assertEqual(
            ap_cost(skills(), row, addon=True, slice_flags=0x10), 19)
        # 0x20/0x100 bonuses exclude ranged kinds 3/4/5.
        self.assertEqual(
            ap_cost(skills(), row, addon=True, slice_flags=0x20), 12)
        self.assertEqual(
            ap_cost(skills(), (0, False, 12), addon=True, slice_flags=0x20),
            18)
        self.assertEqual(
            ap_cost(skills(), (0, False, 12), addon=True, slice_flags=0x100),
            18)
        self.assertEqual(
            ap_cost(skills(), (0, True, 12), addon=True, slice_flags=0x100),
            12)

    def test_p_rejects_on_boundary_draw(self):
        self.assertFalse(p_roll(0.22, 7209))
        self.assertEqual(decide_call(0.22, 7209, 0, 256),
                         {'outcome': 'early', 'via': 'P'})

    def test_p_passes_and_q_rejects(self):
        self.assertTrue(p_roll(0.22, 7208))
        self.assertTrue(q_reject(1))
        self.assertEqual(decide_call(0.22, 7208, 1, 256),
                         {'outcome': 'early', 'via': 'Q'})

    def test_both_pass_select_branch_by_mask(self):
        self.assertFalse(q_reject(0))
        self.assertEqual(decide_call(0.22, 7208, 0, 64),
                         {'outcome': 'dispatch', 'branch': 'factor-0x40',
                          'entry': 0x1405715A})
        self.assertEqual(decide_call(0.22, 7208, 0, 256),
                         {'outcome': 'dispatch', 'branch': 'alt-0x100',
                          'entry': 0x140568C5})

    def test_r_bypasses_p_but_keeps_q(self):
        self.assertEqual(decide_call(0.22, None, 1, 0x100, hit_config=1),
                         {'outcome': 'early', 'via': 'Q'})
        self.assertEqual(decide_call(0.22, None, 0, 0x100, hit_config=1),
                         {'outcome': 'dispatch', 'branch': 'alt-0x100',
                          'entry': 0x140568C5})
        with self.assertRaises(ValueError):
            decide_call(0.22, None, 0, 0x100)

    def test_probability_short_circuits_only_outside_open_closed_interval(self):
        self.assertFalse(p_roll(0.0, None))
        self.assertTrue(p_roll(1.25, None))
        self.assertTrue(p_roll(1.0, 32766))
        # Extended product 32767 * f32(1/32767) = 1073741823/1073741824 < 1
        # (asm fild+fmuls, no f32 rounding of the product): max draw passes.
        self.assertTrue(p_roll(1.0, 32767))
        with self.assertRaises(ValueError):
            p_roll(1.0, None)

    def test_mask_dispatch_covers_all_paths(self):
        self.assertEqual(dispatch_branch(0x40)['branch'], 'factor-0x40')
        self.assertEqual(dispatch_branch(0x100)['branch'], 'alt-0x100')
        self.assertEqual(dispatch_branch(0x80), {'branch': 'path-0x80', 'entry': 0x1405613D})
        self.assertEqual(dispatch_branch(0x20), {'branch': 'path-0x20', 'entry': 0x14056179})
        self.assertEqual(dispatch_branch(0x140),
                         {'branch': 'default', 'entry': 0x140568E7})

    def test_observed_branch_confirms_live15_without_draw(self):
        self.assertEqual(observed_branch({'eax': 0, 'zf': True}, ['BRANCH_E']),
                         {'outcome': 'early', 'via': 'P', 'observed': True})
        self.assertEqual(observed_branch({'eax': 5, 'zf': False},
                                         ['BRANCH_Q', 'BRANCH_E']),
                         {'outcome': 'early', 'via': 'Q', 'observed': True})
        with self.assertRaises(ValueError):
            observed_branch({'eax': 0, 'zf': True}, ['BRANCH_Q'])


class PrecheckTests(TestCase):
    def test_roll_one_triggers(self):
        self.assertEqual(precheck_outcome(hit_config=0, prob=0.5, draw=0),
                         {'outcome': 'early', 'via': 'precheck-0x8'})

    def test_roll_zero_passes_to_gate(self):
        self.assertEqual(precheck_outcome(hit_config=0, prob=0.22, draw=7209),
                         {'outcome': 'pass'})

    def test_config_flag_skips_roll(self):
        self.assertEqual(precheck_outcome(hit_config=7, prob=0.5, draw=0),
                         {'outcome': 'pass'})


class PrecheckPercentTests(TestCase):
    def test_skill_cap_returns_zero_without_inputs(self):
        self.assertEqual(precheck_base_percent(5), 0)
        self.assertEqual(precheck_percent(5), 0)

    def test_below_cap_needs_explicit_inputs(self):
        with self.assertRaises(ValueError):
            precheck_base_percent(4)
        with self.assertRaises(ValueError):
            precheck_percent(4)

    def test_base_formula_sign(self):
        # (10 - (0 + 0)) * 0.5, exact; the flipped form would give -5.0.
        self.assertEqual(precheck_base_percent(0, 0), 5.0)

    def test_percent_clamp(self):
        self.assertEqual(precheck_percent(4, 4.2), 4)
        self.assertEqual(precheck_percent(4, 10.0), 10)
        self.assertEqual(precheck_percent(4, 12.7), 10)
        self.assertEqual(precheck_percent(4, -3.5), 0)

    def test_zero_percent_rolls_nothing(self):
        prob = percent_to_prob(precheck_percent(5))
        self.assertEqual(prob, 0.0)
        self.assertFalse(p_roll(prob, None))


class PMissEventTests(TestCase):
    def test_live_formula3_early_p_miss(self):
        # Ilon->Zemfira [3,2,256], P 0.64 fail, RET al=1.
        self.assertEqual(p_miss_event(3, 2, 256, 0), [3, 2, 260, 0, 0])


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
