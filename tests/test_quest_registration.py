import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'replay'))
sys.path.insert(0, ROOT)
from host_data import pak_data_dir
from pak_reader import Pak
from quest_registration import (DiaryRegistrations, QuestCatalog, QuestRegistrations,
                                UnsupportedQuestRegistration, decode_descriptor,
                                project_descriptor)


class QuestRegistrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = QuestCatalog.from_pak(Pak(os.path.join(pak_data_dir(), 'sdb.pak')))
        cls.commands = (
            {'command_id': 0x07000004, 'reference': 'road'},
            {'command_id': 0x07000001, 'reference': 'road', 'stage_reference': 'road_1'},
        )

    def test_count_query_preserves_pending_and_fill_admits_exact_keys(self):
        empty = QuestRegistrations()
        queued = empty.enqueue(self.commands, self.catalog)
        self.assertEqual(DiaryRegistrations().storyline_rows(self.catalog), ())
        self.assertEqual(queued.notification_count, 2)
        self.assertEqual(queued.notification_count, 2)
        self.assertEqual(queued.roots, ())
        consumed, descriptors = queued.consume()
        root, = consumed.roots
        self.assertEqual((root.key, len(root.children), root.value_word,
                          root.flag_word, root.selector), (482, 1, 0, 1, 255))
        self.assertEqual(root.children, (483,))
        self.assertEqual(consumed.notification_count, 0)
        self.assertEqual([decode_descriptor(word) for word in descriptors],
                         [(482, -1, 0, 1, 255), (482, 483, 0, 1, 0)])
        self.assertEqual(consumed.consume(), (consumed, ()))
        diary = DiaryRegistrations().receive(descriptors)
        row, = diary.storyline_rows(self.catalog)
        self.assertEqual((row.title, row.descriptions),
                         (self.catalog.text[482], (self.catalog.text[483],)))

    def test_unknown_or_unsupported_request_does_not_partially_enqueue(self):
        empty = QuestRegistrations()
        for command in ({'command_id': 0x07000000, 'reference': 'road'},
                        {'command_id': 0x07000004, 'reference': 'not_a_quest'}):
            with self.assertRaises(UnsupportedQuestRegistration):
                empty.enqueue((self.commands[0], command), self.catalog)
            self.assertEqual((empty.notification_count, empty.roots), (0, ()))

    def test_child_without_root_and_existing_root_export_are_explicit_limits(self):
        with self.assertRaises(UnsupportedQuestRegistration):
            QuestRegistrations().enqueue(self.commands[1:], self.catalog)
        state, _ = QuestRegistrations().enqueue(self.commands, self.catalog).consume()
        with self.assertRaises(UnsupportedQuestRegistration):
            state.enqueue(self.commands[:1], self.catalog)
        repeated, _ = state.enqueue(self.commands[1:], self.catalog).consume()
        self.assertEqual(repeated.roots, state.roots)

    def test_receiver_boolean_flags_and_root_sentinel_not_signed_copy(self):
        decoded = decode_descriptor(project_descriptor(17, -1, 9, 0xffffffff, 254))
        self.assertEqual(decoded, (17, -1, 1, 1, 254))
        hidden = project_descriptor(482, -1, 9, 0, 255)
        state = DiaryRegistrations().receive((hidden,))
        self.assertEqual(state.storyline_rows(self.catalog), ())
        visible = project_descriptor(482, -1, 9, 1, 255)
        row, = DiaryRegistrations().receive((visible,)).storyline_rows(self.catalog)
        self.assertEqual(row.partition_word, 1)


if __name__ == '__main__':
    unittest.main()
