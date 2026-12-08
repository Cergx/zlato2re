"""Item label join tests (row 21)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.item_labels import load_item_labels


class ItemLabelsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_item_labels()

    def test_count(self):
        self.assertEqual(len(self.items), 1848)

    def test_quest_spots(self):
        self.assertEqual(self.items[971]['tech'], 'QST_1_0_1')
        self.assertEqual(self.items[971]['lit'], 'Разрешение на выдачу оружия')
        self.assertEqual(self.items[1019]['tech'], 'QST_1_0_51')
        self.assertEqual(self.items[1019]['lit'], 'Браслет Алдана')

    def test_weapon_spots(self):
        self.assertEqual(self.items[713]['tech'], 'BOW_1_01_1')
        self.assertEqual(self.items[919]['tech'], 'ARW_1_0_2')


if __name__ == '__main__':
    unittest.main()
