import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.magic_entries import cast_costs, load_magic_entries


class MagicEntriesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = load_magic_entries()

    def test_entry_census(self):
        # evidence/native-magic-table-contracts.json: 97 entries,
        # 78 with school, 13 per school.
        self.assertEqual(len(self.entries), 97)
        schooled = [e for e in self.entries.values()
                    if e['school_id'] is not None]
        self.assertEqual(len(schooled), 78)
        for school in ('GOD', 'LIGHT', 'NATURE', 'ELEMENTALS', 'SHADOW',
                       'DARK'):
            self.assertEqual(
                sum(1 for e in schooled if e['school'] == school), 13)

    def test_dark_boiling_blood_entry(self):
        # Pinned fixture (tests/test_magic_cost.py): base_EP 0/k_EP 12,
        # base_AP 20/k_AP 0, DARK; special HEALTH_CURRENT -25/0 flags 0x81.
        e = self.entries['dark_boiling_blood']
        self.assertEqual((e['school'], e['school_id']), ('DARK', 5))
        self.assertEqual((e['base_ep'], e['k_ep']), (0, 12))
        self.assertEqual((e['base_ap'], e['k_ap']), (20, 0))
        self.assertEqual(len(e['specials']), 1)
        sp = e['specials'][0]
        self.assertEqual(sp['idspec'], 'IDSPEC_HEALTH_CURRENT')
        self.assertEqual(sp['idspec_id'], 0x30)
        self.assertEqual((sp['base_value'], sp['k_value']), (-25, 0))
        self.assertEqual(sp['flags'], 0x81)
        self.assertEqual(sp['unknown_flags'], [])

    def test_cast_costs_boiling_blood(self):
        # Cergx-like inputs: EP 13 / AP 20 (test_magic_cost pins).
        e = self.entries['dark_boiling_blood']
        self.assertEqual(cast_costs(e, 11, 1, 1), (13, 20))

    def test_weapon_entry_has_no_cast_costs(self):
        e = self.entries['wpn_arrow']
        self.assertIsNone(e['school_id'])
        self.assertIsNone(cast_costs(e, 11, 1, 1))

    def test_unknown_spec_flags_preserved(self):
        # SPECF_TIME_IMMEDIATE has no ported bit; loader must surface
        # it instead of guessing a numeric value.
        found = [s for e in self.entries.values() for s in e['specials']
                 if 'SPECF_TIME_IMMEDIATE' in s['unknown_flags']]
        self.assertTrue(found)
        for sp in found:
            self.assertIsNone(sp['flags'])

    def test_header_example_excluded(self):
        # The FORMAT example in the file header is commented out and
        # must not become a parsed entry.
        self.assertNotIn('lala', self.entries)


if __name__ == '__main__':
    unittest.main()
