"""Regression gates for the reusable native dialogue state primitives."""
import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from PIL import Image, ImageDraw  # noqa: E402

from automation.native_state_gates import (  # noqa: E402
    context_gate, dark_reply_point, diff_gate, owner_multiset, target_gate,
    server_dialog_state)


def _row(kind, ref, amount):
    raw = bytearray(0xC0)
    struct.pack_into('<I', raw, 0x08, kind)
    struct.pack_into('<I', raw, 0xA8, ref)
    struct.pack_into('<i', raw, 0xB0, amount)
    return {'raw_0xC0': bytes(raw).hex(),
            'kind_u32_at_0x08': kind,
            'item_reference_u32_at_0xA8': ref,
            'amount_signed_i32_at_0xB0': amount}



def _u32_reader(memory):
    def read(address):
        if address not in memory:
            raise OSError('unmapped address %#x' % address)
        return memory[address]
    return read


class TestNativeStateGates(unittest.TestCase):
    def test_diff_gate_accepts_self_and_rejects_change(self):
        image = Image.new('RGB', (100, 100), 'white')
        self.assertTrue(diff_gate(image, image, (0, 0, 100, 100))['match'])
        changed = image.copy()
        ImageDraw.Draw(changed).rectangle((0, 0, 60, 99), fill='black')
        result = diff_gate(changed, image, (0, 0, 100, 100))
        self.assertFalse(result['match'])
        self.assertGreater(result['changed'], 0.02)

    def test_dark_reply_point_uses_actual_glyph_pixel(self):
        image = Image.new('RGB', (100, 100), 'white')
        ImageDraw.Draw(image).line((40, 10, 60, 10), fill='black')
        point, check = dark_reply_point(image, (8, 12), x_range=(0, 99))
        self.assertEqual(check['dark_pixels'], 21)
        self.assertIsNotNone(point)
        self.assertEqual(image.getpixel(point), (0, 0, 0))
        blank, check = dark_reply_point(
            Image.new('RGB', (100, 100), 'white'), (8, 12), x_range=(0, 99))
        self.assertIsNone(blank)
        self.assertEqual(check['dark_pixels'], 0)

    def test_context_gate_requires_active_and_same_generation(self):
        self.assertTrue(context_gate({'active': 1, 'generation': 3, 'caller': 22}))
        expected = {'generation': 3, 'caller': 22}
        self.assertTrue(context_gate({'active': 1, 'generation': 3, 'caller': 22},
                                     expected))
        self.assertFalse(context_gate({'active': 1, 'generation': 2, 'caller': 22},
                                      expected))
        self.assertFalse(context_gate({'active': 0, 'generation': 3, 'caller': 4294967295}))


    def test_server_dialog_state_resolves_phrase_and_reply_keys(self):
        memory = {
            0x14088DE8: 0x100000,
            0x1002CC: 1, 0x1002C0: 7, 0x1002D4: 22,
            0x105528: 0, 0x1002C4: 0x200000,
            0x200000: 0x200100, 0x200004: 16546,
            0x200100: 0, 0x200104: 13649,
        }
        state = server_dialog_state(_u32_reader(memory))
        self.assertEqual(state['status'], 'ok')
        self.assertEqual(state['generation'], 7)
        self.assertEqual(state['caller'], 22)
        self.assertEqual(state['phrase_key'], 16546)
        self.assertEqual(state['reply_keys'], [13649])

    def test_server_dialog_state_distinguishes_empty_no_context_and_read_error(self):
        empty = {
            0x14088DE8: 0x100000,
            0x1002CC: 1, 0x1002C0: 7, 0x1002D4: 22,
            0x105528: 0, 0x1002C4: 0,
        }
        self.assertEqual(server_dialog_state(_u32_reader(empty))['status'],
                         'empty')
        self.assertEqual(server_dialog_state(lambda address: 0)['status'],
                         'no_server_context')
        broken = dict(empty)
        broken[0x1002C4] = 0x200000
        state = server_dialog_state(_u32_reader(broken))
        self.assertEqual(state['status'], 'read_error')
        self.assertEqual(state['read_error']['address'], '0x200000')

    def test_server_dialog_state_detects_cycles_and_node_limit(self):
        memory = {
            0x14088DE8: 0x100000,
            0x1002CC: 1, 0x1002C0: 7, 0x1002D4: 22,
            0x105528: 0, 0x1002C4: 0x200000,
            0x200000: 0x200100, 0x200004: 16546,
            0x200100: 0x200000, 0x200104: 13649,
        }
        cycle = server_dialog_state(_u32_reader(memory))
        self.assertEqual(cycle['status'], 'cycle')
        self.assertEqual(cycle['reply_keys'], [13649])
        memory[0x200100] = 0
        limited = server_dialog_state(_u32_reader(memory), max_nodes=1)
        self.assertEqual(limited['status'], 'node_limit')
        with self.assertRaises(ValueError):
            server_dialog_state(_u32_reader(memory), max_nodes=0)

    def test_server_dialog_state_keeps_partial_keys_on_read_error(self):
        memory = {
            0x14088DE8: 0x100000,
            0x1002CC: 1, 0x1002C0: 7, 0x1002D4: 22,
            0x105528: 0, 0x1002C4: 0x200000,
            0x200000: 0x200100, 0x200004: 16546,
            0x200100: 0,
        }
        state = server_dialog_state(_u32_reader(memory))
        self.assertEqual(state['status'], 'read_error')
        self.assertEqual(state['read_error']['address'], '0x200104')
        self.assertEqual(state['node_count'], 1)
        self.assertEqual(state['phrase_key'], 16546)


    def test_owner_multiset_preserves_multiplicity_and_rejects_mismatch(self):
        one = _row(25, 1019, 1)
        money = _row(18, 812, 1000)
        snapshot = {'current_item_records': {'item_records': [one, money, one]}}
        self.assertEqual(owner_multiset(snapshot),
                         [(18, 812, 1000), (25, 1019, 1), (25, 1019, 1)])
        broken = dict(one, amount_signed_i32_at_0xB0=2)
        with self.assertRaises(ValueError):
            owner_multiset({'current_item_records': {'item_records': [broken]}})

    def test_target_gate_requires_one_join_and_module(self):
        client = {'entity_id': 2, 'name_region_cp1251': 'Верховный Жрец Котар',
                  'position_raw': [3414, 616], 'pointer': '0x1000'}
        server = {'actor_key': 2, 'name_region_cp1251': 'L1_3.P1_Kotar',
                  'position_raw': [3414, 616]}
        snapshot = {'client_entities': [client],
                    'server_type2_actor_count_by_key': {'2': 1},
                    'server_type2_positions': {'2': server},
                    'modules': {'Client.dll': {'file_sha256': 'aa', 'base': '0x12000000'}}}
        self.assertTrue(target_gate(snapshot, 'aa', '0x12000000')['valid'])
        snapshot['client_entities'].append(client)
        self.assertFalse(target_gate(snapshot, 'aa', '0x12000000')['valid'])
        snapshot['client_entities'] = [client]
        self.assertFalse(target_gate(snapshot, 'bb', '0x12000000')['valid'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
