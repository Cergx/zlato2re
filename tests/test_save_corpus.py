"""Save-file corpus conformance as a suite regression.

slot1.sav walks 114 BT_PNAME records with zero residue; every slot's
world blob is BT_SCRN and every record payload is BT_PNAME with exact
decompressed lengths. Negative controls: truncated header, corrupt zlib,
and length-mismatch all raise SavError (the walk is not vacuous).
"""
import os
import struct
import sys
import unittest
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
SAVES = os.path.join(
    os.fspath(resolve_host_path('authoritative_zlato2', must_exist=True)),
    'Saves')
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from save_reader import SavError, load, load_hero_root_pools  # noqa: E402


def read_slot(n):
    with open(os.path.join(SAVES, 'slot%d.sav' % n), 'rb') as f:
        return f.read()


def wallet_world(groups, root_life=0):
    """Build the bounded BT_HERO prefix, root LIFE word, and inline groups."""
    body = bytearray(3 * 4 + 0x11c + 3 * 4 + 0x600)
    struct.pack_into('<i', body, 3 * 4 + 0x11c, root_life)
    for items in groups:
        body.extend(struct.pack('<I', items is not None))
        if items is None:
            continue
        body.extend(struct.pack('<I', len(items)))
        for item in items:
            if len(item) == 3:
                kind, amount, extras = item
                reference = 0
            else:
                kind, amount, extras, reference = item
            record = bytearray(0xc0)
            struct.pack_into('<I', record, 8, kind)
            struct.pack_into('<I', record, 0xa8, reference)
            struct.pack_into('<i', record, 0xb0, amount)
            body.extend(record)
            body.extend(struct.pack('<I', len(extras) // 0x14))
            body.extend(extras)
    return b'BT_HERO ' + struct.pack('<I', len(body)) + body


class TestSaveCorpus(unittest.TestCase):

    def test_load_time_wear_gate_relocation(self):
        """The load-time wear gate returns failing clothing to the pack.

        On the admitted RL_5 fixture nothing fails (the control). At sheet
        dword 1 = 7/8/9 the appended references and counts are the native
        menu-save groups: the explicit template constitution requirement
        (297: 13, 381: 12) against the displayed constitution 11/12/13.
        This is the GROUP check; the sheet-effect check (tail[10] +
        level//4) is a separate native gate pinned in
        test_dword8_two_native_checks.
        """
        from pathlib import Path
        from save_editor import NativeSave
        from save_reader import (load_hero_inventory, load_hero_wallet,
                                 load_hero_worn, load_world)
        fixture = (Path(_ROOT) / 'tests' / 'fixtures' / 'skirmish'
                   / 'rl5-viewer-slot1.sav')
        data = fixture.read_bytes()
        world = load_world(data)[1]
        wallet, worn = load_hero_inventory(world)
        self.assertEqual((len(worn), len(wallet.items)), (10, 124))
        self.assertEqual(load_hero_worn(world), worn)
        self.assertEqual(load_hero_wallet(world), wallet)
        native = {7: ([297, 381], 8, 126),
                  8: ([297], 9, 125),
                  9: ([], 10, 124)}
        for dword in (7, 8, 9):
            editor = NativeSave(data)
            editor.set_sheet_dword(1, dword)
            world2 = load_world(editor.rebuild())[1]
            wallet2, worn2 = load_hero_inventory(world2)
            refs, worn_count, bag_count = native[dword]
            self.assertEqual(len(worn2), worn_count, dword)
            self.assertEqual(len(wallet2.items), bag_count, dword)
            moved = [item.item_reference for item
                     in wallet2.items[len(wallet.items):]]
            self.assertEqual(moved, refs, dword)
            self.assertEqual(
                [item.item_reference for item in worn2],
                [item.item_reference for item in worn
                 if item.item_reference not in moved], dword)

    def test_dword8_two_native_checks(self):
        """The dword-8 load carries two different native wear checks.

        Sheet effects follow tail[10] + level//4: at displayed
        constitution 12 the frame applies 297's effect row (int 11) and
        not 381's (dex 20), and it is pixel-identical to the retained
        ac_con_remeasure con8 frame. The written save's groups follow the
        explicit constitution requirement: 297 in the backpack, 381 worn
        (9/125), reproduced on this input in Iteration2783 and in
        5516-slot16. The sources do not contradict each other once each is
        attributed to its own check; the trigger times inside load stay
        open (tests/fixtures/dword8_same_load_wear.json).
        """
        import json
        from pathlib import Path
        from save_reader import load_hero_worn_mods, load_world
        from hero_card import (_clothing_requirement, _displayed_con,
                               _gated_worn_mods, _group_gated_worn_mods,
                               _group_requirement)
        from hero_core import parse_hero_core
        from xp_level import xp_to_level
        root = Path(_ROOT)

        def fixture(name):
            return json.loads((root / 'tests' / 'fixtures' / name)
                              .read_text(encoding='utf-8'))

        world = load_world((root / 'tests' / 'fixtures' / 'skirmish'
                            / 'rl5-viewer-slot1.sav').read_bytes())[1]
        core = parse_hero_core(world)
        level = xp_to_level(core['xp'])
        worn = load_hero_worn_mods(world)
        stats8 = (core['stats'][0], 8) + tuple(core['stats'][2:])
        self.assertEqual(level, 20)
        self.assertEqual(len(worn), 10)
        self.assertEqual(_displayed_con(stats8, worn, 297), 12)
        self.assertEqual(_displayed_con(stats8, worn, 381), 12)
        self.assertEqual(_clothing_requirement(297), (True, 7))
        self.assertEqual(_clothing_requirement(381), (True, 8))
        self.assertEqual(_group_requirement(297), (1, 13))
        self.assertEqual(_group_requirement(381), (1, 12))
        # sheet-effect check at displayed 12: 381 fails, 297 passes
        self.assertEqual(sorted(_gated_worn_mods(worn, stats8, level)[1]),
                         [381])
        # group check at displayed 12: 297 fails, 381 passes
        self.assertEqual(sorted(_group_gated_worn_mods(worn, stats8)),
                         [297])
        # the retained con8 sheet frame is this exact load (pixel-equal)
        ac = fixture('ac_con_remeasure.json')
        point = [p for p in ac['worn_gating_threshold_points']
                 if p['displayed_con'] == 12][0]
        self.assertEqual((point['worn_297'], point['worn_381']),
                         (True, False))
        same = fixture('dword8_same_load_wear.json')
        self.assertEqual(point['frame_sha256'],
                         same['dword8']['sheet']['frame_sha256'])
        self.assertEqual(same['port_expectation']['effect_gate']
                         ['dword8_dropped'], [381])
        self.assertEqual(same['port_expectation']['group_gate']
                         ['dword8_dropped'], [297])
        self.assertEqual(same['dword8']['resave']['candidate_groups'],
                         {'297': 'backpack', '381': 'worn'})
        # the destination record is the group check, not a contradiction
        dest = fixture('slot1_equipment_destination.json')
        obs = [o for o in dest['observations'] if o['sheet_dword_1'] == 8][0]
        self.assertEqual(obs['appended_refs'], [297])
        self.assertEqual((obs['constitution'], obs['worn_count'],
                          obs['backpack_count']), (12, 9, 125))
        self.assertEqual(sorted(_group_gated_worn_mods(worn, stats8)),
                         obs['appended_refs'])
        # dword 9: both checks keep everything
        stats9 = (core['stats'][0], 9) + tuple(core['stats'][2:])
        self.assertEqual(sorted(_gated_worn_mods(worn, stats9, level)[1]),
                         [])
        self.assertEqual(sorted(_group_gated_worn_mods(worn, stats9)), [])
        # dword 7: both checks drop both records
        stats7 = (core['stats'][0], 7) + tuple(core['stats'][2:])
        self.assertEqual(sorted(_gated_worn_mods(worn, stats7, level)[1]),
                         [297, 381])
        self.assertEqual(sorted(_group_gated_worn_mods(worn, stats7)),
                         [297, 381])
        # the group check does not test attention: the native probe at
        # displayed attention 1 (below 297's 10) relocated nothing
        from hero_card import load_item_stats
        probe = same['attention_probe']
        self.assertLess(probe['sheet']['attention'],
                        load_item_stats(297)['requirements']['attention'])
        self.assertEqual(probe['resave']['candidate_groups'],
                         {'297': 'worn', '381': 'worn'})
        stats_probe = (core['stats'][0], 9, core['stats'][2], 0) + tuple(
            core['stats'][4:])
        self.assertEqual(_group_gated_worn_mods(worn, stats_probe), set())
        # ... but a weapon's dexterity requirement IS tested: at displayed
        # dexterity 2 the native save holds 702 in the backpack and the
        # clothing records stay worn
        self.assertEqual(_group_requirement(702), (2, 13))
        dex_probe = same['dexterity_probe']
        self.assertLess(dex_probe['sheet']['dexterity'], 13)
        self.assertEqual(dex_probe['resave']['candidate_groups'],
                         {'297': 'worn', '381': 'worn', '702': 'backpack',
                          '265': 'worn'})
        stats_dex = (core['stats'][0], 9, 0) + tuple(core['stats'][3:])
        self.assertEqual(sorted(_group_gated_worn_mods(worn, stats_dex)),
                         [702])
        # class 11 is gated too: 265 (constitution 9) is in the native
        # backpack at displayed constitution 3
        self.assertEqual(_group_requirement(265), (1, 9))
        con1 = same['class11_probe']
        self.assertEqual(con1['resave']['candidate_groups'],
                         {'265': 'backpack', '297': 'backpack',
                          '381': 'backpack', '702': 'worn'})
        stats_con1 = (core['stats'][0], 1) + tuple(core['stats'][2:])
        self.assertEqual(sorted(_group_gated_worn_mods(worn, stats_con1)),
                         [265, 297, 381])
        # class 3 tests dexterity and class 13 constitution (crafted worlds
        # live under runs/, so the fixture records the native outcomes)
        self.assertEqual(_group_requirement(713), (2, 5))
        self.assertEqual(_group_requirement(330), (1, 9))
        self.assertEqual(same['class3_probe']['resave']['candidate_groups'],
                         {'713': 'backpack', '919': 'backpack'})
        self.assertEqual(same['class13_probe']['resave']['candidate_groups'],
                         {'330': 'backpack', '380': 'backpack'})
        # class 5 tests attention; the worn ammo follows a relocated
        # header-3 weapon only (native totals, not only gated records)
        self.assertEqual(_group_requirement(742), (3, 10))
        probes = same['ammo_and_attention_probes']
        self.assertEqual(probes['c_attention']['resave']['candidate_groups'],
                         {'742': 'backpack', '918': 'backpack'})
        self.assertEqual(probes['a_919_alone']['resave']['candidate_groups'],
                         {'713': 'backpack', '919': 'worn'})
        synthetic = ((3, 713, ()), (10, 919, ()))
        low = (core['stats'][0], 7, 0) + tuple(core['stats'][3:])
        self.assertEqual(sorted(_group_gated_worn_mods(synthetic, low)),
                         [713, 919])
        high = (core['stats'][0], 7, 20) + tuple(core['stats'][3:])
        self.assertEqual(sorted(_group_gated_worn_mods(synthetic, high)), [])
        # ... and a worn header-8 companion follows a relocated header-5
        # record: event-bound (742 pre-bagged -> 918 stays worn, 2795)
        pair58 = ((5, 742, ()), (8, 918, ()))
        low_attention = (core['stats'][0], 7, 20, 0) + tuple(core['stats'][4:])
        self.assertEqual(sorted(_group_gated_worn_mods(pair58,
                                                       low_attention)),
                         [742, 918])
        high_attention = (core['stats'][0], 7, 20, 20) + tuple(
            core['stats'][4:])
        self.assertEqual(sorted(_group_gated_worn_mods(pair58,
                                                       high_attention)), [])

    def test_slot1_walks_114_with_zero_residue(self):
        buf = read_slot(1)
        self.assertEqual(len(buf), 615252)
        (magic, _world), recs = load(buf)
        self.assertEqual(magic, b'BT_SCRN')
        self.assertEqual(len(recs), 114)
        for _name, _a, p in recs:
            self.assertEqual(p[:8], b'BT_PNAME')

    def test_appended_junk_raises_residue(self):
        with self.assertRaises(SavError):
            load(read_slot(1) + b'JUNK')

    def test_hero_root_pools_match_live_observations(self):
        # LIFE/EP/AP dwords after the 0x11c block: slot1 80/50/38
        # (ENERGY 50, AP 38 match live HUD/drain), slot0/slot8 21/21/12.
        for slot, expected in ((0, (21, 21, 12)), (1, (80, 50, 38)),
                               (8, (21, 21, 12))):
            (_magic, world), _recs = load(read_slot(slot))
            self.assertEqual(load_hero_root_pools(world), expected,
                             'slot%d' % slot)

    def test_every_slot_world_is_btscrn(self):
        for n in range(7):
            (magic, _world), _recs = load(read_slot(n))
            self.assertEqual(magic, b'BT_SCRN', 'slot%d' % n)

    def test_truncated_header_raises(self):
        with self.assertRaises(SavError):
            load(read_slot(1)[:50])

    def test_corrupt_zlib_raises(self):
        buf = bytearray(read_slot(1))
        buf[0x70] ^= 0xFF
        with self.assertRaises(SavError):
            load(bytes(buf))

    def test_length_mismatch_raises(self):
        buf = bytearray(read_slot(1))
        struct.pack_into('<I', buf, 0x68, 999999)
        with self.assertRaises(SavError):
            load(bytes(buf))

    def test_configured_slot_browser_reports_verified_records(self):
        from save_browser import configured_save_slots

        slots = configured_save_slots()
        self.assertEqual([slot.number for slot in slots], list(range(10)))
        self.assertTrue(all(slot.file_name == 'slot%d.sav' % slot.number
                            for slot in slots))
        self.assertTrue(all(slot.world_tag == 'BT_SCRN' for slot in slots))
        self.assertEqual(slots[0].level_record_names, ('L1_3',))
        self.assertEqual(len(slots[1].level_record_names), 114)

    def test_info_area_key_reads_top_level_bt_info(self):
        from save_reader import load_info_area_key

        def lp(value):
            return struct.pack('<I', len(value)) + value

        def chunk(tag, body):
            return tag + struct.pack('<I', len(body)) + body

        body = (
            lp(b'Vertas') + struct.pack('<I', 0) + bytes(32)
            + lp('Храм'.encode('cp1251')) + lp(b'L1_3')
            + struct.pack('<I', 1) + bytes(8))
        world = (
            chunk(b'BT_SCRN ', b'opaque BT_INFO embedded marker')
            + chunk(b'BT_INFO ', body)
            + chunk(b'BT_VARS ', b''))
        self.assertEqual(load_info_area_key(world), 'L1_3')

    def test_info_area_key_rejects_malformed_or_ambiguous_chunks(self):
        from save_reader import load_info_area_key

        info = (
            struct.pack('<I', 1) + b'u' + struct.pack('<I', 0) + bytes(32)
            + struct.pack('<I', 1) + b'c'
            + struct.pack('<I', 2) + b'L1'
            + struct.pack('<I', 0) + bytes(8))
        chunk = lambda tag, body: (
            tag + struct.pack('<I', len(body)) + body)
        world = chunk(b'BT_INFO ', info)
        with self.assertRaises(SavError):
            load_info_area_key(world + b'BT_')
        with self.assertRaises(SavError):
            load_info_area_key(world + world)
        with self.assertRaises(SavError):
            load_info_area_key(chunk(b'BT_INFO ', info + b'x'))
        bad_ascii = bytearray(info)
        bad_ascii[4 + 1 + 4 + 32 + 4 + 1 + 4] = 0xFF
        with self.assertRaises(SavError):
            load_info_area_key(chunk(b'BT_INFO ', bytes(bad_ascii)))
        too_long = (
            info[:46] + struct.pack('<I', 0x105) + b'A' * 0x105
            + struct.pack('<I', 0) + bytes(8))
        with self.assertRaises(SavError):
            load_info_area_key(chunk(b'BT_INFO ', too_long))

    def test_each_saved_area_key_matches_a_per_level_record(self):
        from save_browser import configured_save_slots

        slots = configured_save_slots()
        self.assertEqual(
            [slot.saved_area_key for slot in slots],
            ['L1_3', 'RL_5', 'L106', 'L3_1', 'L1_2_10',
             'L1_1', 'L25_2', 'L1_3', 'L1_2', 'L1_3'])
        for slot in slots:
            self.assertIn(slot.saved_area_key, slot.level_record_names)

    def test_visited_records_and_saved_area_key_remain_distinct(self):
        from save_browser import configured_save_slots, visited_and_saved_area

        progress = visited_and_saved_area(configured_save_slots())
        by_number = {row.number: row for row in progress}
        self.assertEqual(by_number[0].visited_count, 1)
        self.assertEqual(by_number[0].saved_area_key, 'L1_3')
        self.assertEqual(by_number[8].visited_count, 2)
        # Slots 4/5 share visited counts but have distinct BT_INFO area keys.
        self.assertEqual(by_number[4].visited_count, 14)
        self.assertEqual(by_number[5].visited_count, 14)
        self.assertEqual(by_number[4].saved_area_key, 'L1_2_10')
        self.assertEqual(by_number[5].saved_area_key, 'L1_1')

    def test_saved_area_loads_into_explicit_port_only_movement(self):
        from host_data import pak_data_dir
        from input_play import load_saved_scene_for_port
        from pak_reader import Pak
        from save_browser import configured_save_slots
        from scene_render import _appearance_paks

        slots = {slot.number: slot for slot in configured_save_slots()}
        levels = Pak(os.path.join(pak_data_dir(), 'levels.pak'))
        scripts, persons = _appearance_paks()
        # This is an explicit port test point, not a saved/native coordinate.
        start = (108, 233)
        observed_keys = []
        for number, expected in ((1, 'RL_5'), (3, 'L3_1')):
            slot = slots[number]
            self.assertEqual(slot.saved_area_key, expected)
            self.assertIn(expected, slot.level_record_names)
            scene, player = load_saved_scene_for_port(
                slot, levels, start, scripts_pak=scripts,
                persons_pak=persons)
            self.assertEqual(scene.name, expected.lower())
            self.assertIsNotNone(scene.lightmap_bytes)
            self.assertIs(player.scene, scene)
            self.assertEqual((player.x, player.y), start)
            before = (player.x, player.y)
            player.step(1, 0)
            self.assertEqual((player.x, player.y), (before[0] + 12, before[1]))
            observed_keys.append(scene.name.casefold())
        self.assertEqual(observed_keys, ['rl_5', 'l3_1'])

        with self.assertRaises(ValueError):
            load_saved_scene_for_port(
                slots[1]._replace(level_record_names=()), levels, start,
                scripts_pak=scripts, persons_pak=persons)
        with self.assertRaises(ValueError):
            load_saved_scene_for_port(
                slots[1], levels, None,
                scripts_pak=scripts, persons_pak=persons)
        # L106 has a saved BT_PNAME row but no exact levels/lvl/l106.lvl.
        # Do not fuzzy-map it to an unrelated numeric level.
        with self.assertRaises(KeyError):
            load_saved_scene_for_port(
                slots[2], levels, start,
                scripts_pak=scripts, persons_pak=persons)


    def test_dialogue_checkpoints_share_across_travel(self):
        from save_browser import dialogue_checkpoints

        by_number = {row.number: row for row in dialogue_checkpoints()}
        # Slots 0/8/9: same dialogue checkpoint despite 1/2/1 visited.
        for number in (0, 8, 9):
            self.assertEqual(by_number[number].last_phrase, 15151.0)
            self.assertEqual(by_number[number].last_answer, 13699.0)
            self.assertEqual(by_number[number].kotar_povtor, 1.0)
        # alk is 0.0 in every slot; povtor reads 1/3/6.
        self.assertTrue(all(row.alk == 0.0 for row in by_number.values()))
        self.assertEqual(by_number[1].kotar_povtor, 6.0)
        # Slots 4/5: same visited set, different dialogue progress too.
        self.assertNotEqual(
            (by_number[4].last_phrase, by_number[4].last_answer),
            (by_number[5].last_phrase, by_number[5].last_answer))

    def test_hero_chunk_span_is_exact_in_every_slot(self):
        from save_reader import load_hero, load_world

        for number in range(10):
            _magic, world = load_world(read_slot(number))
            length, body = load_hero(world)
            self.assertEqual(len(body), length)
            self.assertTrue(world.endswith(body))
        _magic, world0 = load_world(read_slot(0))
        length0, _body0 = load_hero(world0)
        self.assertEqual(length0, 2404)


    def test_hero_root_current_life_from_native_and_signed_streams(self):
        from save_reader import load_hero_root_state, load_world

        _magic, world = load_world(read_slot(1))
        self.assertEqual(load_hero_root_state(world).current_life, 80)
        signed = load_hero_root_state(
            wallet_world((None, None, None), -17))
        self.assertEqual(signed.current_life, -17)

    def test_hero_root_current_life_rejects_truncated_field(self):
        from save_reader import load_hero_root_state

        body = bytes(3 * 4 + 0x11c + 3)
        world = b'BT_HERO ' + struct.pack('<I', len(body)) + body
        with self.assertRaises(SavError):
            load_hero_root_state(world)

    def test_wallet_and_worn_are_separate_and_skip_item_extras(self):
        # Raw groups: the synthetic world has no sheet stats, so the
        # load-time group gate (tested separately) would relocate the
        # weapon 702 and hide the structural split this test pins.
        from save_reader import (SavedWallet, SavedWalletItem,
                                 _load_hero_owner_items)

        extra = bytearray(0xc0 + 8)
        struct.pack_into('<I', extra, 8, 0x12)
        struct.pack_into('<i', extra, 0xb0, 900)
        world = wallet_world((
            [(0x12, 4000, b'')],
            [(0x12, 17, bytes(extra)), (0x19, 200, b''),
             (0x12, 23, b'')],
            [(4, 1, bytes(20), 702), (9, 50, b'', 922)]))
        wallet, worn = _load_hero_owner_items(world, (1, 2))
        self.assertEqual(wallet, (
            SavedWalletItem(0x12, 0, 17, 0, 0),
            SavedWalletItem(0x19, 0, 200, 0, 0),
            SavedWalletItem(0x12, 0, 23, 0, 0)))
        self.assertEqual(SavedWallet(wallet).money, 40)
        self.assertEqual(worn, (
            SavedWalletItem(4, 702, 1, 0, 0),
            SavedWalletItem(9, 922, 50, 0, 0)))

    def test_wallet_zero_for_absent_or_empty_owner(self):
        from save_reader import load_hero_wallet

        for group in (None, []):
            self.assertEqual(load_hero_wallet(
                wallet_world((None, group, None))).money, 0)

    def test_wallet_money_is_signed_wrapping_dword_sum(self):
        from save_reader import load_hero_wallet

        wallet = load_hero_wallet(wallet_world((
            None, [(0x12, 0x7fffffff, b''), (0x12, 2, b'')], None)))
        self.assertEqual(wallet.money, -0x7fffffff)
        wallet = load_hero_wallet(wallet_world((
            None, [(0x12, -12, b''), (0x12, 5, b'')], None)))
        self.assertEqual(wallet.money, -7)

    def test_reference_count_uses_item_a8_not_kind_and_wraps_signed(self):
        from save_reader import load_hero_wallet

        wallet = load_hero_wallet(wallet_world((
            None, [(0x12, 300, b'', 812), (0x19, 250, b'', 812),
                   (0x12, 90, b'', 1019)], None)))
        self.assertEqual(wallet.count_reference(812), 550)
        self.assertEqual(wallet.count_reference(1019), 90)
        self.assertEqual(wallet.count_reference(0x12), 0)
        self.assertEqual(wallet.money, 390)

        wrapped = load_hero_wallet(wallet_world((
            None, [(0x19, 0x7fffffff, b'', 812),
                   (0x19, 2, b'', 812)], None)))
        self.assertEqual(wrapped.count_reference(812), -0x7fffffff)

    def test_wallet_and_worn_reject_truncated_groups_and_overrunning_counts(self):
        from save_reader import load_hero_wallet, load_hero_worn

        prefix = 3 * 4 + 0x11c + 3 * 4 + 0x600
        valid = wallet_world((None, [(0x12, 17, b'')], None))
        bodies = [
            valid[12:12 + prefix - 1],
            valid[12:-1],
            valid[12:12 + prefix + 4] + struct.pack('<2I', 1, 0xffffffff),
            valid[12:12 + prefix + 12 + 0xc0]
            + struct.pack('<I', 0xffffffff)]
        for body in bodies:
            world = b'BT_HERO ' + struct.pack('<I', len(body)) + body
            for reader in (load_hero_wallet, load_hero_worn):
                with self.subTest(length=len(body), reader=reader.__name__):
                    with self.assertRaises(SavError):
                        reader(world)

    def test_wallet_reads_current_item_fields_not_saved_pointer_values(self):
        from save_reader import load_hero_wallet, load_world

        _magic, world = load_world(read_slot(0))
        wallet = load_hero_wallet(world)
        self.assertEqual([(item.kind, item.item_reference, item.amount)
                          for item in wallet.items],
                         [(0x12, 812, 1000), (0x19, 1019, 1)])
        self.assertEqual(wallet.money, 1000)
        self.assertEqual(wallet.count_reference(812), 1000)
        self.assertEqual(wallet.count_reference(1019), 1)



if __name__ == '__main__':
    unittest.main(verbosity=2)
