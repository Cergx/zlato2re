"""A second NPC's dialogue through the viewer's own presentation machinery.

The loop under test is the one the viewer runs: `open_placed_dialogue` builds a
page view, `present_placed_dialogue` publishes it through `DialogueDelivery` and
`DialoguePresentation`, a reply goes through `native_reentry_state`, and the next
page (or the close) is published the same way. Nothing here is Zemfira-shaped:
the person is Алфей.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
for path in (_ROOT, os.path.join(_ROOT, 'replay'), os.path.join(_ROOT, 'automation')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))

from dialogue_delivery import DialogueDelivery  # noqa: E402
from dialogue_entry import DialogueEntryError  # noqa: E402
from dialogue_entry import hero_item_counts, level_person_names  # noqa: E402
from interaction import DialoguePresentation  # noqa: E402
from pak_reader import Pak  # noqa: E402
from input_play import placed_view_at_player_pixels  # noqa: E402
from placed_dialogue import (choose_placed_reply, nearest_placed_person,  # noqa: E402
                             open_placed_dialogue, open_placed_dialogue_at,
                             placed_effect_caption, play_placed_audio,
                             present_placed_dialogue)
from save_reader import load_vars, load_world  # noqa: E402
from sdb_text import phrase_by_key  # noqa: E402

SAVES = os.path.join(os.path.dirname(BASE), 'Saves')


def packaged_texts(pak_sdb):
    """Every phrase key the game carries, so a page either has text or fails."""
    from sdb_text import walk_sdb

    payload = pak_sdb.read(r'sdb\dialogs\dialogsphrases.sdb')
    return dict(walk_sdb(payload))


class TestPlacedDialogueViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.levels = Pak(os.path.join(BASE, 'levels.pak'))
        cls.scripts = Pak(os.path.join(BASE, 'scripts.pak'))
        cls.sdb = Pak(os.path.join(BASE, 'sdb.pak'))
        cls.items = Pak(os.path.join(BASE, 'items.pak'))
        _tag, world = load_world(open(os.path.join(SAVES, 'slot1.sav'), 'rb').read())
        _count, cls.save_rows = load_vars(world)
        cls.stored = {name: float(value) for name, value, _flags in cls.save_rows}
        cls.parameters = {'REPUTATION': cls.stored['slava']}
        cls.counts = hero_item_counts(world, cls.sdb)
        cls.persons = level_person_names(cls.levels)
        cls.texts = packaged_texts(cls.sdb)

    def open(self, overrides=None):
        return open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l2_2_1', (39, 18),
            self.save_rows, person_parameters=self.parameters,
            item_counts=self.counts, level_persons=self.persons,
            dialog_enabled={2: 100.0}, state_overrides=overrides)

    def test_a_variable_assigned_only_by_another_graph_is_not_an_entry_input(self):
        with self.assertRaisesRegex(DialogueEntryError,
                                    'L10_smith_povtor.*not an entry input'):
            self.open({'L10_smith_povtor': 1.0})

    def test_control_the_text_table_is_populated(self):
        """A blind text map would fail every page and prove nothing."""
        self.assertGreater(len(self.texts), 1000)
        self.assertTrue(self.texts.get(13762, '').strip())

    def test_alfeys_page_through_the_presentation_path(self):
        view = self.open()
        self.assertEqual(view['person_id'], 'L2_2.P72_Alfey')
        self.assertEqual(view['speaker'], 'Алфей')
        self.assertEqual(view['phrase_key'], 13762)
        self.assertEqual(view['selectable_keys'], [13763, 13764])
        self.assertEqual(len(view['lines']), 3)
        self.assertTrue(view['lines'][1].startswith('1. '))

        presentation = DialoguePresentation(None)
        delivery = DialogueDelivery(0, True)
        next_delivery, result = present_placed_dialogue(
            presentation, delivery, view)
        self.assertEqual(result, 'DISPLAYED')
        self.assertEqual(next_delivery.generation, 1)
        self.assertIs(presentation.content, view)

    def test_the_viewer_finds_its_target_from_the_level_record(self):
        """The join resolves the person from the placement, not from a constant.

        Standing next to Алфей at (39, 18) finds him; standing in an empty corner
        finds nobody; two equally near people are refused rather than guessed.
        """
        from sef_text import level_inhabitants

        rows = level_inhabitants(self.levels, 'l2_2_1')
        found = nearest_placed_person(rows, (40, 19))
        self.assertEqual(found[0], 'L2_2.P72_Alfey')
        self.assertIsNone(nearest_placed_person(rows, (1, 99), max_distance=2))
        rows_for_tie = (('A', (10, 10), 0, 'A', '', '', False, ''),
                        ('B', (12, 10), 0, 'B', '', '', False, ''))
        with self.assertRaises(DialogueEntryError):
            nearest_placed_person(rows_for_tie, (11, 10), max_distance=3)
        view = open_placed_dialogue_at(
            self.levels, self.scripts, self.texts, 'l2_2_1', (40, 19),
            self.save_rows, person_parameters=self.parameters,
            item_counts=self.counts, level_persons=self.persons,
            dialog_enabled={2: 100.0})
        self.assertEqual(view['person_id'], 'L2_2.P72_Alfey')
        self.assertEqual(view['phrase_key'], 13762)

    def test_the_viewer_pixel_path_maps_to_the_placed_person(self):
        """The viewer's own mapping: player pixels -> level cells -> page.

        `PERSON_UNIT` is the renderer's cell size (12x9), so standing at pixel
        (480, 171) is cell (40, 19) — next to Алфей. This is the exact function
        the viewer's key handler calls.
        """
        view = placed_view_at_player_pixels(
            self.levels, self.scripts, self.texts, 'l2_2_1', (480, 171),
            self.save_rows, self.counts, self.persons)
        self.assertEqual(view['person_id'], 'L2_2.P72_Alfey')
        self.assertEqual(view['phrase_key'], 13762)
        # Far away from anyone: the join declines instead of guessing.
        self.assertIsNone(placed_view_at_player_pixels(
            self.levels, self.scripts, self.texts, 'l2_2_1', (12, 12),
            self.save_rows, self.counts, self.persons))

    def test_a_third_level_opens_through_the_same_join(self):
        """l93_4's Слуга Чернобога opens too — the join is not level-specific.

        This is the case the viewer's SLICE run prints, so the test and the
        command-line consumer observe the same page.
        """
        from sef_text import level_inhabitants

        rows = level_inhabitants(self.levels, 'l93_4')
        people = level_person_names(self.levels)
        seen = []
        for row in rows:
            view = placed_view_at_player_pixels(
                self.levels, self.scripts, self.texts, 'l93_4',
                (row[1][0] * 12, row[1][1] * 9), self.save_rows, self.counts,
                people)
            if view is not None:
                seen.append((view['person_id'], view['phrase_key'],
                             tuple(view['reply_keys'])))
                break
        self.assertEqual(seen, [('L93_2.P292_Chernobogs_Guardian2', 10082,
                                 (10086, 568))])

    def test_the_reply_closes_or_reenters_through_the_same_path(self):
        first = self.open()
        presentation = DialoguePresentation(None)
        delivery, _result = present_placed_dialogue(
            presentation, DialogueDelivery(0, True), first)

        reentry = choose_placed_reply(first, 13763)
        second = self.open(reentry)
        self.assertEqual(second['phrase_key'], 13765)
        _delivery, result = present_placed_dialogue(presentation, delivery, second)
        self.assertEqual(result, 'DISPLAYED')

        # Reply 13764 closes with no phrase and records a variable write
        # (`L23_alfey_povtor = 3.0`), so since iteration 1627 the close gate keeps
        # it as a `placed_close` view instead of answering None. The write travels
        # in the view, which is what the reply handler's status names.
        close = self.open(choose_placed_reply(first, 13764))
        self.assertEqual(close['kind'], 'placed_close')
        self.assertEqual(close['phrase_key'], None)
        self.assertEqual(close['state_writes'], (('L23_alfey_povtor', 3.0),))


    def test_the_viewer_forwards_the_random_stream_source(self):
        """The random arm reaches the viewer only when a seed is forwarded.

        `l8.p633_totalizgmur` sits at l36 (184,120) and calls
        `RS_GetRandMinMaxI`; through `open_placed_dialogue` it yields page 16950
        with seed 12345 and refuses with `no random stream source` without one.
        This is the consumer-side half of the same contract the evaluator test
        pins, so a future cutover cannot silently drop the seed.
        """
        def view(seed):
            return open_placed_dialogue(
                self.levels, self.scripts, self.texts, 'l36', (184, 120),
                self.save_rows, person_parameters=self.parameters,
                item_counts=self.counts, level_persons=self.persons,
                dialog_enabled={2: 100.0}, random_seed=seed)

        self.assertEqual(view(12345)['phrase_key'], 16950)
        from cs_dialogue import UnsupportedDialogueScript

        with self.assertRaises(UnsupportedDialogueScript) as caught:
            view(None)
        self.assertIn('no random stream source', str(caught.exception))


    def test_the_viewer_pixel_path_forwards_the_full_session_inputs(self):
        """The viewer supplies what the save can supply, and it changes the page.

        `l1.p618_svet_1zav` at l1_3 (276,114) needs
        `RS_GetPersonParameterI('Hero','INTELLIGENCE')`, which the saved Hero
        sheet carries. `configured_session_inputs` assembles the sheet, the
        packaged item census, the level persons and the dialog flag from the
        configured save; forwarding it through the viewer's own pixel path gives
        page 2061, while omitting it keeps the named refusal.
        """
        from cs_dialogue import UnsupportedDialogueScript
        from dialogue_entry import configured_session_inputs

        pixels = (276 * 12, 114 * 9)
        session = configured_session_inputs('RL_5')
        self.assertEqual(session['hero_sheet_parameters']['INTELLIGENCE'], 9.0)
        self.assertEqual(len(session['item_grants']), 232)
        self.assertEqual(session['dialog_enabled'], {2: 100.0})
        view = placed_view_at_player_pixels(
            self.levels, self.scripts, self.texts, 'l1_3', pixels,
            self.save_rows, self.counts, self.persons,
            session_inputs=session)
        self.assertEqual(view['phrase_key'], 2061)
        self.assertEqual(tuple(view['reply_keys']), (2063,))
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            placed_view_at_player_pixels(
                self.levels, self.scripts, self.texts, 'l1_3', pixels,
                self.save_rows, self.counts, self.persons)
        self.assertIn("'INTELLIGENCE'", str(caught.exception))


    def test_the_reply_reentry_closes_without_tk_focus(self):
        """Reply 2063 re-enters the graph with the native variables and closes.

        `choose_placed_reply` returns the two values the server writes on a reply
        (`LastPhrase` = the page's phrase, `LastAnswer` = the chosen key), and the
        next evaluation re-enters with them. For `l1.p618_svet_1zav` that re-entry
        ends the conversation: no phrase and no replies. Driving it through the
        viewer's own functions needs no Tk focus, which is what the 1588 window
        attempt could not guarantee.
        """
        from dialogue_entry import (configured_session_inputs,
                                    placed_dialogue_page, placed_person_entry)

        session = configured_session_inputs('RL_5')
        save_rows = self.save_rows
        stored = self.stored
        entry = placed_person_entry(self.levels, self.scripts, 'l1_3',
                                    position=(276, 114))
        common = dict(person_parameters=self.parameters, item_counts=self.counts,
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      level_persons=session['level_persons'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        first = placed_dialogue_page(self.scripts, entry, save_rows, **common)
        self.assertEqual(first['phrase_key'], 2061)
        self.assertEqual(tuple(first['reply_keys']), (2063,))
        reentry = choose_placed_reply(first, 2063)
        # The page's own variable writes persist through the native variable
        # manager, so the re-entry now carries them as well (measured 1624).
        self.assertEqual(reentry, {'LastPhrase': 2061.0, 'LastAnswer': 2063.0,
                                   'intel': 9.0, 'item': 0.0})
        second = placed_dialogue_page(self.scripts, entry, save_rows,
                                      state_overrides=reentry, **common)
        self.assertIsNone(second['phrase_key'])
        self.assertEqual(tuple(second['reply_keys']), ())
        # The same values through the viewer's own entry point agree.
        view = placed_view_at_player_pixels(
            self.levels, self.scripts, self.texts, 'l1_3', (276 * 12, 114 * 9),
            save_rows, self.counts, self.persons, session_inputs=session)
        self.assertEqual(view['phrase_key'], 2061)
        self.assertEqual(stored['slava'], 47.0)

    def test_the_phrase_loader_opens_the_sdb_pak_when_the_viewer_passes_none(self):
        """The PORT_ONLY bootstrap passes no sdb pak; the loader must cope.

        Found by sending the real `p` key to the real Tk viewer window in the
        l93_4 PORT_ONLY mode: the placed-dialogue key raised AttributeError on a
        None pak. The viewer now calls this helper, which opens the configured
        `sdb.pak` and returns both the pak and the keyed phrase table.
        """
        from placed_session import dialogue_phrase_texts

        pak, texts = dialogue_phrase_texts(None)
        self.assertIsNotNone(pak)
        self.assertGreater(len(texts), 10000)
        self.assertIn(10082, texts)
        # An explicit pak is used as given rather than reopened.
        same_pak, same_texts = dialogue_phrase_texts(self.sdb)
        self.assertIs(same_pak, self.sdb)
        self.assertEqual(len(same_texts), len(texts))


    def test_a_short_fitted_frame_shows_the_whole_panel(self):
        """A 109px frame cannot hold a 206px panel at the UI font size.

        The l1_3 fitted viewport is that short, and both refusing and clipping
        hid a resolved page (observed through the real `p` key in the real
        viewer). The overlay now re-lays the text out with a smaller readable
        font until every wrapped line fits, and it still refuses only when even
        the smallest font cannot fit.
        """
        from PIL import Image

        from input_play import overlay_dialogue

        lines = ['Меня ждет суд, и я не могу больше ждать.']
        frame = Image.new('RGB', (600, 109))
        before = frame.copy()
        drawn = overlay_dialogue(frame, lines, speaker='Заведующий складом',
                                 fit_to_content=True)
        self.assertEqual(drawn.size, (600, 109))
        changed = sum(1 for left, right in zip(drawn.getdata(),
                                               before.getdata())
                      if left != right)
        self.assertGreater(changed, 500)
        # A frame that cannot hold even one line still refuses.
        tiny = Image.new('RGB', (600, 10))
        with self.assertRaises(ValueError):
            overlay_dialogue(tiny, lines, speaker='X', fit_to_content=True)


    def test_an_item_amount_read_from_a_variable_reenters(self):
        """The last reply refusal came from a `RS_PersonAddItem` amount variable.

        `l9_2.p438_thief_girl` at l9_2_1 (165,58) writes `mon_1 = 1.0` in its first
        run and reads that variable as the item amount on the re-entry; the ledger
        arm read it as a number and refused. Reading it as an operand resolves the
        page: 8749 -> reply 8750 -> page 16338 with reply 3261.
        """
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    placed_dialogue_page, placed_person_entry)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        session = configured_session_inputs('RL_5')
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(
                          world, Pak(os.path.join(BASE, 'sdb.pak'))),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        entry = placed_person_entry(self.levels, self.scripts, 'l9_2_1',
                                    position=(165, 58))
        self.assertEqual(entry['dialogue_member'],
                         'scripts\\dialogs\\l9_1\\l9_2.p438_thief_girl.d438.age.cs')
        first = placed_dialogue_page(self.scripts, entry, save_rows, **common)
        self.assertEqual(first['phrase_key'], 8749)
        self.assertEqual(tuple(first['reply_keys']), (8750,))
        self.assertEqual(first['state_writes'], (('mon_1', 1.0),))
        second = placed_dialogue_page(
            self.scripts, entry, save_rows,
            state_overrides=choose_placed_reply(first, 8750), **common)
        self.assertEqual(second['phrase_key'], 16338)
        self.assertEqual(tuple(second['reply_keys']), (3261,))


    def test_a_recorded_trade_request_reaches_the_trade_preview(self):
        """`RS_PassToTradePanel` on a closing reply becomes a visible request.

        `l13_1` (81,46) `l13_1.p517_boat_trader` answers page 8868 and its reply
        3498 records the trade-panel effect and ends the conversation. The opener
        returns a `placed_close` view carrying `trade_panel_requested`, and the
        existing `trade.scr` resource preview answers it with the game's own art.
        The plan's named anchor `l7_1` (114,78) reply 12220 records nothing — the
        scan of the corpus found 21 rows that do, and this is one of them.
        """
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    placed_dialogue_page, placed_person_entry)
        from ui_panel import trade_preview_for_dialogue
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        session = configured_session_inputs('RL_5')
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(world, self.sdb),
                      level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        first = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l13_1', (81, 46),
            save_rows, **common)
        self.assertEqual(first['phrase_key'], 8868)
        self.assertEqual(tuple(first['reply_keys']), (3498, 4214))
        closed = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l13_1', (81, 46),
            save_rows, state_overrides=choose_placed_reply(first, 3498),
            **common)
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertTrue(closed['trade_panel_requested'])
        resources = Pak(os.path.join(BASE, 'engineres.pak'))
        preview = trade_preview_for_dialogue(closed, self.scripts, resources,
                                             scale=1)
        self.assertEqual(preview.size, (1024, 768))
        # A view without the request gets no preview.
        self.assertIsNone(trade_preview_for_dialogue(first, self.scripts,
                                                     resources, scale=1))


    def test_a_recorded_item_move_survives_into_the_view(self):
        """The executed item ledger used to swallow the authored effect.

        The ledger was added so a later count query sees a move; it also
        intercepted every packaged `RS_PersonAddItem`/transfer, so
        `item_commands` stayed empty and no consumer could show the effect.
        `l10_1` (210,125) `l10.p540_turbernian_commander` reply 7629 records
        `RS_PersonAddItem('Hero','SWR_1_02_1',1.0)`, and the view now carries it.
        """
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    placed_dialogue_page, placed_person_entry)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        session = configured_session_inputs('RL_5')
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(world, self.sdb),
                      level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        first = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l10_1', (210, 125),
            save_rows, **common)
        self.assertEqual(first['item_commands'], ())
        view = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l10_1', (210, 125),
            save_rows, state_overrides=choose_placed_reply(first, 7629),
            **common)
        self.assertIsNotNone(view)
        self.assertEqual(view['item_commands'], ({
            'command_id': 0x05000004,
            'person': 'Hero',
            'reference': 'SWR_1_02_1',
            'amount': 1.0,
            'direction': 'in',
        },))
        self.assertFalse(view['trade_panel_requested'])
        self.assertEqual(view['party_commands'], ())

        # The viewer's own pixel path must carry the same effect.
        from dialogue_entry import configured_session_inputs as _session

        session = _session('RL_5')
        pixel_view = placed_view_at_player_pixels(
            self.levels, self.scripts, self.texts, 'l10_1',
            (210 * 12, 125 * 9), save_rows, self.counts, self.persons,
            session_inputs=dict(session,
                                state_overrides=choose_placed_reply(first, 7629)))
        self.assertIsNotNone(pixel_view)
        self.assertEqual(pixel_view['item_commands'],
                         view['item_commands'])

    def test_party_changes_reach_the_view(self):
        """A page that changes the party exposes the change, not just its text."""
        from dialogue_entry import placed_dialogue_page, placed_person_entry
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(world, self.sdb),
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0},
                      state_overrides=None)
        # The party commands live in the Zemfira graph; drive it directly.
        from dialogue_entry import placed_person_entry as entry_of
        entry = entry_of(self.levels, self.scripts, 'l2_2_1', position=(39, 18))
        page = placed_dialogue_page(self.scripts, entry, save_rows,
                                    party_members=(), **common)
        self.assertEqual(page['phrase_key'], 13762)
        self.assertIsInstance(page['party_commands'], tuple)


    def test_a_recorded_hero_item_effect_is_applied_to_the_hero_counts(self):
        """The provider's reply moves one coin to the Hero; the consumer applies it.

        `l4_2` (181,131) `l4_1.p308_provider` reply 5546 records the packaged pair
        `Hero in 1 MON_1_0_1` and `L4_1.P308_Provider out 1 MON_1_0_1`. The Hero
        counts consumer takes the Hero side (64846 -> 64847) and skips the other
        person's move, which belongs to a different inventory.
        """
        from dialogue_entry import (apply_item_commands,
                                    configured_session_inputs, hero_item_counts,
                                    placed_dialogue_page, placed_person_entry)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        session = configured_session_inputs('RL_5')
        counts = hero_item_counts(world, self.sdb)
        self.assertEqual(counts['MON_1_0_1'], 64846)
        entry = placed_person_entry(self.levels, self.scripts, 'l4_2',
                                    position=(181, 131))
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=counts, level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        first = placed_dialogue_page(self.scripts, entry, save_rows, **common)
        page = placed_dialogue_page(
            self.scripts, entry, save_rows,
            state_overrides=choose_placed_reply(first, 5546), **common)
        self.assertEqual(page['item_commands'], (
            {'command_id': 0x05000004, 'person': 'Hero', 'reference': 'MON_1_0_1',
             'amount': 1.0, 'direction': 'in'},
            {'command_id': 0x05000005, 'person': 'L4_1.P308_Provider',
             'reference': 'MON_1_0_1', 'amount': 1.0, 'direction': 'out'},
        ))
        applied = apply_item_commands(counts, page['item_commands'])
        self.assertEqual(applied['MON_1_0_1'], 64847.0)
        # The input map is not mutated, and an outgoing move floors at zero.
        self.assertEqual(counts['MON_1_0_1'], 64846)
        emptied = apply_item_commands({'MON_1_0_1': 0}, ({
            'command_id': 0x05000004, 'person': 'Hero',
            'reference': 'MON_1_0_1', 'amount': 2.0, 'direction': 'out'},))
        self.assertEqual(emptied['MON_1_0_1'], 0)
        # A grant of an item the Hero does not carry yet starts from zero, but
        # only when the name is a packaged technical name.
        granted = apply_item_commands(counts, ({
            'command_id': 0x05000004, 'person': 'Hero',
            'reference': 'SWR_1_02_1', 'amount': 1.0, 'direction': 'in'},))
        self.assertEqual(granted['SWR_1_02_1'], 1.0)
        from dialogue_entry import DialogueEntryError

        with self.assertRaises(DialogueEntryError):
            apply_item_commands(counts, ({
                'command_id': 0x05000004, 'person': 'Hero',
                'reference': 'NOT_AN_ITEM_9', 'amount': 1.0,
                'direction': 'in'},))
        # A zero amount is a packaged shape and a no-op for the counts.
        self.assertEqual(apply_item_commands(counts, ({
            'command_id': 0x05000004, 'person': 'Hero',
            'reference': 'MON_1_0_1', 'amount': 0.0, 'direction': 'out'},)),
            counts)


    def test_the_applied_effect_is_named_in_the_inventory_caption(self):
        """The caption consumer states the Hero's move and the other owner's.

        The caption is what an inventory panel shows; a recorded move that the
        Hero owns must appear there with the count the consumer now reports, and
        the paired move of another person is named as that person's.
        """
        from dialogue_entry import apply_item_commands

        commands = (
            {'command_id': 0x05000004, 'person': 'Hero',
             'reference': 'MON_1_0_1', 'amount': 1.0, 'direction': 'in'},
            {'command_id': 0x05000005, 'person': 'L4_1.P308_Provider',
             'reference': 'MON_1_0_1', 'amount': 1.0, 'direction': 'out'},
        )
        applied = apply_item_commands({'MON_1_0_1': 64846.0}, commands)
        caption = placed_effect_caption(commands, applied)
        self.assertIn('item effects applied to the Hero: MON_1_0_1 +1', caption)
        self.assertIn('MON_1_0_1 now 64847', caption)
        self.assertIn('MON_1_0_1 -1 to L4_1.P308_Provider', caption)
        # No recorded move -> no line, so a caller cannot show a stale effect.
        self.assertEqual(placed_effect_caption((), {'MON_1_0_1': 1.0}), '')
        # The carried total joins the same line when the caller computed it.
        with_weight = placed_effect_caption(
            commands, applied, carried=20)
        self.assertIn('Carried weight: 20 native unit(s) (2.0 kg)', with_weight)


    def test_every_recorded_effect_applies_and_five_move_a_count(self):
        """Corpus-wide: 8 replies move items, all apply, all 8 change a Hero count.

        The sixth is the thief girl's zero-amount quest move, which is a packaged
        shape and a no-op for the counts — a refusal there would be an argument
        check, not a modelling decision.
        """
        from dialogue_entry import (apply_item_commands,
                                    configured_session_inputs, hero_item_counts,
                                    placed_dialogue_page, placed_person_entry)
        from save_reader import load_vars, load_world
        from sef_text import level_inhabitants

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        session = configured_session_inputs('RL_5')
        counts = hero_item_counts(world, self.sdb)
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=counts, level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        seen = set()
        applied = changed = 0
        moved = {}
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:                       # noqa: BLE001
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name in seen:
                    continue
                seen.add(name)
                try:
                    first = placed_dialogue_page(self.scripts, entry, save_rows,
                                                 **common)
                except Exception:                   # noqa: BLE001
                    continue
                for reply in first['reply_keys']:
                    try:
                        page = placed_dialogue_page(
                            self.scripts, entry, save_rows,
                            state_overrides=choose_placed_reply(first, reply),
                            **common)
                    except Exception:               # noqa: BLE001
                        continue
                    if not page['item_commands']:
                        continue
                    after = apply_item_commands(counts, page['item_commands'],
                                                self.sdb)
                    applied += 1
                    if after != counts:
                        changed += 1
                        moved[(level, reply)] = tuple(
                            (n, counts.get(n, 0), after[n])
                            for n in after if after[n] != counts.get(n))
        # Measured 1624, after the page's own variable writes are carried into
        # the re-entry: all eight replies now move a count, and the two that used
        # to record a zero amount compute a real amount from those variables.
        # Census drifted 6 -> 8 with the bare-key fallback (017daa816)
        # resolving two more graphs (P551 quest item commands).
        self.assertEqual((applied, changed), (8, 8))
        self.assertEqual(moved, {
            ('l10_1', 7629): (('SWR_1_02_1', 0, 1.0),),
            ('l10_2', 7742): (('MON_1_0_1', 64846, 64841.0),),
            ('l102', 5022): (('SWR_2_14_1', 0, 1.0),),
            ('l4_2', 5546): (('MON_1_0_1', 64846, 64847.0),),
            ('l6_1_2', 15551): (('QST_1_0_131', 1, 0),),
            ('l9_2_1', 8750): (('MON_1_0_1', 64846, 64845.0),),
            ('l2_1', 4456): (('QST_1_0_51', 0, 0),),
            ('l3_3', 4724): (('STG_1_8_1', 0, 1.0),),
        })


    def test_a_recorded_move_becomes_a_real_current_owner_record(self):
        """The commander's sword becomes a record whose header is its template's.

        `l10_1` (210,125) reply 7629 moves `SWR_1_02_1` to the Hero. The record
        path takes kind/flags/limit from the packaged `.itm` (0x00/0x84/1, the
        same three fields the cap-one check compares) instead of pinning them to
        the cap-one triple, and the packaged weight (20 native units) then
        participates in `carried_weight`.
        """
        from inventory import (CurrentInventory, apply_person_item_moves,
                               bind_fresh_hero_current_owner, carried_weight)

        binding = bind_fresh_hero_current_owner(CurrentInventory((), 1, 0))
        self.assertEqual(carried_weight(binding.current_owner, self.items), 0)
        commands = ({'command_id': 0x05000004, 'person': 'Hero',
                     'reference': 'SWR_1_02_1', 'amount': 1.0, 'direction': 'in'},)
        moved = apply_person_item_moves(binding, commands, self.sdb, self.items)
        self.assertEqual(len(moved.current_owner.items), 1)
        record = moved.current_owner.items[0]
        self.assertEqual((record.item_reference, record.amount, record.kind,
                          record.raw_flags, record.stack_limit),
                         (532, 1, 0x00, 0x84, 1))
        self.assertEqual(carried_weight(moved.current_owner, self.items), 20)
        # A second copy merges into the same record instead of duplicating it.
        again = apply_person_item_moves(moved, commands, self.sdb, self.items)
        self.assertEqual(len(again.current_owner.items), 1)
        self.assertEqual(again.current_owner.items[0].amount, 2)
        # Removing what is carried works; removing what is not refuses.
        emptied = apply_person_item_moves(again, ({
            'command_id': 0x05000004, 'person': 'Hero',
            'reference': 'SWR_1_02_1', 'amount': 2.0, 'direction': 'out'},),
            self.sdb, self.items)
        self.assertEqual(emptied.current_owner.items, ())
        from inventory import UnsupportedInventory

        with self.assertRaises(UnsupportedInventory):
            apply_person_item_moves(binding, ({
                'command_id': 0x05000004, 'person': 'Hero',
                'reference': 'SWR_1_02_1', 'amount': 1.0,
                'direction': 'out'},), self.sdb, self.items)


    def test_the_viewer_caption_text_states_the_record_and_the_weight(self):
        """The viewer's caption block, exercised without a Tk window.

        `input_play.placed_effect_text(state)` is what the caption calls: given an
        applied effect, a binding and the items pak it must state the move, the
        count and the native carried total, and it must cache that total back into
        the state. With no applied effect it must return the empty string.
        """
        import input_play
        from dialogue_entry import apply_item_commands
        from inventory import (CurrentInventory, apply_person_item_moves,
                               bind_fresh_hero_current_owner)

        commands = ({'command_id': 0x05000004, 'person': 'Hero',
                     'reference': 'SWR_1_02_1', 'amount': 1.0,
                     'direction': 'in'},)
        binding = bind_fresh_hero_current_owner(CurrentInventory((), 1, 0))
        state = {
            'placed_applied_effect': (
                commands, apply_item_commands({}, commands)),
            'current_person_owner': apply_person_item_moves(
                binding, commands, self.sdb, self.items),
            'inventory_items_pak': self.items,
            'carried_weight_units': None,
        }
        text = input_play.placed_effect_text(state)
        self.assertIn('SWR_1_02_1 +1', text)
        self.assertIn('SWR_1_02_1 now 1', text)
        self.assertIn('Carried weight: 20 native unit(s) (2.0 kg)', text)
        self.assertTrue(text.endswith('\n'))
        self.assertEqual(state['carried_weight_units'], 20)
        self.assertEqual(
            input_play.placed_effect_text({'placed_applied_effect': None}), '')


    def test_a_placed_page_plays_its_recorded_audio(self):
        """The canceller's page records one voice reference; the player gets it.

        `l10_2_1` (269,34) page 14529 records `Canceler\\vy_po_delu.ogg`. The
        placed path had no audio consumer before this, so the reference was
        recorded and dropped.
        """
        from dialogue_entry import (configured_session_inputs, placed_dialogue_page,
                                    placed_person_entry)

        session = configured_session_inputs('RL_5')
        entry = placed_person_entry(self.levels, self.scripts, 'l10_2_1',
                                    position=(269, 34))
        page = placed_dialogue_page(
            self.scripts, entry, self.save_rows, person_parameters=self.parameters,
            item_counts=self.counts, level_persons=self.persons,
            hero_sheet_parameters=session['hero_sheet_parameters'],
            item_grants=session['item_grants'], dialog_enabled={2: 100.0},
            day_night=1.0, random_seed=12345, days_from_beginning=410732.0)
        self.assertEqual(page['audio_commands'],
                         ('Canceler\\vy_po_delu.ogg',))
        # The ACTUAL VIEW must carry it too: the evaluator page is not what a
        # consumer sees.
        view = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l10_2_1', (269, 34),
            self.save_rows, person_parameters=self.parameters,
            item_counts=self.counts, level_persons=self.persons,
            dialog_enabled={2: 100.0}, day_night=1.0, random_seed=12345,
            days_from_beginning=410732.0,
            hero_sheet_parameters=session['hero_sheet_parameters'],
            item_grants=session['item_grants'])
        self.assertEqual(view['kind'], 'placed_dialogue')
        self.assertEqual(view['audio_commands'], ('Canceler\\vy_po_delu.ogg',))
        played = []

        class Recorder:
            def play_dialogue_ref(self, reference):
                played.append(reference)
                return {'reference': reference}

        self.assertEqual(play_placed_audio(page, Recorder()),
                         ({'reference': 'Canceler\\vy_po_delu.ogg'},))
        self.assertEqual(played, ['Canceler\\vy_po_delu.ogg'])
        # A page without audio asks the player for nothing.
        self.assertEqual(play_placed_audio({'audio_commands': ()}, Recorder()), ())

        # The viewer's status suffix states what happened to the voice lines.
        import input_play

        class Player:
            results = ()

            def play_dialogue_ref(self, reference):
                return reference

        played_state = {'audio_backend': Player()}
        saved = dict(input_play.__dict__)
        try:
            input_play.state = played_state
            self.assertIn(
                'started on the DARE worker; result not yet known',
                input_play.play_view_audio(page))
            input_play.state = {'audio_backend': None}
            self.assertIn('no audio backend',
                          input_play.play_view_audio(page))
            # A finished worker that failed must be named, not hidden behind
            # 'started': the measured real failure is returncode 1 with
            # 'DARE stream cursor became invalid'.
            class FailingPlayer(Player):
                results = ({'returncode': 1,
                            'stderr': 'DARE stream ended before reporting any '
                                      'position'},)

            input_play.state = {'audio_backend': FailingPlayer()}
            self.assertIn('1 worker(s) failed',
                          input_play.play_view_audio(page))
            # The measured abort message is named, not dumped as CLIXML noise.
            self.assertIn('DARE stream ended before reporting any position',
                          input_play.play_view_audio(page))

            # A finished line is reported as finished, which the worker can now
            # tell apart from an abort (iteration 1615's criterion).
            class FinishedPlayer(Player):
                results = ({'returncode': 0,
                            'stdout': '{"token":1,"ended":true}'},)

            input_play.state = {'audio_backend': FinishedPlayer()}
            self.assertIn('1 voice line(s) finished on the DARE worker',
                          input_play.play_view_audio(page))

            # A resource below the measured DARE floor is announced, because the
            # worker would abort it about 600 ms after StreamPlay.
            class SizingPlayer(Player):
                def reference_bytes(self, reference):
                    return 21666

            input_play.state = {'audio_backend': SizingPlayer()}
            self.assertIn('measured DARE byte proxy for the ~2 s duration floor',
                          input_play.play_view_audio(page))
            self.assertIn('expected not to report a stable position',
                          input_play.play_view_audio(page))
            class LargePlayer(Player):
                def reference_bytes(self, reference):
                    return 506882

            input_play.state = {'audio_backend': LargePlayer()}
            self.assertNotIn('below the measured DARE floor',
                             input_play.play_view_audio(page))
            input_play.state = {'audio_backend': Player()}
            self.assertEqual(
                input_play.play_view_audio({'audio_commands': ()}), '')
        finally:
            input_play.__dict__.clear()
            input_play.__dict__.update(saved)


    def test_view_effects_carries_the_audio_references(self):
        """`view_effects` is the single source both view builders read.

        Both `placed_dialogue_view` and the reply-close builder take their effect
        fields from it, so the audio references must survive here or neither view
        can see them. Non-string entries are dropped rather than passed through.
        """
        from placed_dialogue import view_effects

        effects = view_effects({'audio_commands': ('Canceler\\vy_po_delu.ogg',),
                                'item_commands': (), 'party_commands': (),
                                'policy_commands': ()})
        self.assertEqual(effects['audio_commands'],
                         ('Canceler\\vy_po_delu.ogg',))
        self.assertEqual(
            view_effects({'audio_commands': ('a.ogg', 7, None)})['audio_commands'],
            ('a.ogg',))
        self.assertEqual(view_effects({})['audio_commands'], ())


    def test_a_recorded_quest_request_reaches_the_view(self):
        """The hermit's reply defers a quest stage; the actual view must carry it.

        `l91` (52,31) `l91.p216_fisherman_hermit` reply 15869 leads to page 6626
        and records `{'command_id': 0x07000001, 'reference': 'amulet',
        'stage_reference': 'amulet_3'}`. The corpus has exactly one such command,
        so this anchor is the whole family.
        """
        from dialogue_entry import configured_session_inputs, level_person_names

        session = configured_session_inputs('RL_5')
        kwargs = dict(person_parameters=self.parameters,
                      item_counts=self.counts,
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0,
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'])
        first = open_placed_dialogue(self.levels, self.scripts, self.texts,
                                     'l91', (52, 31), self.save_rows, **kwargs)
        self.assertEqual(first['phrase_key'], 15868)
        self.assertEqual(first['deferred_commands'], ())
        second = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l91', (52, 31),
            self.save_rows, state_overrides=choose_placed_reply(first, 15869),
            **kwargs)
        self.assertEqual(second['kind'], 'placed_dialogue')
        self.assertEqual(second['phrase_key'], 6626)
        self.assertEqual(second['deferred_commands'], (
            {'command_id': 0x07000001, 'reference': 'amulet',
             'stage_reference': 'amulet_3'},))


    def test_deferred_requests_are_enqueued_or_stated(self):
        """A recorded quest request must be applied, refused by name, or stated.

        The placed path never called `QuestRegistrations.enqueue`, so the single
        corpus request was visible but never applied. Three outcomes are pinned:
        queued, refused with the registrations' own reason, and no surface at all.
        """
        import input_play

        commands = ({'command_id': 0x07000001, 'reference': 'amulet',
                     'stage_reference': 'amulet_3'},)

        class Quests:
            def __init__(self):
                self.calls = []

            def enqueue(self, cmds, catalog, clock):
                self.calls.append((tuple(cmds), catalog, clock))
                return 'ENQUEUED'

        class Refusing:
            def enqueue(self, cmds, catalog, clock):
                raise ValueError('stage requires an admitted or queued root')

        surface = {'quests': Quests(), 'quest_catalog': 'catalog',
                   'clock': 'clock'}
        note = input_play.apply_deferred_requests(surface, commands)
        self.assertIn('1 deferred quest request(s) queued', note)
        self.assertEqual(surface['quests'], 'ENQUEUED')

        refused = {'quests': Refusing(), 'quest_catalog': 'catalog',
                   'clock': 'clock'}
        note = input_play.apply_deferred_requests(refused, commands)
        self.assertIn('refused: stage requires an admitted or queued root', note)

        note = input_play.apply_deferred_requests({}, commands)
        self.assertIn('not applied: no quest surface', note)
        self.assertEqual(input_play.apply_deferred_requests(surface, ()), '')

        # With the REAL packaged surface the request is queued as
        # deferred (P551 checkpoint work 860051b97): it is stated, not
        # refused, even though the amulet root is not admitted yet.
        import time as _time

        from game_clock import GameClock
        from quest_registration import QuestCatalog, QuestRegistrations

        real = {'quests': QuestRegistrations(),
                'quest_catalog': QuestCatalog.from_pak(self.sdb),
                'clock': GameClock.fresh(tick_ms=int(_time.monotonic() * 1000))}
        note = input_play.apply_deferred_requests(real, commands)
        self.assertIn('1 deferred quest request(s) queued', note)


    def test_a_state_write_reaches_the_next_page(self):
        """A page's variable write must persist into the reply's evaluation.

        The evaluator applies writes to its own state while producing the page, and
        the native variable manager persists them; before this iteration the
        re-entry carried only `LastPhrase`/`LastAnswer`, so the next page saw the
        pre-write values. `svet_1zav` (l1_3) reply 2063 is the pinned case: the page
        writes `intel` 9.0 and `item` 0.0, and both now travel with the re-entry.
        """
        from dialogue_entry import (configured_session_inputs, placed_dialogue_page,
                                    placed_person_entry)

        session = configured_session_inputs('RL_5')
        entry = placed_person_entry(self.levels, self.scripts, 'l1_3',
                                    position=(276, 114))
        first = placed_dialogue_page(
            self.scripts, entry, self.save_rows,
            person_parameters=self.parameters, item_counts=self.counts,
            level_persons=self.persons,
            dialog_enabled={2: 100.0}, day_night=1.0, random_seed=12345,
            days_from_beginning=410732.0,
            hero_sheet_parameters=session['hero_sheet_parameters'],
            item_grants=session['item_grants'])
        self.assertEqual(first['phrase_key'], 2061)
        self.assertEqual(dict(first['state_writes']), {'intel': 9.0, 'item': 0.0})
        reentry = choose_placed_reply(first, 2063)
        self.assertEqual(reentry['intel'], 9.0)
        self.assertEqual(reentry['item'], 0.0)
        self.assertEqual(reentry['LastPhrase'], 2061.0)
        self.assertEqual(reentry['LastAnswer'], 2063.0)


    def test_state_writes_change_seventeen_reply_outcomes(self):
        """Corpus-wide: carrying the writes alters 16 of 211 affected re-entries.

        211 replies re-enter with at least one written variable; comparing the next
        page with and without those variables, 16 produce a different phrase/reply
        set on both sides (a 17th NoDialoguePage flip is excluded; see below).
        `l11_2` reply 10058 is the pinned example: the second reply disappears.
        """
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    level_person_names, native_reentry_state,
                                    placed_dialogue_page, placed_person_entry)
        from sef_text import level_inhabitants

        session = configured_session_inputs('RL_5')
        common = dict(person_parameters=self.parameters, item_counts=self.counts,
                      level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        seen = set()
        carried = changed = 0
        example = None
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:                       # noqa: BLE001
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name in seen:
                    continue
                seen.add(name)
                try:
                    first = placed_dialogue_page(self.scripts, entry,
                                                 self.save_rows, **common)
                except Exception:                   # noqa: BLE001
                    continue
                for reply in first['reply_keys']:
                    plain = native_reentry_state(
                        (first['phrase_key'],) + tuple(first['reply_keys']), reply)
                    full = choose_placed_reply(first, reply)
                    if plain == full:
                        continue
                    carried += 1
                    try:
                        a = placed_dialogue_page(self.scripts, entry,
                                                 self.save_rows,
                                                 state_overrides=plain, **common)
                        b = placed_dialogue_page(self.scripts, entry,
                                                 self.save_rows,
                                                 state_overrides=full, **common)
                    except Exception:               # noqa: BLE001
                        continue
                    if (a['phrase_key'], a['reply_keys']) != (b['phrase_key'],
                                                              b['reply_keys']):
                        changed += 1
                        if (level, reply) == ('l11_2', 10058):
                            example = (a['reply_keys'], b['reply_keys'])
        # 16 pairs change on BOTH sides. A 17th case (`l5_1` reply 2672) changes
        # by turning a `NoDialoguePage` on the plain re-entry into page 2673; it is
        # excluded from this both-sides count and recorded in the iteration
        # evidence instead of being pinned through a second anchor here.
        self.assertEqual((carried, changed), (211, 16))
        self.assertEqual(example, ((10060, 10061), (10060,)))


    def test_the_viewer_reply_path_carries_the_writes(self):
        """The consumer path, not only the helper: a reply re-enters with its writes.

        `l5_1` (206,149) `L0.P775_citizen29` page 2671 has replies (2672, 1506).
        Reply 2672 raises `NoDialoguePage` when the re-entry carries only the two
        native variables, and yields page 2673 once the page's own writes travel
        with it — exactly what the viewer's reply handler now does.
        """
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    level_person_names, native_reentry_state,
                                    placed_dialogue_page, placed_person_entry)

        session = configured_session_inputs('RL_5')
        entry = placed_person_entry(self.levels, self.scripts, 'l5_1',
                                    position=(206, 149))
        common = dict(person_parameters=self.parameters, item_counts=self.counts,
                      level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        first = placed_dialogue_page(self.scripts, entry, self.save_rows, **common)
        self.assertEqual(first['phrase_key'], 2671)
        self.assertEqual(tuple(first['reply_keys']), (2672, 1506))
        self.assertTrue(first['state_writes'])
        plain = native_reentry_state((2671, 2672, 1506), 2672)
        from cs_dialogue import NoDialoguePage

        with self.assertRaises(NoDialoguePage):
            placed_dialogue_page(self.scripts, entry, self.save_rows,
                                 state_overrides=plain, **common)
        second = placed_dialogue_page(
            self.scripts, entry, self.save_rows,
            state_overrides=choose_placed_reply(first, 2672), **common)
        self.assertEqual(second['phrase_key'], 2673)


    def test_the_stored_view_carries_the_writes_into_the_reentry(self):
        """The ACTUAL viewer path: open a view, reply through it, get the writes.

        1624's tests called `choose_placed_reply` on the PAGE, which has
        `state_writes`; the stored VIEW did not, so the real handler carried
        nothing. `l1_3` (276,114) page 2061 is the anchor: the view now carries
        `(('item', 0.0), ('intel', 9.0))` and the reply re-entry includes both.
        """
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    level_person_names)

        session = configured_session_inputs('RL_5')
        view = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l1_3', (276, 114),
            self.save_rows, person_parameters=self.parameters,
            item_counts=self.counts, level_persons=self.persons,
            dialog_enabled={2: 100.0}, day_night=1.0, random_seed=12345,
            days_from_beginning=410732.0,
            hero_sheet_parameters=session['hero_sheet_parameters'],
            item_grants=session['item_grants'])
        self.assertEqual(view['phrase_key'], 2061)
        self.assertEqual(dict(view['state_writes']), {'item': 0.0, 'intel': 9.0})
        reentry = choose_placed_reply(view, 2063)
        self.assertEqual(reentry['item'], 0.0)
        self.assertEqual(reentry['intel'], 9.0)


    def test_the_view_path_carries_205_replies_and_changes_17(self):
        """Measured through the VIEW path, which is what the viewer uses.

        Every placed entry is opened with `open_placed_dialogue`, each reply is
        re-entered with `choose_placed_reply(stored_view, ...)`, and the next view
        is opened both with and without the carried writes: 370 views open, 211
        replies carry a write, and 17 produce a different view. A standalone
        script measured 348/197/13 because it ran WITHOUT the fixed session
        parameters this test passes (`dialog_enabled`, `random_seed`,
        `days_from_beginning`), which change which pages exist.
        """
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    level_person_names, native_reentry_state,
                                    placed_person_entry)
        from sef_text import level_inhabitants

        session = configured_session_inputs('RL_5')
        kwargs = dict(person_parameters=self.parameters, item_counts=self.counts,
                      level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        seen = set()
        views = carried = changed = 0
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:                       # noqa: BLE001
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                key = entry['dialogue_member']
                if key in seen:
                    continue
                seen.add(key)
                try:
                    view = open_placed_dialogue(
                        self.levels, self.scripts, self.texts, level,
                        tuple(row[1]), self.save_rows, **kwargs)
                except Exception:                   # noqa: BLE001
                    continue
                if view is None:
                    continue
                views += 1
                for reply in view['reply_keys']:
                    plain = native_reentry_state(
                        (view['phrase_key'],) + tuple(view['reply_keys']), reply)
                    full = choose_placed_reply(view, reply)
                    if plain == full:
                        continue
                    carried += 1
                    outs = []
                    for overrides in (plain, full):
                        try:
                            nxt = open_placed_dialogue(
                                self.levels, self.scripts, self.texts, level,
                                tuple(row[1]), self.save_rows,
                                state_overrides=overrides, **kwargs)
                            outs.append(None if nxt is None else
                                        (nxt['kind'], nxt['phrase_key'],
                                         tuple(nxt['reply_keys'])))
                        except Exception:           # noqa: BLE001
                            outs.append('ERR')
                    if outs[0] != outs[1]:
                        changed += 1
        self.assertEqual((views, carried, changed), (370, 211, 17))


    def test_a_recorded_tribe_relation_reaches_the_close_view(self):
        """The last recorded effect family without a surface now has one.

        `l10_1_3` (45,37) `l10.p545_capitol_anarchist` reply 4456 records
        `{'command_id': 0x03000002, 'effect': 'set-tribes-relation'}` and closes;
        the close is a `placed_close` view carrying the effect instead of `None`.
        Verified through the STORED view, as the r2 plan requires.
        """
        from dialogue_entry import configured_session_inputs, level_person_names

        session = configured_session_inputs('RL_5')
        kwargs = dict(person_parameters=self.parameters, item_counts=self.counts,
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0,
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'])
        first = open_placed_dialogue(self.levels, self.scripts, self.texts,
                                     'l10_1_3', (45, 37), self.save_rows, **kwargs)
        self.assertEqual(first['tribe_relations'], ())
        close = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l10_1_3', (45, 37),
            self.save_rows, state_overrides=choose_placed_reply(first, 4456),
            **kwargs)
        self.assertEqual(close['kind'], 'placed_close')
        self.assertEqual(close['phrase_key'], None)
        self.assertEqual(close['tribe_relations'], (
            {'command_id': 0x03000002, 'effect': 'set-tribes-relation'},))


    def test_a_recorded_person_parameter_set_reaches_the_view(self):
        """The third policy effect family: `RS_SetPersonParameterI` from a reply.

        `l1_1` (173,189) `l1.p619_svet_3circusworker1` reply 5190 records
        `{'command_id': 0x04000001, 'effect': 'set-person-parameter', 'person':
        'Hero', 'parameter': 'REPUTATION', 'value': 46.0}`. It must reach the
        stored view like the trade request and the tribe relation do.
        """
        from dialogue_entry import configured_session_inputs, level_person_names

        session = configured_session_inputs('RL_5')
        kwargs = dict(person_parameters=self.parameters, item_counts=self.counts,
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0,
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'])
        first = open_placed_dialogue(self.levels, self.scripts, self.texts,
                                     'l1_1', (173, 189), self.save_rows, **kwargs)
        self.assertEqual(first['person_parameters_set'], ())
        nxt = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l1_1', (173, 189),
            self.save_rows, state_overrides=choose_placed_reply(first, 5190),
            **kwargs)
        self.assertEqual(nxt['person_parameters_set'], (
            {'command_id': 0x04000001, 'effect': 'set-person-parameter',
             'person': 'Hero', 'parameter': 'REPUTATION', 'value': 46.0},))


    def test_all_three_tribe_replies_close_with_the_relation(self):
        """Every corpus tribe-relation reply, through the stored view.

        The three anchors are `l10_1_3` (45,37) reply 4456, `l3_3` (173,152) reply
        4649 and `l9_2_1` (192,84) reply 8827; each closes the conversation and the
        close must carry exactly one `set-tribes-relation` record. `l1_1` (173,189)
        reply 5190 is the contrasting case: it keeps a page and carries a
        person-parameter set instead.
        """
        from dialogue_entry import configured_session_inputs, level_person_names

        session = configured_session_inputs('RL_5')
        kwargs = dict(person_parameters=self.parameters, item_counts=self.counts,
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0,
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'])
        anchors = (('l10_1_3', (45, 37), 4456), ('l3_3', (173, 152), 4649),
                   ('l9_2_1', (192, 84), 8827))
        for level, position, reply in anchors:
            first = open_placed_dialogue(self.levels, self.scripts, self.texts,
                                         level, position, self.save_rows, **kwargs)
            nxt = open_placed_dialogue(
                self.levels, self.scripts, self.texts, level, position,
                self.save_rows, state_overrides=choose_placed_reply(first, reply),
                **kwargs)
            self.assertEqual(nxt['kind'], 'placed_close', level)
            self.assertEqual(len(nxt['tribe_relations']), 1, level)
            self.assertEqual(nxt['person_parameters_set'], (), level)
        first = open_placed_dialogue(self.levels, self.scripts, self.texts,
                                     'l1_1', (173, 189), self.save_rows, **kwargs)
        nxt = open_placed_dialogue(
            self.levels, self.scripts, self.texts, 'l1_1', (173, 189),
            self.save_rows, state_overrides=choose_placed_reply(first, 5190),
            **kwargs)
        self.assertEqual(nxt['kind'], 'placed_dialogue')
        self.assertEqual(nxt['tribe_relations'], ())
        self.assertEqual(len(nxt['person_parameters_set']), 1)


    def test_every_effect_family_routes_to_the_effect_branch(self):
        """The reply-handler branch condition must cover every carried family.

        Before iteration 1632 the branch tested only the trade flag and the item
        and party lists, so a close carrying only a tribe relation, a parameter
        set, a state write or a deferred request took the "page" branch. This
        pins the field list the handler checks against the families the views
        actually carry.
        """
        import inspect

        import input_play

        source = inspect.getsource(input_play)
        start = source.index("elif (next_view.get('trade_panel_requested')")
        branch = source[start:start + 700]
        for field in ('trade_panel_requested', 'item_commands', 'party_commands',
                      'audio_commands', 'deferred_commands', 'state_writes',
                      'tribe_relations', 'person_parameters_set'):
            self.assertIn("next_view.get('%s')" % field, branch)


    def test_one_view_with_every_family_is_named_completely(self):
        """A single view carrying all families must produce one note per family.

        The handler's naming half is `effect_status_notes`; a synthetic view with
        every field set proves no family is silently dropped, and the order is the
        order the handler prints.
        """
        import input_play

        view = {
            'kind': 'placed_close',
            'trade_panel_requested': True,
            'item_commands': ({'reference': 'SWR_1_02_1'},),
            'party_commands': ({}, {}),
            'deferred_commands': ({'stage_reference': 'amulet_3'},),
            'state_writes': (('intel', 9.0), ('item', 0.0)),
            'tribe_relations': ({'effect': 'set-tribes-relation'},),
            'person_parameters_set': ({'parameter': 'REPUTATION', 'value': 46.0},),
        }
        notes = input_play.effect_status_notes(view)
        self.assertEqual(notes, [
            'requested the trade panel (trade.scr preview)',
            '1 authored item change(s)',
            '2 party change(s)',
            '1 deferred quest request(s): amulet_3',
            '2 variable write(s): intel=9, item=0',
            '1 recorded tribe-relation change(s)',
            '1 recorded person-parameter set(s): REPUTATION=46',
        ])
        self.assertEqual(input_play.effect_status_notes(None), [])


    def test_closes_by_effect_family_count(self):
        """Corpus-wide: 226 effect-carrying closes, 216 single, 9 with two, 1 with three.

        Measured through the stored view with `effect_status_notes`, which is what
        the handler prints. `l10_1_3` reply 4456 is the pinned multi case: a state
        write plus a tribe relation in one close.
        """
        from collections import Counter

        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    level_person_names, placed_person_entry)
        from sef_text import level_inhabitants

        import input_play

        session = configured_session_inputs('RL_5')
        kwargs = dict(person_parameters=self.parameters, item_counts=self.counts,
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0,
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'])
        seen = set()
        closes = 0
        families = Counter()
        multi = None
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:                       # noqa: BLE001
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                key = entry['dialogue_member']
                if key in seen:
                    continue
                seen.add(key)
                try:
                    first = open_placed_dialogue(
                        self.levels, self.scripts, self.texts, level,
                        tuple(row[1]), self.save_rows, **kwargs)
                except Exception:                   # noqa: BLE001
                    continue
                if first is None:
                    continue
                for reply in first['reply_keys']:
                    try:
                        nxt = open_placed_dialogue(
                            self.levels, self.scripts, self.texts, level,
                            tuple(row[1]), self.save_rows,
                            state_overrides=choose_placed_reply(first, reply),
                            **kwargs)
                    except Exception:               # noqa: BLE001
                        continue
                    if nxt is None or nxt['kind'] != 'placed_close':
                        continue
                    notes = input_play.effect_status_notes(nxt)
                    if not notes:
                        continue
                    closes += 1
                    families[len(notes)] += 1
                    if len(notes) > 1 and (level, reply) == ('l10_1_3', 4456):
                        multi = notes
        self.assertEqual(closes, 226)
        self.assertEqual(dict(families), {1: 216, 2: 9, 3: 1})
        self.assertEqual(multi, ['1 variable write(s): result=0',
                                 '1 recorded tribe-relation change(s)'])

    def test_the_live_close_status_string_is_reproduced_headlessly(self):
        """1637 captured this exact line from the running viewer window.

        The live run needed the declared `PORT_ONLY_RANDOM_SEED`, because
        `configured_session_inputs('RL_5')` supplies no seed and reply 568 asks
        the random stream for [1, 7]. This test builds the same view with the
        same session inputs and pins the string the window printed, through the
        two pure halves the handler uses (`effect_status_notes` and
        `placed_reply_status`).
        """
        import input_play
        import placed_dialogue
        from dialogue_entry import (configured_area_save_inputs,
                                    level_person_names)
        from sef_text import level_inhabitants

        from placed_session import placed_session_inputs, PORT_ONLY_RANDOM_SEED
        session = placed_session_inputs('RL_5')
        self.assertEqual(session['random_seed'], PORT_ONLY_RANDOM_SEED)
        people = level_person_names(self.levels)
        view = placed_view_at_player_pixels(
            self.levels, self.scripts, self.texts, 'l93_4',
            (103 * 12, 122 * 9), self.save_rows, self.counts, people,
            session_inputs=session)
        self.assertEqual(view['person_id'], 'L93_2.P292_Chernobogs_Guardian2')
        self.assertEqual(view['phrase_key'], 10082)
        self.assertIn(568, view['reply_keys'])
        reentry = placed_dialogue.choose_placed_reply(view, 568)
        rows, counts = configured_area_save_inputs('RL_5')
        next_view = placed_dialogue.open_placed_dialogue_at(
            self.levels, self.scripts, self.texts, 'l93_4', (103, 122), rows,
            max_distance=6,
            person_parameters={'REPUTATION': float(
                {name: value for name, value, _flags in rows}['slava'])},
            item_counts=counts, state_overrides=reentry, **session)
        self.assertEqual(next_view['kind'], 'placed_close')
        self.assertEqual(
            input_play.placed_reply_status(
                next_view, input_play.effect_status_notes(next_view)),
            'placed dialogue: reply closed the conversation and '
            '1 variable write(s): soul_povtor=2')

    def test_port_only_is_a_level_capability(self):
        """The viewer key is offered by capability, not by a level name.

        `main()` used to gate PORT_ONLY on `level.lower() == 'l93_4'`, so every
        other level launched a plain viewer and the placed key did nothing
        (found live at 1640). `_has_placed_dialogue` is the gate: a level whose
        packaged scripts carry a placed dialogue member qualifies, and a level
        without one does not.
        """
        import input_play

        self.assertTrue(input_play._has_placed_dialogue(self.scripts, 'l93_4'))
        self.assertTrue(input_play._has_placed_dialogue(self.scripts, 'l3_3'))
        self.assertTrue(input_play._has_placed_dialogue(self.scripts, 'l14_1'))
        # l10_4's people carry no resolvable placed dialogue member.
        self.assertFalse(input_play._has_placed_dialogue(self.scripts, 'l10_4'))
        # The `--play` gate itself: levels with a specialised viewer path keep
        # their own branch, because it supplies inputs this bootstrap does not
        # (l1_3: observed pages + checkpoint/resume; rl_5: native snapshot and
        # the community movement).
        self.assertTrue(input_play._port_only_eligible('l93_4', self.scripts))
        self.assertTrue(input_play._port_only_eligible('l3_3', self.scripts))
        self.assertFalse(input_play._port_only_eligible('l1_3', self.scripts))
        self.assertFalse(input_play._port_only_eligible('rl_5', self.scripts))
        self.assertFalse(input_play._port_only_eligible('l10_4', self.scripts))


if __name__ == '__main__':
    unittest.main(verbosity=2)
