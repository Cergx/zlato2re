"""Text-coverage oracle must expose missing native dialogue, not false greens."""
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))
sys.path.insert(0, str(ROOT / 'tools'))

from automation.host_paths import resolve_host_path
from interaction import type12_dialogue_keys
from scenario_oracle import compare_text, run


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

    def test_type12_record_decodes_little_endian_keys_and_rejects_truncation(self):
        import json
        scenario = json.loads((ROOT / 'evidence/scenarios/startup-kotar.json')
                              .read_text(encoding='utf-8'))
        source = scenario['native']['type12_record']
        record = (bytes.fromhex(source['record_prefix_hex'])
                  + bytes.fromhex(source['reply_entries_hex']))
        self.assertEqual(type12_dialogue_keys(record), (0x40A2, [0x3551]))
        with self.assertRaises(ValueError):
            type12_dialogue_keys(record[:-3])

    def test_provenance_checkpoint_uses_observed_record_and_keeps_content_gap(self):
        import json
        scenario = json.loads((ROOT / 'evidence/scenarios/startup-kotar.json')
                              .read_text(encoding='utf-8'))
        observed = run(scenario, Path(resolve_host_path('pak_data_dir',
                                                       must_exist=True)))
        fixture = json.loads((ROOT / 'evidence/scenarios/startup-kotar-diff.json')
                             .read_text(encoding='utf-8'))
        self.assertEqual(observed, fixture)
        provenance = observed['port_checkpoint']['phrase_provenance']
        self.assertIn('PROVEN_RUNTIME', provenance['selection'])
        self.assertEqual(provenance['record']['phrase_key'], '0x40a2')
        self.assertEqual(provenance['record']['reply_count'], 1)
        self.assertEqual(provenance['record']['reply_keys'], ['0x3551'])
        self.assertEqual(provenance['record']['selected_reply_key'], '0x3551')
        self.assertTrue(provenance['selection_transition']['verified'])
        by_key = {entry['key']: entry for entry in provenance['entries']}
        self.assertEqual(set(by_key), {'0x40a2', '0x3551'})
        self.assertFalse(by_key['0x40a2']['heuristic'])
        self.assertFalse(by_key['0x3551']['heuristic'])
        self.assertEqual(by_key['0x3551']['text'], 'Я слушаю.')
        self.assertEqual(observed['diff']['classification'], 'CONTENT_GAP')


if __name__ == '__main__':
    unittest.main(verbosity=2)
