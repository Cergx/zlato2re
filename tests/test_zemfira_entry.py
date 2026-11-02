"""Source-backed Zemfira initial dialogue contract.

The registered RL_5 actor Земфира (Client type2 entity ID2, resource
L0.P1044_Zemfira) is spoken to by the authored D143 graph. The level person
record gives the loader key, the configured slot1 save gives the persisted
entry inputs, and the calculated page is the one the native frame shows.

Native oracle: evidence/product-iteration-1049.json
(runs/iteration1049-zemfira-initial-page/hover-671-384.png).
Saves and archives are read-only configured inputs.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

from automation.host_paths import resolve_host_path
from cs_dialogue import UnsupportedDialogueScript
from dialogue_entry import (DialogueEntryError, ZEMFIRA_CAPTURE_CAMERA,
                            ZEMFIRA_CAPTURE_CELL, ZEMFIRA_CAPTURE_WORLD,
                            ZEMFIRA_DIALOGUE_KEY, ZEMFIRA_DIALOGUE_MEMBER,
                            ZEMFIRA_PERSON_ID, ZEMFIRA_RESOURCE,
                            authored_dialogue, configured_area_save_rows,
                            dialogue_member_for_key, native_reentry_state,
                            page_text,
                            person_script_member, placed_person_entry,
                            verify_ally_cross_reference, zemfira_entry_state,
                            zemfira_initial_page, zemfira_target_hit,
                            zemfira_target_marker)
from pak_reader import Pak
from save_reader import load_vars, load_world

DATA = Path(str(resolve_host_path('pak_data_dir', must_exist=True)))
SAVES = Path(str(resolve_host_path('authoritative_zlato2', must_exist=True))) / 'Saves'

NATIVE_PHRASE_KEY = 886
NATIVE_REPLY_KEYS = (892, 6645, 4391)
NATIVE_PHRASE_TEXT = 'О чем ты хотел поговорить?'


def scripts_pak():
    return Pak(str(DATA / 'scripts.pak'))


def levels_pak():
    return Pak(str(DATA / 'levels.pak'))


def sdb_pak():
    return Pak(str(DATA / 'sdb.pak'))


def slot1_rows():
    _tag, world = load_world((SAVES / 'slot1.sav').read_bytes())
    _count, rows = load_vars(world)
    return {name: value for name, value, _flags in rows}


class TestZemfiraDialogueEntry(unittest.TestCase):

    def test_authored_dialogue_key_comes_from_the_level_person_record(self):
        record = authored_dialogue(levels_pak(), scripts_pak())
        self.assertEqual(record['person_id'], ZEMFIRA_PERSON_ID)
        self.assertEqual(record['appearance_resource'], ZEMFIRA_RESOURCE)
        self.assertEqual(record['scr_dialog'], ZEMFIRA_DIALOGUE_KEY)
        self.assertEqual(record['dialogue_member'], ZEMFIRA_DIALOGUE_MEMBER)
        self.assertIn(ZEMFIRA_DIALOGUE_MEMBER, scripts_pak().by_name)

    def test_level_sef_is_the_unique_carrier_of_the_person_key(self):
        """The trigger source is data-linked, not assumed.

        Scanning every member of the packaged levels for the person key must
        find exactly one carrier: the level SEF whose person record names this
        dialogue. A positive control (a string known to sit in the same package
        family) runs first, so an empty scan cannot pass as a clean result.
        """
        pak = levels_pak()
        needle = b'p143_zemfira'
        hits = []
        for name in pak.by_name:
            try:
                payload = pak.read(name)
            except Exception:
                continue
            if needle in payload:
                hits.append(name)
        self.assertEqual(hits, [r'levels\single\l2_2_1\l2_2_1.sef'])
        # Positive control: the same walker must see a known-plaintext needle.
        control = []
        for name in pak.by_name:
            try:
                payload = pak.read(name)
            except Exception:
                continue
            if b'Zemfira' in payload:
                control.append(name)
                break
        self.assertTrue(control, 'control needle found nothing, scan is blind')

    def test_ally_descriptor_cross_references_the_same_graph(self):
        line = verify_ally_cross_reference(scripts_pak())
        self.assertIn('L2_1.P143_Zemfira.D143', line)

    def test_calculated_initial_page_matches_the_observed_native_page(self):
        page = zemfira_initial_page(scripts_pak(), slot1_rows())
        self.assertEqual(page['phrase_key'], NATIVE_PHRASE_KEY)
        self.assertEqual(tuple(page['reply_keys']), NATIVE_REPLY_KEYS)
        self.assertEqual(page['state_writes'], ())
        rows = page_text(sdb_pak(), page['phrase_key'], page['reply_keys'])
        self.assertEqual(rows[0][1], NATIVE_PHRASE_TEXT)
        self.assertEqual([text for _key, text in rows],
                         [NATIVE_PHRASE_TEXT,
                          'Ни о чем. Пойдем дальше.',
                          'Я хотел, что бы ты подождала меня здесь.',
                          'Я хотел бы поговорить о твоей манере боя.'])

    def test_entry_state_uses_persisted_values_and_a_fresh_phrase(self):
        rows = slot1_rows()
        self.assertEqual(rows['L23_IvlisHome_HelpIvlis'], 26.0)
        self.assertEqual(rows['L23_zevfira_povtor'], 10.0)
        state = zemfira_entry_state(rows)
        self.assertEqual(state['LastPhrase'], 0.0)
        self.assertEqual(state['L23_IvlisHome_HelpIvlis'], 26.0)
        self.assertEqual(state['L23_zevfira_povtor'], 10.0)

    def test_absent_persisted_variable_fails_closed(self):
        rows = dict(slot1_rows())
        del rows['L23_zevfira_povtor']
        with self.assertRaises(DialogueEntryError):
            zemfira_entry_state(rows)
        with self.assertRaises(DialogueEntryError):
            zemfira_initial_page(scripts_pak(), rows)

    def test_page_is_selected_by_the_persisted_values_not_hardcoded(self):
        rows = dict(slot1_rows())
        rows['L23_IvlisHome_HelpIvlis'] = 0.0
        rows['L23_zevfira_povtor'] = 0.0
        with self.assertRaises(UnsupportedDialogueScript):
            zemfira_initial_page(scripts_pak(), rows)

    def test_dialogue_member_requires_a_scene_qualified_key(self):
        with self.assertRaises(DialogueEntryError):
            dialogue_member_for_key('zemfira')

    def test_target_marker_is_the_retained_native_capture_position(self):
        marker = zemfira_target_marker(ZEMFIRA_CAPTURE_CAMERA)
        self.assertEqual(tuple(marker['world_position']), ZEMFIRA_CAPTURE_WORLD)
        self.assertEqual(tuple(marker['cell']), ZEMFIRA_CAPTURE_CELL)
        self.assertEqual(marker['entity_id'], 2)
        self.assertEqual(marker['resource'], ZEMFIRA_RESOURCE)
        self.assertEqual(marker['screen_point'],
                         [ZEMFIRA_CAPTURE_WORLD[0] - ZEMFIRA_CAPTURE_CAMERA[0],
                          ZEMFIRA_CAPTURE_WORLD[1] - ZEMFIRA_CAPTURE_CAMERA[1]])
        self.assertIn('PORT_ONLY', marker['policy'])

    def test_target_hit_is_camera_relative(self):
        camera = ZEMFIRA_CAPTURE_CAMERA
        point = zemfira_target_marker(camera)['screen_point']
        self.assertTrue(zemfira_target_hit(point[0], point[1], camera))
        self.assertFalse(zemfira_target_hit(point[0] + 40, point[1], camera))
        self.assertFalse(zemfira_target_hit(point[0], point[1] + 40, camera))
        # The same screen point resolves to another world cell once the
        # camera moves, so it is no longer the marked actor.
        moved = (camera[0] + 100, camera[1] + 50)
        self.assertFalse(zemfira_target_hit(point[0], point[1], moved))
        self.assertTrue(zemfira_target_hit(point[0] - 100, point[1] - 50, moved))

    def test_rl5_entry_rows_are_the_configured_slot_values(self):
        rows = configured_area_save_rows('RL_5')
        self.assertEqual(rows['L23_IvlisHome_HelpIvlis'], 26.0)
        self.assertEqual(rows['L23_zevfira_povtor'], 10.0)
        with self.assertRaises(DialogueEntryError):
            configured_area_save_rows('NOT_A_CONFIGURED_AREA')

    def test_calculated_page_assembly_matches_the_native_page(self):
        from input_play import _calculated_zemfira_page

        page = _calculated_zemfira_page(scripts_pak(), sdb_pak(), slot1_rows())
        self.assertEqual(page['keys'], [NATIVE_PHRASE_KEY, *NATIVE_REPLY_KEYS])
        self.assertEqual(page['lines'][0], NATIVE_PHRASE_TEXT)
        self.assertEqual(page['speaker'], 'Земфира')
        self.assertEqual(page['selectable_keys'], NATIVE_REPLY_KEYS)
        self.assertEqual(page['source'], 'CSCRIPT_CALCULATED')
        self.assertEqual(page['state_writes'], ())

    def test_calculated_page_assembly_fails_closed_without_entry_inputs(self):
        from input_play import _calculated_zemfira_page

        rows = dict(slot1_rows())
        del rows['L23_IvlisHome_HelpIvlis']
        with self.assertRaises(DialogueEntryError):
            _calculated_zemfira_page(scripts_pak(), sdb_pak(), rows)

    def test_reply_892_closes_the_dialogue_without_a_state_write(self):
        from input_play import _calculated_zemfira_page

        page = _calculated_zemfira_page(scripts_pak(), sdb_pak(), slot1_rows())
        self.assertEqual(page['selectable_keys'], NATIVE_REPLY_KEYS)
        self.assertEqual(page['calculated_only_selectable_keys'],
                         NATIVE_REPLY_KEYS)
        reply = _calculated_zemfira_page(
            scripts_pak(), sdb_pak(), slot1_rows(),
            last_phrase=NATIVE_PHRASE_KEY, last_answer=892)
        self.assertTrue(reply['close_requested'],
                        'the authored 892 reply does not request a close')
        self.assertEqual(reply['keys'], [],
                         'the closing reply still produced a page')
        self.assertEqual(reply['keys'], [])
        self.assertEqual(reply['state_writes'], ())
        self.assertEqual(reply['selected_reply_key'], 892)

    def test_the_other_authored_replies_open_their_own_pages(self):
        from input_play import _calculated_zemfira_page

        for selected, phrase, replies in ((6645, 899, (900,)),
                                          (4391, 4394, (4443, 4462, 4502))):
            with self.subTest(reply=selected):
                page = _calculated_zemfira_page(
                    scripts_pak(), sdb_pak(), slot1_rows(),
                    last_phrase=NATIVE_PHRASE_KEY, last_answer=selected)
                self.assertEqual(page['keys'][0], phrase)
                self.assertEqual(page['keys'][1:], list(replies))
                self.assertFalse(page['close_requested'])


    def test_unreadable_packaged_member_fails_closed(self):
        """An unreadable packaged member must fail closed, not abort.

        The reader raises CsError, which is not a ValueError, so before the
        repair the refusal escaped the callers' `except ValueError` and
        aborted the session instead of producing the visible error.
        """
        class BrokenPak:
            by_name = {}

            def read(self, name):
                return b'not a tier-A stream'

        with self.assertRaises(DialogueEntryError):
            zemfira_initial_page(BrokenPak(), slot1_rows())
        try:
            zemfira_initial_page(BrokenPak(), slot1_rows())
        except ValueError as exc:
            self.assertIn('could not be read', str(exc))
        else:
            self.fail('the unreadable packaged member did not fail closed')

    def test_the_entry_is_the_placed_level_row(self):
        """The port's entry is the level's placement row, not a lookup table.

        Dialogue entry is placement-driven: the server caches every dialogue at
        startup and has no per-NPC start command, so the level person record is
        what selects the graph. That only means anything if the person the port
        enters is the row the level actually places - same id, same key - and if
        the constructor agrees with the constant the viewer uses.
        """
        entry = authored_dialogue(levels_pak(), scripts_pak())
        self.assertEqual(entry['person_id'], ZEMFIRA_PERSON_ID)
        self.assertEqual(entry['scr_dialog'], ZEMFIRA_DIALOGUE_KEY)
        # The same key, resolved twice: once by the constructor the entry used
        # and once by the shared key rule, must name the packaged member.
        self.assertEqual(dialogue_member_for_key(entry['scr_dialog']),
                         ZEMFIRA_DIALOGUE_MEMBER)
        self.assertEqual(entry['dialogue_member'], ZEMFIRA_DIALOGUE_MEMBER)

    def test_the_native_reentry_state_is_the_page_and_the_choice(self):
        """The reply path's variables, produced in one place.

        Native: 0x14043AA7 sets `LastAnswer` to the selected key, clears the
        close flag at `+0x5528`, then 0x14043220 sets `LastPhrase` to the shown
        phrase. The producer takes the page's key list so the two cannot be
        swapped, and refuses a key that is not a reply of that page.
        """
        self.assertEqual(native_reentry_state((886, 892, 6645), 6645),
                         {'LastPhrase': 886.0, 'LastAnswer': 6645.0})
        with self.assertRaises(DialogueEntryError):
            native_reentry_state((886, 892, 6645), 4391)
        with self.assertRaises(DialogueEntryError):
            native_reentry_state((886, 892), 886)
        with self.assertRaises(DialogueEntryError):
            native_reentry_state((), 886)

    def test_a_level_without_the_person_fails_closed(self):
        """Placement is the gate: a level that does not place her has no entry."""
        with self.assertRaises(DialogueEntryError):
            authored_dialogue(levels_pak(), scripts_pak(), level='l10_1')

    def test_a_second_placed_person_enters_by_position(self):
        """The entry is generic: a different person in the same level enters.

        Position is the identity because keys are shared (91 of 261 levels put
        one key on several persons). Алфей sits at (39, 18) in l2_2_1 and is a
        different person from Земфира, so this proves the entry is not a
        Zemfira-only lookup table.
        """
        entry = placed_person_entry(levels_pak(), scripts_pak(), 'l2_2_1',
                                    position=(39, 18))
        self.assertEqual(entry['person_id'], 'L2_2.P72_Alfey')
        self.assertEqual(entry['display_name'], 'Алфей')
        self.assertEqual(entry['scr_dialog'], 'l2_1\\l2_2.p72_alfey.d72.age')
        self.assertEqual(entry['dialogue_member'],
                         'scripts\\dialogs\\l2_1\\l2_2.p72_alfey.d72.age.cs')
        self.assertEqual(entry['appearance_resource'], 'L0.P1175_Peasants_Male01')
        # And the graph it names really loads: Tier A, closing exactly.
        from cs_reader import read_cs
        parsed = read_cs(scripts_pak().read(entry['dialogue_member']))
        self.assertEqual(parsed['tier'], 'A')
        self.assertEqual(parsed['end'], len(scripts_pak().read(entry['dialogue_member'])))

    def test_the_entry_needs_exactly_one_identity(self):
        """Neither identity, or both, is a caller error rather than a guess."""
        levels, scripts = levels_pak(), scripts_pak()
        with self.assertRaises(DialogueEntryError):
            placed_person_entry(levels, scripts, 'l2_2_1')
        with self.assertRaises(DialogueEntryError):
            placed_person_entry(levels, scripts, 'l2_2_1', position=(39, 18),
                                display_name='Алфей')

    def test_an_unplaced_position_fails_closed(self):
        with self.assertRaises(DialogueEntryError):
            placed_person_entry(levels_pak(), scripts_pak(), 'l2_2_1',
                                position=(1, 1))

    def test_person_script_member_follows_the_person_id(self):
        self.assertEqual(person_script_member('L2_2.P72_Alfey'),
                         'scripts\\persons\\l2_2.p72_alfey.scr')
        with self.assertRaises(DialogueEntryError):
            person_script_member('   ')


if __name__ == '__main__':
    unittest.main()