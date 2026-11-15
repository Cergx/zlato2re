"""Capture-source discipline for native-authored saves (C239)."""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
from save_reader import SavError, load_world  # noqa: E402
from save_browser import configured_save_slots  # noqa: E402

FIXTURES = ROOT / 'fixtures' / 'native-saves'
BASELINE = ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Saves'
VALID = FIXTURES / '2005-post-close.sav'
MIDWRITE = FIXTURES / '2006-post-close-midwrite.sav'
PROVENANCE = FIXTURES / 'provenance.json'


class TestSaveCaptureSource(unittest.TestCase):

    def test_fixture_digests_and_native_day0_headers(self):
        provenance = json.loads(PROVENANCE.read_text(encoding='utf-8'))
        for name in ('2005-post-close.sav', '2006-post-close-midwrite.sav'):
            raw = (FIXTURES / name).read_bytes()
            fact = provenance['fixtures'][name]
            self.assertEqual(len(raw), fact['bytes'])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), fact['sha256'])
        self.assertEqual(provenance['baseline']['sha256'],
                         hashlib.sha256((BASELINE / 'slot0.sav').read_bytes()).hexdigest())

    def test_both_native_post_fixtures_decode_but_day0_header_refuses(self):
        from save_reader import load_header
        for path in (VALID, MIDWRITE):
            with self.assertRaises(SavError) as caught:
                load_header(path.read_bytes())
            self.assertIn('timestamp', str(caught.exception))
            _magic, world = load_world(path.read_bytes())
            self.assertTrue(world)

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

    def test_invalid_header_refuses_and_stable_copy_retry_succeeds(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'slot0.sav'
            shutil.copy2(MIDWRITE, target)
            with self.assertRaises(SavError) as caught:
                configured_save_slots(tmp, capture_point='post-close')
            self.assertIn('no usable header', str(caught.exception))

            def finish_copy():
                time.sleep(0.3)
                shutil.copy2(BASELINE / 'slot0.sav', target)

            thread = threading.Thread(target=finish_copy)
            thread.start()
            try:
                slots = configured_save_slots(
                    tmp, capture_point='post-close', retry_seconds=3.0)
            finally:
                thread.join()
            self.assertEqual([slot.number for slot in slots], [0])
            self.assertEqual(slots[0].world_tag, 'BT_SCRN')
