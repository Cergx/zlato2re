"""The authored Земфира party contract: the 900 branch and its re-entry.

The tests use the production evaluator, the production entry contract and
the packaged level/save data, so they check the authored behaviour rather
than a restatement of it:

  * the reply 900 removes Земфира from the hero's party, writes
    L23_zevfira_povtor = 4.0 and closes the dialogue;
  * a later entry consumes the SESSION state and shows the authored party
    page 15090 with its sound and the add-back to the party, while the
    persisted rows would still select the initial page;
  * the party roster is admitted from the packaged level record, and the
    native command result is 4 - the native party size.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [ROOT, os.path.join(ROOT, 'replay')]

from cs_dialogue import (RS_ADD_TO_HERO_PARTY_NAME,  # noqa: E402
                         RS_REMOVE_FROM_HERO_PARTY_NAME)
from dialogue_entry import (configured_area_save_rows,  # noqa: E402
                             zemfira_calculated_page, ZEMFIRA_LEVEL,
                             ZEMFIRA_PERSON_ID)
from host_data import pak_data_dir  # noqa: E402
from pak_reader import Pak  # noqa: E402
from party import (HeroParty, PartyError, admitted_hero_party,  # noqa: E402
                   level_party_member, native_party_result, party_size)

SCRIPTS = Pak(os.path.join(pak_data_dir(), 'scripts.pak'))
LEVELS = Pak(os.path.join(pak_data_dir(), 'levels.pak'))


def save_rows():
    return configured_area_save_rows('RL_5')


class PartyAdmissionTests(unittest.TestCase):
    def test_the_admitted_member_is_the_level_party_inventory(self):
        member = level_party_member(LEVELS, ZEMFIRA_LEVEL)
        self.assertEqual(member, ZEMFIRA_PERSON_ID)

    def test_a_level_without_a_party_member_fails_closed(self):
        with self.assertRaises(PartyError):
            admitted_hero_party(LEVELS, 'l2_1', ZEMFIRA_PERSON_ID)

    def test_the_persisted_flag_is_the_native_command_result(self):
        # The configured save holds HeroHasParty = 2.0, which is 4 - 2 for the
        # hero and Земфира: the admitted membership has to be two members.
        rows = save_rows()
        self.assertEqual(rows['HeroHasParty'], 2.0)
        roster = admitted_hero_party(LEVELS, ZEMFIRA_LEVEL, ZEMFIRA_PERSON_ID)
        self.assertEqual(party_size(roster.members), 2)
        self.assertEqual(native_party_result(roster.members), 2.0)

    def test_the_roster_changes_membership_once(self):
        roster = admitted_hero_party(LEVELS, ZEMFIRA_LEVEL, ZEMFIRA_PERSON_ID)
        removed, changed = roster.apply({
            'command_id': RS_REMOVE_FROM_HERO_PARTY_NAME,
            'person': ZEMFIRA_PERSON_ID})
        self.assertTrue(changed)
        self.assertEqual(removed.members, ())
        self.assertEqual(native_party_result(removed.members), 3.0)
        restored, changed = removed.apply({
            'command_id': RS_ADD_TO_HERO_PARTY_NAME,
            'person': ZEMFIRA_PERSON_ID})
        self.assertTrue(changed)
        self.assertEqual(restored.members, (ZEMFIRA_PERSON_ID,))
        self.assertEqual(native_party_result(restored.members), 2.0)

    def test_removing_a_person_who_is_not_a_member_changes_nothing(self):
        roster = HeroParty(())
        updated, changed = roster.apply({
            'command_id': RS_REMOVE_FROM_HERO_PARTY_NAME,
            'person': ZEMFIRA_PERSON_ID})
        self.assertFalse(changed)
        self.assertEqual(updated.members, ())


class Authored900BranchTests(unittest.TestCase):
    def branch(self):
        rows = save_rows()
        initial = zemfira_calculated_page(SCRIPTS, rows)
        topic = zemfira_calculated_page(SCRIPTS, rows,
                                        last_phrase=initial['phrase_key'],
                                        last_answer=6645)
        self.assertEqual(topic['phrase_key'], 899)
        self.assertEqual(list(topic['reply_keys']), [900])
        return zemfira_calculated_page(SCRIPTS, rows,
                                       last_phrase=topic['phrase_key'],
                                       last_answer=900,
                                       party_members=(ZEMFIRA_PERSON_ID,))

    def test_the_900_reply_removes_the_person_writes_the_state_and_closes(self):
        branch = self.branch()
        self.assertTrue(branch['close_requested'])
        self.assertIn(('L23_zevfira_povtor', 4.0), branch['state_writes'])
        commands = list(branch['party_commands'])
        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]['command_id'],
                         RS_REMOVE_FROM_HERO_PARTY_NAME)
        self.assertEqual(commands[0]['person'], ZEMFIRA_PERSON_ID)
        self.assertEqual(commands[0]['result'], 3.0)

    def test_the_re_entry_consumes_the_session_state(self):
        branch = self.branch()
        session = dict(branch['state'])
        session.update(dict(branch['state_writes']))
        reentry = zemfira_calculated_page(SCRIPTS, save_rows(), last_phrase=0.0,
                                          state_overrides=session,
                                          party_members=())
        self.assertEqual(reentry['phrase_key'], 15090)
        self.assertEqual(list(reentry['reply_keys']), [15088])
        self.assertEqual(reentry['audio_commands'],
                         ('Zemfira\\rada_tebja_videt.ogg',))
        commands = list(reentry['party_commands'])
        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]['command_id'],
                         RS_ADD_TO_HERO_PARTY_NAME)
        self.assertEqual(commands[0]['person'], ZEMFIRA_PERSON_ID)
        self.assertEqual(commands[0]['result'], 2.0)
        self.assertIn(('HeroHasParty', 2.0), reentry['state_writes'])

    def test_the_production_evaluation_publishes_the_decision(self):
        # The production step CONSUMES the stored state flag and publishes
        # the decision into the session, so the session - not a reader that
        # recomputes it - carries the consequence of the state transition.
        from input_play import apply_zemfira_branch
        branch = zemfira_calculated_page(
            SCRIPTS, save_rows(), last_phrase=4394, last_answer=4462,
            party_members=(ZEMFIRA_PERSON_ID,))
        state = {'zemfira_session_state': {},
                 'hero_party_members': (ZEMFIRA_PERSON_ID,),
                 'zemfira_policies': None, 'zemfira_policy_result': None,
                 'zemfira_decisions': None}
        apply_zemfira_branch(state, branch)
        self.assertEqual(state['zemfira_decisions'],
                         {ZEMFIRA_PERSON_ID: 'FLEE'})
        self.assertEqual(
            state['zemfira_policies'].flag_of(ZEMFIRA_PERSON_ID), 1)

    def test_the_persisted_rows_alone_select_the_initial_page(self):
        # The contrast that makes the session state load-bearing: without it
        # the re-entry would show the initial page again.
        rows = save_rows()
        initial = zemfira_calculated_page(SCRIPTS, rows)
        self.assertEqual(initial['phrase_key'], 886)
        self.assertEqual(rows['L23_zevfira_povtor'], 10.0)

    def test_an_unknown_session_override_fails_closed(self):
        with self.assertRaises(ValueError):
            zemfira_calculated_page(SCRIPTS, save_rows(),
                                     state_overrides={'not_a_variable': 1.0})


if __name__ == '__main__':
    unittest.main()
