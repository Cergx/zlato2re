import json
import os
import struct
import sys
import tempfile
import unittest
from dataclasses import replace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from dialogue_delivery import DialogueDelivery
from game_clock import GameClock
from inventory import CurrentInventory, CurrentItem, ScriptPersonOwnerBinding
from kotar_checkpoint import (
    KotarSessionCheckpoint, decode_checkpoint, encode_checkpoint,
    load_checkpoint, save_checkpoint)
from quest_registration import (
    DiaryRegistrations, QuestRegistrations, QuestRequest, RegisteredQuest)


BASE_RESOURCES = {
    'levels:levels\\lvl\\l1_3.lvl': b'l1_3-level-contract',
    'scripts:scripts\\dialogs\\l1_1\\l1_3.p1_kotar.d1.age.cs': b'kotar-script',
    'scripts:scripts\\inventory\\hero_items.inv': b'hero-items',
    'sdb:sdb\\dialogs\\dialogsphrases.sdb': b'dialogue-phrases',
    'sdb:sdb\\diary\\single_quest_tech.sdb': b'quest-tech',
    'sdb:sdb\\diary\\single_quest_lit.sdb': b'quest-localized',
    'sdb:sdb\\items\\tech_names.sdb': b'item-names',
}


def _item_template(reference=1019, kind=25, flags=40, stack=1):
    return (struct.pack('<IIIII', 4, reference, kind, flags, stack)
            + struct.pack('<I', 0) + struct.pack('<I', 0))


def _resources(references=(1019,), *, flags=40):
    result = dict(BASE_RESOURCES)
    for reference in references:
        result['items:items\\data\\%d.itm' % reference] = _item_template(
            reference, flags=flags)
    return result


def _session(phase='closed_initial'):
    clock = GameClock.fresh(tick_ms=0x1234).advance(731)
    root = RegisteredQuest(
        key=7, value_word=0, flag_word=1, selector=0xff,
        date_words=clock.snapshot()[:3], children=(9,),
        completed_children=(), end_date_words=None)
    owner = ScriptPersonOwnerBinding(
        'Hero', CurrentInventory((CurrentItem(25, 1019, 1, 40, 1),),
                                 world_level=0, rng_state_after_fill=0x12345678))
    return KotarSessionCheckpoint(
        'l1_3', phase, owner,
        {'L23_IvlisHome_HelpIvlis': 0.0,
         'Kotar_povtor': 1.0 if phase == 'closed_initial' else 2.0,
         'L1_Svetlograd_n1_GetWeapon': 0.0,
         'L1_Svetlograd_s1_MainQuest': 1.0,
         'LastAnswer': 0.0, 'port_private_numeric': 4.25},
        QuestRegistrations((root,), ()), DiaryRegistrations((root,)),
        clock, DialogueDelivery(9, False), 9, 9)


class KotarSessionCheckpointTests(unittest.TestCase):
    def encode(self, session=None):
        return encode_checkpoint(session or _session(), _resources())

    def provider(self, references):
        return _resources(references)

    def test_full_supported_state_roundtrips_and_rebases_monotonic_tick(self):
        original = _session()
        payload = self.encode(original)
        restored = decode_checkpoint(payload, self.provider, 0xdeadbeef)
        self.assertEqual(restored.scene, original.scene)
        self.assertEqual(restored.admission_phase, original.admission_phase)
        self.assertEqual(restored.current_person_owner, original.current_person_owner)
        self.assertEqual(restored.script_state, original.script_state)
        self.assertEqual(restored.quests, original.quests)
        self.assertEqual(restored.diary, original.diary)
        self.assertEqual(restored.clock.snapshot(), original.clock.snapshot())
        self.assertEqual(restored.clock.last_tick, 0xdeadbeef)
        self.assertEqual(restored.clock.active, original.clock.active)
        self.assertEqual(restored.clock.weekday_bias, original.clock.weekday_bias)
        self.assertEqual(restored.delivery, original.delivery)
        self.assertEqual(restored.presentation_cached_id, 9)
        self.assertEqual(restored.presentation_mirror_id, 9)

    def test_closed_repeat_phase_roundtrips_as_terminal_admission(self):
        original = _session('closed_repeat')
        restored = decode_checkpoint(self.encode(original), self.provider, 500)
        self.assertEqual(restored.admission_phase, 'closed_repeat')
        self.assertEqual(restored.script_state['Kotar_povtor'], 2.0)

    def test_pending_notifications_are_not_checkpointable(self):
        original = _session()
        request = QuestRequest(8, -1, 0, 1, (1124, 5, 11))
        invalid = replace(original, quests=QuestRegistrations((), (request,)))
        with self.assertRaisesRegex(ValueError, 'pending'):
            self.encode(invalid)

    def test_active_dialogue_or_unsynchronized_presentation_is_rejected(self):
        original = _session()
        with self.assertRaisesRegex(ValueError, 'closed dialogue'):
            self.encode(replace(original, delivery=DialogueDelivery(9, True)))
        with self.assertRaisesRegex(ValueError, 'unsynchronized'):
            self.encode(replace(original, presentation_cached_id=8))

    def test_wrong_phase_script_pair_and_duplicate_owner_item_are_rejected(self):
        original = _session()
        with self.assertRaisesRegex(ValueError, 'script state'):
            self.encode(replace(original, admission_phase='closed_repeat'))
        items = original.current_person_owner.current_owner.items
        duplicate = replace(
            original.current_person_owner.current_owner,
            items=items + (CurrentItem(25, 1019, 1, 40, 1),))
        binding = ScriptPersonOwnerBinding('Hero', duplicate)
        with self.assertRaisesRegex(ValueError, 'exactly one'):
            self.encode(replace(original, current_person_owner=binding))

    def test_resource_identity_mismatch_is_rejected(self):
        payload = self.encode()

        def changed_resources(references):
            resources = self.provider(references)
            resources['sdb:sdb\\dialogs\\dialogsphrases.sdb'] = b'changed'
            return resources

        with self.assertRaisesRegex(ValueError, 'resource identity'):
            decode_checkpoint(payload, changed_resources, 1)

    def test_corrupt_item_metadata_is_rejected_against_packaged_template(self):
        document = json.loads(self.encode())
        document['session']['owner']['current_owner']['items'][0]['raw_flags'] = 41
        payload = (json.dumps(document, sort_keys=True, separators=(',', ':'))
                   + '\n').encode('utf-8')
        with self.assertRaisesRegex(ValueError, 'disagrees with its template'):
            decode_checkpoint(payload, self.provider, 1)

    def test_duplicate_truncated_and_unknown_checkpoint_fields_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
            decode_checkpoint(b'{"format":"a","format":"b"}', self.provider, 0)
        payload = self.encode()
        with self.assertRaisesRegex(ValueError, 'complete UTF-8 JSON'):
            decode_checkpoint(payload[:-4], self.provider, 0)
        document = json.loads(payload)
        document['unexpected'] = True
        with self.assertRaisesRegex(ValueError, 'unsupported fields'):
            decode_checkpoint(json.dumps(document).encode(), self.provider, 0)

    def test_atomic_file_roundtrip_keeps_only_the_final_checkpoint(self):
        with tempfile.TemporaryDirectory(prefix='.kotar-checkpoint-test-',
                                         dir=ROOT) as directory:
            path = os.path.join(directory, 'session.json')
            save_checkpoint(path, _session(), _resources())
            restored = load_checkpoint(path, self.provider, 777)
            self.assertEqual(restored.current_person_owner, _session().current_person_owner)
            self.assertEqual(os.listdir(directory), ['session.json'])


if __name__ == '__main__':
    unittest.main()
