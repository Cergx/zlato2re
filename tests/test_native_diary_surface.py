"""Quest/diary persistence surface spans on the pinned native saves."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
from save_reader import load_vars, load_world  # noqa: E402

FILES = {
    'baseline': ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Saves' / 'slot0.sav',
    '2005': ROOT / 'fixtures' / 'native-saves' / '2005-post-close.sav',
    '2006': ROOT / 'fixtures' / 'native-saves' / '2006-post-close-midwrite.sav',
}
DIARY_OFFSET = 836621
DIARY_LENGTH = 188
HSTRY_OFFSET = 836821
HSTRY_LENGTH = 384
CHANGED = {
    '2005': ((836677, 6, 7),
             (836681, 28, 45),
             (836685, 2, 34),
             (836689, 280, 620),
             (836773, 6, 7),
             (836777, 28, 45),
             (836781, 2, 34),
             (836785, 280, 620)),
    '2006': ((836677, 6, 7),
             (836681, 28, 48),
             (836685, 2, 53),
             (836689, 280, 640),
             (836773, 6, 7),
             (836777, 28, 48),
             (836781, 2, 53),
             (836785, 280, 640)),
}


class TestNativeDiarySurface(unittest.TestCase):

    def test_diary_and_history_chunk_spans(self):
        for label, path in FILES.items():
            with self.subTest(label=label):
                world = load_world(path.read_bytes())[1]
                self.assertEqual(world.find(b'BT_DIARY'), DIARY_OFFSET)
                self.assertEqual(world.find(b'BT_HSTRY'), HSTRY_OFFSET)
                self.assertEqual(struct.unpack_from('<I', world, DIARY_OFFSET + 8)[0], DIARY_LENGTH)
                self.assertEqual(struct.unpack_from('<I', world, HSTRY_OFFSET + 8)[0], HSTRY_LENGTH)
                self.assertEqual(DIARY_OFFSET + 12 + DIARY_LENGTH, HSTRY_OFFSET)
                self.assertEqual(HSTRY_OFFSET + 12 + HSTRY_LENGTH, world.find(b'BT_HERO '))

    def test_post_diary_clock_words_change_and_history_is_byte_identical(self):
        base = load_world(FILES['baseline'].read_bytes())[1]
        for label in ('2005', '2006'):
            world = load_world(FILES[label].read_bytes())[1]
            for offset, before, after in CHANGED[label]:
                self.assertEqual(struct.unpack_from('<I', base, offset)[0], before)
                self.assertEqual(struct.unpack_from('<I', world, offset)[0], after)
            self.assertEqual(world[HSTRY_OFFSET:HSTRY_OFFSET + 12 + HSTRY_LENGTH],
                             base[HSTRY_OFFSET:HSTRY_OFFSET + 12 + HSTRY_LENGTH])

    def test_quest_request_ids_are_absent_from_the_decoded_save_surface(self):
        for label, path in FILES.items():
            with self.subTest(label=label):
                world = load_world(path.read_bytes())[1]
                self.assertEqual(world.find(b'road'), -1)
                rows = load_vars(world)[1]
                quest_named = [name for name, _value, _flags in rows
                               if any(token in name.lower()
                                      for token in ('road', 'stage', 'quest'))]
                self.assertEqual(quest_named, ['L1_Svetlograd_s1_MainQuest'])
                for command_id in (0x07000004, 0x07000001):
                    self.assertEqual(world.find(struct.pack('<I', command_id)), -1)


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
