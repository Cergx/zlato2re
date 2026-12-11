"""Offline port checks: first-pass merchant generation (explicit RNG state)."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.merchant_generation import (  # noqa: E402
    ItemTemplate, MsvcRand, SpecialTemplate, chance_roll, f32,
    filtered_candidate_pool, generate_first_pass, generate_stock,
    generate_stock_from_inv, parse_itemclass_specials,
    parse_special_templates, qty_roll, stock_params_from_header)


class ScriptedRand:
    """rand() source with scripted values; overdraw raises IndexError."""

    def __init__(self, values):
        self.values = list(values)
        self.draws = 0

    def rand(self):
        self.draws += 1
        return self.values.pop(0)


def row(tech='AXE_2_1_1', nums=(1, 10, 50, 1, 3)):
    return {'id': tech, 'nums': list(nums)}


PLAIN = {'AXE_2_1_1': ItemTemplate(cap=None, flags=0)}

# .itm hdr0 (save 'kind') -> scr itemclass name, EXE registry-traced
# (0x420208: explicit id pushes for 26 T_* names 0..25; scr sections
# exist for the 15 weapon/armour/jewellery names only).
HDR0_CLASS = {
    0: 'T_SWORD', 1: 'T_AXE', 2: 'T_SPEAR', 3: 'T_BOW', 4: 'T_CROSSBOW',
    5: 'T_HANDGUNS', 6: 'T_CROSIER', 7: 'T_MACE', 11: 'T_HELM',
    12: 'T_ARMOUR', 13: 'T_SHIELD', 14: 'T_ELBARMS', 15: 'T_BRACELET',
    16: 'T_AMULET', 17: 'T_RING',
}


class MerchantGenerationTest(unittest.TestCase):
    def test_rand_core_seed1_sequence(self):
        rng = MsvcRand(1)
        self.assertEqual([rng.rand() for _ in range(5)],
                         [41, 18467, 6334, 26500, 19169])
        self.assertEqual(rng.draws, 5)
        one = MsvcRand(1)
        one.rand()
        self.assertEqual(one.state, 2745024)

    def test_chance_fast_paths_no_draw(self):
        rng = ScriptedRand([])
        self.assertFalse(chance_roll(rng, 0.0))
        self.assertEqual(rng.draws, 0)
        self.assertTrue(chance_roll(rng, 1.5))
        self.assertEqual(rng.draws, 0)
        rng = ScriptedRand([32767])
        self.assertTrue(chance_roll(rng, 1.0))  # thr == 1 still draws
        self.assertEqual(rng.draws, 1)

    def test_chance_threshold_strict(self):
        self.assertTrue(chance_roll(ScriptedRand([0]), 0.5))
        self.assertFalse(chance_roll(ScriptedRand([32767]), 0.5))

    def test_qty_roll_formula(self):
        self.assertEqual(qty_roll(ScriptedRand([0]), 1, 3), 1)
        self.assertEqual(qty_roll(ScriptedRand([32767]), 1, 3), 3)
        self.assertEqual(qty_roll(ScriptedRand([16384]), 1, 3), 2)
        rng = ScriptedRand([])
        self.assertEqual(qty_roll(rng, 5, 5), 5)
        self.assertEqual(rng.draws, 0)

    def test_level_filter_bounds_no_draws(self):
        rng = ScriptedRand([])
        self.assertEqual(generate_first_pass([row()], 0, rng, PLAIN), [])
        self.assertEqual(rng.draws, 0)
        rng = ScriptedRand([])
        self.assertEqual(
            generate_first_pass([row()], 11, rng, PLAIN, level_offset=0.5), [])
        self.assertEqual(rng.draws, 0)
        rng = ScriptedRand([0, 0])
        out = generate_first_pass([row()], 10, rng, PLAIN, level_offset=0.5)
        self.assertEqual([(o.amount, o.mod_attempts) for o in out], [(1, 0)])
        self.assertEqual(rng.draws, 2)

    def test_chance_fail_consumes_one_draw(self):
        rng = ScriptedRand([32767])
        self.assertEqual(generate_first_pass([row()], 5, rng, PLAIN), [])
        self.assertEqual(rng.draws, 1)

    def test_qty_zero_no_spawn(self):
        rng = ScriptedRand([0])
        out = generate_first_pass(
            [row(nums=(1, 10, 100, 0, 0))], 5, rng, PLAIN)
        self.assertEqual(out, [])
        self.assertEqual(rng.draws, 1)

    def test_mods_plain_branch(self):
        templates = {'AXE_2_1_1': ItemTemplate(cap=None, flags=4)}
        r = row(nums=(1, 10, 100, 1, 1))
        rng = ScriptedRand([0, 0, 0, 0])
        out = generate_first_pass([r], 5, rng, templates)
        self.assertEqual([(o.mod_attempts, o.mods_unresolved) for o in out],
                         [(3, True)])
        self.assertEqual(rng.draws, 4)  # chance 0.45/0.30/0.15 all pass
        rng = ScriptedRand([0, 32767])
        out = generate_first_pass([r], 5, rng, templates)
        self.assertEqual(out[0].mod_attempts, 0)
        self.assertEqual(rng.draws, 2)  # first mod roll 0.45 fails
        rng = ScriptedRand([0, 0, 32767])
        out = generate_first_pass([r], 5, rng, templates)
        self.assertEqual(out[0].mod_attempts, 1)
        self.assertEqual(rng.draws, 3)  # second roll 0.30 fails

    def test_mods_0x40_branch(self):
        templates = {'AXE_2_1_1': ItemTemplate(cap=None, flags=4 | 0x40)}
        r = row(nums=(1, 10, 100, 1, 1))
        rng = ScriptedRand([0] * 10)
        out = generate_first_pass([r], 5, rng, templates)
        self.assertEqual(out[0].mod_attempts, 9)
        self.assertEqual(rng.draws, 10)  # chance + 9 mod rolls (0.09..0.01)
        rng = ScriptedRand([0, 32767])
        out = generate_first_pass([r], 5, rng, templates)
        self.assertEqual(out[0].mod_attempts, 0)
        self.assertEqual(rng.draws, 2)

    def test_mods_skipped_existing_field(self):
        templates = {'AXE_2_1_1': ItemTemplate(
            cap=None, flags=4, existing_mod_field=1)}
        rng = ScriptedRand([0])
        out = generate_first_pass(
            [row(nums=(1, 10, 100, 1, 1))], 5, rng, templates)
        self.assertEqual(out[0].mod_attempts, 0)
        self.assertEqual(rng.draws, 1)

    def test_amount_above_one_skips_mods(self):
        templates = {'AXE_2_1_1': ItemTemplate(cap=None, flags=4)}
        rng = ScriptedRand([0, 32767])  # chance pass, qty -> 3
        out = generate_first_pass([row()], 5, rng, templates)
        self.assertEqual([(o.amount, o.mod_attempts) for o in out], [(3, 0)])
        self.assertEqual(rng.draws, 2)

    def test_cap_splits_amount(self):
        templates = {'AXE_2_1_1': ItemTemplate(cap=2, flags=0)}
        rng = ScriptedRand([0])
        out = generate_first_pass(
            [row(nums=(1, 10, 100, 3, 3))], 5, rng, templates)
        self.assertEqual([o.amount for o in out], [2, 1])
        self.assertEqual(rng.draws, 1)

    def test_explicit_state_determinism(self):
        first = MsvcRand(1)
        out1 = generate_first_pass([row()], 5, first, PLAIN)
        self.assertEqual([(o.tech, o.amount) for o in out1],
                         [('AXE_2_1_1', 2)])
        self.assertEqual(first.draws, 2)
        self.assertEqual(first.state, 3357800067)
        second = MsvcRand(1)
        out2 = generate_first_pass([row()], 5, second, PLAIN)
        self.assertEqual(out1, out2)

    def test_real_inv008_axe_row_shape(self):
        from automation.host_paths import resolve_host_path
        from replay.inv_reader import parse_inv
        from replay.pak_reader import Pak
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        sp = Pak(os.path.join(base, 'scripts.pak'))
        parsed = parse_inv(sp.read('scripts\\inventory\\inv008_weapon_trader.inv'))
        axes = [r for r in parsed['items'] if r['id'] == 'AXE_2_1_1']
        self.assertEqual(len(axes), 1)
        self.assertEqual(axes[0]['nums'], [1, 10, 50, 1, 3])
        rng = ScriptedRand([0, 0])
        out = generate_first_pass(axes, 10, rng, PLAIN)
        self.assertEqual([(o.amount, o.condition) for o in out], [(1, 100)])

    def test_generate_stock_roll_order_across_passes(self):
        templates = {
            'AXE_2_1_1': ItemTemplate(cap=None, flags=0),
            'ZERO_1': ItemTemplate(cap=None, flags=4),
        }
        rows = [row(nums=(1, 10, 100, 1, 3)),
                row('ZERO_1', nums=(1, 10, 0, 2, 4))]
        # Draws in order: prologue thr=0.5 r=0; pass1 AXE chance100 r=0,
        # qty r=32767 -> 3; pass1 ZERO thr=0 fails with no draw;
        # pass2 AXE thr=(100*0.01)/50=0.02 r=32767 fails;
        # pass2 ZERO chance==0 spawns, qty=qty_roll(ceil_trunc(2/3),
        # ceil_trunc(4/3)) = qty_roll(1, 2) r=0 -> 1, then mod roll
        # thr=0.45 r=32767 fails (amount==1, flags&4).
        rng = ScriptedRand([0, 0, 32767, 32767, 0, 32767])
        out = generate_stock(rows, 5, rng, templates, entry_threshold=0.5,
                             entry_bypass=True, pass2_chance_divisor=50.0,
                             pass2_qty_divisor=3.0)
        self.assertEqual([(o.tech, o.amount, o.mod_attempts) for o in out],
                         [('AXE_2_1_1', 3, 0), ('ZERO_1', 1, 0)])
        self.assertEqual(rng.draws, 6)
        self.assertEqual(rng.values, [])
        # Failing entry roll without bypass aborts before both passes.
        rng = ScriptedRand([32767])
        out = generate_stock(rows, 5, rng, templates, entry_threshold=0.5,
                             entry_bypass=False, pass2_chance_divisor=50.0,
                             pass2_qty_divisor=3.0)
        self.assertEqual(out, [])
        self.assertEqual(rng.draws, 1)

    def test_inv008_header_params_and_roll_order(self):
        from automation.host_paths import resolve_host_path
        from replay.inv_reader import parse_inv
        from replay.pak_reader import Pak
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        sp = Pak(os.path.join(base, 'scripts.pak'))
        parsed = parse_inv(
            sp.read('scripts\\inventory\\inv008_weapon_trader.inv'))
        params = stock_params_from_header(parsed['header'])
        self.assertEqual(
            (params.entry_threshold, params.pass2_chance_divisor,
             params.pass2_qty_divisor, params.level_offset),
            (0.75, 50.0, 3.0, 0.0))
        axes = [r for r in parsed['items'] if r['id'] == 'AXE_2_1_1']
        self.assertEqual(len(axes), 1)
        single = {'header': parsed['header'], 'items': axes}
        templates = {'AXE_2_1_1': ItemTemplate(cap=None, flags=516)}
        # prologue thr=0.75 r=0 pass; pass1 chance thr=0.5 r=0 pass;
        # qty_roll(1,3) r=32767 -> 3; pass2 thr=(50*0.01)/50=0.01 fails.
        rng = ScriptedRand([0, 0, 32767, 32767])
        out = generate_stock_from_inv(single, 10, rng, templates)
        self.assertEqual([(o.tech, o.amount, o.mod_attempts) for o in out],
                         [('AXE_2_1_1', 3, 0)])
        self.assertEqual(rng.draws, 4)
        self.assertEqual(rng.values, [])

    def test_mod_special_selection_removal_draws(self):
        def special(scale):
            return SpecialTemplate(
                tier_present=(True, False, False), tier_flags=(64, 0, 0),
                tier_scale=(scale, 0.0, 0.0), amount_modes=(1, 0, 0),
                amount_factors=(1.0, 0.0, 0.0),
                range_present=(True, False, False))
        templates = {
            'AXE_2_1_1': ItemTemplate(
                cap=None, flags=4,
                special_candidates=(9, 36, 51, 77),
                valid_specials=frozenset({9, 36, 51, 77, 12}),
                special_templates={36: special(0.2), 51: special(0.45)}),
            'PLAIN_1': ItemTemplate(cap=None, flags=0),
        }
        rows = [row(nums=(1, 10, 100, 1, 1)),
                row('PLAIN_1', nums=(1, 10, 100, 1, 1))]
        # chance100 r=0; mod rolls 0.45 r=0, 0.30 r=0, 0.15 r=32767 fail
        # -> attempts=2. Removals qty_roll(0,3) r=0 (drop 9),
        # qty_roll(0,2) r=32767 (drop 77) -> kept (36, 51).
        # Rec36: tier/range/amount rolls are qty_roll(x, x) no-draws;
        # adj qty_roll(0,1) r=32767 -> amount 2. Rec51: amount
        # qty_roll(1,2) r=0 -> 1, adj qty_roll(0,1) r=0 -> 1.
        # First roll after the records is PLAIN_1's chance r=0.
        rng = ScriptedRand([0, 0, 0, 32767, 0, 32767, 32767, 0, 0, 0])
        out = generate_first_pass(rows, 5, rng, templates)
        self.assertEqual(out[0].specials, (36, 51))
        self.assertEqual(out[0].mod_attempts, 2)
        self.assertEqual(out[0].mod_records,
                         ((36, 2, 65, 0, 0), (51, 1, 65, 0, 0)))
        self.assertFalse(out[0].mods_unresolved)
        self.assertEqual(out[1].tech, 'PLAIN_1')
        self.assertEqual(out[1].amount, 1)
        self.assertEqual(rng.draws, 10)
        self.assertEqual(rng.values, [])

    def test_special_templates_scr_and_capture_records(self):
        from automation.host_paths import resolve_host_path
        from replay.pak_reader import Pak
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        sp = Pak(os.path.join(base, 'scripts.pak'))
        source = sp.read(
            'scripts\\item_class_specials\\specials.scr').decode('cp1251')
        templates = parse_special_templates(source)
        t9 = templates[9]
        self.assertEqual(t9.tier_present, (True, False, False))
        self.assertEqual(t9.tier_flags, (0x40, 0x80, 0x100))
        self.assertEqual(t9.tier_scale, (1.0, 1.0, 1.0))
        self.assertEqual(t9.range_present, (True, False, False))
        self.assertEqual(t9.amount_modes, (1, 2, 4))
        self.assertEqual(t9.amount_factors, (f32(0.025),) * 3)
        t36 = templates[36]
        self.assertEqual(t36.range_present, (True, False, False))
        self.assertEqual(t36.amount_factors, (f32(0.2),) * 3)
        classes = parse_itemclass_specials(source)
        self.assertEqual(classes['T_AXE'][:3], (0, 1, 2))
        self.assertIn(9, classes['T_AXE'])
        self.assertIn(36, classes['T_AXE'])
        item_templates = {'AXE_2_1_1': ItemTemplate(
            cap=None, flags=4, special_candidates=(9, 36),
            valid_specials=frozenset(classes['T_AXE']),
            special_templates={9: t9, 36: t36})}
        # chance100 r=0; mods 0.45/0.30 pass, 0.15 fail -> attempts=2,
        # no removals. Rec9 adj qty_roll(0,1) r=32767 -> amount 2.
        # Rec36: only PERMANENT present, adj qty_roll(0,1) r=0 -> 1.
        rng = ScriptedRand([0, 0, 0, 32767, 32767, 0])
        out = generate_first_pass(
            [row(nums=(1, 10, 100, 1, 1))], 5, rng, item_templates)
        self.assertEqual(out[0].mod_records,
                         ((9, 2, 65, 0, 0), (36, 1, 65, 0, 0)))
        self.assertFalse(out[0].mods_unresolved)
        self.assertEqual(rng.draws, 6)
        self.assertEqual(rng.values, [])

    def test_inv008_default_candidates_fixed_state(self):
        from automation.host_paths import resolve_host_path
        from replay.inv_reader import parse_inv
        from replay.pak_reader import Pak
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        sp = Pak(os.path.join(base, 'scripts.pak'))
        raw = sp.read(
            'scripts\\inventory\\inv008_weapon_trader.inv').decode('cp1251')
        # Explicit-directive branch: no inv resource carries `special`
        # lines (all 238 packaged .inv files scanned offline).
        self.assertEqual(
            [l for l in raw.splitlines()
             if l.strip().casefold().startswith('special')], [])
        parsed = parse_inv(raw.encode('cp1251'))
        source = sp.read(
            'scripts\\item_class_specials\\specials.scr').decode('cp1251')
        templates = parse_special_templates(source)
        classes = parse_itemclass_specials(source)
        pool = filtered_candidate_pool(templates, classes['T_AXE'])
        self.assertEqual(
            pool, tuple(i for i in range(58) if i in set(classes['T_AXE'])))
        self.assertEqual(list(pool), sorted(pool))
        self.assertEqual(len(pool), 29)
        idx = [i for i, r in enumerate(parsed['items'])
               if r['id'] == 'AXE_2_1_1'][0]
        axe = parsed['items'][idx]
        nxt = parsed['items'][idx + 1]
        self.assertEqual(nxt['id'], 'AXE_2_2_1')
        rng = MsvcRand(3)
        out = generate_stock_from_inv(
            {'header': parsed['header'], 'items': [axe]}, 10, rng,
            {'AXE_2_1_1': ItemTemplate(cap=None, flags=516)},
            special_data=(templates, classes))
        self.assertEqual(out[0].specials, (27, 38))
        self.assertEqual(out[0].mod_records,
                         ((27, 2, 65, 0, 0), (38, 2, 65, 0, 0)))
        self.assertFalse(out[0].mods_unresolved)
        # Selection preserves ascending pool order.
        positions = [pool.index(s) for s in out[0].specials]
        self.assertEqual(positions, sorted(positions))
        # Fixed RNG state before the next row.
        self.assertEqual(rng.state, 1951609278)
        self.assertEqual(rng.draws, 37)
        out2 = generate_stock_from_inv(
            {'header': parsed['header'], 'items': [nxt]}, 10, rng,
            {nxt['id']: ItemTemplate(cap=None, flags=0)},
            special_data=(templates, classes))
        self.assertEqual(out2, [])
        self.assertEqual(rng.state, 3979134027)
        self.assertEqual(rng.draws, 40)

    def test_inv008_full_stock_regression(self):
        """Full inv008 run as regression. Per-tech kind comes from the
        .itm hdr0 index (save 'kind' field; native [item+8] passed to
        the manager filter): EXE registry at 0x420208 assigns explicit
        ids to 26 T_* names (scr has sections for 15; hdr0 8/9/10 ammo
        and >=18 money/material/etc. have no scr class).
        Remaining gaps: cap=hdr2 is a
        hypothesis (61/70 slot8 records sit exactly at hdr2, the rest
        below — not instruction-traced); the per-item candidate clone
        is modelled by the kind pool. level=10 and MsvcRand(3) are
        chosen control inputs, not native entry values."""
        from automation.host_paths import resolve_host_path
        from replay.inv_reader import parse_inv
        from replay.item_catalog import parse_tag4_item_record
        from replay.item_labels import load_item_labels
        from replay.pak_reader import Pak
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        sp = Pak(os.path.join(base, 'scripts.pak'))
        items_pak = Pak(os.path.join(base, 'items.pak'))
        parsed = parse_inv(
            sp.read('scripts\\inventory\\inv008_weapon_trader.inv'))
        self.assertEqual(len(parsed['items']), 582)
        source = sp.read(
            'scripts\\item_class_specials\\specials.scr').decode('cp1251')
        special_data = (parse_special_templates(source),
                        parse_itemclass_specials(source))
        tech_to_uid = {}
        for uid, v in load_item_labels().items():
            tech_to_uid.setdefault(v['tech'], []).append(uid)
        templates = {}
        for item in parsed['items']:
            tech = item['id']
            if tech in templates:
                continue
            uids = tech_to_uid[tech]
            self.assertEqual(len(uids), 1)
            h0, h1, h2 = parse_tag4_item_record(
                items_pak.read('items\\data\\%d.itm' % uids[0])
            )['unresolved_header']
            # flags = hdr1 & ~0x80 (join-exact 70/70); cap = hdr2 (hypothesis).
            templates[tech] = ItemTemplate(
                cap=h2, flags=h1 & ~0x80,
                itemclass=HDR0_CLASS.get(h0, ''))
        self.assertEqual(len(templates), 568)
        runs = []
        for _ in range(2):
            rng = MsvcRand(3)
            out = generate_stock_from_inv(
                parsed, 10, rng, templates, special_data=special_data)
            runs.append((out, rng.state, rng.draws))
        self.assertEqual(runs[0], runs[1])
        out, state, draws = runs[0]
        self.assertEqual(len(out), 138)
        self.assertEqual(draws, 2361)
        self.assertEqual(state, 2761097202)
        self.assertEqual((out[0].tech, out[0].amount), ('MON_1_0_1', 642))
        self.assertEqual((out[-1].tech, out[-1].amount), ('RCP_1_0_227', 1))
        self.assertTrue(all(not o.mods_unresolved for o in out))
        modded = [o for o in out if o.mod_records]
        self.assertEqual(len(modded), 44)
        self.assertEqual(modded[0].tech, 'AXE_1_02_1')
        self.assertEqual(modded[0].mod_records, ((8, 1, 65, 0, 0),))

    def test_per_kind_controls_axe_money_material(self):
        from automation.host_paths import resolve_host_path
        from replay.inv_reader import parse_inv
        from replay.item_catalog import parse_tag4_item_record
        from replay.item_labels import load_item_labels
        from replay.pak_reader import Pak
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        sp = Pak(os.path.join(base, 'scripts.pak'))
        items_pak = Pak(os.path.join(base, 'items.pak'))
        parsed = parse_inv(
            sp.read('scripts\\inventory\\inv008_weapon_trader.inv'))
        source = sp.read(
            'scripts\\item_class_specials\\specials.scr').decode('cp1251')
        special_data = (parse_special_templates(source),
                        parse_itemclass_specials(source))
        tech_to_uid = {}
        for uid, v in load_item_labels().items():
            tech_to_uid.setdefault(v['tech'], []).append(uid)

        def resource_template(tech):
            uid = tech_to_uid[tech][0]
            h0, h1, h2 = parse_tag4_item_record(
                items_pak.read('items\\data\\%d.itm' % uid)
            )['unresolved_header']
            return ItemTemplate(cap=h2, flags=h1 & ~0x80,
                                itemclass=HDR0_CLASS.get(h0, ''))

        def single(tech):
            rowitem = [r for r in parsed['items'] if r['id'] == tech][0]
            rng = MsvcRand(3)
            out = generate_stock_from_inv(
                {'header': parsed['header'], 'items': [rowitem]}, 10, rng,
                {tech: resource_template(tech)},
                special_data=special_data)
            return out, rng

        out, rng = single('AXE_2_1_1')
        self.assertEqual(out[0].mod_records,
                         ((27, 2, 65, 0, 0), (38, 2, 65, 0, 0)))
        self.assertEqual((rng.draws, rng.state), (37, 1951609278))
        out, rng = single('MON_1_0_1')
        self.assertEqual(
            [(o.tech, o.amount, o.mod_records) for o in out],
            [('MON_1_0_1', 642, ())])
        self.assertEqual((rng.draws, rng.state), (4, 2743275959))
        out, rng = single('MAT_1_7_1')
        self.assertEqual(out, [])
        self.assertEqual((rng.draws, rng.state), (3, 2756632324))


if __name__ == '__main__':
    unittest.main()
