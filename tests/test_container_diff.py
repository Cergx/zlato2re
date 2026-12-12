import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.container_capture import collect_slots
from tools.container_diff import _unique_object, compare


def capture(*keys):
    return {'pid': 12, 'manager': 34, 'bound': 1000, 'owners': {'151': [
        {'owner': 151, 'uid': 492, 'item_id': key, 'flags': 0x84, 'mods': [],
         'modifier_count': 0, 'kind': 1, 'amount': 1, 'condition': 100,
         'base': 220, 'row': 10000 + key * 256}
        for key in keys]}}


class ContainerDiffTest(unittest.TestCase):
    def test_repeated_uid_reordered_with_distinct_flags(self):
        after = capture(260, 259, 258)
        for row, flags in zip(after['owners']['151'], (0x204, 4, 0x84)):
            row['flags'] = flags
        diff = compare(capture(258, 259, 260), after)
        self.assertEqual([(r['item_id'], r['cleared'], r['gained'])
                          for r in diff['changed']],
                         [(259, '0x80', '0x0'), (260, '0x80', '0x200')])

    def test_changed_owner_and_nested_data(self):
        after = capture(1, 3)
        row = after['owners']['151'].pop(0)
        row.update(owner=43, modifier_count=1, mods=[[7, 2, 1]])
        after['owners']['43'] = [row]
        diff = compare(capture(1, 2), after)
        self.assertEqual(diff['only_before'], [2])
        self.assertEqual(diff['only_after'], [3])
        self.assertEqual(diff['changed'][0]['changes'],
                         {'owner': [151, 43], 'modifier_count': [0, 1],
                          'mods': [[], [[7, 2, 1]]]})

    def test_same_missing_field_on_both_sides(self):
        for field in ('flags', 'amount', 'modifier_count'):
            pair = capture(1), capture(1)
            for snapshot in pair:
                del snapshot['owners']['151'][0][field]
            with self.assertRaisesRegex(ValueError, field):
                compare(*pair)

    def test_truncated_modifiers_on_new_slot(self):
        for mods in ([], [[1, 2]], [[1, True, 3]]):
            after = capture(1, 2)
            after['owners']['151'][1].update(modifier_count=1, mods=mods)
            with self.assertRaisesRegex(ValueError, 'modifiers for slot 2'):
                compare(capture(1), after)

    def test_invalid_key_cannot_alias_valid_slot(self):
        for key in (True, 1.0, -1, 1000):
            after = capture(1)
            after['owners']['151'][0]['item_id'] = key
            with self.assertRaisesRegex(ValueError, 'item_id|invalid slot'):
                compare(capture(1), after)

    def test_duplicate_owner_cannot_overwrite_first_group(self):
        with self.assertRaisesRegex(ValueError, 'duplicate JSON key: 151'):
            _unique_object([('151', [1]), ('151', [2])])

    def test_read_error_and_null_row_preserve_other_slots(self):
        def read(key, ptr):
            if key == 1:
                raise OSError('short read')
            return capture(key)['owners']['151'][0]

        snap = dict(pid=12, manager=34, **collect_slots(
            [0, 20, 30, 40], bytes([0x0b]), read))
        self.assertEqual(snap['read_errors'], [
            {'item_id': 0, 'row': 0, 'error': 'null occupied row'},
            {'item_id': 1, 'row': 20, 'error': 'short read'}])
        self.assertEqual([r['item_id'] for r in snap['owners']['151']], [3])
        with self.assertRaisesRegex(ValueError, 'unverified row reads'):
            compare(snap, snap)

    def test_bitmap_detects_symmetric_loss_and_replacement(self):
        snap = dict(pid=12, manager=34, **collect_slots(
            [10] * 9, bytes([0x80, 1]), lambda key, ptr: capture(key)['owners']['151'][0]))
        self.assertEqual(compare(snap, snap)['coverage'], 'bitmap')
        self.assertEqual(compare(capture(7), capture(7))['coverage'], 'recorded_only')
        with self.assertRaisesRegex(ValueError, 'incompatible occupancy'):
            compare(snap, capture(7, 8))
        rows = snap['owners']['151']
        rows.pop()
        with self.assertRaisesRegex(ValueError, 'occupancy mismatch in slot 8'):
            compare(snap, snap)
        rows.append(capture(6)['owners']['151'][0])
        with self.assertRaisesRegex(ValueError, 'occupancy mismatch in slot 6'):
            compare(snap, snap)

    def test_mismatched_session_refused(self):
        for field in ('pid', 'manager'):
            with self.assertRaisesRegex(ValueError, field):
                compare(capture(1), {**capture(1), field: 99})

    def test_ambiguous_or_incomplete_capture_refused(self):
        wrong = capture(1)
        wrong['owners']['151'][0]['owner'] = 43
        partial = capture(1)
        del partial['owners']['151'][0]['flags']
        for bad in (capture(), capture(1, 1), wrong, partial):
            with self.assertRaises(ValueError):
                compare(capture(1), bad)


if __name__ == '__main__':
    unittest.main()
