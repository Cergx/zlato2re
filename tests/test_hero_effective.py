"""The saved Hero's effective Strength and Constitution, as a regression.

The native's attribute accessors apply a modifier lookup over the actor
proxy's 0x14-byte rows and then the proxy's bonus field and the runtime
upper clamp. This module computes the pair from the admitted capture and
refuses to publish it unless the model reproduces the NATIVE'S OWN values,
which the capture carries.

These tests pin the recovered term rules, the applicability rules, the
rounding, the clamp, the fail-closed capture contract and the refusal
when the model disagrees with the native.
"""
import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from hero_effective import (  # noqa: E402
    ADMITTED_CAPTURE_PATH, CONSTITUTION_MODIFIER_TYPE, FLAG_FLAT,
    FLAG_MAXIMUM, FLAG_NEVER, FLAG_PERCENT, STRENGTH_MODIFIER_TYPE,
    EffectiveAttributeError, effective_attribute, effective_attributes,
    load_admitted_effective_capture, modifier_lookup,
    publish_session_effective_attributes, round_half_away,
)


def _capture(**overrides):
    """A captured actor: the server record, the rows and the flags."""
    capture = {
        'area_key': 'RL_5', 'slot': 1, 'actor_key': 1,
        'server_record': [8, 11, 20, 13, 9, 7, 11],
        'rows': [], 'flag': 1, 'level': 20, 'sublevel': 51, 'condition': 1.0,
        'bonus_strength': 0, 'bonus_constitution': 0, 'clamp_limit': 30,
        'native_values': [8, 15],
    }
    capture.update(overrides)
    return capture


def _row(**overrides):
    row = {'occupied': True, 'type': 6, 'value': 0, 'flags': FLAG_FLAT,
           'packed_range': 0}
    row.update(overrides)
    return row


class TestTheLookupTerms(unittest.TestCase):

    def test_a_flat_row_adds_its_value(self):
        """The 0x40 term is the row value itself."""
        capture = _capture(rows=[_row(value=2)])
        looked = modifier_lookup(capture, 11.0, 6)
        self.assertEqual(looked['value'], 13.0)
        self.assertEqual(looked['terms'], [2.0])

    def test_a_percent_row_scales_the_input(self):
        """The 0x80 term is the row value * 0.01 * the input."""
        capture = _capture(rows=[_row(value=50, flags=FLAG_PERCENT)])
        looked = modifier_lookup(capture, 20.0, 6)
        self.assertAlmostEqual(looked['value'], 20.0 + 50 * 0.01 * 20.0)

    def test_the_maximum_row_discards_the_other_terms(self):
        """A 0x100 row's largest value REPLACES the result."""
        capture = _capture(rows=[_row(value=2),
                                _row(value=7, flags=FLAG_MAXIMUM)])
        looked = modifier_lookup(capture, 11.0, 6)
        self.assertTrue(looked['max_mode'])
        self.assertEqual(looked['value'], 7.0)

    def test_only_the_requested_type_participates(self):
        """A row of another modifier type is ignored."""
        capture = _capture(rows=[_row(type=7, value=2)])
        self.assertEqual(modifier_lookup(capture, 11.0, 6)['value'], 11.0)

    def test_an_unoccupied_row_is_skipped(self):
        """The occupancy bitmap decides which rows exist."""
        capture = _capture(rows=[_row(value=2, occupied=False)])
        self.assertEqual(modifier_lookup(capture, 11.0, 6)['value'], 11.0)

    def test_the_never_flag_excludes_the_row(self):
        """The 0x200 flag makes a row never apply."""
        capture = _capture(rows=[_row(value=2, flags=FLAG_FLAT | FLAG_NEVER)])
        self.assertEqual(modifier_lookup(capture, 11.0, 6)['value'], 11.0)

    def test_the_condition_bits_gate_the_row(self):
        """0x02 needs the proxy's float at 1.0, 0x04 at 0.0."""
        capture = _capture(rows=[_row(value=2, flags=FLAG_FLAT | 0x02)],
                           condition=0.0)
        self.assertEqual(modifier_lookup(capture, 11.0, 6)['value'], 11.0)
        capture = _capture(rows=[_row(value=2, flags=FLAG_FLAT | 0x04)],
                           condition=0.0)
        self.assertEqual(modifier_lookup(capture, 11.0, 6)['value'], 13.0)

    def test_the_level_range_gates_the_row(self):
        """The packed range holds four 4-bit levels, compared with the
        proxy's level and sub-level."""
        packed = (10 << 8) | 0 | (10 << 24) | (5 << 16)
        capture = _capture(rows=[_row(value=2, flags=FLAG_FLAT | 0x08,
                                      packed_range=packed)],
                           level=10, sublevel=5)
        self.assertEqual(modifier_lookup(capture, 11.0, 6)['value'], 13.0)
        capture = _capture(rows=[_row(value=2, flags=FLAG_FLAT | 0x08,
                                      packed_range=(10 << 8))],
                           level=12, sublevel=0)
        self.assertEqual(modifier_lookup(capture, 11.0, 6)['value'], 11.0)

    def test_a_level_above_the_four_bit_range_excludes_the_row(self):
        """The native's range fields are four bits, so an actor above
        level 15 is outside every level range."""
        capture = _capture(rows=[_row(value=2, flags=FLAG_FLAT | 0x08,
                                      packed_range=(10 << 8) | (10 << 24))],
                           level=20, sublevel=51)
        self.assertEqual(modifier_lookup(capture, 11.0, 6)['value'], 11.0)


