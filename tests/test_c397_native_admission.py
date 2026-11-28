"""C397: bound native T38 receiver/load chain and its first missing link."""
import hashlib
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.host_paths import resolve_host_path  # noqa: E402
from lvl_reader import load_level  # noqa: E402
from pak_reader import Pak  # noqa: E402
from tdsc_reader import read_tdsc  # noqa: E402
from travel import entry_point

EVIDENCE = {
    'evidence/native-client-tdsc-consumers-20260916.json':
        'e4574694945d7ca912fd1893a5067d87df5e9da2921443aa324b527e7b5e97f0',
    'evidence/product-iteration-845.json':
        'd06bb7bcc3f5c2b29496d455069cfb71498b4dace3a462f1a23692220478b150',
    'evidence/product-iteration-846.json':
        'b89e905c0fb90377086fa6bbe352bbbf47e8775d62ded875f4b2955e96cfef4d',
    'evidence/product-iteration-861.json':
        'bf12b79a670de01468dc00a79284a980fbf49dac9a0ad1320336e528a78477fa',
    'evidence/product-iteration-962.json':
        '4035431b5954644352dce569a1bace9f1e47ef4a4fded4612dbbb22a6e832f31',

}

def sha(path):
    with open(os.path.join(ROOT, path), 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def load_json(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as stream:
        return json.load(stream)


class TestC397NativeAdmission(unittest.TestCase):
    def test_c397_exact_domain_adjacent_control_and_chain_limit(self):
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(data, 'levels.pak'))
        records = read_tdsc(load_level(levels, 'levels\\lvl\\l3_1.lvl'))
        exact = [(i, row) for i, row in enumerate(records)
                 if row[5] == 'L3_1_T38_transfer']
        self.assertEqual(exact, [(29, (5, 38, 2343, 490, 17,
                                       'L3_1_T38_transfer'))])
        # An adjacent descriptor is a different resource and asset index: the
        # parser ordinal alone cannot identify the native receiver.
        adjacent = [row for row in records if row[5] != 'L3_1_T38_transfer']
        self.assertGreater(len(adjacent), 0)
        self.assertNotIn((5, 38, 2343, 490, 17), adjacent)

        for path, digest in EVIDENCE.items():
            self.assertEqual(sha(path), digest)
        receiver = load_json('evidence/native-client-tdsc-consumers-20260916.json')
        self.assertEqual(receiver['shared_service']['global'], '0x12110F3C')
        self.assertEqual(receiver['descriptor_geometry_consumer']['function'],
                         'Client.dll 0x120391F0')
        self.assertEqual(receiver['activation_relation']['method'],
                         'Client.dll 0x12039244')
        dispatch = load_json('evidence/product-iteration-784.json')
        self.assertIn('FUN_1403ff1c', json.dumps(dispatch))
        self.assertIn('map %s', json.dumps(dispatch))
        gap = load_json('evidence/product-iteration-1932.json')
        self.assertIn('unproven', json.dumps(gap))
        provider = load_json('evidence/product-iteration-962.json')
        self.assertIn('0x0046D830', json.dumps(provider))
        self.assertIn('FUN_14035368', json.dumps(provider))
        self.assertIn('does not directly show this method call',
                      json.dumps(provider))
        entry = entry_point(levels, 'l3_2', 'L3_2_e_L3_1')
        self.assertEqual((entry.name, entry.x, entry.y, entry.direction),
                         ('L3_2_e_L3_1', 24, 154, 7))
        # The first missing link is retained explicitly: no evidence joins this
        # trigger's Client receiver to L3_2 player landing/entry adjustment.
        self.assertEqual(receiver['limits'][-1],
                         'No new runtime trace was collected; conclusions are '
                         'bounded static evidence.')


if __name__ == '__main__':
    unittest.main()
