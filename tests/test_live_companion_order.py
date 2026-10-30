"""Focused regression for the RE-C095 live companion/order readout."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

from input_play import _live_companion_order_text  # noqa: E402
from party import AllyPolicyState  # noqa: E402

ZEMFIRA = 'L2_1.P143_Zemfira'


class LiveCompanionOrderTests(unittest.TestCase):
    def test_unknown_order_is_not_code_zero(self):
        text = _live_companion_order_text((ZEMFIRA,), AllyPolicyState())
        self.assertIn('stored order: unknown', text)
        self.assertIn('not code 0', text)
        self.assertNotIn('code 0 (', text)
        self.assertIn('flag=absent (not evaluated)', text)

    def test_absent_member_does_not_claim_active_order(self):
        text = _live_companion_order_text(
            (), AllyPolicyState({ZEMFIRA: 1}, {ZEMFIRA: 1}))
        self.assertIn('absent', text)
        self.assertIn('retained stored order is not an active member', text)
        self.assertIn('code 1 (CMD_ALLY_ALL_TARGET)', text)

    def test_missing_policy_state_is_unavailable_not_zero(self):
        text = _live_companion_order_text((ZEMFIRA,), None)
        self.assertIn('unavailable (no live policy state)', text)
        self.assertIn('not code 0', text)
        self.assertIn('flag=absent (not evaluated)', text)

    def test_code_zero_and_code_one_readouts(self):
        zero = _live_companion_order_text(
            (ZEMFIRA,), AllyPolicyState({ZEMFIRA: 0}, {ZEMFIRA: 1}))
        self.assertIn('code 0 (CMD_ALLY_DO_NOT_FIGHT)', zero)
        self.assertIn('stored flee branch (calculated)', zero)
        one = _live_companion_order_text(
            (ZEMFIRA,), AllyPolicyState({ZEMFIRA: 1}, {ZEMFIRA: 1}))
        self.assertIn('code 1 (CMD_ALLY_ALL_TARGET)', one)
        self.assertIn('AI consequence unsupported', one)

    def test_readout_is_read_only(self):
        policies = AllyPolicyState({ZEMFIRA: 1}, {ZEMFIRA: 1})
        before = policies.readback(ZEMFIRA)
        members = (ZEMFIRA,)
        _live_companion_order_text(members, policies)
        self.assertEqual(members, (ZEMFIRA,))
        self.assertEqual(policies.readback(ZEMFIRA), before)

    def test_broken_policy_state_fails_closed_in_refresh(self):
        class Broken:
            def readback(self, _person):
                raise ValueError('boom')
        try:
            _live_companion_order_text((ZEMFIRA,), Broken())
        except ValueError:
            pass
        else:
            self.fail('broken policy state did not raise to the refresh guard')


if __name__ == '__main__':
    unittest.main(verbosity=2)
