"""C414: strict schema28 closed L3_3/P333 checkpoint codec (PORT_ONLY)."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.host_paths import resolve_host_path
from pak_reader import Pak
import placed_checkpoint as pc

IDENTITY = {
    'level': 'l3_3', 'target': [173, 152], 'area_key': 'L3_1', 'seed': 12345,
    'entry_point': {'name': 'L3_3_e_L3_1', 'x': 157, 'y': 38, 'direction': 5,
                    'source_level': 'l3_1', 'script_name': 'tg_exit_L3_3.scr',
                    'target_level': 'l3_3'},
}
ORIGIN = {'level': 'l3_1', 'target': [194, 64], 'area_key': 'L3_1',
          'seed': 12345, 'start': [2208, 576]}
SESSION = {'day_night': 1.0, 'days_from_beginning': None,
           'dialog_enabled': {2: 100.0}, 'seed': 12345}
BLOBS = {'l3_3': b'fixture'}
DIGEST = '0' * 64


class TestC414L33P333Checkpoint(unittest.TestCase):
    def setUp(self):
        root = resolve_host_path('pak_data_dir')
        self.items = Pak(str(root / 'scripts.pak'))
        self.sdb = Pak(str(root / 'sdb.pak'))

    def encode(self, committed=None, walker=None, identity=None):
        return pc.encode_l33_p333_checkpoint(
            identity or IDENTITY, committed or pc.L33_P333_COMMITTED, {},
            walker or pc.L33_P333_WALKER, ORIGIN, [], BLOBS, SESSION,
            DIGEST, self.items, self.sdb)

    def test_round_trip_and_strict_refusals(self):
        payload = self.encode()
        self.assertEqual(pc.read_l33_p333_identity(payload)['walker'],
                         pc.L33_P333_WALKER)
        decoded = pc.decode_l33_p333_checkpoint(
            payload, IDENTITY, BLOBS, SESSION, DIGEST, self.items, self.sdb)
        self.assertEqual(decoded[0], pc.L33_P333_COMMITTED)
        self.assertEqual(decoded[4], pc.L33_P333_WALKER)
        self.assertEqual(decoded[5], ORIGIN)
        self.assertEqual(payload, self.encode())
        with self.assertRaises(pc.PlacedCheckpointError):
            self.encode(committed={'shantazhist_povtor': 2.0, 'result': 0.0})
        walked = dict(pc.L33_P333_WALKER, x=2011)
        with self.assertRaises(pc.PlacedCheckpointError):
            self.encode(walker=walked)
        wrong = dict(IDENTITY, seed=12346)
        with self.assertRaises(pc.PlacedCheckpointError):
            self.encode(identity=wrong)


if __name__ == '__main__':
    unittest.main()
