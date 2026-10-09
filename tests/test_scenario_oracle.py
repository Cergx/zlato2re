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
        followup = observed['followup_checkpoint']
        followup_provenance = followup['port_checkpoint']['phrase_provenance']
        self.assertEqual(followup_provenance['record']['phrase_key'], '0x31a7')
        self.assertEqual(followup_provenance['record']['reply_count'], 2)
        self.assertEqual(followup_provenance['record']['reply_keys'],
                         ['0x3aad', '0x31ad'])
        self.assertEqual(followup_provenance['record']['selected_reply_key'], '0x31ad')
        self.assertTrue(followup_provenance['selection_transition']['verified'])
        next_record = followup_provenance['next_record_after_selection']
        self.assertEqual(next_record['phrase_key'], '0x31b3')
        self.assertEqual(next_record['reply_keys'], ['0x31b4', '0x3aad'])
        self.assertIsNone(next_record['selected_reply_key'])
        followup_by_key = {entry['key']: entry for entry in followup_provenance['entries']}
        self.assertEqual(set(followup_by_key), {'0x31a7', '0x3aad', '0x31ad'})
        self.assertEqual(
            [followup_by_key[key]['text'] for key in ('0x31a7', '0x3aad', '0x31ad')],
            scenario['native']['followup_checkpoint']['visible_text'])
        self.assertTrue(all(not entry['heuristic'] for entry in followup_by_key.values()))
        self.assertEqual(followup['diff']['classification'], 'CONTENT_GAP')
        page = followup['dialogue_page_progression']
        page_record = page['port_checkpoint']['record']
        self.assertEqual(page_record['phrase_key'], '0x31b3')
        self.assertEqual(page_record['reply_keys'], ['0x31b4', '0x3aad'])
        self.assertIsNone(page_record['selected_reply_key'])
        visible_reply = page['native_screen']['visible_reply']
        self.assertEqual(visible_reply['key'], '0x31b4')
        self.assertEqual(visible_reply['text'], 'И я - один из этих трех да?')
        self.assertEqual(
            visible_reply['rendered_line'],
            scenario['native']['followup_checkpoint']['dialogue_page_progression']['visible_text'][1])
        page_entries = {entry['key']: entry
                        for entry in page['port_checkpoint']['sdb_entries']}
        self.assertEqual(page_entries['0x31b4']['text'], visible_reply['text'])
        self.assertFalse(page_entries['0x31b4']['heuristic'])
        self.assertFalse(page['native_screen']['other_offered_reply']['visible_in_captured_screen'])
        self.assertEqual(page['selection_attempt']['inputs_sent'], 0)
        scrolls = page['native_screen']['scroll_sequence']
        self.assertEqual(len(scrolls), 7)
        self.assertTrue(all(step['changed_ratio'] > 0 and step['type12_hits'] == 0
                            for step in scrolls))
        self.assertEqual(page['diff']['classification'], 'CONTENT_GAP')
        replication = page['replication_check']
        self.assertEqual(replication['run_id'],
                         '20261009T061625.327800Z-kotar-stage2-select-31b4-retry-5e3a9a')
        self.assertEqual(replication['scroll_count'], 7)
        self.assertFalse(replication['visible_reply_in_screenshot'])
        self.assertEqual(replication['manual_gate_status'], 'REJECTED_VISUAL_GATE')
        self.assertTrue(replication['foreground_gate_passed'])
        self.assertFalse(replication['selection_input_sent'])
        self.assertEqual(replication['record_ptr'], '0x1af184')
        self.assertEqual(replication['reply_keys_offered'], ['0x31b4', '0x3aad'])
        self.assertTrue(replication['cleanup']['baseline_hashes_match'])
        self.assertFalse(replication['cleanup']['external_writes'])
        self.assertTrue(replication['cleanup']['no_disposable_orphans'])
        self.assertTrue(all(replication['cleanup']['configured_inputs_unchanged'].values()))

    def test_replication_gate_rejects_false_visibility_or_selection(self):
        import json
        data_dir = Path(resolve_host_path('pak_data_dir', must_exist=True))
        for field in ('visible_reply_in_screenshot', 'selection_input_sent'):
            scenario = json.loads((ROOT / 'evidence/scenarios/startup-kotar.json')
                                  .read_text(encoding='utf-8'))
            scenario['native']['followup_checkpoint']['dialogue_page_progression'][
                'replication_check'][field] = True
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, 'replication gate or record disagrees'):
                    run(scenario, data_dir)

    def test_unoffered_page_reply_is_rejected(self):
        import json
        scenario = json.loads((ROOT / 'evidence/scenarios/startup-kotar.json')
                              .read_text(encoding='utf-8'))
        scenario['native']['followup_checkpoint']['dialogue_page_progression'][
            'visible_reply']['key'] = '0xdead'
        data_dir = Path(resolve_host_path('pak_data_dir', must_exist=True))
        with self.assertRaisesRegex(ValueError, 'absent from the native record'):
            run(scenario, data_dir)


    def test_unoffered_followup_reply_is_rejected(self):
        import json
        scenario = json.loads((ROOT / 'evidence/scenarios/startup-kotar.json')
                              .read_text(encoding='utf-8'))
        scenario['native']['followup_checkpoint']['type12_record'][
            'selected_reply_key'] = '0xdead'
        data_dir = Path(resolve_host_path('pak_data_dir', must_exist=True))
        with self.assertRaisesRegex(ValueError, 'absent from the native record'):
            run(scenario, data_dir)



if __name__ == '__main__':
    unittest.main(verbosity=2)
