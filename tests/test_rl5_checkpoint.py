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
        self.assertEqual(restored.cell, (72, 80))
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
