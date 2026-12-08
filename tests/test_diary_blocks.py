"""Diary block walk tests."""
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.diary_blocks import MARKER, diary_chunk, walk_blocks


class DiaryBlocksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.walk = walk_blocks(diary_chunk(1))

    def test_count(self):
        self.assertEqual(self.walk['count'], 42)

    def test_block_shape_census(self):
        sizes = Counter(bl['size'] for bl in self.walk['blocks'])
        self.assertEqual(sizes[22], 126)
        self.assertEqual(sizes[45], 41)
        self.assertEqual(sizes[8], 15)
        self.assertEqual(sizes[14], 15)
        self.assertEqual(sizes[2], 1)

    def test_blocks_start_with_marker(self):
        chunk = diary_chunk(1)
        import struct
        words = struct.unpack('<%di' % (len(chunk) // 4), chunk)
        for block in self.walk['blocks']:
            self.assertEqual(words[block['offset']], MARKER)

    def test_slot0_single_entry(self):
        walk = walk_blocks(diary_chunk(0))
        self.assertEqual(walk['count'], 1)
        self.assertEqual(len(walk['blocks']), 1)
        self.assertEqual(walk['blocks'][0]['size'], 2)

    def test_22block_pending_is_max(self):
        groups = {}
        for block in self.walk['blocks']:
            if block['size'] != 22:
                continue
            groups.setdefault(block['group'], []).append(block)
        checked = 0
        for blocks in groups.values():
            dated = [bl['stage'] for bl in blocks if bl['dated']]
            pending = [bl['stage'] for bl in blocks if not bl['dated']]
            if dated and pending:
                self.assertGreater(min(pending), max(dated))
                checked += 1
        self.assertGreater(checked, 20)

    def test_group_entries_equal_count(self):
        entries = {self.walk['head_group']}
        for block in self.walk['blocks']:
            if block['size'] == 45:
                entries.add(block['group'])
        self.assertEqual(self.walk['head_group'], 4)
        self.assertEqual(len(entries), 42)
        self.assertEqual(len(entries), self.walk['count'])

    def test_logical_22s_join_graph(self):
        from collections import Counter
        from replay.diary_blocks import logical_records
        records = logical_records(self.walk)
        sizes = Counter(rec['size'] for rec in records)
        self.assertEqual(sizes[22], 141)
        self.assertEqual(sizes[45], 41)

    def test_stage_texts_join_total(self):
        from replay.diary_blocks import stage_texts
        from replay.quest_tables import load_quest_tables
        texts = stage_texts(self.walk, load_quest_tables())
        self.assertEqual(len(texts), 126)
        self.assertEqual(texts[81]['tech'], 'L11_rouge_2')
        self.assertTrue(texts[81]['lit'])

    def test_current_quest_texts(self):
        from replay.diary_blocks import current_quest_texts
        from replay.quest_tables import load_quest_tables
        current = current_quest_texts(self.walk, load_quest_tables())
        self.assertEqual(len(current), 31)
        self.assertEqual(current[79]['tech'], 'L11_rouge_5')
        self.assertTrue(current[79]['lit'])

if __name__ == '__main__':
    unittest.main()
