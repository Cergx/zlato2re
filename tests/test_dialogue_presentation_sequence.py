"""Native checkpoint-backed presentation lifecycle sequence.

Drives DialoguePresentation through the PROVEN_RUNTIME incoming record
sequence (initial id1 -> stage-1 id2 -> stage-2 id3 -> clear id7) and pins
the native transition outcomes DISPLAYED/DISPLAYED/DISPLAYED/CLEARED plus
duplicate-id UNCHANGED. Record bytes come from the scenario fixtures, not
hand-built guesses; resolve_content only unwraps the record the dispatcher
already accepted.
"""
import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'replay'))
from interaction import DialoguePresentation


def load_record(prefix_hex, entries_hex):
    return bytes.fromhex(prefix_hex) + bytes.fromhex(entries_hex)


def scenario_records():
    scenario = json.loads(
        (ROOT / 'evidence' / 'scenarios' / 'startup-kotar.json').read_text(encoding='utf-8'))
    native = scenario['native']
    initial = native['type12_record']
    followup = native['followup_checkpoint']['type12_record']
    nxt = followup['next_record_after_selection']
    clear = json.loads(
        (ROOT / 'evidence' / 'scenarios' / 'kotar-dialogue-clear.json').read_text(encoding='utf-8'))
    return (load_record(initial['record_prefix_hex'], initial['reply_entries_hex']),
            load_record(followup['record_prefix_hex'], followup['reply_entries_hex']),
            load_record(nxt['record_prefix_hex'], nxt['reply_entries_hex']),
            bytes.fromhex(clear['record_hex']))


class TestDialoguePresentationSequence(unittest.TestCase):
    def test_native_checkpoint_sequence_transitions(self):
        initial, stage1, stage2, clear = scenario_records()
        ids = [struct.unpack_from('<I', raw)[0] for raw in (initial, stage1, stage2, clear)]
        self.assertEqual(ids, [1, 2, 3, 7])
        state = DialoguePresentation(cached_id=None)
        seen = []

        def resolve(raw):
            seen.append(struct.unpack_from('<I', raw)[0])
            return {'record_id': struct.unpack_from('<I', raw)[0]}

        self.assertEqual(state.receive(initial, resolve), 'DISPLAYED')
        self.assertEqual(state.receive(stage1, resolve), 'DISPLAYED')
        self.assertEqual(state.receive(stage2, resolve), 'DISPLAYED')
        # Duplicate delivery of the current record is a no-op, not a re-resolve.
        self.assertEqual(state.receive(stage2, resolve), 'UNCHANGED')
        self.assertEqual(state.receive(clear, resolve), 'CLEARED')
        self.assertTrue(state.closed)
        # Resolver ran once per changed supported record; duplicate and clear
        # never invoke content lookup.
        self.assertEqual(seen, [1, 2, 3])
        self.assertEqual((state.cached_id, state.mirror_id), (7, 7))


if __name__ == '__main__':
    unittest.main()
