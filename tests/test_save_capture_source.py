"""Capture-source and day-zero provenance for native saves (C239/C241)."""
import hashlib
import json
import shutil
import struct
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
from save_reader import SavError, load_header, load_world  # noqa: E402
from save_browser import configured_save_slots  # noqa: E402

FIXTURES = ROOT / 'fixtures' / 'native-saves'
BASELINE = ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Saves'
VALID = FIXTURES / '2005-post-close.sav'
SECOND = FIXTURES / '2006-post-close-midwrite.sav'
PROVENANCE = FIXTURES / 'provenance.json'


def bad_weekday_copy(source, target):
    raw = bytearray(source.read_bytes())
    struct.pack_into('<H', raw, 28, 8)
    target.write_bytes(bytes(raw))


class TestSaveCaptureSource(unittest.TestCase):

    def test_fixture_digests_and_weekday_zero_headers(self):
        provenance = json.loads(PROVENANCE.read_text(encoding='utf-8'))
        for name in ('2005-post-close.sav', '2006-post-close-midwrite.sav'):
            raw = (FIXTURES / name).read_bytes()
            fact = provenance['fixtures'][name]
            self.assertEqual(len(raw), fact['bytes'])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), fact['sha256'])
            header = load_header(raw)
            self.assertTrue(header.weekday_zero)
            self.assertEqual((header.month, header.day), (11, 15))
        self.assertEqual(provenance['baseline']['sha256'],
                         hashlib.sha256((BASELINE / 'slot0.sav').read_bytes()).hexdigest())

    def test_both_native_post_fixtures_load_green_through_live_route(self):
        for path in (VALID, SECOND):
            _magic, world = load_world(path.read_bytes())
            self.assertTrue(world)
            with tempfile.TemporaryDirectory() as tmp:
                shutil.copy2(path, Path(tmp) / 'slot0.sav')
                slots = configured_save_slots(tmp, capture_point='post-close')
                self.assertEqual([slot.number for slot in slots], [0])
                self.assertEqual(slots[0].saved_time, (2026, 11, 15, 2,
                                                      5 if path == VALID else 9,
                                                      25 if path == VALID else 33))

    def test_in_dialogue_baseline_equality_is_named_and_installs_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy2(BASELINE / 'slot0.sav', Path(tmp) / 'slot0.sav')
            with self.assertRaises(SavError) as caught:
                configured_save_slots(tmp, baseline_dir=BASELINE,
                                      capture_point='in-dialogue')
            self.assertIn('equals the baseline', str(caught.exception))
            self.assertIn('F5 does not write during dialogue',
                          str(caught.exception))

    def test_missing_baseline_refuses_in_dialogue_capture(self):
        with tempfile.TemporaryDirectory() as tmp, \
                tempfile.TemporaryDirectory() as other:
            shutil.copy2(VALID, Path(tmp) / 'slot0.sav')
            with self.assertRaises(SavError) as caught:
                configured_save_slots(tmp, baseline_dir=other,
                                      capture_point='in-dialogue')
            self.assertIn('has no baseline', str(caught.exception))

    def test_non_dayzero_invalid_header_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_weekday_copy(VALID, Path(tmp) / 'slot0.sav')
            with self.assertRaises(SavError) as caught:
                configured_save_slots(tmp, capture_point='post-close')
            self.assertIn('no usable header', str(caught.exception))
            self.assertIn('timestamp', str(caught.exception))

    def test_invalid_header_refuses_and_stable_copy_retry_succeeds(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'slot0.sav'
            bad_weekday_copy(VALID, target)
            with self.assertRaises(SavError) as caught:
                configured_save_slots(tmp, capture_point='post-close')
            self.assertIn('no usable header', str(caught.exception))

            def finish_copy():
                time.sleep(0.3)
                shutil.copy2(VALID, target)

            thread = threading.Thread(target=finish_copy)
            thread.start()
            try:
                slots = configured_save_slots(
                    tmp, capture_point='post-close', retry_seconds=3.0)
            finally:
                thread.join()
            self.assertEqual([slot.number for slot in slots], [0])
            self.assertEqual(slots[0].world_tag, 'BT_SCRN')


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
