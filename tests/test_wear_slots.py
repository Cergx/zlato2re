"""Wear slot tests."""
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.wear_slots import load_wear_slots


class WearSlotsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wear = load_wear_slots()

    def test_count(self):
        self.assertEqual(len(self.wear), 637)
    def test_slot_census(self):
        from collections import Counter
        slots = Counter(entry['slot'] for entry in self.wear.values()
                        if entry['slot'])
        self.assertEqual(len(slots), 7)
        self.assertEqual(slots['bows'], 26)
        self.assertEqual(slots['onehand_wpn'], 142)

    def test_bow_spot(self):
        self.assertEqual(self.wear['BOW_1_01_1']['slot'], 'bows')

    def test_orphans_are_armor(self):
        orphans = {tech for tech, entry in self.wear.items()
                   if not entry['slot']}
        self.assertEqual(len(orphans), 160)
        prefixes = {tech.split('_')[0] for tech in orphans}
        self.assertEqual(prefixes, {'HLM', 'ELB', 'ARM', 'SHL', 'QST'})

if __name__ == '__main__':
    unittest.main()
