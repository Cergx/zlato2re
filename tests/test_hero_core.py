"""Hero-core port tests: both live sheets."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from save_reader import load_world
from replay.hero_core import parse_hero_core


def core_of(slot):
    buf = open(str(resolve_host_path('authoritative_zlato2') / 'Saves' / slot), 'rb').read()
    return parse_hero_core(load_world(buf)[1])


class CoreTests(unittest.TestCase):
    def test_cergx(self):
        c = core_of('slot1.sav')
        self.assertEqual(c['grid'], (56, 86))
        self.assertEqual(c['stats'], (8, 11, 20, 13, 9, 7, 11))
        self.assertEqual(c['xp'], 19389)
        self.assertEqual(c['xppts'], 91)

    def test_vertas(self):
        c = core_of('slot0.sav')
        self.assertEqual(c['grid'], (279, 71))
        self.assertEqual(c['stats'], (5, 5, 5, 5, 5, 5, 5))
        self.assertEqual(c['xp'], 0)
        self.assertEqual(c['xppts'], 300)


if __name__ == '__main__':
    unittest.main(verbosity=2)
