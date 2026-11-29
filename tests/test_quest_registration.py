import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'replay'))
sys.path.insert(0, ROOT)
from kotar_session import drain_calculated_quest_registrations
from host_data import pak_data_dir
from pak_reader import Pak
from game_clock import GameClock
from quest_registration import (DiaryRegistrations, QuestCatalog, QuestRegistrations,
                                QuestNotification, UnsupportedQuestRegistration,
                                decode_descriptor, project_descriptor)


class QuestRegistrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = QuestCatalog.from_pak(Pak(os.path.join(pak_data_dir(), 'sdb.pak')))
        cls.commands = (
            {'command_id': 0x07000004, 'reference': 'road'},
            {'command_id': 0x07000001, 'reference': 'road', 'stage_reference': 'road_1'},
        )
        cls.clock = GameClock.fresh()

    def test_count_query_preserves_pending_and_fill_admits_exact_keys(self):
        empty = QuestRegistrations()
        queued = empty.enqueue(self.commands, self.catalog, self.clock)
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
        self.assertEqual(decode_descriptor(descriptors[0].descriptor), (482, -1, 0, 1, 255))
        self.assertEqual(decode_descriptor(descriptors[1].descriptor)[:4], (482, 483, 0, 1))
        self.assertEqual(descriptors[0].date_words, self.clock.snapshot()[:3])
        self.assertIsNone(descriptors[1].date_words)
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
                empty.enqueue((self.commands[0], command), self.catalog, self.clock)
            self.assertEqual((empty.notification_count, empty.roots), (0, ()))

    def test_child_without_root_allocates_at_fill_and_existing_export_refuses(self):
        queued = QuestRegistrations().enqueue(self.commands[1:], self.catalog, self.clock)
        self.assertEqual((queued.notification_count, queued.roots), (1, ()))
        state, notes = queued.consume()
        root, = state.roots
        self.assertEqual((root.key, root.children, root.completed_children), (482, (483,), ()))
        self.assertEqual(decode_descriptor(notes[0].descriptor), (482, 483, 0, 1, 0))
        self.assertIsNone(notes[0].date_words)
        with self.assertRaises(UnsupportedQuestRegistration):
            DiaryRegistrations().receive(notes)  # Child-first delivery stays unsupported.
        with self.assertRaises(UnsupportedQuestRegistration):
            state.enqueue(self.commands[:1], self.catalog, self.clock)
        repeated, _ = state.enqueue(self.commands[1:], self.catalog, self.clock).consume()
        self.assertEqual(repeated.roots, state.roots)

    def test_p251_stage_first_batch_registers_root48_child56_with_empty_diary(self):
        batch = ({'command_id': 0x07000001, 'reference': 'never',
                  'stage_reference': 'never_8'},
                 {'command_id': 0x07000003, 'reference': 'never',
                  'stage_reference': 'never_7'})
        queued = QuestRegistrations().enqueue(batch, self.catalog, self.clock)
        self.assertEqual(queued.notification_count, 2)
        state, _diary, _notes = drain_calculated_quest_registrations(queued, DiaryRegistrations())
        root, = state.roots
        self.assertEqual((root.key, root.children, root.completed_children,
                          root.value_word, root.flag_word),
                         (48, (56,), (), 0, 0))
        self.assertEqual(DiaryRegistrations().storyline_rows(self.catalog), ())

    def test_reordered_missing_child_completion_is_ignored_without_mutation(self):
        batch = ({'command_id': 0x07000003, 'reference': 'never',
                  'stage_reference': 'never_7'},
                 {'command_id': 0x07000001, 'reference': 'never',
                  'stage_reference': 'never_8'})
        state, _diary, _notes = drain_calculated_quest_registrations(
            QuestRegistrations().enqueue(batch, self.catalog, self.clock),
            DiaryRegistrations())
        root, = state.roots
        self.assertEqual((root.key, root.children, root.completed_children),
                         (48, (56,), ()))
        self.assertEqual(DiaryRegistrations().storyline_rows(self.catalog), ())

    def test_receiver_boolean_flags_and_root_sentinel_not_signed_copy(self):
        decoded = decode_descriptor(project_descriptor(17, -1, 9, 0xffffffff, 254))
        self.assertEqual(decoded, (17, -1, 1, 1, 254))
        hidden = project_descriptor(482, -1, 9, 0, 255)
        state = DiaryRegistrations().receive((QuestNotification(hidden, (1124, 5, 11)),))
        self.assertEqual(state.storyline_rows(self.catalog), ())
        visible = project_descriptor(482, -1, 9, 1, 255)
        row, = DiaryRegistrations().receive((QuestNotification(visible, (1124, 5, 11)),)).storyline_rows(self.catalog)
        self.assertEqual(row.partition_word, 1)
        self.assertIsNone(row.date_text)  # End/second-partition date is not modeled.
        with self.assertRaises(UnsupportedQuestRegistration):
            DiaryRegistrations().receive((QuestNotification(visible, None),))

    def test_date_is_captured_at_enqueue_not_later_fill_or_render(self):
        queued = QuestRegistrations().enqueue(self.commands, self.catalog, self.clock)
        next_day = self.clock.advance(1_080_000)
        self.assertNotEqual(next_day.snapshot()[:3], self.clock.snapshot()[:3])
        consumed, notes = queued.consume()
        diary = DiaryRegistrations().receive(notes)
        row, = diary.storyline_rows(self.catalog)
        self.assertEqual(row.date_text, '11.05.1124')
        self.assertEqual(consumed.roots[0].date_words, self.clock.snapshot()[:3])
        self.assertEqual(diary.roots[0].date_words, notes[0].date_words)

    def test_new_day_and_variant_dates_are_not_captured_startup_constants(self):
        for clock, expected in ((self.clock.advance(1_080_000), '12.05.1124'),
                                (GameClock.fresh(1), '10.12.1126')):
            _, notes = QuestRegistrations().enqueue(self.commands, self.catalog, clock).consume()
            row, = DiaryRegistrations().receive(notes).storyline_rows(self.catalog)
            self.assertEqual(row.date_text, expected)

    def test_completion_preserves_start_changes_end_and_closes_children(self):
        state, enabled = QuestRegistrations().enqueue(self.commands, self.catalog, self.clock).consume()
        diary = DiaryRegistrations().receive(enabled)
        later = self.clock.advance(1_080_000)
        queued = state.enqueue(({'command_id': 0x07000000, 'reference': 'road'},), self.catalog, later)
        self.assertEqual(queued.roots, state.roots)  # No admission at count-query time.
        result, notes = queued.consume()
        root, = result.roots
        self.assertEqual((root.value_word, root.flag_word, root.selector), (1, 1, 510))
        self.assertEqual(root.date_words, (1124, 5, 11))
        self.assertEqual(root.end_date_words, (1124, 5, 12))
        self.assertEqual(root.completed_children, (483,))
        diary = diary.receive(notes)
        row, = diary.storyline_rows(self.catalog)
        self.assertEqual((row.partition_word, row.date_text), (1, '12.05.1124'))
        self.assertEqual(diary.roots[0].selector, 254)  # Native byte projection.
        self.assertEqual(row.descriptions, (self.catalog.text[483],))

    def test_repeated_completion_refreshes_end_but_not_start_or_child_membership(self):
        state, _ = QuestRegistrations().enqueue(self.commands, self.catalog, self.clock).consume()
        complete = ({'command_id': 0x07000000, 'reference': 'road'},)
        clock = self.clock.advance(1_080_000)
        state, _ = state.enqueue(complete, self.catalog, clock).consume()
        clock = clock.advance(1_080_000).advance(1_080_000)
        state, notes = state.enqueue(complete, self.catalog, clock).consume()
        root, = state.roots
        self.assertEqual((root.date_words, root.end_date_words),
                         ((1124, 5, 11), (1124, 5, 13)))
        self.assertEqual((root.children, root.completed_children), ((483,), (483,)))
        self.assertEqual(len(notes), 1)  # Closed children are not re-notified.

    def test_unadmitted_or_pending_root_completion_fails_without_mutation(self):
        complete = ({'command_id': 0x07000000, 'reference': 'road'},)
        empty = QuestRegistrations()
        with self.assertRaises(UnsupportedQuestRegistration):
            empty.enqueue(complete, self.catalog, self.clock)
        queued = empty.enqueue(self.commands, self.catalog, self.clock)
        with self.assertRaises(UnsupportedQuestRegistration):
            queued.enqueue(complete, self.catalog, self.clock)
        self.assertEqual((queued.roots, queued.notification_count), ((), 2))

    def test_pending_reenable_is_closed_again_by_completion_before_fill(self):
        stage = {'command_id': 0x07000001, 'reference': 'road', 'stage_reference': 'road_5'}
        complete = {'command_id': 0x07000000, 'reference': 'road'}
        state, notes = QuestRegistrations().enqueue(
            self.commands + (stage,), self.catalog, self.clock).consume()
        diary = DiaryRegistrations().receive(notes)
        later = self.clock.advance(1_080_000)
        state, notes = state.enqueue((complete,), self.catalog, later).consume()
        diary = diary.receive(notes)
        next_date = later.advance(1_080_000).advance(1_080_000)
        queued = state.enqueue((stage, complete), self.catalog, next_date)
        self.assertEqual(queued.roots, state.roots)
        state, notes = queued.consume()
        diary = diary.receive(notes)
        root, = state.roots
        self.assertEqual(set(root.completed_children), set(root.children))
        self.assertEqual(set(diary.roots[0].completed_children), set(root.children))
        self.assertEqual((root.value_word, root.date_words, root.end_date_words),
                         (1, (1124, 5, 11), (1124, 5, 13)))
        self.assertEqual(diary.storyline_rows(self.catalog)[0].date_text, '13.05.1124')
        self.assertEqual(state.notification_count, 0)

    def test_new_stage_is_admitted_and_closed_in_one_completion_fill(self):
        state, notes = QuestRegistrations().enqueue(
            self.commands, self.catalog, self.clock).consume()
        diary = DiaryRegistrations().receive(notes)
        later = self.clock.advance(1_080_000)
        batch = ({'command_id': 0x07000001, 'reference': 'road', 'stage_reference': 'road_5'},
                 {'command_id': 0x07000000, 'reference': 'road'})
        queued = state.enqueue(batch, self.catalog, later)
        self.assertEqual(queued.roots[0].children, (483,))
        state, notes = queued.consume()
        diary = diary.receive(notes)
        root, = state.roots
        self.assertEqual(root.children, (483, 487))
        self.assertEqual(set(root.completed_children), {483, 487})
        self.assertEqual(set(diary.roots[0].completed_children), {483, 487})
        row, = diary.storyline_rows(self.catalog)
        self.assertEqual((row.partition_word, row.date_text, row.descriptions),
                         (1, '12.05.1124', (self.catalog.text[483], self.catalog.text[487])))


if __name__ == '__main__':
    unittest.main()
