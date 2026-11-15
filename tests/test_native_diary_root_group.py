"""Stored root-group framing in BT_DIARY (C243 r3)."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
from save_reader import load_world  # noqa: E402
from pak_reader import Pak  # noqa: E402
from automation.host_paths import resolve_host_path  # noqa: E402
from quest_registration import DiaryRegistrations, QuestCatalog, QuestRegistrations  # noqa: E402
from game_clock import GameClock  # noqa: E402
from kotar_session import drain_calculated_quest_registrations  # noqa: E402
from replay.placed_terminal import PlacedTerminalSession  # noqa: E402

FILES = {
    'baseline': ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Saves' / 'slot0.sav',
    '2005': ROOT / 'fixtures' / 'native-saves' / '2005-post-close.sav',
    '2006': ROOT / 'fixtures' / 'native-saves' / '2006-post-close-midwrite.sav',
}
BODY = 836633
LENGTH = 188
STRIDE = 0x58


class TestNativeDiaryRootGroup(unittest.TestCase):

    def _body(self, path):
        world = load_world(path.read_bytes())[1]
        return world[BODY:BODY + LENGTH]

    def test_outer_group_root_header_and_child_closure(self):
        for label, path in FILES.items():
            with self.subTest(label=label):
                body = self._body(path)
                outer = struct.unpack_from('<I', body, 0)[0]
                group_count = struct.unpack_from('<I', body, 4)[0]
                self.assertEqual(outer, 1)
                self.assertEqual(group_count, 2)
                self.assertEqual(group_count * STRIDE + 8 + 4, LENGTH)
                root = struct.unpack_from('<4I', body, 8)
                child = struct.unpack_from('<4I', body, 8 + STRIDE)
                pending = struct.unpack_from('<I', body, LENGTH - 4)[0]
                self.assertEqual(root, (482, 1, 0, 1))
                self.assertEqual(child, (482, 483, 0, 0xffffffff))
                self.assertEqual(pending, 0)

    def test_root_second_word_is_child_count_not_child_key(self):
        body = self._body(FILES['2005'])
        root_child_count = struct.unpack_from('<I', body, 12)[0]
        child_key = struct.unpack_from('<I', body, 8 + STRIDE + 4)[0]
        self.assertEqual(root_child_count, 1)
        self.assertEqual(child_key, 483)
        self.assertNotEqual(root_child_count, child_key)

    def test_port_close_requests_resolve_to_the_stored_root_and_child_keys(self):
        data = resolve_host_path('pak_data_dir', must_exist=True)
        catalog = QuestCatalog.from_pak(Pak(str(Path(data) / 'sdb.pak')))
        self.assertEqual(catalog.resolve('road'), 482)
        self.assertEqual(catalog.resolve('road_1'), 483)
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        references = [request['reference'] for request in session.quest_requests]
        self.assertEqual(references, ['road', 'road'])
        self.assertEqual(session.quest_requests[1]['stage_reference'], 'road_1')

    def test_consumed_root_matches_the_stored_child_483(self):
        data = resolve_host_path('pak_data_dir', must_exist=True)
        catalog = QuestCatalog.from_pak(Pak(str(Path(data) / 'sdb.pak')))
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        quests = QuestRegistrations().enqueue(
            session.quest_requests, catalog, GameClock.fresh())
        _quests, diary, notifications = drain_calculated_quest_registrations(
            quests, DiaryRegistrations())
        self.assertEqual(len(notifications), 2)
        roots = {root.key: root for root in diary.roots}
        self.assertEqual(roots[482].children, (483,))
        self.assertEqual(roots[482].completed_children, ())

    def test_ordinary_close_installs_calculated_diary_once(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        self.assertIsNone(session.calculated_diary)
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        diary = session.calculated_diary
        self.assertIsNotNone(diary)
        roots = {root.key: root for root in diary.roots}
        self.assertEqual(roots[482].children, (483,))
        self.assertEqual(roots[482].completed_children, ())
        self.assertEqual(roots[482].value_word, 0)
        self.assertEqual(roots[482].flag_word, 1)
        self.assertEqual(session.calculated_quests.pending, ())
        self.assertEqual(session.calculated_diary.roots, diary.roots)
        session.restart(open_page=False)
        self.assertIsNone(session.calculated_quests)
        self.assertIsNone(session.calculated_diary)

    def test_group_key_and_child_are_identical_in_all_three_files(self):
        base = self._body(FILES['baseline'])
        for label in ('2005', '2006'):
            body = self._body(FILES[label])
            self.assertEqual(body[8:8 + 8], base[8:8 + 8])
            self.assertEqual(body[8 + STRIDE:8 + STRIDE + 8],
                             base[8 + STRIDE:8 + STRIDE + 8])
            self.assertEqual(body[-4:], base[-4:])
