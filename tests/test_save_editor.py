import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import assert_writable_target, resolve_host_path
from replay import save_editor, save_reader as sav
from replay.hero_core import parse_hero_core
from replay.xp_level import xp_to_level

BASE = resolve_host_path('runtime_base') / 'game' / 'Saves'


def tail(data):
    return data[112 + struct.unpack_from('<I', data, 108)[0]:]


class SaveEditorTest(unittest.TestCase):
    def setUp(self):
        self.raw = (BASE / 'slot4.sav').read_bytes()

    def test_roundtrip_all_base_slots(self):
        for number in range(10):
            with self.subTest(slot=number):
                raw = (BASE / ('slot%d.sav' % number)).read_bytes()
                rebuilt = save_editor.NativeSave(raw).rebuild()
                self.assertEqual(raw[:104], rebuilt[:104])
                self.assertEqual(tail(raw), tail(rebuilt))
                self.assertEqual(sav.load(raw), sav.load(rebuilt))

    def test_only_hero_life_changed(self):
        save = save_editor.NativeSave(self.raw)
        self.assertEqual((save.area, save.life), ('L1_2_10', 36))
        save.life = 3
        raw = save.rebuild()
        original = sav.load_world(self.raw)[1]
        expected = bytearray(original)
        struct.pack_into('<i', expected, original.index(b'BT_HERO ') + 12 + 0x128, 3)
        self.assertEqual(sav.load_world(raw)[1], expected)
        self.assertEqual(sav.load_hero_root_state(expected).current_life, 3)
        self.assertEqual(raw[:104], self.raw[:104])
        self.assertEqual(tail(raw), tail(self.raw))
        for bad in (True, 0, -1, 2**31, 1.5):
            with self.assertRaises(sav.SavError):
                save.life = bad
            self.assertEqual(save.life, 3)

    def test_set_var_structural_edit(self):
        # Structural BT_VARS edit by name: only that f64 changes,
        # the rebuilt world/tiling stays valid, life offset stable.
        from replay.bt_vars import load_vars_full
        raw = (BASE / 'slot1.sav').read_bytes()
        save = save_editor.NativeSave(raw)
        before_life = save.life
        save.set_var('voevoda_povtor', 42.5)
        rebuilt = save.rebuild()
        world_after, = [sav.load_world(rebuilt)[1]]
        start = world_after.index(b'BT_VARS ')
        size, = struct.unpack_from('<I', world_after, start + 8)
        rows = dict((name, value) for name, value, _kind in
                    load_vars_full(world_after[start:start + 12 + size]))
        self.assertEqual(rows['voevoda_povtor'], 42.5)
        self.assertEqual(save_editor.NativeSave(rebuilt).life, before_life)
        self.assertEqual(len(save.describe()['vars_changes']), 1)
        with self.assertRaises(sav.SavError):
            save.set_var('no_such_var_name_xyz', 1.0)

    def test_sheet_energy_and_worn_controls(self):
        save = save_editor.NativeSave(self.raw)
        self.assertEqual((save.sheet_dword(0), save.sheet_dword(1), save.energy), (8, 7, 33))
        save.set_sheet_dword(1, 50)
        save.energy = 0
        raw1 = (BASE / 'slot1.sav').read_bytes()
        save1 = save_editor.NativeSave(raw1)
        touched = save1.zero_worn_mod_amounts()
        self.assertGreater(touched, 0)
        worn1 = sav.load_hero_worn(sav.load_world(save1.rebuild())[1])
        self.assertTrue(worn1)
        self.assertEqual(save.zero_worn_mod_amounts(), 0)  # slot4 worn rows carry no mods
        rebuilt = save_editor.NativeSave(save.rebuild())
        self.assertEqual((rebuilt.sheet_dword(1), rebuilt.energy), (50, 0))
        self.assertEqual(rebuilt.zero_skills(), None)
        self.assertTrue(all(rebuilt.sheet_dword(i) == 0 for i in range(11, 43)))
        worn = sav.load_hero_worn(sav.load_world(save1.rebuild())[1])
        original = sav.load_hero_worn(sav.load_world(raw1)[1])
        self.assertEqual([(w.kind, w.item_reference) for w in worn],
                         [(w.kind, w.item_reference) for w in original])
        for bad in (lambda: save.set_sheet_dword(71, 1),
                    lambda: save.set_sheet_dword(0, True),
                    lambda: setattr(save, 'energy', -1)):
            with self.assertRaises(sav.SavError):
                bad()

    def test_child_sheet_dword_edits_only_that_block_byte(self):
        raw = (BASE / 'slot1.sav').read_bytes()
        save = save_editor.NativeSave(raw)
        before = sav.load_world(raw)[1]
        save.set_child_sheet_dword(46, 0, 16)
        after = sav.load_world(save.rebuild())[1]
        diff = [i for i in range(len(before)) if before[i] != after[i]]
        self.assertEqual(len(diff), 1)
        zem = [child for child in sav.load_hero_tail(after).children
               if child.name_id == 46][0]
        self.assertEqual(zem.attrs[0], 16)
        self.assertEqual(save.describe()['child_changes'],
                         [dict(name_id=46, index=0, value=16,
                               world_offset=diff[0])])
        # refusals leave the world untouched
        for bad in ((999, 0, 1), (46, 71, 1), (46, 0, 2 ** 31), (46, True, 1)):
            with self.assertRaises(sav.SavError):
                save.set_child_sheet_dword(*bad)
        self.assertEqual(sav.load_world(save.rebuild())[1], after)

    def test_slot1_injured_pair_only_worn_amounts_differ(self):
        raw = (BASE / 'slot1.sav').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         'a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c')
        control = save_editor.NativeSave(raw)
        self.assertEqual((control.area, control.life), ('RL_5', 80))
        control.life = 40
        baseline = control.rebuild()
        variant = save_editor.NativeSave(baseline)
        self.assertEqual(variant.zero_worn_mod_amounts(), 23)
        edited = variant.rebuild()
        self.assertEqual(edited[:104], baseline[:104])
        self.assertEqual(tail(edited), tail(baseline))
        before, after = (sav.load_world(blob)[1] for blob in (baseline, edited))
        core = parse_hero_core(before)
        self.assertEqual((core['grid'], core['xp'], xp_to_level(core['xp'])),
                         ((73, 81), 19389, 20))
        self.assertEqual(parse_hero_core(after), core)
        self.assertEqual(sav.load_hero_inventory(after), sav.load_hero_inventory(before))
        self.assertEqual(sav.load_hero_root_state(after).current_life, 40)
        # Independently pinned world offsets, not the editor's change log.
        expected = bytearray(before)
        for offset in (886907, 886927, 887143, 887163, 887183, 887203, 887223,
                       887243, 887459, 887479, 887499, 887715, 887735, 887951,
                       888363, 888579, 888599, 888815, 888835, 889051, 889071,
                       889091, 889111):
            self.assertNotEqual(struct.unpack_from('<i', before, offset)[0], 0)
            struct.pack_into('<i', expected, offset, 0)
        self.assertEqual(after, expected)

    def test_slot1_isolated_negative_modifier(self):
        raw = (BASE / 'slot1.sav').read_bytes()
        save = save_editor.NativeSave(raw)
        expected = bytearray(sav.load_world(raw)[1])
        self.assertEqual(struct.unpack_from('<Ii', expected, 887239), (28, -10))
        struct.pack_into('<i', expected, 887243, 0)
        self.assertEqual(save.zero_worn_mod_amounts(target=(1, 5)), 1)
        rebuilt = save.rebuild()
        self.assertEqual(sav.load_world(rebuilt)[1], expected)
        self.assertEqual(tail(rebuilt), tail(raw))
        self.assertEqual(save.describe()['worn_changes'], [
            dict(item=1, modifier=5, reference=233, effect=28,
                 before=-10, after=0, world_offset=887243)])

    def test_paired_swaps_match_native_inputs_and_reverse_exactly(self):
        raw = (BASE / 'slot1.sav').read_bytes()
        proof = json.loads((ROOT / 'tests/fixtures/slot1_paired_cells.json').read_bytes())
        self.assertEqual(hashlib.sha256(raw).hexdigest(), proof['source_sha256'])
        control, rings, bracelets = proof['loads']
        for pair, trial, sides in [('rings', rings, (8, 1)), ('bracelets', bracelets, (9, 2))]:
            save = save_editor.NativeSave(raw)
            save.swap_worn_pair(pair)
            self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), trial['sha256'])
            self.assertEqual(save.describe()['pair_swaps'], [
                dict(pair=pair, left_before=sides[0], right_before=sides[1])])
            save.swap_worn_pair(pair)
            self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), control['sha256'])

    def test_single_accessory_changes_only_native_cell_byte(self):
        raw = (BASE / 'slot2.sav').read_bytes()
        proof = json.loads((ROOT / 'tests/fixtures/slot2_single_cells.json').read_bytes())
        self.assertEqual(hashlib.sha256(raw).hexdigest(), proof['source_sha256'])
        control, rings, bracelets = proof['loads']
        for pair, trial, index in [('rings', rings, 1), ('bracelets', bracelets, 2)]:
            save = save_editor.NativeSave(raw)
            save.swap_worn_pair(pair)
            edited = save.rebuild()
            self.assertEqual(hashlib.sha256(edited).hexdigest(), trial['sha256'])
            before, after = (sav.load_world(blob)[1] for blob in (raw, edited))
            self.assertEqual([i for i, (a, b) in enumerate(zip(before, after, strict=True))
                              if a != b], trial['changed_world_bytes'])
            save.swap_worn_pair(pair)
            self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), control['sha256'])
            self.assertEqual(save.describe()['pair_swaps'], [
                dict(pair=pair, left_before=None, right_before=index),
                dict(pair=pair, left_before=index, right_before=None)])

    def test_empty_or_duplicate_pair_is_atomic(self):
        save = save_editor.NativeSave((BASE / 'slot3.sav').read_bytes())
        before = bytes(save._world)
        for pair in ('rings', 'bracelets'):
            with self.assertRaisesRegex(sav.SavError, 'both paired cells are empty'):
                save.swap_worn_pair(pair)
            self.assertEqual(save._world, before)
        save = save_editor.NativeSave((BASE / 'slot1.sav').read_bytes())
        body = memoryview(save._world)[save._life_offset - sav.HERO_ROOT_LIFE_OFFSET:]
        off = next(o for g, i, o, _, _ in sav._owner_records(body) if (g, i) == (2, 8))
        struct.pack_into('<I', body, off + 12, 0x8002002c)
        before = bytes(body)
        with self.assertRaisesRegex(sav.SavError, 'ambiguous'):
            save.swap_worn_pair('rings')
        self.assertEqual(body, before)
        self.assertEqual(save.describe()['pair_swaps'], [])

    def test_cli_reproduces_native_both_zero_ring_control(self):
        proof = json.loads((ROOT / 'tests/fixtures/slot2_ring_ap.json').read_bytes())
        work = assert_writable_target(resolve_host_path('runtime_work'))
        args = ['save_editor', '--source', str(BASE / 'slot2.sav'), '--xp', '15300',
                '--move-item', '1', '29', '236', '--zero-worn-mod', '7', '0',
                '--zero-worn-mod', '7', '1', '--install', '10']
        with tempfile.TemporaryDirectory(dir=work) as tmp, patch.object(
                save_editor, 'resolve_host_path', return_value=Path(tmp)), patch.object(
                sys, 'argv', args), patch('builtins.print'):
            directory = Path(tmp) / 'Saves'
            directory.mkdir()
            save_editor.main()
            data = (directory / 'slot10.sav').read_bytes()
            marker = json.loads((directory / 'slot10.experimental.json').read_bytes())
            self.assertEqual(hashlib.sha256(data).hexdigest(), proof['loads'][3]['sha256'])
            self.assertEqual(marker['xp'], 15300)
            self.assertEqual(marker['worn_changes'], proof['loads'][3]['zeroed'])

    def test_generated_ring215_rows_match_native_inputs(self):
        proof = json.loads((ROOT / 'tests/fixtures/slot2_ring215_generated.json').read_bytes())
        for case in proof['cases']:
            save = save_editor.NativeSave((BASE / 'slot2.sav').read_bytes())
            save.set_sheet_dword(8, 15300)
            row = 0 if case['zeroed']['effect'] == 7 else 1
            save.zero_worn_mod_amounts(target=(1, row))
            self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), case['input_sha256'])

    def test_generated_bracelet6_rows_match_native_inputs(self):
        proof = json.loads((ROOT / 'tests/fixtures/slot2_bracelet6_generated.json').read_bytes())
        for row, case in enumerate(proof['cases']):
            save = save_editor.NativeSave((BASE / 'slot2.sav').read_bytes())
            save.set_sheet_dword(8, 15300)
            save.zero_worn_mod_amounts(target=(2, row))
            self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), case['input_sha256'])

    def test_generated_clothing_rows_match_native_inputs(self):
        proof = json.loads((ROOT / 'tests/fixtures/slot1_clothing_generated.json').read_bytes())
        for case in proof['cases']:
            save = save_editor.NativeSave((BASE / 'slot1.sav').read_bytes())
            ordinal = {297: 6, 381: 7}[case['item']]
            save.zero_worn_mod_amounts(target=(ordinal, case['row']))
            self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), case['input_sha256'])

    def test_nonattribute_rows_match_native_inputs(self):
        proof = json.loads((ROOT / 'tests/fixtures/nonattr_effects.json').read_bytes())
        for case in proof['cases']:
            save = save_editor.NativeSave((BASE / 'slot1.sav').read_bytes())
            save.zero_worn_mod_amounts(target=(case['item'] and {265: 0, 155: 3, 702: 4}[case['item']], case['row']))
            self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), case['input_sha256'])

    def test_accessory_transfers_match_loaded_native_inputs(self):
        proof = json.loads((ROOT / 'tests/fixtures/accessory_from_bag.json').read_bytes())
        low, below, threshold, bracelets = proof['loads']
        for trial in (low, below, threshold):
            save = save_editor.NativeSave((BASE / 'slot2.sav').read_bytes())
            save.set_sheet_dword(8, trial['xp'])
            save.move_item(1, 29, 236)
            self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), trial['sha256'])
            save.move_item(2, 7, 236)
            self.assertEqual(save.describe()['item_moves'][-1]['flags_after'], 0x8000002c)
        save = save_editor.NativeSave((BASE / 'slot3.sav').read_bytes())
        save.move_item(1, 29, 6)
        save.move_item(1, 54, 9)
        self.assertEqual(hashlib.sha256(save.rebuild()).hexdigest(), bracelets['sha256'])
        save.move_item(2, 4, 6)
        save.move_item(2, 4, 9)
        self.assertEqual([m['flags_after'] for m in save.describe()['item_moves']],
                         [0x4020c, 0x8000c, 0x20c, 0xc])

    def test_accessory_right_fallback_and_full_pair_refusal(self):
        save = save_editor.NativeSave((BASE / 'slot2.sav').read_bytes())
        save.swap_worn_pair('rings')
        save.move_item(1, 29, 236)
        self.assertEqual(save.describe()['item_moves'][0]['flags_after'], 0x8002002c)
        # Model a third ring while both cells are occupied.
        body = memoryview(save._world)[save._life_offset - sav.HERO_ROOT_LIFE_OFFSET:]
        off = next(o for g, i, o, _, _ in sav._owner_records(body) if (g, i) == (1, 0))
        struct.pack_into('<II', body, off + 8, 17, 0x2c)
        struct.pack_into('<I', body, off + 168, 236)
        before = bytes(body)
        with self.assertRaisesRegex(sav.SavError, 'both paired cells are occupied'):
            save.move_item(1, 0, 236)
        self.assertEqual(body, before)
        self.assertEqual(len(save.describe()['item_moves']), 1)

    def test_manual_equip_order_and_lossless_record_moves(self):
        raw = (BASE / 'slot1.sav').read_bytes()
        save = save_editor.NativeSave(raw)
        native = json.loads((ROOT / 'tests/fixtures/slot1_manual_equip.json').read_bytes())

        def records(data):
            _, body = sav.load_hero(sav.load_world(data)[1])
            return [[body[item:extras + count * 20]
                     for group, _, item, extras, count in sav._owner_records(body)
                     if group == owner] for owner in (1, 2)]

        bag, worn = records(raw)
        save.move_item(2, 6, 297)
        save.move_item(2, 6, 381)
        remaining = worn[:6] + worn[8:]
        proof = json.loads((ROOT / 'tests/fixtures/slot1_editor_flags.json').read_bytes())
        removed = []
        for record, flags in zip(worn[6:8], reversed(proof['flags']), strict=True):
            self.assertEqual(struct.unpack_from('<I', record, 12)[0], flags['after'])
            removed.append(record[:12] + struct.pack('<I', flags['before']) + record[16:])
        self.assertEqual(records(save.rebuild()), [bag + removed, remaining])
        save.move_item(1, 125, 381)
        save.move_item(1, 124, 297)
        rebuilt = save.rebuild()
        self.assertEqual(records(rebuilt), [bag, remaining + worn[6:8][::-1]])
        self.assertEqual([it.item_reference for it in sav.load_hero_worn(
            sav.load_world(rebuilt)[1])], native['worn_refs'])
        self.assertEqual(tail(rebuilt), tail(raw))
        self.assertEqual([m['appended_index'] for m in save.describe()['item_moves']],
                         [124, 125, 8, 9])

    def test_occupied_clothing_cell_refuses_before_mutation(self):
        save = save_editor.NativeSave((BASE / 'slot1.sav').read_bytes())
        save.move_item(2, 6, 297)
        # Model a second occupant in the saved flag word.
        start = save._life_offset - sav.HERO_ROOT_LIFE_OFFSET
        body = memoryview(save._world)[start:]
        first = next(off for g, _, off, _, _ in sav._owner_records(body) if g == 2)
        struct.pack_into('<I', body, first + 12, 0x100000)
        before = bytes(body)
        with self.assertRaisesRegex(sav.SavError, 'already occupied'):
            save.move_item(1, 124, 297)
        self.assertEqual(body, before)
        self.assertEqual(len(save.describe()['item_moves']), 1)

    def test_move_refusals_preserve_world_and_log(self):
        save = save_editor.NativeSave((BASE / 'slot1.sav').read_bytes())
        for args in ((2, 6, 381), (2, 10, 297), (0, 0, 297), (True, 0, 297)):
            with self.assertRaises(sav.SavError):
                save.move_item(*args)
        self.assertEqual(save.describe()['item_moves'], [])
        struct.pack_into('<I', save._world, 889043, 0xffffffff)
        before = bytes(save._world)
        with self.assertRaisesRegex(sav.SavError, 'extras exceed'):
            save.move_item(2, 6, 297)
        self.assertEqual(save._world, before)
        self.assertEqual(save.describe()['item_moves'], [])

    def test_invalid_or_truncated_worn_target_is_atomic(self):
        raw = (BASE / 'slot1.sav').read_bytes()
        save = save_editor.NativeSave(raw)
        for target in ((5, 0), (1, 6), (-1, 0), (True, 0)):
            with self.assertRaises(sav.SavError):
                save.zero_worn_mod_amounts(target=target)
        struct.pack_into('<I', save._world, 889043, 0xffffffff)
        before = bytes(save._world)
        with self.assertRaisesRegex(sav.SavError, 'extras exceed'):
            save.zero_worn_mod_amounts(target=(0, 0))
        self.assertEqual(save._world, before)
        self.assertEqual(save.describe()['worn_changes'], [])

    def test_reject_bad_stream_checksum_slack_and_truncation(self):
        end = len(self.raw) - len(tail(self.raw))
        bad = bytearray(self.raw)
        bad[end - 1] ^= 1
        slack = bytearray(self.raw)
        slack.insert(end, 0)
        struct.pack_into('<I', slack, 108, end - 112 + 1)
        for data in (bad, slack, self.raw[:108], self.raw[:-1], self.raw + b'x'):
            with self.assertRaises(sav.SavError):
                save_editor.NativeSave(bytes(data))

    def test_embedded_hero_marker_not_a_chunk(self):
        world = bytearray(sav.load_world(self.raw)[1])
        hero = world.index(b'BT_HERO ')
        world[hero:hero + 8] = b'BT_OTHER'
        struct.pack_into('<8sI', world, hero + 12, b'BT_HERO ', len(world) - hero - 24)
        stream = zlib.compress(world)
        raw = self.raw[:104] + struct.pack('<II', len(world), len(stream)) + stream + tail(self.raw)
        with self.assertRaisesRegex(sav.SavError, 'top-level BT_HERO'):
            save_editor.NativeSave(raw)

    def test_install_exclusive_marked_copy(self):
        save = save_editor.NativeSave(self.raw)
        save.life = 3
        work = assert_writable_target(resolve_host_path('runtime_work'))
        with tempfile.TemporaryDirectory(dir=work) as tmp, patch.object(
                save_editor, 'resolve_host_path', return_value=Path(tmp)):
            directory = Path(tmp) / 'Saves'
            directory.mkdir()
            path = directory / 'slot10.sav'
            save.install(10)
            with self.assertRaises(sav.SavError):
                save.install(10)
            blob = path.read_bytes()
            doc = json.loads(path.with_suffix('.experimental.json').read_text())
            self.assertTrue(doc['experimental'])
            self.assertEqual(doc['sha256'], hashlib.sha256(blob).hexdigest())
            self.assertEqual(doc['source_sha256'], hashlib.sha256(self.raw).hexdigest())
            self.assertEqual(save_editor.NativeSave(blob).life, 3)


if __name__ == '__main__':
    unittest.main(verbosity=2)
