"""Diary graph edge tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from save_reader import load_world
from replay.diary_graph import diary_edges
from replay.quest_tables import load_quest_tables


def _diary(slot):
    path = (ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Saves'
            / slot)
    world = load_world(path.read_bytes())[1]
    start = world.find(b'BT_DIARY')
    return world[start:world.find(b'BT_', start + 8)]


def _stem(quests, tid):
    return (quests.get(tid) or {}).get('tech', '').split('_')[0]


class DiaryGraphTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.quests = load_quest_tables()
        cls.edges = diary_edges(_diary('slot1.sav'))

    def test_edge_count(self):
        self.assertEqual(len(self.edges), 182)

    def test_internal_vs_unlock_split(self):
        internal = [edge for edge in self.edges
                    if _stem(self.quests, edge[1]).startswith(
                        _stem(self.quests, edge[0]))
                    or _stem(self.quests, edge[0]).startswith(
                        _stem(self.quests, edge[1]))]
        self.assertEqual(len(internal), 141)
        self.assertEqual(len(self.edges) - len(internal), 41)

    def test_unlock_spots(self):
        self.assertIn((10, 463), self.edges)   # orden_4 -> axe
        self.assertIn((5, 482), self.edges)    # tower_5 -> road
        self.assertIn((2, 544), self.edges)    # tower_2 -> L19_sword

    def test_internal_spots(self):
        self.assertIn((463, 465), self.edges)  # axe -> axe_2
        self.assertIn((494, 503), self.edges)  # book -> book_10
        self.assertIn((504, 510), self.edges)  # bag -> bag_6

    def test_slot0_has_no_marked_edges(self):
        # slot0's single pair (482,483) sits at first-record offsets
        # without the late marker (pinned in test_quest_tables).
        self.assertEqual(diary_edges(_diary('slot0.sav')), [])

    def test_family_grouping_invariant(self):
        from replay.diary_graph import family_stages
        tech_of = {sid: v['tech'] for sid, v in self.quests.items()}
        grouped = family_stages(self.edges, tech_of)
        # 40 follows from the stem rule (re-justify if it changes);
        # the total and memberships below are the independent pins.
        self.assertEqual(len(grouped), 40)
        total = sum(len(stages) for stages in grouped.values())
        self.assertEqual(total, 182)
        self.assertIn(510, grouped['bag'])
        self.assertIn(465, grouped['axe'])

    def test_family_grouping_refuses_unknown(self):
        from replay.diary_graph import family_stages
        with self.assertRaises(KeyError):
            family_stages([(9999, 1)], {0: 'tower'})

    def test_current_stages(self):
        from replay.diary_graph import current_stages
        tech_of = {sid: v['tech'] for sid, v in self.quests.items()}
        current = current_stages(self.edges, tech_of)
        self.assertEqual(len(current), 40)
        self.assertEqual(current['bag'], 536)
        self.assertEqual(current['tower'], 3)
        self.assertEqual(current['road'], 487)
        self.assertEqual(current['helm'], 521)

    def test_edge_context_labels(self):
        from replay.diary_graph import edge_context
        labels = edge_context(_diary('slot1.sav'))
        self.assertEqual(len(labels), 182)
        self.assertEqual(labels.count('SSSS'), 73)
        self.assertTrue(all(set(w) <= set('SPMT') for w in labels))


if __name__ == '__main__':
    unittest.main()
