"""Keyed BT_DIARY population in the pinned native saves (C243 r2)."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
from save_reader import load_world  # noqa: E402

FILES = {
    'baseline': ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Saves' / 'slot0.sav',
    '2005': ROOT / 'fixtures' / 'native-saves' / '2005-post-close.sav',
    '2006': ROOT / 'fixtures' / 'native-saves' / '2006-post-close-midwrite.sav',
}
DIARY_BODY = 836633
DIARY_LENGTH = 188
RECORD0 = DIARY_BODY + 8
RECORD1 = DIARY_BODY + 96
STRIDE = 88


class TestNativeDiaryKeyedRecords(unittest.TestCase):

    def _body(self, path):
        world = load_world(path.read_bytes())[1]
        return world[DIARY_BODY:DIARY_BODY + DIARY_LENGTH]

    def test_two_keyed_records_resolve_road_and_stage_keys(self):
        for label, path in FILES.items():
            with self.subTest(label=label):
                body = self._body(path)
                header = struct.unpack_from('<2I', body, 0)
                self.assertEqual(header, (1, 2))
                rec0 = struct.unpack_from('<5I', body, RECORD0 - DIARY_BODY)
                rec1 = struct.unpack_from('<5I', body, RECORD1 - DIARY_BODY)
                self.assertEqual(rec0[:4], (482, 1, 0, 1))
                self.assertEqual(rec1[:4], (482, 483, 0, 0xffffffff))
                self.assertEqual(len(body), 8 + 2 * STRIDE + 4)

    def test_root_sentinel_child_is_absent_from_this_keyed_population(self):
        for label, path in FILES.items():
            with self.subTest(label=label):
                body = self._body(path)
                children = [struct.unpack_from('<I', body, start + 4)[0]
                            for start in (RECORD0 - DIARY_BODY, RECORD1 - DIARY_BODY)]
                self.assertNotIn(0xffffffff, children)
                self.assertEqual(children, [1, 483])

    def test_records_are_population_identical_and_only_date_words_differ(self):
        baseline = self._body(FILES['baseline'])
        for label in ('2005', '2006'):
            body = self._body(FILES[label])
            for start in (0, 8, RECORD0 - DIARY_BODY, RECORD1 - DIARY_BODY):
                for offset in range(0, 16, 4):
                    self.assertEqual(struct.unpack_from('<I', body, start + offset)[0],
                                     struct.unpack_from('<I', baseline, start + offset)[0])
            # Key/child/status words are population-identical; only date/pointer
            # regions change between baseline and the post-close saves.
            self.assertEqual(struct.unpack_from('<4I', body, RECORD0 - DIARY_BODY),
                             struct.unpack_from('<4I', baseline, RECORD0 - DIARY_BODY))
            self.assertEqual(struct.unpack_from('<4I', body, RECORD1 - DIARY_BODY),
                             struct.unpack_from('<4I', baseline, RECORD1 - DIARY_BODY))
