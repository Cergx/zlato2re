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
    def test_provenance_checkpoint_resolves_kotar_keys_heuristically(self):
        """Port phrase provenance must resolve both Kotar keys, marked heuristic.

        Observes the new oracle surface (sef binding + SDB texts), not just
        compare_text: speaker is the sef display name, keys are the pinned
        provenance keys, selection stays explicitly heuristic, and the
        reply-key ambiguity is recorded rather than silently picked.
        """
        import json
        diff = json.loads((Path(__file__).resolve().parents[1]
                           / 'evidence/scenarios/startup-kotar-diff.json')
                          .read_text(encoding='utf-8'))
        prov = diff['port_checkpoint']['phrase_provenance']
        self.assertIn('HEURISTIC', prov['selection'])
        self.assertIn('0x1E01 vs 0x3551', prov['selection'])
        by_key = {e['key']: e for e in prov['entries']}
        self.assertEqual(set(by_key), {'0x40a2', '0x1e01'})
        for e in prov['entries']:
            self.assertTrue(e['heuristic'])
            self.assertEqual(e['speaker'], 'Верховный Жрец Котар')
        self.assertIn('Слушай меня внимательно', by_key['0x40a2']['text'])
        self.assertEqual(by_key['0x1e01']['text'], 'Я слушаю.')
        # The text-coverage diff must STILL complain: heuristic provenance
        # is not the native selection contract, so no false green.
        self.assertEqual(diff['diff']['classification'], 'CONTENT_GAP')


if __name__ == '__main__':
    unittest.main(verbosity=2)
