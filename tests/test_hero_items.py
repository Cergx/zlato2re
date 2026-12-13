"""Saved hero-wallet UID tests (board row 22)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from save_reader import load_world
from replay.hero_items import inventory_items, inventory_uids
from replay.item_labels import load_item_labels


def _world(slot):
    path = (ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Saves'
            / slot)
    return load_world(path.read_bytes())[1]


class HeroItemsTest(unittest.TestCase):
    def test_vertas_two_records(self):
        world = _world('slot0.sav')
        self.assertEqual(inventory_items(world), [(812, 1000), (1019, 1)])
        self.assertEqual(inventory_uids(world), [812, 1019])

    def test_cergx_variable_extra_records(self):
        items = inventory_items(_world('slot1.sav'))
        self.assertEqual(len(items), 124)
        self.assertEqual(items[:11], [
            (812, 64846), (920, 50), (1035, 1), (1507, 1), (919, 50),
            (407, 3), (439, 3), (1028, 1), (1029, 1), (938, 1),
            (1068, 1),
        ])
        self.assertEqual(inventory_uids(_world('slot1.sav'))[10], 1068)

    def test_slot2_variable_extra_records(self):
        items = inventory_items(_world('slot2.sav'))
        self.assertEqual(len(items), 79)
        self.assertEqual(items[:3], [(812, 19964), (414, 1), (412, 2)])

    def test_money_always_first(self):
        for slot in ('slot%d.sav' % n for n in range(10)):
            self.assertEqual(inventory_uids(_world(slot))[0], 812)

    def test_labels_join(self):
        labels = load_item_labels()
        self.assertEqual(labels[920]['lit'], 'Дробящие стрелы')
        self.assertEqual(labels[938]['tech'], 'POT_1_00_12')


if __name__ == '__main__':
    unittest.main()
