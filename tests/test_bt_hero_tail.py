"""BT_HERO tail parser: stamps + status records + container header.

load_hero_tail consumes the post-group tail exactly on clean saves
(slot0/slot8: zero trailing children) and reports the child span on
combat saves (slot1). Synthetic bodies pin the record grammar and the
truncation refusals (non-vacuous controls).
"""
import os
import struct
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))
sys.path.insert(0, os.path.join(ROOT, 'automation'))

from automation.host_paths import resolve_host_path  # noqa: E402
from save_reader import SavError, load_hero_tail, load_world  # noqa: E402


def read_world(slot):
    saves = os.path.join(
        os.fspath(resolve_host_path('authoritative_zlato2', must_exist=True)),
        'Saves')
    with open(os.path.join(saves, 'slot%d.sav' % slot), 'rb') as f:
        return load_world(f.read())[1]


def synthetic_world(status_records=(), children=b'', truncate=0):
    """Minimal BT_HERO body: empty groups + tail with given records."""
    body = bytearray(3 * 4 + 0x11c + 3 * 4 + 0x600)
    for _ in range(3):
        body.extend(struct.pack('<I', 0))          # absent groups
    body.extend(struct.pack('<2i', 7, 8))           # pre dwords
    body.extend(bytes(range(128)))                  # stamps
    body.extend(struct.pack('<i', len(status_records)))
    for rec in status_records:
        body.extend(struct.pack('<5i', *rec))
    body.extend(struct.pack('<i', 9))               # container header
    body.extend(children)
    if truncate:
        body = body[:-truncate]
    return b'BT_HERO ' + struct.pack('<I', len(body)) + bytes(body)


class TestBtHeroTail(unittest.TestCase):

    def test_synthetic_records_exact(self):
        world = synthetic_world(status_records=[(0, 3, 80, 14087, -1),
                                                  (0x22, 5, 0x50, 8, -1)])
        tail = load_hero_tail(world)
        self.assertEqual(tail.pre_dwords, (7, 8))
        self.assertEqual(tail.stamps, bytes(range(128)))
        self.assertEqual(tail.status_records,
                         ((0, 3, 80, 14087, -1), (0x22, 5, 0x50, 8, -1)))
        self.assertEqual(tail.container_header, 9)
        self.assertEqual(tail.trailing_children_len, 0)

    def test_synthetic_truncated_refused(self):
        world = synthetic_world(status_records=[(0, 3, 80, 14087, -1)],
                                truncate=6)
        with self.assertRaises(SavError):
            load_hero_tail(world)

    def test_slot0_slot8_clean_exact_end(self):
        for slot in (0, 8):
            tail = load_hero_tail(read_world(slot))
            self.assertEqual(len(tail.stamps), 128)
            self.assertEqual(tail.status_records, ())
            self.assertEqual(tail.trailing_children_len, 0)

    def test_slot1_children_span_positive(self):
        tail = load_hero_tail(read_world(1))
        self.assertGreater(tail.trailing_children_len, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
