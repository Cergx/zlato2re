"""Interaction stem-join conformance as a suite regression.

Pure functions only (no render): stem_of casing/separator behavior,
build_index shape (481 stems, 64 multi-directory, 555 files), and the
341/782 person-stem join with a pinned multi-dir case
(l89_3.p15_zazabornaya_bandit1 -> 2 dialogues across l1_1 + l89).

Backslash-only split is safe on shipped data (corpus keys carry zero
forward slashes); forward-slash input behavior is a pinned limitation,
not asserted here.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from interaction import build_index, person_dialogues, stem_of  # noqa: E402
from pak_reader import Pak  # noqa: E402


class TestInteractionStem(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.sp = Pak(os.path.join(BASE, 'scripts.pak'))
        cls.idx = build_index(cls.sp)

    def test_stem_of_lowercases_and_strips_dirs(self):
        self.assertEqual(stem_of('scripts\\persons\\l0.p358_good_ghost.scr'),
                         'l0.p358_good_ghost')
        self.assertEqual(stem_of('scripts\\PERSONS\\L0.P1_Foo.SCR'),
                         'l0.p1_foo')

    def test_build_index_shape_is_pinned(self):
        files = sum(len(v) for v in self.idx.values())
        self.assertEqual(files, 555)
        self.assertEqual(len(self.idx), 481)
        multi = sum(1 for v in self.idx.values() if len(v) > 1)
        self.assertEqual(multi, 64)

    def test_person_join_is_341_of_782(self):
        persons = [k for k in self.sp.by_name
                   if 'persons' in k.lower() and k.endswith('.scr')]
        self.assertEqual(len(persons), 782)
        hits = sum(1 for p in persons if stem_of(p) in self.idx)
        self.assertEqual(hits, 341)

    def test_multi_dir_stem_keeps_both_keys(self):
        stem = 'l89_3.p15_zazabornaya_bandit1'
        keys = self.idx[stem]
        self.assertEqual(len(keys), 2)
        dirs = {k.split('\\')[-2] for k in keys}
        self.assertEqual(dirs, {'l1_1', 'l89'})
        person = 'scripts\\persons\\l89_3.p15_zazabornaya_bandit1.scr'
        self.assertEqual(len(person_dialogues(self.sp, person,
                                              self.idx)), 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
