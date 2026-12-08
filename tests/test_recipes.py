"""Recipe port tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.item_labels import load_item_labels
from replay.recipes import load_recipes


class RecipesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recipes = load_recipes()
        cls.labels = load_item_labels()

    def test_count(self):
        self.assertEqual(len(self.recipes), 328)

    def test_antidote_spot(self):
        recipe = self.recipes[1393]
        self.assertEqual(recipe['level'], 2)
        self.assertEqual(recipe['school'], 'alchemy')
        self.assertEqual(recipe['inputs'], (445, 440))
        self.assertEqual(recipe['output'], 943)
        self.assertEqual(self.labels[943]['lit'], 'Противоядие')

    def test_smith_tier_spot(self):
        recipe = self.recipes[1111]
        self.assertEqual(recipe['level'], 1)
        self.assertEqual(recipe['school'], 'smithing')
        self.assertEqual(recipe['output'], 918)

    def test_outputs_are_items(self):
        for recipe in self.recipes.values():
            self.assertIn(recipe['output'], self.labels)
            for uid in recipe['inputs']:
                self.assertIn(uid, self.labels)

    def test_input_output_types(self):
        from collections import Counter
        prefixes = Counter()
        for recipe in self.recipes.values():
            for uid in recipe['inputs']:
                prefixes['in_' + self.labels[uid]['tech'].split('_')[0]] += 1
            prefixes['out_' + self.labels[recipe['output']]['tech'].split('_')[0]] += 1
        self.assertEqual(prefixes['in_MAT'], 382)
        self.assertEqual(prefixes['in_RGT'], 88)
        self.assertEqual(prefixes['out_POT'], 44)
        self.assertEqual(prefixes['out_CLU'], 45)


if __name__ == '__main__':
    unittest.main()
