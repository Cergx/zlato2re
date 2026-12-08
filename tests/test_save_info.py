"""BT_INFO port tests: all authoritative saves plus scratch pair."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from save_reader import load_world
from replay.save_info import current_date, is_combat_save, parse_bt_info, save_time


def info_of(slot):
    buf = open(str(resolve_host_path('authoritative_zlato2') / 'Saves' / slot), 'rb').read()
    return parse_bt_info(load_world(buf)[1])


class InfoTests(unittest.TestCase):
    def test_names(self):
        self.assertEqual(info_of('slot0.sav')[0], 'Вертас')
        self.assertEqual(info_of('slot1.sav')[0], 'Cergx')

    def test_combat_flag(self):
        self.assertFalse(is_combat_save(info_of('slot0.sav')[1]))
        self.assertTrue(is_combat_save(info_of('slot1.sav')[1]))

    def test_dates(self):
        self.assertEqual(current_date(info_of('slot0.sav')[1]), (1124, 5, 11))
        self.assertEqual(current_date(info_of('slot1.sav')[1]), (1125, 9, 11))

    def test_caption_times(self):
        self.assertEqual(save_time(info_of('slot0.sav')[1]), (6, 52))
        self.assertEqual(save_time(info_of('slot1.sav')[1]), (21, 5))


if __name__ == '__main__':
    unittest.main(verbosity=2)
