import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.container_diff import compare


def capture(*keys):
    return {'pid': 12, 'manager': 34, 'owners': {'151': [
        {'owner': 151, 'uid': 492, 'item_id': key, 'flags': 0x84, 'mods': []}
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
        row.update(owner=43, mods=[[7, 2, 1]])
        after['owners']['43'] = [row]
        diff = compare(capture(1, 2), after)
        self.assertEqual(diff['only_before'], [2])
        self.assertEqual(diff['only_after'], [3])
        self.assertEqual(diff['changed'][0]['changes'],
                         {'owner': [151, 43], 'mods': [[], [[7, 2, 1]]]})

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
