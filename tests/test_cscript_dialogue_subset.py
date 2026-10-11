"""Behavioral checks for the bounded l1_3 Kotar CScript slice."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from cs_dialogue import UnsupportedDialogueScript, evaluate_supported_dialogue
from input_play import (_calculated_kotar_page, _kotar_script_nodes,
                        _observed_kotar_pages)
from pak_reader import Pak


class TestKotarCscriptSubset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = resolve_host_path('pak_data_dir', must_exist=True)
        cls.levels = Pak(data / 'levels.pak')
        cls.scripts = Pak(data / 'scripts.pak')
        cls.sdb = Pak(data / 'sdb.pak')
        cls.nodes = _kotar_script_nodes(cls.scripts)
        cls.pages = _observed_kotar_pages(cls.levels, cls.sdb, 'l1_3')
        cls.native = json.loads(
            (ROOT / 'evidence' / 'client-dialogue-cs-20261004.json')
            .read_text(encoding='utf-8')
        )['RUNTIME_ITERATION762_CSCRIPT_D_SAY_TYPE12_SOURCE']['runtime']['host_type12']

    def test_compiled_graph_calculates_independent_native_stage1_keys(self):
        page = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, self.pages[0])
        expected = [int(self.native['phrase_key'], 0)] + [
            int(key, 0) for key in self.native['reply_keys']]
        self.assertEqual(page['keys'], expected)
        self.assertEqual(page['keys'], self.pages[1]['keys'])
        self.assertTrue(all(text for text in page['lines']))
        # This output is calculated from the compiled graph; these source-side
        # effects are deliberately not applied by the bounded evaluator.
        self.assertEqual(page['source'], 'CSCRIPT_CALCULATED')
        self.assertIn('D_PlaySound', page['ignored_commands'])
        self.assertIn('state_write:Kotar_povtor', page['ignored_commands'])

    def test_unknown_state_predicate_is_rejected(self):
        nodes = copy.deepcopy(self.nodes)
        nodes[2].s = b'UnrecoveredVariable'
        with self.assertRaisesRegex(UnsupportedDialogueScript, 'state variable'):
            evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0x40A2, 'LastAnswer': 0x3551})

    def test_unknown_command_is_rejected(self):
        nodes = copy.deepcopy(self.nodes)
        mutated = 0
        for node in nodes:
            if node.tag != 50:
                continue
            left_index = node.dword.get(0x10)
            right_index = node.dword.get(0x14)
            if not (isinstance(left_index, tuple) and isinstance(right_index, tuple)):
                continue
            left, right = nodes[left_index[1]], nodes[right_index[1]]
            if (left.tag == 23 and left.s == b'result' and right.tag == 48
                    and right.f64 == float(0x01000004)):
                right.f64 = float(0x01000009)
                mutated += 1
        self.assertGreater(mutated, 0, 'compiled graph has no D_Say command to mutate')
        with self.assertRaisesRegex(UnsupportedDialogueScript, 'unsupported command'):
            evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0x40A2, 'LastAnswer': 0x3551})

    def test_missing_dialogue_state_is_rejected(self):
        with self.assertRaisesRegex(UnsupportedDialogueScript, 'LastAnswer'):
            evaluate_supported_dialogue(self.nodes, {'LastPhrase': 0x40A2})


if __name__ == '__main__':
    unittest.main()
