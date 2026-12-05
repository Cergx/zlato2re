from unittest import TestCase

from replay.calc_gate import (decide_call, dispatch_branch, observed_branch,
                              p_roll, precheck_outcome, q_reject)


class CalcGateTests(TestCase):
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
        self.assertFalse(p_roll(1.0, 32767))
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
