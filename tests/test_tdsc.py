"""Regression: BLK_TDSC trigger-descriptor decode over real level bytes."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from automation.host_paths import resolve_host_path  # noqa: E402
from lvl_reader import load_level  # noqa: E402
from pak_reader import Pak  # noqa: E402
from tdsc_reader import load_tdsc, tdsc_exits  # noqa: E402

BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
L1_3 = 'levels\\lvl\\l1_3.lvl'

# All 175 levels decode since iteration 726 (param1 0/5, extended
# name punctuation). Any new failure fails for review.
KNOWN_VARIANTS = []


class TestTdsc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pak = Pak(os.path.join(BASE, 'levels.pak'))
        cls.records = load_tdsc(cls.pak, L1_3)

    def test_l1_3_walks_23_with_zero_residue(self):
        self.assertEqual(len(self.records), 23)

    def test_exit_record_matches_legacy_contract(self):
        exits = tdsc_exits(load_level(self.pak, L1_3))
        self.assertEqual(len(exits), 1)
        self.assertEqual(exits[0], (5, 11, -1, 2933, 21,
                                    'L1_3_T11_exit_to_L1_2'))

    def test_t11_name_record_ordinal_and_asset_number(self):
        matches = [(index, record) for index, record in enumerate(self.records)
                   if record[5] == 'L1_3_T11_exit_to_L1_2']
        self.assertEqual(matches, [(21, (5, 11, -1, 2933, 21,
                                         'L1_3_T11_exit_to_L1_2'))])
        self.assertEqual([index for index, record in enumerate(self.records)
                          if record[1] == 11], [21])

    def test_every_record_opens_with_param1_5(self):
        self.assertTrue(all(rec[0] == 5 for rec in self.records))

    def test_first_record_matches_known_values(self):
        self.assertEqual(self.records[0], (5, 0, 2033, 1260, 15,
                                           'L1_3_T0_FILLING'))

    def test_corpus_closure_with_known_variants(self):
        from lvl_reader import load_level
        from tdsc_reader import read_tdsc

        levels = [key for key in self.pak.by_name if key.endswith('.lvl')]
        self.assertEqual(len(levels), 175)
        exact, variant = 0, []
        for key in levels:
            try:
                read_tdsc(load_level(self.pak, key))
                exact += 1
            except Exception:
                variant.append(key)
        self.assertEqual(exact, 175)
        self.assertEqual(variant, KNOWN_VARIANTS)

    def test_sef_transitions_resolve_to_tdsc(self):
        from lvl_reader import load_level
        from sef_text import parse_persons
        from tdsc_reader import read_tdsc

        lvl_names = {key.split(chr(92))[-1][:-4].lower()
                     for key in self.pak.by_name if key.endswith('.lvl')}
        total, missing = 0, []
        for key in self.pak.by_name:
            if not key.endswith('.sef'):
                continue
            level = key.split(chr(92))[-2]
            if level.lower() not in lvl_names:
                continue
            src = self.pak.read(key).decode('cp1251', 'replace')
            if 'triggers:' not in src:
                continue
            names = {rec[5] for rec in read_tdsc(load_level(
                self.pak, 'levels\\lvl\\' + level + '.lvl'))}
            for person in parse_persons(src.split('triggers:')[-1]):
                resource = person.get('resource')
                if person.get('is_transition') and resource:
                    total += 1
                    if resource not in names:
                        missing.append((level, resource))
        self.assertEqual(total, 324)
        self.assertEqual(missing, [('l14_3', 'L14_3_T3_perehod'),
                                   ('l29_2', 'L21_2_T4_enter_first'),
                                   ('l29_2', 'L21_2_T3_enter_bottom')])


if __name__ == '__main__':
    unittest.main(verbosity=2)
