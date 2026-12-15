"""BT_VARS table tests."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from save_reader import load_world
from replay.bt_vars import load_vars, load_vars_full, write_vars_full


def _chunk(slot):
    path = (ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Saves'
            / slot)
    world = load_world(path.read_bytes())[1]
    start = world.index(b'BT_VARS ')
    size, = struct.unpack_from('<I', world, start + 8)
    return world[start:start + 12 + size]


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

    def test_final_record_has_its_own_kind(self):
        self.assertEqual(load_vars_full(_chunk('slot1.sav'))[-1],
                         ('svet_tipmoney_time_now', 410732.0, 0))

    def test_kind_precedes_name_and_value(self):
        rows = load_vars_full(_chunk('slot1.sav'))
        by_name = {name: kind for name, _value, kind in rows}
        self.assertEqual(by_name['LastPhrase'], 1)
        self.assertEqual(by_name['fTest'], 2)
        self.assertEqual(by_name['alk'], 0)
        self.assertEqual(by_name['Kotar_povtor'], 0)
        self.assertEqual({kind for kind in by_name.values()}, {0, 1, 2})

    def test_kind_is_independent_of_entry_order_across_saves(self):
        slot0 = load_vars_full(_chunk('slot0.sav'))
        slot1 = load_vars_full(_chunk('slot1.sav'))
        a = {name: kind for name, _value, kind in slot0}
        b = {name: kind for name, _value, kind in slot1}
        shared = a.keys() & b.keys()
        self.assertGreater(len(shared), 800)
        self.assertEqual({name: a[name] for name in shared},
                         {name: b[name] for name in shared})


    def test_write_roundtrip_byte_identical(self):
        # FUN_14002324 framing: reader rows re-emit byte-identically.
        for slot in ('slot0.sav', 'slot1.sav'):
            chunk = _chunk(slot)
            rows = load_vars_full(chunk)
            self.assertEqual(write_vars_full(rows), chunk)

    def test_write_refusals(self):
        with self.assertRaises(ValueError):
            write_vars_full([('x', 1.0, 3)])
        with self.assertRaises(ValueError):
            write_vars_full([('x' * 261, 1.0, 0)])


if __name__ == '__main__':
    unittest.main()
