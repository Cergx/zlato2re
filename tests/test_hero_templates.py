"""Hero template tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.hero_templates import load_hero_templates


class HeroTemplatesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.templates = load_hero_templates()

    def test_names(self):
        self.assertEqual(sorted(self.templates),
                         ['Default', 'Fighter', 'Mage', 'Thief'])

    def test_default_pools_match_vertas(self):
        default = self.templates['Default']
        self.assertEqual(default['pools']['person_points'], 300)
        self.assertEqual(default['pools']['skill_points'], 10)
        self.assertEqual(default['stats'], (5, 5, 5, 5, 5, 5, 5))

    def test_presets_spend_pools(self):
        for name in ('Fighter', 'Mage', 'Thief'):
            pools = self.templates[name]['pools']
            self.assertEqual(pools['person_points'], 0)
            self.assertEqual(pools['skill_points'], 0)

    def test_fighter_spot(self):
        fighter = self.templates['Fighter']
        self.assertEqual(fighter['stats'][:2], (14, 12))
        self.assertTrue(fighter['skills'])


if __name__ == '__main__':
    unittest.main()
