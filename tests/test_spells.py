"""Spell reference join tests (row 20)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.spells import load_spells


class SpellsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spells = load_spells()

    def test_table_sizes(self):
        lit = sum(1 for s in self.spells.values() if s['lit'] is not None)
        tech = sum(1 for s in self.spells.values() if s['tech'] is not None)
        desc = sum(1 for s in self.spells.values() if s['desc'] is not None)
        self.assertEqual((lit, tech, desc), (78, 97, 79))

    def test_combat_spots(self):
        self.assertEqual(self.spells[52]['lit'], 'Сияющая мерзость')
        self.assertEqual(self.spells[52]['tech'], 'natr_acid_cloud')
        self.assertEqual(self.spells[54]['lit'], 'Древесные корни')
        self.assertEqual(self.spells[55]['lit'], 'Лечение')
        self.assertEqual(self.spells[55]['tech'], 'natr_heal')

    def test_overlay_desc_wins(self):
        self.assertTrue(self.spells[22]['desc'].endswith(
            'за счет интеллекта и мудрости.'))

    def test_desc_nonempty_where_present(self):
        descs = [s['desc'] for s in self.spells.values() if s['desc']]
        self.assertEqual(len(descs), 79)
        self.assertTrue(all(len(d) > 10 for d in descs))


if __name__ == '__main__':
    unittest.main()
