"""Diary meta-word skip tests."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.diary_blocks import diary_chunk, walk_blocks
from replay.diary_meta import meta_is_runtime


class DiaryMetaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        chunk = diary_chunk(1)
        words = struct.unpack('<%di' % (len(chunk) // 4), chunk)
        cls.blocks = [
            words[b['offset']:b['offset'] + 22]
            for b in walk_blocks(chunk)['blocks'] if b['size'] == 22]

    def test_all_slot1_blocks_look_runtime(self):
        runtime = sum(1 for b in self.blocks if meta_is_runtime(b))
        self.assertEqual((len(self.blocks), runtime), (126, 125))

    def test_dateless_zero_meta_counts(self):
        blank = (335564595, 1, 2, 0, 0, 0) + (0,) * 9 + (0, 0, 0, 0, 0, 0, 0)
        self.assertTrue(meta_is_runtime(blank))

    def test_code_pointer_counts(self):
        block = [0] * 22
        block[7] = 0x14048441
        self.assertTrue(meta_is_runtime(tuple(block)))

    def test_short_block_refused(self):
        with self.assertRaises(ValueError):
            meta_is_runtime((0,) * 8)


if __name__ == '__main__':
    unittest.main(verbosity=2)
