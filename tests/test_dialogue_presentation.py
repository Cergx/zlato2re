"""Recovered Client presentation transitions; not Server dialogue VM tests."""
import struct
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'replay'))
from interaction import DialoguePresentation


def record(identity, phrase, replies=()):
    return struct.pack('<IIIII', identity, phrase, len(replies), 2, 16) + b''.join(
        struct.pack('<I', key) for key in replies)


class TestDialoguePresentation(unittest.TestCase):
    def test_changed_record_updates_both_caches_before_resolution(self):
        state = DialoguePresentation(cached_id=1, content={'phrase': 0x40a2})
        def resolve(raw):
            self.assertEqual((state.cached_id, state.mirror_id), (2, 2))
            return {'phrase': struct.unpack_from('<I', raw, 4)[0]}
        self.assertEqual(state.receive(record(2, 0x31a7), resolve), 'DISPLAYED')
        self.assertEqual(state.content, {'phrase': 0x31a7})
        self.assertFalse(state.closed)

    def test_duplicate_id_precedes_clear_and_preserves_display(self):
        content = {'phrase': 0x31b3, 'replies': [0x31b4]}
        state = DialoguePresentation(cached_id=3, content=content)
        state.mirror_id = 99
        def forbidden(_):
            self.fail('duplicate record invoked content lookup')
        self.assertEqual(state.receive(record(3, 0), forbidden), 'UNCHANGED')
        self.assertIs(state.content, content)
        self.assertEqual((state.cached_id, state.mirror_id), (3, 3))
        self.assertFalse(state.closed)

    def test_changed_zero_zero_clears_without_sdb_lookup(self):
        state = DialoguePresentation(cached_id=6, content={'phrase': 0x31ca})
        def forbidden(_):
            self.fail('clear path attempted SDB key0 lookup')
        raw = bytes.fromhex('0700000000000000000000000000000010000000')
        self.assertEqual(state.receive(raw, forbidden), 'CLEARED')
        self.assertTrue(state.closed)
        self.assertIsNone(state.content)
        self.assertEqual((state.cached_id, state.mirror_id), (7, 7))
        self.assertEqual(state.receive(raw, forbidden), 'UNCHANGED')
        self.assertTrue(state.closed)

    def test_nonzero_phrase_zero_replies_uses_content_path(self):
        state = DialoguePresentation(cached_id=1, content={'phrase': 1})
        self.assertEqual(state.receive(record(2, 0x52),
                         lambda _: {'phrase': 0x52, 'replies': []}), 'DISPLAYED')
        self.assertEqual(state.content['phrase'], 0x52)
        self.assertFalse(state.closed)

    def test_zero_phrase_nonzero_replies_is_not_clear_and_is_unsupported(self):
        content = {'phrase': 0x52}
        state = DialoguePresentation(cached_id=4, content=content)
        def forbidden(_):
            self.fail('unsupported key0 content was guessed')
        self.assertEqual(state.receive(record(5, 0, [0x31b7]), forbidden), 'UNSUPPORTED')
        self.assertIs(state.content, content)  # last supported display, not native parity
        self.assertFalse(state.closed)
        self.assertIsNotNone(state.unsupported)
        self.assertEqual((state.cached_id, state.mirror_id), (5, 5))

    def test_clear_predicate_uses_full_dwords_not_low_key_or_count_byte(self):
        for phrase, count in [(0x10000, 0), (0, 0x100)]:
            state = DialoguePresentation(cached_id=1, content={'phrase': 0x52})
            raw = struct.pack('<IIIII', 2, phrase, count, 2, 16)
            result = state.receive(raw, lambda _: None)
            self.assertEqual(result, 'UNSUPPORTED')
            self.assertFalse(state.closed)
            self.assertEqual(state.content, {'phrase': 0x52})


if __name__ == '__main__':
    unittest.main()
