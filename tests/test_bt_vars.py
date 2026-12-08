"""BT_VARS table tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from save_reader import load_world
from replay.bt_vars import load_vars


def _chunk(slot):
    path = (ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Saves'
            / slot)
    world = load_world(path.read_bytes())[1]
    start = world.find(b'BT_VARS')
    return world[start:world.find(b'BT_', start + 8)]


class BtVarsTest(unittest.TestCase):
    def test_slot1_exact(self):
        variables = load_vars(_chunk('slot1.sav'))
        self.assertEqual(len(variables), 945)
        self.assertEqual(variables['voevoda_povtor'], 10.0)
        self.assertEqual(variables['L19_2_state'], 1.0)
        self.assertEqual(variables['L1_Svetlograd_n1_GetWeapon'], 4.0)
        self.assertEqual(variables['Kotar_povtor'], 6.0)

    def test_slot0_exact(self):
        variables = load_vars(_chunk('slot0.sav'))
        self.assertEqual(len(variables), 878)
        self.assertEqual(variables['Kotar_povtor'], 1.0)
        self.assertEqual(variables['L1_Svetlograd_n1_GetWeapon'], 0.0)
        self.assertEqual(variables['L23_IvlisHome_HelpIvlis'], 0.0)

    def test_last_record_no_pad(self):
        variables = load_vars(_chunk('slot1.sav'))
        self.assertEqual(variables['svet_tipmoney_time_now'], 410732.0)

    def test_flags_static_kinds(self):
        from replay.bt_vars import load_vars_full
        by_name = {name: flag
                   for name, _value, flag in
                   load_vars_full(_chunk('slot1.sav'))}
        self.assertEqual(by_name['Kotar_povtor'], 2)
        self.assertEqual(by_name['alk'], 2)
        self.assertEqual(by_name['L1_Svetlograd_n1_GetWeapon'], 0)
        self.assertEqual(by_name['voevoda_povtor'], 0)
        self.assertEqual(by_name['problem_ustran_povtor'], 1)
        self.assertEqual(by_name['svet_tipmoney_time_now'], -1)
        kinds = {flag for flag in by_name.values()}
        self.assertEqual(kinds, {-1, 0, 1, 2})

    def test_flags_identical_across_saves(self):
        from replay.bt_vars import load_vars_full
        flags = {}
        for slot in ('slot0.sav', 'slot1.sav'):
            flags[slot] = {name: flag
                           for name, _value, flag in
                           load_vars_full(_chunk(slot))}
        shared = set(flags['slot0.sav']) & set(flags['slot1.sav'])
        self.assertGreater(len(shared), 800)
        mismatched = sorted(
            name for name in shared
            if flags['slot0.sav'][name] != flags['slot1.sav'][name])
        self.assertEqual(mismatched, [
            'L14_1_state', 'L19.P373_Jena_Raba_Life', 'L27_state',
            'L9_1_state', 'bStateDoor', 'core_19', 'core_59', 'dialog2',
            'item2', 'item3', 'item5', 'paperguard_povtor',
            'piratcapitan_life', 'rebel_fighter_povtor'])
        for name in mismatched:
            self.assertEqual((flags['slot0.sav'][name],
                              flags['slot1.sav'][name]), (1, 0))


if __name__ == '__main__':
    unittest.main()
