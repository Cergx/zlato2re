"""Farewell-branch (0x3aad) lifecycle coverage from native bytes.

The stage-1 record (id2) followed by the farewell record (id3 phrase 0x3b2f,
one reply 0x3583) must drive DISPLAYED/DISPLAYED through DialoguePresentation,
the keys must resolve to non-heuristic SDB text, and the transition screenshot
identity must hold. Native bytes come from evidence/scenarios/kotar-farewell-0x3b2f.json.
"""
import hashlib
import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))
sys.path.insert(0, str(ROOT / 'tools'))

from automation.host_paths import resolve_host_path
from interaction import DialoguePresentation, dialogue_phrase_keys
from pak_reader import Pak


def farewell_fixture():
    return json.loads((ROOT / 'evidence' / 'scenarios' / 'kotar-farewell-0x3b2f.json').read_text(encoding='utf-8'))


class TestDialogueFarewellBranch(unittest.TestCase):
    def test_farewell_record_lifecycle_and_sdb_text(self):
        fixture = farewell_fixture()
        record_data = fixture['record']
        record = (bytes.fromhex(record_data['record_prefix_hex'])
                  + bytes.fromhex(record_data['reply_entries_hex']))
        record_id, phrase, count = struct.unpack_from('<III', record)
        self.assertEqual((record_id, phrase, count), (3, 0x3b2f, 1))
        data = resolve_host_path('pak_data_dir', must_exist=True)
        levels = Pak(data / 'levels.pak')
        sdb = Pak(data / 'sdb.pak')
        rows = dialogue_phrase_keys(levels, sdb, 'l1_3', record)
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(not row[3] for row in rows))
        speakers = {row[0] for row in rows}
        self.assertEqual(speakers, {'Верховный Жрец Котар'})
        by_key = {row[1]: row[2] for row in rows}
        self.assertIn('нетерпеливый', by_key[0x3b2f])
        self.assertEqual(by_key[0x3583], 'Прощайте.')
        # Lifecycle: stage-1 record then farewell record.
        startup = json.loads((ROOT / 'evidence' / 'scenarios' / 'startup-kotar.json').read_text(encoding='utf-8'))
        followup = startup['native']['followup_checkpoint']['type12_record']
        stage1 = (bytes.fromhex(followup['record_prefix_hex'])
                  + bytes.fromhex(followup['reply_entries_hex']))
        state = DialoguePresentation(cached_id=None)
        seen = []
        self.assertEqual(state.receive(stage1, lambda raw: seen.append(struct.unpack_from('<I', raw)[0]) or {'id': 2}), 'DISPLAYED')
        self.assertEqual(state.receive(record, lambda raw: seen.append(struct.unpack_from('<I', raw)[0]) or {'id': 3}), 'DISPLAYED')
        self.assertEqual(seen, [2, 3])
        self.assertEqual((state.cached_id, state.mirror_id), (3, 3))
        # Transition screenshot identity.
        transition = record_data['selection_transition']
        self.assertTrue(transition['transition_verified'])
        shot = (ROOT / transition['screenshot']).resolve()
        self.assertTrue(shot.is_relative_to(ROOT))
        self.assertEqual(hashlib.sha256(shot.read_bytes()).hexdigest(), transition['screenshot_sha256'])


if __name__ == '__main__':
    unittest.main()