class TestTheAccessor(unittest.TestCase):

    def test_the_rounding_is_half_away_from_zero(self):
        """The native adds 0.5 above zero and -0.5 otherwise."""
        self.assertEqual(round_half_away(2.5), 3)
        self.assertEqual(round_half_away(-2.5), -3)
        self.assertEqual(round_half_away(2.4), 2)
        self.assertEqual(round_half_away(-2.4), -2)

    def test_the_bonus_applies_only_when_the_flag_is_set(self):
        """The proxy's flag at +0x0C decides the bonus."""
        capture = _capture(flag=1, bonus_strength=3)
        accessor = effective_attribute(capture, 0, STRENGTH_MODIFIER_TYPE,
                                       'bonus_strength')
        self.assertEqual(accessor['effective'], 11)
        self.assertTrue(accessor['bonus_applied'])
        capture = _capture(flag=0, bonus_strength=3)
        accessor = effective_attribute(capture, 0, STRENGTH_MODIFIER_TYPE,
                                       'bonus_strength')
        self.assertEqual(accessor['effective'], 8)
        self.assertFalse(accessor['bonus_applied'])

    def test_the_clamp_bounds_the_result(self):
        """The runtime upper clamp and the lower bound of 1 apply."""
        capture = _capture(flag=1, bonus_strength=100, clamp_limit=30)
        accessor = effective_attribute(capture, 0, STRENGTH_MODIFIER_TYPE,
                                       'bonus_strength')
        self.assertEqual(accessor['effective'], 30)
        capture = _capture(flag=1, bonus_strength=0, clamp_limit=30,
                           server_record=[0, 0, 0, 0, 0, 0, 0])
        accessor = effective_attribute(capture, 0, STRENGTH_MODIFIER_TYPE,
                                       'bonus_strength')
        self.assertEqual(accessor['effective'], 1)

    def test_the_pair_needs_the_native_arbitration(self):
        """Without the native's own values nothing is published."""
        capture = _capture(native_values=None)
        with self.assertRaises(EffectiveAttributeError):
            effective_attributes(capture)

    def test_a_model_that_disagrees_with_the_native_is_refused(self):
        """The model must reproduce the native's own values exactly."""
        capture = _capture(native_values=[9, 15])
        with self.assertRaises(EffectiveAttributeError):
            effective_attributes(capture)


