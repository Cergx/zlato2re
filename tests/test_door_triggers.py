"""Door/trigger join tests (l1_3)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.door_triggers import load_doors


class DoorTriggersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doors = load_doors('l1_3')
        cls.by_name = {door['door']: door for door in cls.doors}

    def test_five_doors(self):
        self.assertEqual(len(self.doors), 5)
        self.assertEqual(
            [door['door'] for door in self.doors],
            ['door_mainkelya', 'door_sklad', 'door_kelya3', 'door_kelya2',
             'door_kelya1'])

    def test_warehouse_triggers(self):
        sklad = self.by_name['door_sklad']
        self.assertEqual(sklad['open'], 'L1_3_T16_to_open_sklad')
        self.assertEqual(sklad['close'], 'L1_3_T13_to_close_sklad')
        self.assertEqual(sklad['open_at'], (3042, 928))
        self.assertEqual(sklad['close_at'], (3000, 901))

    def test_all_triggers_resolve(self):
        for door in self.doors:
            self.assertIsNotNone(door['open_at'], door['door'])
            self.assertIsNotNone(door['close_at'], door['door'])

    def test_open_close_adjacent(self):
        for door in self.doors:
            x0, y0 = door['open_at']
            x1, y1 = door['close_at']
            self.assertLess(abs(x0 - x1) + abs(y0 - y1), 100)

    def test_l1_2_eight_doors(self):
        doors = load_doors('l1_2')
        self.assertEqual(len(doors), 8)
        by_name = {door['door']: door for door in doors}
        kuzna = by_name['door_kuzna']
        self.assertEqual(kuzna['open_at'], (3123, 2158))
        self.assertEqual(kuzna['close_at'], (3100, 2141))
        for door in doors:
            self.assertIsNotNone(door['open_at'])
            self.assertIsNotNone(door['close_at'])


if __name__ == '__main__':
    unittest.main()
