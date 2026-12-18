"""Pinned facts of the SEQ value table (Iteration2691, queue card N02)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from pak_reader import Pak                                  # noqa: E402
from wear_formats import iad_blocks, parse_iad, parse_seq, signed_rect  # noqa: E402
from automation.host_paths import resolve_host_path          # noqa: E402

BACK = '\\'
TAG_ANIM = {0x1: 'rt_stay', 0x2: 'rt_fun', 0x4: 'tb_stay', 0x8: 'tb_fun',
            0x10: 'tb_go', 0x20: 'rt_go', 0x40: 'cast', 0x80: 'suffer',
            0x100: 'die', 0x200: 'run', 0x400: 'ss_attack',
            0x10000: 'hits0', 0x20000: 'hits1', 0x40000: 'hits2',
            0x80000: 'hits3'}


class SeqValueTableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(resolve_host_path('authoritative_zlato2')) / 'Data'
        cls.wear = Pak(str(data / 'wear.pak'))
        cls.files = {}
        for name in cls.wear.by_name:
            parts = name.split(BACK)
            if name.endswith('.seq') and len(parts) == 4:
                anim, kind = parts[3][:-4].rsplit('_', 1)
                cls.files[(parts[1], anim, kind)] = parse_seq(
                    cls.wear.read(name))

    def test_file_count(self):
        self.assertEqual(len(self.files), 345)

    def test_armor_is_always_two(self):
        armor = [seq for (_, _, kind), seq in self.files.items()
                 if kind == 'armor']
        self.assertEqual(len(armor), 69)
        for seq in armor:
            self.assertEqual({v for row in seq.matrix for v in row}, {2})

    def test_all_zero_files_are_shield_only(self):
        zero_files = [(profile, anim, kind)
                      for (profile, anim, kind), seq in self.files.items()
                      if {v for row in seq.matrix for v in row} == {0}]
        self.assertEqual(len(zero_files), 8)
        self.assertEqual({kind for _, _, kind in zero_files}, {'shield'})
        self.assertIn(('bows', 'die', 'shield'), zero_files)

    def test_value_zero_never_marks_an_empty_cell(self):
        sentinel_at = {}
        for (profile, anim, kind), seq in self.files.items():
            prefix = 'wear%s%s%s%s%s' % (BACK, profile, BACK, kind, BACK)
            for name in self.wear.by_name:
                if not (name.startswith(prefix) and name.endswith('.iad')):
                    continue
                for record in parse_iad(self.wear.read(name)):
                    if TAG_ANIM.get(record.tag) != anim:
                        continue
                    (h1, t1), _ = iad_blocks(record)
                    cols = h1[0]
                    if not cols or len(t1) % cols:
                        continue
                    rows = len(t1) // cols
                    if (rows, cols) != (seq.rows, seq.columns):
                        continue
                    for r in range(rows):
                        for c in range(cols):
                            if signed_rect(t1[r * cols + c])[0] < 0:
                                sentinel_at.setdefault(
                                    seq.matrix[r][c], 0)
                                sentinel_at[seq.matrix[r][c]] += 1
        self.assertNotIn(0, sentinel_at)
        self.assertNotIn(1, sentinel_at)
        self.assertNotIn(3, sentinel_at)
        self.assertEqual(sentinel_at, {2: 76, 4: 588})

    def test_cross_profile_split(self):
        keys = {}
        for (profile, anim, kind), seq in self.files.items():
            keys.setdefault((anim, kind), {})[profile] = seq.matrix
        same = different = 0
        for matrices in keys.values():
            reference = next(iter(matrices.values()))
            for matrix in matrices.values():
                if matrix == reference:
                    same += 1
                else:
                    different += 1
        self.assertEqual((same, different), (227, 118))


if __name__ == '__main__':
    unittest.main()
