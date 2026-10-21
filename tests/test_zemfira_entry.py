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
from dialogue_entry import (DialogueEntryError, ZEMFIRA_DIALOGUE_KEY,
                            ZEMFIRA_DIALOGUE_MEMBER, ZEMFIRA_PERSON_ID,
                            ZEMFIRA_RESOURCE,
                            authored_dialogue, dialogue_member_for_key,
                            page_text, verify_ally_cross_reference,
                            zemfira_entry_state, zemfira_initial_page)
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


if __name__ == '__main__':
    unittest.main()
