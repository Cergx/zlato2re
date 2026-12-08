"""Exact-span wallet/quest differential on the pinned native post-close saves."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
from save_reader import load_hero, load_vars, load_world  # noqa: E402

FILES = {
    'baseline': ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Saves' / 'slot0.sav',
    '2005': ROOT / 'fixtures' / 'native-saves' / '2005-post-close.sav',
    '2006': ROOT / 'fixtures' / 'native-saves' / '2006-post-close-midwrite.sav',
}
MAIN_QUEST_ENTRY_OFFSET = 766845
HERO_TAG_OFFSET = 837217
REF1019_RECORD_OFFSET = 2056


class TestNativeCloseWalletDifferential(unittest.TestCase):

    def _decode(self, path):
        world = load_world(path.read_bytes())[1]
        rows = {name: (value, flags)
                for name, value, flags in load_vars(world)[1]}
        body = load_hero(world)[1]
        rec = REF1019_RECORD_OFFSET
        item = {
            'kind': struct.unpack_from('<I', body, rec + 8)[0],
            'reference': struct.unpack_from('<I', body, rec + 0xa8)[0],
            'amount': struct.unpack_from('<i', body, rec + 0xb0)[0],
        }
        return world, rows, body, item

    def test_mainquest_and_ref1019_have_identical_exact_spans_in_all_three(self):
        for label, path in FILES.items():
            with self.subTest(label=label):
                world, rows, body, item = self._decode(path)
                self.assertEqual(world.find(b'BT_HERO '), HERO_TAG_OFFSET)
                name_len = struct.unpack_from('<I', world, MAIN_QUEST_ENTRY_OFFSET)[0]
                name_off = MAIN_QUEST_ENTRY_OFFSET + 4
                self.assertEqual(world[name_off:name_off + name_len], b'L1_Svetlograd_s1_MainQuest')
                value_off = name_off + name_len
                self.assertEqual(struct.unpack_from('<d', world, value_off)[0], 1.0)
                self.assertEqual(struct.unpack_from('<I', world, value_off + 8)[0], 0)
                self.assertEqual(rows['L1_Svetlograd_s1_MainQuest'], (1.0, 0))
                self.assertEqual(rows['ZLATO_state'], (1.0, 0))
                self.assertEqual(item, {'kind': 25, 'reference': 1019, 'amount': 1})
                self.assertEqual(struct.unpack_from('<i', body, REF1019_RECORD_OFFSET + 0xb0)[0], 1)

    def test_no_post_vs_baseline_differential_exists_for_the_target_fields(self):
        decoded = {label: self._decode(path) for label, path in FILES.items()}
        baseline = decoded['baseline']
        for label in ('2005', '2006'):
            world, rows, _body, item = decoded[label]
            self.assertEqual(rows['L1_Svetlograd_s1_MainQuest'],
                             baseline[1]['L1_Svetlograd_s1_MainQuest'])
            self.assertEqual(rows['ZLATO_state'], baseline[1]['ZLATO_state'])
            self.assertEqual(item, baseline[3])
            self.assertEqual(world[MAIN_QUEST_ENTRY_OFFSET:MAIN_QUEST_ENTRY_OFFSET + 40],
                             baseline[0][MAIN_QUEST_ENTRY_OFFSET:MAIN_QUEST_ENTRY_OFFSET + 40])


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
