"""Hero spellbook tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from automation.host_paths import resolve_host_path
from save_reader import load_world
from replay.hero_record import read_hero_sheet
from replay.spellbook import known_spell_ids, known_spells


def _sheet(slot):
    buf = open(str(resolve_host_path('authoritative_zlato2') / 'Saves'
                   / slot), 'rb').read()
    return read_hero_sheet(load_world(buf)[1])


class SpellbookTest(unittest.TestCase):
    def test_vertas_knows_nothing(self):
        self.assertEqual(known_spell_ids(_sheet('slot0.sav')), [])

    def test_native_books(self):
        for slot, ids in {
            1: [2, 5, 9, 10, 13, 14, 21, 24, 25, 37, 38, 39, 44, 46, 48,
                50, 52, 56, 58, 59, 63, 64, 65, 67, 73],
            2: [2, 5, 10, 13, 38, 44, 48, 64, 67],
            3: [5, 10, 44], 6: [5, 10, 44],
            4: [], 5: [], 7: [], 8: [], 9: [],
        }.items():
            self.assertEqual(known_spell_ids(_sheet(f'slot{slot}.sav')), ids, slot)

    def test_names_join(self):
        spells = known_spells(_sheet('slot1.sav'))
        self.assertEqual([s['tech'] for s in spells if s['id'] < 13],
                         ['dark_death_mirror', 'dark_fire_blood',
                          'dark_pilnoeoblako', 'dark_plotnostup'])

    def test_mask_bits(self):
        sheet = [0] * 71
        sheet[42] = 0b101
        self.assertEqual(known_spell_ids(sheet), [])
        sheet[46] = (1 << 23) | (1 << 16) | 1
        self.assertEqual(known_spell_ids(sheet), [0, 2, 68])


if __name__ == '__main__':
    unittest.main(verbosity=2)
