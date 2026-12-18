"""The save -> wear.pak resource contract on real save pieces."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from item_labels import load_item_labels                     # noqa: E402
from pak_reader import Pak                                  # noqa: E402
from wear_resource import (WearResourceRefusal,             # noqa: E402
                           resolve_worn_resource,
                           resource_directories)
from wear_slots import load_wear_slots                       # noqa: E402
from automation.host_paths import resolve_host_path          # noqa: E402

SAVE = ROOT / 'tests' / 'fixtures' / 'skirmish' / 'rl5-viewer-slot1.sav'


def worn_uids():
    sys.path.insert(0, str(ROOT / 'tools'))
    from wear_appearance_report import worn_table
    from save_reader import load_hero_inventory, load_world
    world = load_world(SAVE.read_bytes())[1]
    labels = load_item_labels()
    rows = worn_table(world, labels, load_wear_slots())
    return [row['uid'] for row in rows]


class WearResourceContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(resolve_host_path('authoritative_zlato2')) / 'Data'
        cls.directories = resource_directories(
            Pak(str(data / 'wear.pak')))
        cls.labels = load_item_labels()
        cls.slots = load_wear_slots()
        cls.worn = worn_uids()

    def resolve(self, uid):
        return resolve_worn_resource(uid, self.labels, self.slots,
                                     self.directories)

    def test_worn_set_is_ten_real_records(self):
        self.assertEqual(len(self.worn), 10)

    def test_every_worn_record_resolves_or_refuses_by_name(self):
        for uid in self.worn:
            try:
                entry = self.resolve(uid)
            except WearResourceRefusal as refusal:
                # a refusal must name the reason and the field
                self.assertIn(refusal.reason,
                              ('unknown_item', 'unknown_group', 'no_resource'))
                self.assertTrue(refusal.field)
                continue
            self.assertEqual(entry['uid'], uid)
            self.assertTrue(entry['directories'])

    def test_known_anchor_uid_702(self):
        entry = self.resolve(702)
        self.assertEqual(entry['tech'], 'CBW_2_08_1')
        self.assertEqual(entry['group'], 'Arbalet_platina')
        self.assertEqual(entry['slot'], 'xbows_guns')
        self.assertEqual(entry['kinds'], ['weapon'])
        self.assertEqual(entry['profiles'], ['xbows_guns'])
        self.assertIn('xbows_guns/weapon', entry['directories'])

    def test_unknown_group_refuses_instead_of_absence(self):
        # worn ring/bracelet techs have no herowear entry: refusal, not None
        for uid in (233, 6):
            with self.assertRaises(WearResourceRefusal) as caught:
                self.resolve(uid)
            self.assertEqual(caught.exception.reason, 'unknown_group')
            self.assertEqual(caught.exception.field, 'tech')

    def test_unknown_item_refuses(self):
        with self.assertRaises(WearResourceRefusal) as caught:
            self.resolve(99999999)
        self.assertEqual(caught.exception.reason, 'unknown_item')

    def test_no_resource_refuses(self):
        labels = {1: {'tech': 'X_1', 'lit': 'Нет ресурса'}}
        slots = {'X_1': {'group': 'Not_A_Group', 'slot': None}}
        with self.assertRaises(WearResourceRefusal) as caught:
            resolve_worn_resource(1, labels, slots, self.directories)
        self.assertEqual(caught.exception.reason, 'no_resource')

    def test_directory_match_is_case_insensitive(self):
        # herowear writes Arbalet_platina, the pak directory is lowercase
        self.assertIn('arbalet_platina', self.directories)
        self.assertNotIn('Arbalet_platina', self.directories)

    def test_weapon_profile_mappings(self):
        # three worn weapon classes from the corpus: crossbow, bow, staff
        self.assertEqual(self.slots['CBW_2_08_1']['slot'], 'xbows_guns')
        self.assertEqual(self.slots['BOW_1_01_1']['slot'], 'bows')
        self.assertEqual(self.slots['STG_1_4_1']['slot'], 'xbows_guns')
        self.assertEqual(self.directories['arbalet_platina'],
                         ['xbows_guns/weapon'])
        self.assertEqual(self.directories['bow_derevo'], ['bows/weapon'])
        self.assertEqual(self.directories['rujie_bronza'],
                         ['xbows_guns/weapon'])

    def test_every_herowear_group_has_a_directory(self):
        # the controlled join that supersedes the earlier 0/88 claim
        groups = {entry['group'] for entry in self.slots.values()}
        self.assertEqual(len(groups), 131)
        missing = sorted(g for g in groups
                         if not self.directories.get(g.lower()))
        self.assertEqual(missing, [])


if __name__ == '__main__':
    unittest.main()
