import os
import sys
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from dialogue_delivery import DialogueDelivery
from input_play import (
    _commit_fresh_kotar_restart, _dialogue_callback_epoch_is_current,
    _dialogue_callback_epoch_matches, _kotar_checkpoint_ready,
    _kotar_restart_delivery, _kotar_restart_start_ready,
    _prepare_kotar_checkpoint_replacement, _publish_kotar_checkpoint_replacement)
from interaction import DialoguePresentation
from kotar_checkpoint import KotarSessionCheckpoint


INITIAL_INPUTS = {
    'L23_IvlisHome_HelpIvlis': 0.0,
    'Kotar_povtor': 0.0,
    'L1_Svetlograd_n1_GetWeapon': 0.0,
}


def _ready_state(phase='closed_initial'):
    owner = SimpleNamespace(
        current_owner=SimpleNamespace(count_reference=lambda _reference: 1))
    quests = SimpleNamespace(pending=(), roots=('shared-root',))
    diary = SimpleNamespace(roots=('shared-root',))
    return ({
        'dialogue_admission': phase,
        'done': False,
        'scene_changed': False,
        'walking': False,
        'dialogue_index': None,
        'dialogue_page_kind': None,
        'dialogue_page': None,
        'dialogue_delivery': DialogueDelivery(17, False),
        'script_state': {
            'L23_IvlisHome_HelpIvlis': 0.0,
            'Kotar_povtor': 1.0 if phase == 'closed_initial' else 2.0,
            'L1_Svetlograd_n1_GetWeapon': 0.0,
            'L1_Svetlograd_s1_MainQuest': 1.0,
        },
        'current_person_owner': owner,
        'current_quests': quests,
        'current_diary': diary,
        'game_clock': SimpleNamespace(active=True),
        'dialogue_callback_epoch': 12,
        'dialogue_choice_buttons': ['stale-choice'],
        'dialogue_reply_selected': True,
        'kotar_dismiss_button': ['stale-dismiss'],
        'kotar_dismiss_epoch': 11,
        'fresh_restart_pending': False,
        'kotar_restart_inputs': None,
        'inventory_inspection_selection': 'earned-row',
    }, DialoguePresentation(17))


def _prepared(state):
    return {
        'owner': object(),
        'initial_inputs': dict(INITIAL_INPUTS),
        'quests': SimpleNamespace(pending=(), roots=()),
        'diary': SimpleNamespace(roots=()),
        'clock': SimpleNamespace(active=True),
    }


