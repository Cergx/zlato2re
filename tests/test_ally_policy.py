"""The authored ally-policy effect and its bounded reader.

The contract is the native one: Server.dll FUN_14042308 (RS_AllyCmd) stores
the policy code of the member NAMED BY THE COMMAND on the person's order
field (actor+0x6cc) after the party-membership condition, and FUN_140421a8
maps the policy name to that code byte for byte. The native reader
(FUN_1401a24c) reads the stored order with the actor's state flag, its LIFE
against a threshold and the referenced object; this port models the stored
order and its readback, and it models the ONE proven case of the decision -
a zero stored order always takes the native's flee branch - while the case
that also needs the LIFE threshold and the referenced object is left
unsupported.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [ROOT, os.path.join(ROOT, 'replay')]

from party import (AllyPolicyState, UnsupportedPolicy,  # noqa: E402
                   apply_policy_command, policy_code)

PARTY = ('L2_1.P143_Zemfira',)


class PolicyTableTests(unittest.TestCase):
    def test_the_native_codes_are_mapped(self):
        self.assertEqual(policy_code('CMD_ALLY_DO_NOT_FIGHT'), 0)
        self.assertEqual(policy_code('CMD_ALLY_ALL_TARGET'), 1)
        self.assertEqual(policy_code('CMD_ALLY_WEAK_TARGET'), 2)
        self.assertEqual(policy_code('CMD_ALLY_HERO_DANGER'), 3)
        self.assertEqual(policy_code('CMD_ALLY_HERO_TARGET'), 4)
        self.assertEqual(policy_code('CMD_ALLY_NOT_HERO_TARGET'), 5)

    def test_the_lookup_is_byte_exact_like_the_native(self):
        # The native lookup (FUN_140421a8) compares the name byte for byte;
        # a differently cased name is not one of its literals.
        self.assertIsNone(policy_code('cmd_ally_all_target'))
        with self.assertRaises(UnsupportedPolicy):
            apply_policy_command(PARTY, AllyPolicyState(),
                                  'cmd_ally_all_target', person=PARTY[0])

    def test_an_unknown_policy_is_unsupported(self):
        self.assertIsNone(policy_code('CMD_ALLY_SOMETHING_ELSE'))
        with self.assertRaises(UnsupportedPolicy):
            apply_policy_command(PARTY, AllyPolicyState(),
                                  'CMD_ALLY_SOMETHING_ELSE', person=PARTY[0])


class PolicyApplicationTests(unittest.TestCase):
    def test_the_policy_is_stored_and_read_back(self):
        policies, result = apply_policy_command(
            PARTY, AllyPolicyState(), 'CMD_ALLY_ALL_TARGET', person=PARTY[0])
        self.assertEqual(policies.policy_of(PARTY[0]), 1)
        self.assertEqual(result['readback'], 'POLICY_SET')
        self.assertEqual(result['policy_code'], 1)
        self.assertEqual(result['policy_name'], 'CMD_ALLY_ALL_TARGET')

    def test_the_do_not_fight_code_reads_back_as_no_order(self):
        # The native reader tests the stored order for NONZERO, so the code 0
        # of CMD_ALLY_DO_NOT_FIGHT is no order, not an applied policy.
        policies, result = apply_policy_command(
            PARTY, AllyPolicyState(), 'CMD_ALLY_DO_NOT_FIGHT', person=PARTY[0])
        self.assertEqual(policies.policy_of(PARTY[0]), 0)
        self.assertEqual(result['readback'], 'NO_POLICY')
        self.assertEqual(result['policy_code'], 0)
        self.assertEqual(result['policy_name'], 'CMD_ALLY_DO_NOT_FIGHT')

    def test_a_refused_policy_leaves_no_partial_effect(self):
        # The policy is resolved before the branch is committed, so an
        # unknown policy or an actor outside the party changes nothing.
        policies = AllyPolicyState()
        with self.assertRaises(UnsupportedPolicy):
            apply_policy_command(PARTY, policies, 'CMD_ALLY_NOPE',
                                  person=PARTY[0])
        self.assertEqual(policies.policy_of(PARTY[0]), None)

    def test_a_member_without_a_policy_reads_back_as_none(self):
        policies, result = apply_policy_command(
            PARTY, AllyPolicyState(), 'CMD_ALLY_ALL_TARGET', person=PARTY[0])
        other = policies.readback('L2_1.P999_Someone')
        self.assertEqual(other['readback'], 'NO_POLICY')
        self.assertIsNone(other['policy_code'])

    def test_the_decision_is_not_simulated(self):
        _policies, result = apply_policy_command(
            PARTY, AllyPolicyState(), 'CMD_ALLY_ALL_TARGET', person=PARTY[0])
        self.assertFalse(result['decision_supported'])
        self.assertIn('LIFE', result['decision_limit'])

    def test_a_member_without_a_stored_order_decides_nothing(self):
        # The native's order field holds whatever its setup wrote for a
        # member that never received a policy command, and this port does
        # not know that value: no decision may be asserted for it.
        result = AllyPolicyState().readback(PARTY[0])
        self.assertEqual(result['readback'], 'NO_POLICY')
        self.assertIsNone(result['decision'])
        self.assertFalse(result['decision_supported'])

    def test_the_state_flag_is_stored_and_read_back(self):
        # The native's decision WRITES the actor's state flag at +0x6d0 and
        # the flag is kept (the save restore writes it back), so the port
        # stores it per member next to the stored order.
        policies, result = apply_policy_command(
            PARTY, AllyPolicyState(), 'CMD_ALLY_DO_NOT_FIGHT', person=PARTY[0])
        self.assertEqual(policies.flag_of(PARTY[0]), 1)
        self.assertEqual(result['state_flag'], 1)
        self.assertEqual(result['decision'], 'FLEE')

    def test_the_decision_is_read_from_the_stored_flag(self):
        # The flag is state, not a value recomputed on every read: a member
        # whose flag was never evaluated has no decision at all.
        policies, result = apply_policy_command(
            PARTY, AllyPolicyState(), 'CMD_ALLY_ALL_TARGET', person=PARTY[0])
        self.assertIsNone(policies.flag_of(PARTY[0]))
        self.assertIsNone(result['state_flag'])
        self.assertIsNone(result['decision'])

    def test_the_do_not_fight_order_decides_the_native_flee_branch(self):
        # The code 0 of CMD_ALLY_DO_NOT_FIGHT is a ZERO stored order for the
        # native reader, so the same branch is decided.
        policies, result = apply_policy_command(
            PARTY, AllyPolicyState(), 'CMD_ALLY_DO_NOT_FIGHT', person=PARTY[0])
        self.assertEqual(result['readback'], 'NO_POLICY')
        self.assertEqual(result['decision'], 'FLEE')
        self.assertTrue(result['decision_supported'])

    def test_an_actor_outside_the_party_is_refused(self):
        with self.assertRaises(UnsupportedPolicy):
            apply_policy_command(PARTY, AllyPolicyState(),
                                  'CMD_ALLY_ALL_TARGET',
                                  person='L2_1.P999_Someone')

    def test_a_missing_interlocutor_is_refused(self):
        with self.assertRaises(UnsupportedPolicy):
            apply_policy_command(PARTY, AllyPolicyState(),
                                  'CMD_ALLY_ALL_TARGET', person=None)


if __name__ == '__main__':
    unittest.main()
