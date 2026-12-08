"""Headless checks for native Kotar presentation-record lifecycle.

The executable viewer's reply buttons are exercised separately by an observing
Tk smoke. These tests pin record-backed initial display, CLEAR, and fixture
provenance without duplicating the viewer callbacks.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))
sys.path.insert(0, str(ROOT / 'tools'))
from automation.host_paths import resolve_host_path
from interaction import DialoguePresentation
from pak_reader import Pak
from input_play import _observed_kotar_pages


def pak_dir():
    return resolve_host_path('pak_data_dir', must_exist=True)


class TestDialogueViewerPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = pak_dir()
        from scene_render import _appearance_paks
        scripts, _ = _appearance_paks()
        levels = Pak(data / 'levels.pak')
        sdb = Pak(data / 'sdb.pak')
        cls.pages = _observed_kotar_pages(levels, sdb, 'l1_3')
        assert len(cls.pages) == 4, 'expected four record-backed Kotar checkpoints'

    def test_initial_native_page_and_clear_through_presentation(self):
        page = self.pages[0]
        presentation = DialoguePresentation(cached_id=None)
        self.assertEqual(
            presentation.receive(page['record'], lambda _record: page),
            'DISPLAYED')
        self.assertIs(presentation.content, page)

        import json
        clear = json.loads((ROOT / 'evidence' / 'scenarios'
                            / 'kotar-dialogue-clear.json').read_text(encoding='utf-8'))
        self.assertEqual(presentation.receive(bytes.fromhex(clear['record_hex']),
                                              lambda _record: None), 'CLEARED')
        self.assertTrue(presentation.closed)
        self.assertIsNone(presentation.content)

    def test_native_page_records_match_provenance(self):
        pages = self.pages
        self.assertEqual([len(page['keys']) for page in pages], [2, 3, 2, 3])
        self.assertEqual(pages[3]['keys'], [0x52, 0x31b7, 0x3aad])
        self.assertEqual(pages[3]['lines'][1:], [
            'Меня?! Но почему меня?',
            'Мне все это не очень интересно. Лучше сразу скажите, зачем вызывали.',
        ])
        self.assertTrue(pages[0]['selection_transition_verified'])
        self.assertTrue(pages[1]['selection_transition_verified'])
        self.assertFalse(pages[3]['selection_transition_verified'])



if __name__ == '__main__':
    unittest.main()
