"""Hero-card port tests: both live sheets end to end."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from save_reader import load_world
from replay.hero_card import hero_card


def card_of(slot):
    buf = open(str(resolve_host_path('authoritative_zlato2') / 'Saves' / slot), 'rb').read()
    return hero_card(load_world(buf)[1])


class CardTests(unittest.TestCase):
    def test_vertas_card(self):
        self.assertEqual(card_of('slot0.sav'), {
            'name': 'Вертас', 'level': 1, 'xp': 0, 'xppts': 300,
            'stats': (5, 5, 5, 5, 5, 5, 5), 'grid': (279, 71),
            'date': (1124, 5, 11), 'time': (6, 52), 'combat': False,
            'worn': ()})

    def test_cergx_card(self):
        self.assertEqual(card_of('slot1.sav'), {
            'name': 'Cergx', 'level': 20, 'xp': 19389, 'xppts': 91,
            'stats': (8, 11, 20, 13, 9, 7, 11), 'grid': (56, 86),
            'date': (1125, 9, 11), 'time': (21, 5), 'combat': True,
            'worn': ((11, 265, 1), (17, 233, 1), (15, 6, 1), (16, 155, 1),
                     (4, 702, 1), (9, 922, 50), (12, 297, 1), (14, 381, 1),
                     (17, 236, 1), (15, 76, 1))})


if __name__ == '__main__':
    unittest.main(verbosity=2)
