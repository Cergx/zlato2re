"""Viewer captured-page path through the presentation lifecycle.

Replicates the replay/input_play.py captured-page callbacks
(receive_kotar_page / select_captured_kotar_reply / receive_captured_clear)
headless against the real _observed_kotar_pages output and pins the
presentation outcomes: page 0 DISPLAYED, verified reply edge advances to
page 1 DISPLAYED, last page has no edge, and the captured CLEAR record
closes the presentation. Tkinter is never constructed; only the callback
logic under test is replicated, so this stays a logic regression, not a
GUI test.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))
sys.path.insert(0, str(ROOT / 'tools'))
from automation.host_paths import resolve_host_path
from interaction import DialoguePresentation, captured_reply_transition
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

    def test_viewer_page_callbacks_through_lifecycle(self):
        pages = self.pages
        presentation = DialoguePresentation(cached_id=None)
        dialogue_index = None

        def receive_kotar_page(index):
            nonlocal dialogue_index
            page = pages[index]
            result = presentation.receive(page['record'], lambda _record: page)
            if result == 'DISPLAYED':
                dialogue_index = index
            return result

        def select_captured_kotar_reply():
            nonlocal dialogue_index
            from interaction import captured_reply_transition
            edge = captured_reply_transition(pages, dialogue_index)
            if edge is None:
                return None
            receive_kotar_page(edge[0])
            return edge

        self.assertEqual(receive_kotar_page(0), 'DISPLAYED')
        self.assertEqual(dialogue_index, 0)
        self.assertIs(presentation.content, pages[0])
        edge = select_captured_kotar_reply()
        self.assertIsNotNone(edge)
        self.assertEqual(edge[0], 1)
        self.assertEqual(dialogue_index, 1)
        self.assertIs(presentation.content, pages[1])
        # Last page offers no verified edge (replies disabled).
        self.assertIsNone(captured_reply_transition(pages, len(pages) - 1))
        import json
        clear = json.loads((ROOT / 'evidence' / 'scenarios'
                            / 'kotar-dialogue-clear.json').read_text(encoding='utf-8'))
        self.assertEqual(presentation.receive(bytes.fromhex(clear['record_hex']),
                                              lambda _record: None), 'CLEARED')
        self.assertTrue(presentation.closed)

    def test_viewer_page_records_match_provenance(self):
        pages = self.pages
        self.assertEqual([len(page['keys']) for page in pages], [2, 3, 2, 1])
        self.assertTrue(pages[0]['selection_transition_verified'])
        self.assertTrue(pages[1]['selection_transition_verified'])
        self.assertFalse(pages[3]['selection_transition_verified'])


if __name__ == '__main__':
    unittest.main()
