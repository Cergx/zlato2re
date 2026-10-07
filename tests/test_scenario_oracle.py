"""Text-coverage oracle must expose missing native dialogue, not false greens."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from scenario_oracle import compare_text


class TestScenarioOracle(unittest.TestCase):
    def test_coverage_preserves_missing_extra_and_multiplicity(self):
        result = compare_text(['Доброе утро.', 'Я слушаю.', 'Я слушаю.'],
                              ['Доброе\nутро.', 'Я слушаю.', 'Другой ответ.'])
        self.assertEqual(result['classification'], 'CONTENT_GAP')
        self.assertEqual(result['missing_current'], ['Я слушаю.'])
        self.assertEqual(result['extra_current'], ['Другой ответ.'])
        self.assertEqual(result['matched_count'], 2)
        self.assertEqual(compare_text(['Я слушаю.'], [])['missing_current'],
                         ['Я слушаю.'])
        self.assertEqual(compare_text(['Я слушаю.'], ['Я слушаю.'])['classification'],
                         'EXACT')
        with self.assertRaises(ValueError):
            compare_text([], [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
