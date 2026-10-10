"""Quest-progress queries over real BT_VARS save bytes.

Native contract: evidence/product-iteration-626.json (flag census) and
evidence/product-iteration-624.json (live SDB keys). Saves are read-only.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))

from automation.host_paths import resolve_host_path
from interaction import quest_progress
from save_reader import load_vars, load_world


def rows_of(slot):
    base = Path(str(resolve_host_path('authoritative_zlato2', must_exist=True))) / 'Saves'
    _, world = load_world((base / ('slot%d.sav' % slot)).read_bytes())
    return load_vars(world)[1]


class TestQuestProgress(unittest.TestCase):
    def test_slot0_kotar_and_live_keys(self):
        progress = quest_progress(rows_of(0))
        self.assertEqual(progress['kotar_povtor'], 1.0)
        self.assertEqual((progress['last_phrase_key'], progress['last_answer_key']), (0x3b2f, 0x3583))
        self.assertIn('L12_1_state', progress['active_states'])
        self.assertTrue(all(name.endswith('_state') for name in progress['active_states']))

    def test_slot1_kotar_advances(self):
        progress = quest_progress(rows_of(1))
        self.assertEqual(progress['kotar_povtor'], 6.0)
        self.assertGreater(len(progress['active_states']), 0)

    def test_empty_rows_yield_defaults(self):
        progress = quest_progress([])
        self.assertEqual(progress, {'kotar_povtor': 0.0, 'active_states': [],
                                    'last_phrase_key': 0, 'last_answer_key': 0})

    def test_unknown_names_miss_null_safe(self):
        # Mirrors the native registry null-miss path (0x14007389): absent keys
        # yield defaults without error, even with a populated table.
        rows = [('Kotar_povtor', 2.0, 2), ('Some_state', 1.0, 1)]
        progress = quest_progress(rows)
        self.assertEqual(progress['kotar_povtor'], 2.0)
        self.assertEqual(progress['active_states'], ['Some_state'])
        self.assertEqual((progress['last_phrase_key'], progress['last_answer_key']), (0, 0))

if __name__ == '__main__':
    unittest.main()
