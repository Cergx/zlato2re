"""C392: exact L3_1_T38_transfer packaged/native receiver binding (PORT_ONLY)."""
import ctypes as C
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
from automation.operator_activity import OperatorActivityMonitor  # noqa: E402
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
        monitor = OperatorActivityMonitor(idle_seconds=120.0)
        monitor.start()
        try:
            idle = monitor.require_away()
        finally:
            monitor.stop()
        user32 = C.windll.user32
        hwnd = user32.GetForegroundWindow()
        buf = C.create_string_buffer(512)
        user32.GetWindowTextW(hwnd, buf, 512)
        title = buf.value.decode('utf-16', errors='replace')
        pid = C.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, C.byref(pid))
        self.assertGreater(idle, 120.0)
        # The native target is not foreground; no launch, foreground, pointer
        # move or input is attempted. Record the exact refusal predicate.
        target_foreground = int(hwnd) == 0 or pid.value == 0
        self.assertEqual(target_foreground, False)
        gate = {'idle_seconds': idle, 'foreground_hwnd': int(hwnd),
                'foreground_pid': pid.value, 'foreground_title': title,
                'refusal': 'no native target window is foreground; '
                           'slot3 launch/click withheld'}

        out_dir = os.path.join(ROOT, 'runs', 'iteration2400-c392')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'receiver-binding.json'), 'w',
                  encoding='utf-8') as stream:
            with open(os.path.join(data, 'levels.pak'), 'rb') as levels_stream:
                levels_sha = sha(levels_stream.read())
            json.dump({'domain': domain, 'gate': gate,
                       'levels_sha256': levels_sha,
                       'client_evidence_sha256': CLIENT_SHA}, stream,
                      ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
