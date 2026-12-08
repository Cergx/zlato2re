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

    def test_cergx_knows_three(self):
        self.assertEqual(known_spell_ids(_sheet('slot1.sav')), [0, 1, 13])

    def test_names_join(self):
        spells = known_spells(_sheet('slot1.sav'))
        self.assertEqual([s['tech'] for s in spells],
                         ['dark_boiling_blood', 'dark_control_last',
                          'elem_brick_wall'])

    def test_mask_bits(self):
        sheet = [0] * 71
        sheet[42] = 0b101
        self.assertEqual(known_spell_ids(sheet), [0, 2])


if __name__ == '__main__':
    unittest.main(verbosity=2)
