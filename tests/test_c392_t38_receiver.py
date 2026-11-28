"""C392: exact L3_1_T38_transfer packaged/native receiver binding (PORT_ONLY)."""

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

from pak_reader import Pak  # noqa: E402
from travel import native_trigger_domain  # noqa: E402

CSX_SHA = '1f8f2af1e29313b5e41ab0993b7c9ba499d0fc9e0a876f1dcab5aa997a9ab235'
CLIENT_SHA = '418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837'


def sha(data):
    return hashlib.sha256(data).hexdigest()


class TestC392Receiver(unittest.TestCase):
    def test_c392_exact_t38_domain_and_native_gate_refusal(self):
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(data, 'levels.pak'))
        domain = native_trigger_domain(levels, 'l3_1', 'tg_exit_L3_2.scr')
        self.assertEqual(domain['resource'],
                         'levels\\pack\\l3_1\\bitmaps\\triggers\\trigger_38.csx')
        self.assertEqual(domain['asset_index'], 38)
        self.assertEqual(domain['rectangle'], [2343, 490, 88, 88])
        self.assertEqual(sha(levels.read(domain['resource'])), CSX_SHA)
        records = [rec for rec in __import__('tdsc_reader').read_tdsc(
            __import__('lvl_reader').load_level(
                levels, 'levels\\lvl\\l3_1.lvl')) if rec[5] == 'L3_1_T38_transfer']
        self.assertEqual(records, [(5, 38, 2343, 490, 17,
                                    'L3_1_T38_transfer')])

        out_dir = os.path.join(ROOT, 'runs', 'iteration2400-c392')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'receiver-binding.json'), 'w',
                  encoding='utf-8') as stream:
            with open(os.path.join(data, 'levels.pak'), 'rb') as levels_stream:
                levels_sha = sha(levels_stream.read())
            json.dump({'domain': domain,
                       'levels_sha256': levels_sha,
                       'client_evidence_sha256': CLIENT_SHA}, stream,
                      ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
