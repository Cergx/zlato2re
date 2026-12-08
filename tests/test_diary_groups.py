"""Diary 45-block group header tests."""
import struct
import sys
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.diary_blocks import diary_chunk, walk_blocks
from replay.diary_graph import diary_edges
from replay.diary_groups import group_headers


class DiaryGroupsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chunk = diary_chunk(1)
        cls.walk = walk_blocks(cls.chunk)
        cls.headers = group_headers(cls.walk, cls.chunk)

    def test_count(self):
        self.assertEqual(len(self.headers), 41)

    def test_first_header_spot(self):
        self.assertEqual(self.headers[0], {
            'section': 3, 'offered': 6, 'flag': 1, 'ref_id': 216,
            'date': (1125, 8, 21), 'chapter': -1, 'entry': (6, 7, 1)})

    def test_offered_edges_or_unreached(self):
        edges = set(diary_edges(self.chunk))
        words = struct.unpack('<%di' % (len(self.chunk) // 4),
                              self.chunk)
        mins = set()
        seen = set()
        by_group = defaultdict(set)
        for block in self.walk['blocks']:
            if block['size'] == 22:
                w = words[block['offset']:block['offset'] + 22]
                by_group[w[1]].add(w[2])
                seen.add(w[2])
        mins = set(min(s) for s in by_group.values())
        edged = unreached = 0
        for header in self.headers:
            offer = header['offered']
            if any((offer, m) in edges for m in mins):
                edged += 1
            else:
                unreached += 1
                self.assertNotIn(offer, seen)
        self.assertEqual((edged, unreached), (38, 3))

    def test_unreached_spots(self):
        offers = sorted(h['offered'] for h in self.headers)
        for stage in (71, 383, 544):
            self.assertIn(stage, offers)

    def test_entry_echoes_offer(self):
        for header in self.headers:
            offer, nxt, _flag = header['entry']
            self.assertEqual((offer, nxt),
                             (header['offered'], header['offered'] + 1))

    def test_ref_id_collides(self):
        from collections import Counter
        ids = Counter(h['ref_id'] for h in self.headers)
        self.assertEqual((len(self.headers), len(ids)), (41, 40))
        self.assertEqual(ids[481], 2)

    def test_chapters_group_hubs(self):
        from collections import Counter
        chapters = Counter(h['chapter'] for h in self.headers)
        self.assertEqual(chapters[-1], 10)
        self.assertEqual(chapters[15], 5)
        by_offer = {h['offered']: h['chapter'] for h in self.headers}
        self.assertEqual(
            [by_offer[s] for s in (79, 85, 351, 357, 363)], [2, 2, 13, 13, 13])


if __name__ == '__main__':
    unittest.main(verbosity=2)