class KotarRestartTests(unittest.TestCase):
    def test_closed_initial_and_repeat_restart_keep_cache_monotonic(self):
        for phase in ('closed_initial', 'closed_repeat'):
            with self.subTest(phase=phase):
                state, presentation = _ready_state(phase)
                cached_before = presentation.cached_id
                delivery_before = state['dialogue_delivery']
                self.assertTrue(_kotar_checkpoint_ready(
                    'l1_3', state, presentation))
                self.assertTrue(_commit_fresh_kotar_restart(
                    'l1_3', state, presentation, _prepared(state)))
                self.assertIs(state['dialogue_delivery'].active, False)
                self.assertEqual(state['dialogue_delivery'].generation, cached_before)
                self.assertEqual(presentation.cached_id, cached_before)
                self.assertEqual(presentation.mirror_id, cached_before)
                self.assertIsNot(state['dialogue_delivery'], delivery_before)
                self.assertTrue(state['fresh_restart_pending'])
                self.assertEqual(state['script_state'], {})
                self.assertEqual(state['dialogue_callback_epoch'], 13)
                self.assertEqual(state['dialogue_choice_buttons'], [])
                self.assertEqual(state['kotar_dismiss_button'], [])
                self.assertIsNone(state['inventory_inspection_selection'])
                self.assertTrue(_kotar_restart_start_ready(
                    'l1_3', state, presentation))
                active = _kotar_restart_delivery(
                    state['dialogue_delivery'], presentation, active=True)
                self.assertTrue(active.active)
                self.assertEqual(active.generation, cached_before)
                self.assertTrue(presentation.closed)

    def test_refusal_leaves_earned_state_and_delivery_unchanged(self):
        state, presentation = _ready_state()
        state['current_quests'] = SimpleNamespace(
            pending=(object(),), roots=('shared-root',))
        before = state.copy()
        self.assertFalse(_commit_fresh_kotar_restart(
            'l1_3', state, presentation, _prepared(state)))
        self.assertEqual(state, before)
        self.assertEqual(presentation.cached_id, 17)
        self.assertEqual(presentation.mirror_id, 17)

    def test_checkpoint_replacement_replaces_supported_state_and_invalidates_views(
            self):
        state, presentation = _ready_state()
        player_position = object()
        camera = object()
        world_fields = object()
        state.update({
            'player_position': player_position,
            'camera': camera,
            'world_fields': world_fields,
            'journal_hint_hovered': True,
            'journal_hint_text': 'stale hint',
        })
        owner = SimpleNamespace(
            person_name='Checkpoint Hero',
            current_owner=SimpleNamespace(count_reference=lambda _reference: 1))
        clock = SimpleNamespace(active=True, marker='restored-clock')
        quests = SimpleNamespace(pending=(), roots=('restored-root',))
        diary = SimpleNamespace(roots=('restored-root',))
        delivery = DialogueDelivery(25, False)
        script_state = {
            'L23_IvlisHome_HelpIvlis': 0.0,
            'Kotar_povtor': 2.0,
            'L1_Svetlograd_n1_GetWeapon': 0.0,
            'L1_Svetlograd_s1_MainQuest': 1.0,
        }
        restored = KotarSessionCheckpoint(
            'l1_3', 'closed_repeat', owner, script_state, quests, diary,
            clock, delivery, 25, 25)
        prepared = _prepare_kotar_checkpoint_replacement(
            'l1_3', state, presentation, restored)
        self.assertEqual(state['dialogue_admission'], 'closed_initial')
        self.assertEqual(state['dialogue_callback_epoch'], 12)

        _publish_kotar_checkpoint_replacement(state, presentation, prepared)

        self.assertIs(state['current_person_owner'], owner)
        self.assertIs(state['game_clock'], clock)
        self.assertIs(state['current_quests'], quests)
        self.assertIs(state['current_diary'], diary)
        self.assertIs(state['dialogue_delivery'], delivery)
        self.assertEqual(state['script_state'], script_state)
        self.assertIsNot(state['script_state'], script_state)
        self.assertEqual(state['dialogue_admission'], 'closed_repeat')
        self.assertEqual(state['dialogue_callback_epoch'], 13)
        self.assertFalse(_dialogue_callback_epoch_matches(
            12, state['dialogue_callback_epoch']))
        self.assertEqual(state['dialogue_choice_buttons'], [])
        self.assertEqual(state['kotar_dismiss_button'], [])
        self.assertIsNone(state['dialogue_index'])
        self.assertIsNone(state['dialogue_page_kind'])
        self.assertIsNone(state['dialogue_page'])
        self.assertIsNone(state['dialogue_error'])
        self.assertFalse(state['dialogue_reply_selected'])
        self.assertIsNone(state['kotar_dismiss_epoch'])
        self.assertIsNone(state['inventory_inspection_selection'])
        self.assertFalse(state['journal_hint_hovered'])
        self.assertIsNone(state['journal_hint_text'])
        self.assertIs(state['player_position'], player_position)
        self.assertIs(state['camera'], camera)
        self.assertIs(state['world_fields'], world_fields)
        self.assertEqual(presentation.cached_id, 25)
        self.assertEqual(presentation.mirror_id, 25)
        self.assertTrue(presentation.closed)
        self.assertIsNone(presentation.unsupported)

    def test_checkpoint_replacement_refuses_active_page_without_mutation(self):
        state, presentation = _ready_state()
        state['dialogue_page'] = {'active': True}
        before = state.copy()
        delivery = DialogueDelivery(25, False)
        restored = KotarSessionCheckpoint(
            'l1_3', 'closed_repeat', object(), {}, object(), object(),
            object(), delivery, 25, 25)

        with self.assertRaisesRegex(
                ValueError, 'session is not at a supported closed boundary'):
            _prepare_kotar_checkpoint_replacement(
                'l1_3', state, presentation, restored)

        self.assertEqual(state, before)
        self.assertEqual(presentation.cached_id, 17)
        self.assertEqual(presentation.mirror_id, 17)
        self.assertTrue(presentation.closed)

    def test_old_dialogue_callback_epoch_is_rejected_after_restart(self):
        state, presentation = _ready_state()
        old_epoch = state['dialogue_callback_epoch']
        self.assertTrue(_commit_fresh_kotar_restart(
            'l1_3', state, presentation, _prepared(state)))
        self.assertFalse(_dialogue_callback_epoch_matches(
            old_epoch, state['dialogue_callback_epoch']))
        self.assertTrue(_dialogue_callback_epoch_matches(
            state['dialogue_callback_epoch'], state['dialogue_callback_epoch']))
        self.assertTrue(_dialogue_callback_epoch_matches(None, 99))
        self.assertFalse(_dialogue_callback_epoch_is_current(
            old_epoch, state['dialogue_callback_epoch']))
        self.assertTrue(_dialogue_callback_epoch_is_current(
            state['dialogue_callback_epoch'], state['dialogue_callback_epoch']))
        self.assertFalse(_dialogue_callback_epoch_is_current(None, 99))

    def test_restart_delivery_rejects_active_or_unsynchronized_cache(self):
        presentation = DialoguePresentation(17)
        with self.assertRaisesRegex(ValueError, 'inactive synchronized closed'):
            _kotar_restart_delivery(
                DialogueDelivery(17, True), presentation, active=False)
        with self.assertRaisesRegex(ValueError, 'inactive synchronized closed'):
            _kotar_restart_delivery(
                DialogueDelivery(16, False), presentation, active=True)
        self.assertTrue(presentation.closed)
        self.assertEqual(presentation.cached_id, 17)
        self.assertEqual(presentation.mirror_id, 17)


if __name__ == '__main__':
    unittest.main()