class TestTheAdmittedCapture(unittest.TestCase):

    def test_the_capture_is_read_from_the_evidence_file(self):
        """The values are never hardcoded in the module."""
        path = os.path.join(_ROOT, ADMITTED_CAPTURE_PATH)
        self.assertTrue(os.path.isfile(path), path)
        capture = load_admitted_effective_capture('RL_5', 1)
        self.assertEqual(capture['area_key'], 'RL_5')
        self.assertEqual(capture['slot'], 1)

    def test_another_area_or_slot_is_refused(self):
        """A capture of another session fails closed."""
        with self.assertRaises(EffectiveAttributeError):
            load_admitted_effective_capture('L1_3', 1)
        with self.assertRaises(EffectiveAttributeError):
            load_admitted_effective_capture('RL_5', 2)

    def test_the_sessions_own_spelling_of_the_area_is_admitted(self):
        """The live session passes the SCENE's spelling ('rl_5') and the
        capture carries the SAVE's ('RL_5'); the same area in another case
        is the same area."""
        capture = load_admitted_effective_capture('rl_5', 1)
        self.assertEqual(capture['area_key'], 'RL_5')
        with self.assertRaises(EffectiveAttributeError):
            load_admitted_effective_capture('l1_3', 1)

    def test_the_required_inputs_are_mandatory(self):
        """A capture that drops a required input is refused, never
        defaulted."""
        for name in ('rows', 'level', 'sublevel', 'condition', 'clamp_limit',
                     'flag', 'bonus_strength', 'bonus_constitution',
                     'server_record', 'native_values'):
            capture = _capture()
            capture[name] = None
            with self.assertRaises(EffectiveAttributeError):
                effective_attributes(capture)

    def test_a_capture_without_an_actor_is_refused(self):
        """The capture must name the actor it was read from."""
        with self.assertRaises(EffectiveAttributeError):
            effective_attributes(_capture(actor_key=None))

    def test_the_captured_inputs_reproduce_the_recovered_values(self):
        """The captured rows give the strength 8 and the constitution 15."""
        capture = load_admitted_effective_capture('RL_5', 1)
        strength = effective_attributes(dict(capture, native_values=[8, 15]))
        self.assertEqual(strength['strength'], 8)
        self.assertEqual(strength['constitution'], 15)

    def test_the_capture_digests_are_enforced(self):
        """A capture read from different bytes is refused, not published."""
        capture = load_admitted_effective_capture('rl_5', 1)
        self.assertEqual(len(capture['client_dll_sha256']), 64)
        self.assertEqual(len(capture['save_sha256']), 64)
        from hero_effective import _check_capture_digests
        with self.assertRaises(EffectiveAttributeError):
            _check_capture_digests(dict(capture, save_sha256='0' * 64))

    def test_the_capture_pins_its_actor_and_its_source(self):
        """The capture names the actor, the receiver and the digests."""
        capture = load_admitted_effective_capture('RL_5', 1)
        self.assertEqual(capture['actor_key'], 1)
        self.assertEqual(capture['receiver_global'], '0x12110EFC')
        self.assertEqual(capture['proxy_vtable'], '0x12131340')
        self.assertEqual(len(capture['client_dll_sha256']), 64)
        self.assertEqual(len(capture['save_sha256']), 64)

    def test_the_publication_refuses_without_the_native_arbitration(self):
        """The session publication never publishes an unarbitrated pair."""
        values, provenance, error = publish_session_effective_attributes('RL_5', 1)
        capture = load_admitted_effective_capture('RL_5', 1)
        if capture.get('native_values') is None:
            self.assertIsNone(values)
            self.assertIsNone(provenance)
            self.assertIn('native_values', error)
        else:
            self.assertIsNone(error)
            self.assertEqual(values['strength'], capture['native_values'][0])


if __name__ == '__main__':
    unittest.main()
