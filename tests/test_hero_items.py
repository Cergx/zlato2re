"""Hero inventory uid-walk tests (row 22)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from save_reader import load_world
from replay.hero_items import inventory_uids
from replay.item_labels import load_item_labels


def _hero(slot):
    path = (ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Saves'
            / slot)
    world = load_world(path.read_bytes())[1]
    start = world.find(b'BT_HERO ')
    return world[start:world.find(b'BT_', start + 8)]


class HeroItemsTest(unittest.TestCase):
    def test_vertas_two_records(self):
        self.assertEqual(inventory_uids(_hero('slot0.sav')), [812, 1019])

    def test_cergx_ten_records(self):
        self.assertEqual(inventory_uids(_hero('slot1.sav')),
                         [812, 920, 1035, 1507, 919, 407, 439, 1028, 1029,
                          938])

    def test_slot2_stops_at_zero(self):
        self.assertEqual(inventory_uids(_hero('slot2.sav')), [812, 414, 16])

    def test_vertas_amounts(self):
        from replay.hero_items import inventory_items
        self.assertEqual(inventory_items(_hero('slot0.sav')),
                         [(812, 1000), (1019, 1)])

    def test_cergx_amounts(self):
        from replay.hero_items import inventory_items
        items = dict(inventory_items(_hero('slot1.sav')))
        self.assertEqual(items[812], 64846)
        self.assertEqual(items[920], 50)
        self.assertEqual(items[919], 50)
        self.assertEqual(items[407], 3)
        self.assertEqual(items[938], 1)

    def test_zemfira_block(self):
        from replay.hero_items import inventory_items
        self.assertEqual(inventory_items(_hero('slot1.sav'), start=1010),
                         [(1068, 1), (924, 50), (438, 1), (1486, 1),
                          (46, 1)])

    def test_slot4_block2_refused(self):
        from replay.hero_items import inventory_items
        with self.assertRaises(ValueError):
            inventory_items(_hero('slot4.sav'), start=1010)

    def test_money_always_first(self):
        for slot in ('slot%d.sav' % n for n in range(10)):
            self.assertEqual(inventory_uids(_hero(slot))[0], 812)

    def test_labels_join(self):
        labels = load_item_labels()
        self.assertEqual(labels[920]['lit'], 'Дробящие стрелы')
        self.assertEqual(labels[938]['tech'], 'POT_1_00_12')


if __name__ == '__main__':
    unittest.main()
