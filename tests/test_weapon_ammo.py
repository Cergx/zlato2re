"""Weapon template census tests."""
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.weapon_ammo import load_weapon_templates


class WeaponAmmoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.templates = load_weapon_templates()

    def test_count(self):
        self.assertEqual(len(self.templates), 172)

    def test_family_split(self):
        counts = Counter(self.templates.values())
        self.assertEqual(counts['WPN_arrow'], 45)
        self.assertEqual(counts['WPN_bolt'], 44)
        self.assertEqual(counts['WPN_axe'], 31)
        self.assertEqual(counts['WPN_spear'], 24)
        self.assertEqual(counts['WPN_dagger'], 22)
        self.assertEqual(counts['WPN_stone'], 6)

    def test_bow_spot(self):
        self.assertEqual(self.templates[713], 'WPN_arrow')

    def test_nonweapons_absent(self):
        for uid in (812, 938, 971):
            self.assertNotIn(uid, self.templates)

    def test_ammo_shares_family(self):
        self.assertEqual(self.templates[919], 'WPN_arrow')
        self.assertEqual(self.templates[924], 'WPN_bolt')


if __name__ == '__main__':
    unittest.main()
