"""Contract tests for the strict PORT_ONLY RL_5 checkpoint profile."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if os.path.join(ROOT, 'replay') not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, 'replay'))

from rl5_checkpoint import (decode_checkpoint, encode_checkpoint,
                            load_checkpoint, save_checkpoint)

BLOBS = {'levels.pak': b'L' * 64, 'scripts.pak': b'S' * 64, 'sdb.pak': b'D' * 64}

SESSION = {
    'camera': (176, 342),
    'world_position': (868, 723),
    'cell': (72, 80),
    'float_world': (868.75, 723.5),
    'heading': 4,
    'camera_follow_enabled': True,
    'party_members': ['L2_1.P143_Zemfira'],
    'session_overrides': {'L23_zevfira_povtor': 4.0},
    'policies': {'L2_1.P143_Zemfira': 1},
    'policy_flags': {'L2_1.P143_Zemfira': 0},
}


class TestRl5Checkpoint(unittest.TestCase):

    def test_round_trip_preserves_the_settled_session_state(self):
        payload = encode_checkpoint(SESSION, BLOBS)
        restored = decode_checkpoint(payload, lambda: BLOBS)
        self.assertEqual(restored.camera, (176, 342))
        self.assertEqual(restored.world_position, (868, 723))
        self.assertEqual(restored.float_world, (868.75, 723.5))
        self.assertEqual(restored.cell, (72, 80))
        self.assertEqual(restored.heading, 4)
        self.assertTrue(restored.camera_follow_enabled)
        self.assertEqual(restored.party_members, ('L2_1.P143_Zemfira',))
        self.assertEqual(restored.session_overrides, {'L23_zevfira_povtor': 4.0})
        self.assertEqual(restored.policies, {'L2_1.P143_Zemfira': 1})
        self.assertEqual(restored.policy_flags, {'L2_1.P143_Zemfira': 0})


    def test_foreign_resources_are_refused(self):
        payload = encode_checkpoint(SESSION, BLOBS)
        with self.assertRaises(ValueError):
            decode_checkpoint(payload, lambda: {
                'levels.pak': b'X' * 64, 'scripts.pak': b'S' * 64,
                'sdb.pak': b'D' * 64})

    def test_a_policy_outside_the_roster_is_refused(self):
        session = dict(SESSION)
        session['policies'] = {'L2_1.P143_Other': 1}
        with self.assertRaises(ValueError):
            encode_checkpoint(session, BLOBS)

    def test_absent_roster_retains_the_named_order(self):
        session = dict(SESSION)
        session['party_members'] = []
        payload = encode_checkpoint(session, BLOBS)
        restored = decode_checkpoint(payload, lambda: BLOBS)
        self.assertEqual(restored.party_members, ())
        self.assertEqual(restored.policies, {'L2_1.P143_Zemfira': 1})
        self.assertEqual(restored.policy_flags, {'L2_1.P143_Zemfira': 0})

    def test_a_roster_member_outside_the_admission_is_refused(self):
        session = dict(SESSION)
        session['party_members'] = ['L2_1.P143_Other']
        session['policies'] = {}
        session['policy_flags'] = {}
        with self.assertRaises(ValueError):
            encode_checkpoint(session, BLOBS)

    def test_a_tampered_payload_is_refused(self):
        import json
        document = json.loads(encode_checkpoint(SESSION, BLOBS).decode('utf-8'))
        document['camera'] = [1, 2, 3]
        with self.assertRaises(ValueError):
            decode_checkpoint(json.dumps(document).encode('utf-8'), lambda: BLOBS)

    def test_a_foreign_profile_is_refused(self):
        import json
        document = json.loads(encode_checkpoint(SESSION, BLOBS).decode('utf-8'))
        document['profile'] = 'calculated-kotar-closed-session-v1'
        with self.assertRaises(ValueError):
            decode_checkpoint(json.dumps(document).encode('utf-8'), lambda: BLOBS)

    def test_the_file_round_trip_is_atomic_and_strict(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, 'checkpoint.json')
            length = save_checkpoint(path, SESSION, BLOBS)
            self.assertGreater(length, 0)
            restored = load_checkpoint(path, lambda: BLOBS)
            self.assertEqual(restored.policies, {'L2_1.P143_Zemfira': 1})
            self.assertEqual(
                sorted(os.listdir(directory)), ['checkpoint.json'])


    def test_a_cell_that_disagrees_with_the_position_is_refused(self):
        session = dict(SESSION)
        session['cell'] = (71, 79)
        with self.assertRaises(ValueError):
            encode_checkpoint(session, BLOBS)

    def test_a_duplicate_roster_member_is_refused(self):
        session = dict(SESSION)
        session['party_members'] = ['L2_1.P143_Zemfira', 'L2_1.P143_Zemfira']
        with self.assertRaises(ValueError):
            encode_checkpoint(session, BLOBS)


    def test_duplicate_roster_in_checkpoint_is_refused(self):
        import json
        document = json.loads(encode_checkpoint(SESSION, BLOBS).decode('utf-8'))
        document['party_members'] *= 2
        with self.assertRaisesRegex(ValueError, 'duplicate member'):
            decode_checkpoint(json.dumps(document).encode('utf-8'), lambda: BLOBS)

    def test_schema_requires_an_exact_integer_type(self):
        import json
        for schema in (True, 1.0):
            with self.subTest(schema=schema):
                document = json.loads(
                    encode_checkpoint(SESSION, BLOBS).decode('utf-8'))
                document['schema'] = schema
                with self.assertRaisesRegex(ValueError, 'schema'):
                    decode_checkpoint(json.dumps(document).encode('utf-8'),
                                      lambda: BLOBS)
    def test_heading_and_follow_are_strict_on_write(self):
        for field, values in (
                ('heading', (True, 8, 10, 1.0)),
                ('camera_follow_enabled', (0, 1, 'true'))):
            for value in values:
                with self.subTest(field=field, value=value):
                    session = dict(SESSION)
                    session[field] = value
                    with self.assertRaises(ValueError):
                        encode_checkpoint(session, BLOBS)

    def test_heading_and_follow_are_strict_on_read(self):
        import json
        for field, value in (('heading', 8),
                             ('heading', True),
                             ('camera_follow_enabled', 1)):
            with self.subTest(field=field, value=value):
                document = json.loads(
                    encode_checkpoint(SESSION, BLOBS).decode('utf-8'))
                document[field] = value
                with self.assertRaises(ValueError):
                    decode_checkpoint(json.dumps(document).encode('utf-8'),
                                      lambda: BLOBS)

    def test_previous_checkpoint_schema_is_rejected(self):
        import json
        document = json.loads(encode_checkpoint(SESSION, BLOBS).decode('utf-8'))
        document['schema'] = 1
        document['profile'] = 'calculated-rl5-settled-session-v1'
        with self.assertRaisesRegex(ValueError, 'schema'):
            decode_checkpoint(json.dumps(document).encode('utf-8'), lambda: BLOBS)


    def test_float_world_must_be_finite_and_match_world_position(self):
        import json
        for value in ((True, 723.5), (float('nan'), 723.5), (869.0, 723.5)):
            with self.subTest(value=value):
                session = dict(SESSION)
                session['float_world'] = value
                with self.assertRaises(ValueError):
                    encode_checkpoint(session, BLOBS)

        document = json.loads(encode_checkpoint(SESSION, BLOBS).decode('utf-8'))
        document['float_world'][0] = 869.0
        with self.assertRaisesRegex(ValueError, 'float world'):
            decode_checkpoint(json.dumps(document).encode('utf-8'), lambda: BLOBS)
    def test_position_pairs_require_integer_coordinates_on_write(self):
        for field, value in (('camera', (True, 342)),
                             ('world_position', (868.5, 723)),
                             ('cell', (72, 80.0))):
            with self.subTest(field=field):
                session = dict(SESSION)
                session[field] = value
                with self.assertRaisesRegex(ValueError, 'integer'):
                    encode_checkpoint(session, BLOBS)

    def test_position_pairs_require_integer_coordinates_on_read(self):
        import json
        document = json.loads(encode_checkpoint(SESSION, BLOBS).decode('utf-8'))
        document['world_position'][0] = 868.5
        with self.assertRaisesRegex(ValueError, 'integer'):
            decode_checkpoint(json.dumps(document).encode('utf-8'),
                              lambda: BLOBS)
    def test_the_identity_binds_the_session_inputs(self):
        # The identity is the digests of the archives AND of the session
        # inputs; a different identity is refused.
        payload = encode_checkpoint(SESSION, BLOBS)
        with self.assertRaises(ValueError):
            decode_checkpoint(payload, lambda: dict(BLOBS, **{'save:slot1.sav': b'S'}))

if __name__ == '__main__':
    unittest.main()
