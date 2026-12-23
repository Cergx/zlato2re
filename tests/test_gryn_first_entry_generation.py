"""First-entry Gryn stock generation from a save without the L1_2 chunk.

Verifiable without the game: the RNG state at the loader's first roll
and the generated records are pinned exactly (level=10, MsvcRand(3)
are explicit control inputs, not native entry values). Draw 1 from
seed 3 is the prologue entry roll against threshold 0.75 (inv008
regenerate_chance 75): rand value 48 passes.
"""
import json
import subprocess
import sys
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import assert_writable_target, resolve_host_path  # noqa: E402
from replay.merchant_generation import MsvcRand, chance_roll  # noqa: E402
from replay.save_merchant import (  # noqa: E402
    SaveMerchantError, generated_seller_records, load_trade_snapshot,
    snapshot_from_generated)


def _save(name):
    return (Path(resolve_host_path('authoritative_zlato2'))
            / 'Saves' / name).read_bytes()


class GrynFirstEntryGenerationTest(unittest.TestCase):
    def test_first_roll_point_and_pinned_records(self):
        # Draw 1 = prologue entry roll (threshold 0.75); seed 3 -> 48, pass.
        self.assertEqual(MsvcRand(3).rand(), 48)
        self.assertTrue(chance_roll(MsvcRand(3), 0.75))
        rng = MsvcRand(3)
        records = generated_seller_records(
            _save('slot0.sav'), level=10, rng=rng, start_id=1000)
        self.assertEqual(len(records), 138)
        self.assertEqual(rng.draws, 2361)
        self.assertEqual(rng.state, 2761097202)
        self.assertEqual(records[0]['save_id'], 1000)
        self.assertEqual(records[-1]['save_id'], 1137)
        self.assertEqual(
            (records[0]['technical_name'], records[0]['amount'],
             records[0]['kind'], records[0]['effects']),
            ('MON_1_0_1', 642, 18, []))
        self.assertEqual(
            (records[-1]['technical_name'], records[-1]['amount']),
            ('RCP_1_0_227', 1))
        modded = [r for r in records if r['effects']]
        self.assertEqual(len(modded), 44)
        self.assertEqual(modded[0]['technical_name'], 'AXE_1_02_1')
        self.assertEqual(modded[0]['effects'],
                         [{'special_id': 8, 'amount': 1, 'flags': 65}])
        self.assertTrue(modded[0]['flags'] & 0x200)
        # Bit rule over all records (slot8 join: 31/31 modded, 0/39 plain).
        self.assertTrue(all(
            bool(r['flags'] & 0x200) == bool(r['effects'])
            for r in records))
        self.assertTrue(all(r['durability'] == 100 for r in records))
        # base_price = .itm tail dword 2 (slot8 join 70/70).
        self.assertTrue(all(isinstance(r['base_price'], int)
                            for r in records))
        self.assertEqual(records[0]['base_price'], 1)
        self.assertEqual(modded[0]['base_price'], 440)
        # Cross-check the pin against that record's own .itm tail[2].
        import os as _os
        import struct as _struct
        from replay.item_catalog import parse_tag4_item_record
        from replay.pak_reader import Pak
        pak_dir = _os.fspath(
            resolve_host_path('pak_data_dir', must_exist=True))
        tail = parse_tag4_item_record(Pak(
            _os.path.join(pak_dir, 'items.pak')).read(
                'items\\data\\%d.itm' % modded[0]['reference'])
            )['opaque_tail']
        self.assertEqual(_struct.unpack_from('<I', tail, 8)[0],
                         modded[0]['base_price'])

    def test_rejects_save_with_l1_2_chunk(self):
        with self.assertRaises(SaveMerchantError):
            generated_seller_records(
                _save('slot8.sav'), level=10, rng=MsvcRand(3))

    def test_snapshot_from_generated(self):
        snap = snapshot_from_generated(
            _save('slot0.sav'), level=10, rng=MsvcRand(3))
        # Wallet binds first generated ref-812 (MON_1_0_1) stack.
        # UNTRACED: native consolidation of the six generated 812
        # stacks (sum 7492 at this control seed) into the single
        # save wallet record is not traced; 642 pins current model.
        self.assertEqual(snap.seller.money, 642)
        self.assertEqual(len(snap.instances), 94)
        self.assertTrue(all(i.amount == 1 for i in snap.instances))
        modded = [i for i in snap.instances
                  if i.technical_name == 'AXE_1_02_1' and i.modifier_count]
        self.assertEqual(len(modded), 1)
        preview = {
            'person_id': 'L1_2.P388_Kojemyaka',
            'position': [238, 266],
            'inventory_reference': 'inv008_weapon_trader',
            'rows': [{'item_reference': 454, 'id': 'AXE_1_02_1'}],
        }
        self.assertEqual(
            snap.quote(preview, modded[0].instance_id).unit_price, 1350)
        with self.assertRaises(SaveMerchantError):
            snapshot_from_generated(
                _save('slot8.sav'), level=10, rng=MsvcRand(3))

    def test_generated_snapshot_sell_back(self):
        # Buy a plain generated instance, sell it back at the counter-price.
        from replay.trade_price import (native_trade_price_multiplier,
                                       native_trade_unit_price)
        snap = snapshot_from_generated(
            _save('slot0.sav'), level=10, rng=MsvcRand(3))
        preview = {
            'person_id': 'L1_2.P388_Kojemyaka',
            'position': [238, 266],
            'inventory_reference': 'inv008_weapon_trader',
            'rows': [{'item_reference': r, 'id': 'x'} for r in
                     sorted({i.reference for i in snap.instances})],
        }
        mult = native_trade_price_multiplier(
            snap.price_skill, snap.addon_mode, snap.special_perks)
        chosen = None
        for item in snap.instances:
            if item.modifier_count:
                continue
            quote = snap.quote(preview, item.instance_id)
            if 0 < quote.total <= snap.buyer.money:
                chosen = (item, quote)
                break
        self.assertIsNotNone(chosen)
        item, buy_quote = chosen
        expected_sell = native_trade_unit_price(
            item.base_price, (), 'sell', mult, item.durability)
        bought, buy_receipt = snap.buy(preview, item.instance_id)
        self.assertEqual(bought.sell_quote(preview, item.instance_id).unit_price,
                         expected_sell)
        updated, receipt = bought.sell(preview, item.instance_id)
        self.assertEqual(receipt['direction'], 'sell')
        self.assertEqual(receipt['total'], expected_sell * item.amount)
        self.assertEqual(receipt['buyer_after'],
                         buy_receipt['buyer_after'] + receipt['total'])
        self.assertEqual(receipt['seller_after'],
                         buy_receipt['seller_after'] - receipt['total'])
        self.assertIn(item.instance_id, updated.seller.inventory_ids)
        self.assertNotIn(item.instance_id, updated.buyer.inventory_ids)
        self.assertEqual(updated.revision, 2)

    def test_terminal_generated_snapshot_purchase(self):
        # Product path: generation flags arm the snapshot, it binds at
        # the closed Gryn boundary, quote uses generated stock, and the
        # wallet lines carry the approximate marking (first 812 stack).
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        with self.assertRaises(SaveMerchantError):
            load_trade_snapshot(save_copy, generation_level=10)
        with self.assertRaises(SaveMerchantError):
            load_trade_snapshot(
                ROOT / 'tests' / 'fixtures' / 'gryn_purchase_snapshot.json',
                generation_level=10, generation_seed=3)
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l1_3', '--x', '284', '--y', '68',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3'],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        checkpoint = out_dir / 'generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'choose 1', 'choose 1',
            'travel l1_2 tg_exit_L1_2.scr',
            'speaker 238 266', 'choose 2', 'choose 1',
            'trade-quote 106', 'trade-buy 106', 'trade-state',
            'inventory', 'help', 'save ' + str(checkpoint),
            'restart', 'trade-state', 'quit', '',
        ])
        history, _ = proc.communicate(script, timeout=180)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        # Restart rewinds the generated ledger to revision 0 (the
        # saved checkpoint file above is untouched by restart).
        restart_at = history.index('Saved ')
        self.assertIn('revision=0 merchant=L1_2.P388_Kojemyaka',
                      history[restart_at:])
        self.assertIn(
            'Trade ledger (PORT_ONLY, generated Gryn session;',
            history[restart_at:])
        self.assertIn('wallet=642 inventory=138/138',
                      history[restart_at:])
        self.assertIn(
            'Generated offer (PORT_ONLY): instance=106 ref=824', history)
        self.assertIn('unit_price=112', history)
        self.assertIn(
            'PORT_ONLY generated Gryn purchase: instance=106 ref=824 x1 '
            'for 112.', history)
        self.assertIn('Wallets: Hero 1000->888; Gryn 642->754.', history)
        self.assertIn('Gryn wallet approximate', history)
        self.assertIn(
            'trade-bind <snapshot-path> [<level> <seed> [<merchant>] | '
            '<merchant>], trade-state', history)
        self.assertIn(
            'optional level/seed pair builds first-entry stock', history)
        self.assertIn('closed merchant trade boundary', history)
        self.assertIn(
            'merchant token (gryn|p662) selects the generation identity',
            history)
        self.assertIn('pinned L1_2 merchant identity', history)
        self.assertIn(
            'captured/generated merchant buyer/seller', history)
        self.assertIn(
            'Trade ledger (PORT_ONLY, generated Gryn session;', history)
        self.assertIn(
            'seller wallet approximate (first generated 812 stack).',
            history)
        self.assertIn('reference=824 amount=1', history)
        self.assertIn('technical=CLU_1_3_3', history)
        # The schema-33 checkpoint carries the generated market with
        # its provenance: after resume the wallet stays marked
        # approximate and a second generated buy keeps working.
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history2, _ = proc2.communicate(
            'choose 2\nchoose 1\ntrade-buy 54\nquit\n', timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn(
            'PORT_ONLY generated Gryn purchase: instance=54 ref=584 x1 '
            'for 100.', history2)
        self.assertIn(
            'Wallets: Hero 888->788; Gryn 754->854.', history2)
        self.assertIn('Gryn wallet approximate', history2)
        # trade-bind without generation args cannot load the slot0
        # source: it refuses with state unchanged, never crashes.
        # With <level> <seed> it binds at the same closed boundary.
        proc3 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l1_3', '--x', '284', '--y', '68'],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        bind_script = '\n'.join([
            'choose 1', 'choose 1', 'choose 1',
            'travel l1_2 tg_exit_L1_2.scr',
            'speaker 238 266', 'choose 2', 'choose 1',
            'trade-bind ' + str(save_copy),
            'trade-bind ' + str(save_copy) + ' 10',
            'trade-bind ' + str(save_copy) + ' 10 3',
            'trade-buy 106', 'quit', '',
        ])
        history3, _ = proc3.communicate(bind_script, timeout=180)
        self.assertEqual(proc3.returncode, 0, history3[-3000:])
        self.assertIn('Refused: trade bind failed:', history3)
        self.assertIn('state unchanged', history3)
        self.assertIn(
            'use trade-bind <snapshot-path> '
            '[<level> <seed> [<merchant>] | <merchant>]', history3)
        self.assertIn(
            'Bound generated Gryn ledger: revision=0 '
            'merchant=L1_2.P388_Kojemyaka buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history3)
        self.assertIn(
            'PORT_ONLY generated Gryn purchase: instance=106 ref=824 x1 '
            'for 112.', history3)
        self.assertIn('Gryn wallet approximate', history3)

    def test_terminal_generated_snapshot_walk_purchase(self):
        # Walk mode: the armed generated snapshot binds only at the
        # closed Gryn boundary, buys, and the schema-34 walk
        # checkpoint carries provenance and approximate marking.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'walk-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'trade-quote 106',
            'open', 'choose 1', 'choose 1', 'choose 1',
            'exit-select tg_exit_L1_2.scr 28 2935',
            'go L1_2.P388_Kojemyaka',
            'open', 'choose 2', 'choose 1',
            'trade-quote 106', 'trade-buy 106', 'trade-state',
            'inventory',
            'go L0.P741_priest1',
            'inventory',
            'save ' + str(checkpoint),
            'restart', 'trade-state', 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3'],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertEqual(
            history.count('no captured trade snapshot is loaded'), 1)
        self.assertEqual(history.count(
            'Bound generated Gryn ledger: revision=0 '
            'merchant=L1_2.P388_Kojemyaka buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).'), 1)
        self.assertIn('unit_price=112 total=112 Hero_wallet=1000', history)
        self.assertIn(
            'PORT_ONLY generated Gryn purchase: instance=106 ref=824 x1 '
            'for 112.', history)
        self.assertIn('Wallets: Hero 1000->888; Gryn 642->754.', history)
        self.assertIn(
            'Trade ledger (PORT_ONLY, generated Gryn session;', history)
        self.assertTrue(checkpoint.exists())
        saved_at = history.index('Saved ')
        tail = history[saved_at:]
        self.assertIn('revision=0 merchant=L1_2.P388_Kojemyaka', tail)
        self.assertIn('wallet=642 inventory=138/138', tail)
        self.assertIn(
            'seller wallet approximate (first generated 812 stack).', tail)
        # Resume of the schema-34 walk checkpoint keeps the purchase
        # and its approximate marking.
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n', timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn(
            'Trade ledger (PORT_ONLY, generated Gryn session;', history2)
        self.assertIn('revision=1 merchant=L1_2.P388_Kojemyaka', history2)
        self.assertIn('Hero owner=171 wallet=888', history2)
        self.assertIn('wallet=754 inventory=137/138', history2)
        self.assertIn(
            'seller wallet approximate (first generated 812 stack).',
            history2)

    def test_generation_cli_flags_refuse_misuse(self):
        # parser.error exits 2 before any session starts: generation
        # flags require --trade-snapshot, level/seed come together,
        # and neither combines with --resume-checkpoint.
        def run(args):
            return subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', *args],
                cwd=str(ROOT), capture_output=True, text=True, timeout=120)
        proc = run(['--trade-generation-level', '10',
                    '--trade-generation-seed', '3'])
        self.assertEqual(proc.returncode, 2)
        self.assertIn('require --trade-snapshot', proc.stderr)
        proc = run(['--trade-snapshot', 'x.json',
                    '--trade-generation-level', '10'])
        self.assertEqual(proc.returncode, 2)
        self.assertIn('must be given together', proc.stderr)
        proc = run(['--trade-snapshot', 'x.json',
                    '--trade-generation-seed', '3',
                    '--resume-checkpoint', 'y.json'])
        self.assertEqual(proc.returncode, 2)
        self.assertIn('cannot be combined with --resume-checkpoint',
                      proc.stderr)
        proc = run(['--trade-generation-merchant', 'p662'])
        self.assertEqual(proc.returncode, 2)
        self.assertIn(
            '--trade-generation-merchant requires --trade-snapshot',
            proc.stderr)

    def test_p662_inv019_generation(self):
        # Second merchant (P662 potion trader, L1_2 (155,123)): the
        # same first-entry machinery over inv019 (118 rows). Level/
        # seed are explicit control inputs; seller_owner_key=140 is
        # an explicit builder input (runtime owner ids are not joined).
        rng = MsvcRand(3)
        records = generated_seller_records(
            _save('slot0.sav'), level=10, rng=rng,
            stem='inv019_alchemist_trader')
        self.assertEqual(len(records), 21)
        self.assertEqual(rng.draws, 200)
        self.assertEqual(rng.state, 1981476715)
        self.assertEqual(
            (records[0]['technical_name'], records[0]['amount'],
             records[0]['reference'], records[0]['base_price']),
            ('MON_1_0_1', 642, 812, 1))
        self.assertTrue(all(not r['effects'] for r in records))
        snap = snapshot_from_generated(
            _save('slot0.sav'), level=10, rng=MsvcRand(3),
            stem='inv019_alchemist_trader',
            merchant_person_id='L0.P662_potiontraider1',
            merchant_position=(155, 123),
            inventory_reference='inv019_alchemist_trader',
            seller_owner_key=140)
        self.assertEqual(snap.merchant_person_id,
                         'L0.P662_potiontraider1')
        self.assertEqual(snap.merchant_position, (155, 123))
        self.assertEqual(snap.inventory_reference,
                         'inv019_alchemist_trader')
        self.assertEqual(snap.seller.owner_key, 140)
        self.assertEqual(snap.seller.money, 642)
        self.assertEqual(len(snap.instances), 1)
        self.assertIn(
            'inv019_alchemist_trader level=10 records=21 draws=200',
            dict(snap.provenance)['generated_first_entry'])
        with self.assertRaises(SaveMerchantError):
            generated_seller_records(
                _save('slot0.sav'), level=10, rng=MsvcRand(3),
                stem='../evil')
        with self.assertRaises(SaveMerchantError):
            snapshot_from_generated(
                _save('slot0.sav'), level=10, rng=MsvcRand(3),
                stem='inv019_alchemist_trader',
                merchant_person_id='L0.P662_potiontraider1')

    def test_terminal_p662_generated_purchase(self):
        # Second merchant end to end: launch-armed P662 generated
        # snapshot binds on its one-click close, buys its only
        # singleton, and the schema-33 checkpoint resumes it.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p662-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'choose 1', 'choose 1',
            'travel l1_2 tg_exit_L1_2.scr',
            'speaker 155 123', 'choose 1',
            'trade-quote 9', 'trade-buy 9', 'trade-state',
            'inventory', 'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l1_3', '--x', '284', '--y', '68',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p662'],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history, _ = proc.communicate(script, timeout=180)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'Generated offer (PORT_ONLY): instance=9 ref=939',
            history)
        self.assertIn('unit_price=175 total=175 Hero_wallet=1000',
                      history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertIn('Merchant wallet approximate', history)
        self.assertIn(
            'Trade ledger (PORT_ONLY, generated merchant session;',
            history)
        self.assertIn('merchant owner=140 wallet=817', history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history2, _ = proc2.communicate(
            'trade-state\ninventory\nquit\n', timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn(
            'Trade ledger (PORT_ONLY, generated merchant session;',
            history2)
        self.assertIn('revision=1 merchant=L0.P662_potiontraider1',
                      history2)
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=140 wallet=817', history2)
        self.assertIn('reference=939 amount=1', history2)
        # Walk mode: same merchant binds at its boundary and the
        # schema-34 walker checkpoint (target = market position)
        # resumes the purchase.
        walk_checkpoint = out_dir / 'p662-walk-checkpoint.json'
        walk_checkpoint.unlink(missing_ok=True)
        walk_script = '\n'.join([
            'trade-quote 9',
            'open', 'choose 1', 'choose 1', 'choose 1',
            'exit-select tg_exit_L1_2.scr 28 2935',
            'go L0.P662_potiontraider1',
            'open', 'choose 1',
            'trade-quote 9', 'trade-buy 9', 'trade-state',
            'inventory', 'save ' + str(walk_checkpoint), 'quit', '',
        ])
        proc3 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p662'],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history3, _ = proc3.communicate(walk_script, timeout=300)
        self.assertEqual(proc3.returncode, 0, history3[-3000:])
        self.assertEqual(
            history3.count('no captured trade snapshot is loaded'), 1)
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history3)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.', history3)
        self.assertTrue(walk_checkpoint.exists())
        proc4 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(walk_checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history4, _ = proc4.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc4.returncode, 0, history4[-3000:])
        self.assertIn(
            'Trade ledger (PORT_ONLY, generated merchant session;',
            history4)
        self.assertIn('revision=1 merchant=L0.P662_potiontraider1',
                      history4)
        self.assertIn('Hero owner=171 wallet=825', history4)
        self.assertIn('merchant owner=140 wallet=817', history4)
        # Mid-session bind with the merchant token: bogus merchant
        # refuses by usage, p662 binds at the boundary and buys.
        proc5 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l1_3', '--x', '284', '--y', '68'],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        bind_script = '\n'.join([
            'choose 1', 'choose 1', 'choose 1',
            'travel l1_2 tg_exit_L1_2.scr',
            'speaker 155 123', 'choose 1',
            'trade-bind ' + str(save_copy) + ' 10 3 bogus',
            'trade-bind ' + str(save_copy) + ' 10 3 p662',
            'trade-buy 9', 'quit', '',
        ])
        history5, _ = proc5.communicate(bind_script, timeout=180)
        self.assertEqual(proc5.returncode, 0, history5[-3000:])
        self.assertIn(
            'use trade-bind <snapshot-path> '
            '[<level> <seed> [<merchant>] | <merchant>]', history5)
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history5)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.', history5)

    def test_p662_save_derived_snapshot_and_terminal(self):
        # Visited-level P662 stock from slot8's L1_2 chunk: 17 records,
        # wallet 815, four singletons. Two POT records carry a
        # second modifier amount of 0xFFFFFFFF, decoded signed (-1)
        # per the Client price loop `fild [edx+4]` at 0x1206eac4;
        # their quotes are 250 with the signed amount.
        from replay.save_merchant import snapshot_from_save
        from replay.trade_snapshot import (
            P662_INVENTORY_REFERENCE, P662_MERCHANT_PERSON_ID,
            P662_MERCHANT_POSITION, P662_SELLER_OWNER_KEY)
        snap = snapshot_from_save(
            _save('slot8.sav'),
            merchant_person_id=P662_MERCHANT_PERSON_ID,
            merchant_position=P662_MERCHANT_POSITION,
            inventory_reference=P662_INVENTORY_REFERENCE,
            seller_owner_key=P662_SELLER_OWNER_KEY)
        self.assertEqual(snap.seller.money, 815)
        self.assertEqual(
            [(i.instance_id, i.technical_name, i.reference)
             for i in snap.instances],
            [(46, 'POT_1_00_3', 929), (47, 'POT_1_00_7', 933),
             (59, 'RCP_2_0_15', 1407), (60, 'RGT_1_0_1', 437)])
        self.assertEqual(
            [json.loads(e)['amount'] for e in snap.instances[0].effects],
            [1, -1])
        preview = {
            'person_id': 'L0.P662_potiontraider1',
            'position': [155, 123],
            'inventory_reference': 'inv019_alchemist_trader',
            'rows': [{'item_reference': i.reference,
                      'id': i.technical_name} for i in snap.instances],
        }
        self.assertEqual(snap.quote(preview, 46).unit_price, 250)
        self.assertEqual(snap.quote(preview, 47).unit_price, 250)
        self.assertEqual(snap.quote(preview, 59).unit_price, 875)
        self.assertEqual(snap.quote(preview, 60).unit_price, 25)
        self.assertIn(
            'records=17', dict(snap.provenance)['save_person_inventory'])
        self.assertNotIn('native_price_evaluation',
                         dict(snap.provenance))
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot8-copy.sav'
        save_copy.write_bytes(_save('slot8.sav'))
        loaded = load_trade_snapshot(
            save_copy, generation_merchant='p662')
        self.assertEqual(loaded.seller.money, 815)
        self.assertEqual(len(loaded.instances), 4)
        checkpoint = out_dir / 'p662-save-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'choose 1', 'choose 1',
            'travel l1_2 tg_exit_L1_2.scr',
            'speaker 155 123', 'choose 1',
            'trade-quote 60', 'trade-buy 60', 'trade-state',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l1_3', '--x', '284', '--y', '68',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-merchant', 'p662'],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history, _ = proc.communicate(script, timeout=180)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound captured merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=815.', history)
        self.assertIn('unit_price=25 total=25 Hero_wallet=1000', history)
        self.assertIn(
            'PORT_ONLY captured merchant purchase: instance=60 '
            'ref=437 x1 for 25.', history)
        self.assertIn('Wallets: Hero 1000->975; merchant 815->840.',
                      history)
        wallets_line = next(line for line in history.splitlines()
                            if 'Wallets: Hero 1000->975' in line)
        self.assertNotIn('approximate', wallets_line)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L0.P662_potiontraider1',
                      history2)
        self.assertIn('merchant owner=140 wallet=840', history2)

    def test_terminal_p707_generated_purchase(self):
        # Third merchant (spell trader, universal script with a bare
        # dialogue key resolved at the dialogs root): generated
        # snapshot binds on its close, buys singleton 69, schema-33
        # checkpoint resumes it.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p707-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'choose 1', 'choose 1',
            'travel l1_2 tg_exit_L1_2.scr',
            'speaker 140 135', 'choose 1',
            'trade-quote 69', 'trade-buy 69', 'trade-state',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l1_3', '--x', '284', '--y', '68',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p707'],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history, _ = proc.communicate(script, timeout=180)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn('Page 807 (L0.P707_spelltraider2)', history)
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'Generated offer (PORT_ONLY): instance=69 ref=1583',
            history)
        self.assertIn('unit_price=125 total=125 Hero_wallet=1000',
                      history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L0.P707_spelltraider2',
                      history2)
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=141 wallet=767', history2)

    def test_remaining_traders_generated_and_saved(self):
        # P655 (armor), P448 (jeweler), P711 (food): registry-driven
        # generated snapshots bind on the universal-script close and
        # buy their cheapest singleton; save-derived builders decode
        # slot8 (P711 has no singleton stock there and refuses).
        from replay.save_merchant import snapshot_from_save
        from replay.trade_snapshot import (
            MERCHANT_REGISTRY, TradeSnapshotError)
        cases = [
            # key, records, draws, state, slot8 records, slot8 wallet,
            # instance, ref, price, hero after, merchant after
            ('p655', 59, 1216, 119504835, 37, 1196, 11, 261, 450, 550, 1092),
            ('p448', 116, 1923, 2833283716, 48, 1395, 12, 1, 100, 900, 707),
            ('p711', 20, 77, 442828134, 11, 1305, 9, 413, 187, 813, 829),
        ]
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        for (key, n_records, draws, state, n_s8, wallet_s8, inst_id,
             ref, price, hero_after, merch_after) in cases:
            entry = MERCHANT_REGISTRY[key]
            rng = MsvcRand(3)
            records = generated_seller_records(
                _save('slot0.sav'), level=10, rng=rng,
                stem=entry['inventory_reference'])
            self.assertEqual(len(records), n_records, key)
            self.assertEqual(rng.draws, draws, key)
            self.assertEqual(rng.state, state, key)
            if key == 'p711':
                with self.assertRaises(TradeSnapshotError):
                    snapshot_from_save(
                        _save('slot8.sav'),
                        merchant_person_id=entry['person_id'],
                        merchant_position=entry['position'],
                        inventory_reference=entry['inventory_reference'],
                        seller_owner_key=entry['seller_owner_key'])
            else:
                snap8 = snapshot_from_save(
                    _save('slot8.sav'),
                    merchant_person_id=entry['person_id'],
                    merchant_position=entry['position'],
                    inventory_reference=entry['inventory_reference'],
                    seller_owner_key=entry['seller_owner_key'])
                self.assertEqual(snap8.seller.money, wallet_s8, key)
                self.assertEqual(
                    snap8.seller.capacity, n_s8, key)
            checkpoint = out_dir / ('%s-checkpoint.json' % key)
            checkpoint.unlink(missing_ok=True)
            x, y = entry['position']
            script = '\n'.join([
                'choose 1', 'choose 1', 'choose 1',
                'travel l1_2 tg_exit_L1_2.scr',
                'speaker %d %d' % (x, y), 'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--trade-snapshot', str(save_copy),
                 '--trade-generation-level', '10',
                 '--trade-generation-seed', '3',
                 '--trade-generation-merchant', key],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=180)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound generated merchant ledger: revision=0 '
                'merchant=%s buyer_wallet=1000 seller_wallet=%d '
                '(seller wallet approximate).'
                % (entry['person_id'], merch_after - price),
                history)
            self.assertIn('unit_price=%d total=%d Hero_wallet=1000'
                          % (price, price), history)
            self.assertIn(
                'PORT_ONLY generated merchant purchase: instance=%d '
                'ref=%d x1 for %d.' % (inst_id, ref, price), history)
            self.assertIn(
                'Wallets: Hero 1000->%d; merchant %d->%d.'
                % (hero_after, merch_after - price, merch_after), history)
            self.assertTrue(checkpoint.exists(), key)

    def test_terminal_universal_traders_walk_purchase(self):
        # Walk mode for the universal-script merchants: early quote
        # refuses once, boundary auto-bind, buy cheapest singleton,
        # schema-34 save and resume. P711 walks by coordinates
        # (`go <x> <y>`): its speaker id has three placements and
        # `go <id>` refuses it as ambiguous.
        from replay.trade_snapshot import MERCHANT_REGISTRY
        cases = [
            # key, go target, instance, ref, price, hero after, merchant after
            ('p707', None, 69, 1583, 125, 875, 767),
            ('p655', None, 11, 261, 450, 550, 1092),
            ('p448', None, 12, 1, 100, 900, 707),
            ('p711', (157, 144), 9, 413, 187, 813, 829),
        ]
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        for key, go_at, inst_id, ref, price, hero_after, merch_after in cases:
            entry = MERCHANT_REGISTRY[key]
            checkpoint = out_dir / ('%s-walk-checkpoint.json' % key)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'trade-quote %d' % inst_id,
                'open', 'choose 1', 'choose 1', 'choose 1',
                'exit-select tg_exit_L1_2.scr 28 2935',
                ('go %d %d' % go_at) if go_at else
                ('go %s' % entry['person_id']),
                'open', 'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--trade-snapshot', str(save_copy),
                 '--trade-generation-level', '10',
                 '--trade-generation-seed', '3',
                 '--trade-generation-merchant', key],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertEqual(
                history.count('no captured trade snapshot is loaded'), 1,
                key)
            self.assertIn(
                'Bound generated merchant ledger: revision=0 '
                'merchant=%s buyer_wallet=1000 seller_wallet=%d '
                '(seller wallet approximate).'
                % (entry['person_id'], merch_after - price), history, key)
            self.assertIn(
                'PORT_ONLY generated merchant purchase: instance=%d '
                'ref=%d x1 for %d.' % (inst_id, ref, price), history, key)
            self.assertIn(
                'Wallets: Hero 1000->%d; merchant %d->%d.'
                % (hero_after, merch_after - price, merch_after), history,
                key)
            self.assertTrue(checkpoint.exists(), key)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--walk', '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn(
                'revision=1 merchant=%s' % entry['person_id'], history2,
                key)
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, key)
            self.assertIn(
                'merchant owner=%d wallet=%d'
                % (entry['seller_owner_key'], merch_after), history2, key)

    def test_terminal_p55_cross_level_generated_purchase(self):
        # First non-L1_2 merchant: registry chunk/level generalization.
        # Save-derived decode reads slot1's L2_1 chunk directly (the
        # slot1 hero exceeds buyer capacity, so the snapshot arm is
        # generated from slot0 instead).
        from replay.save_merchant import load_person_inventory
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L2_1', 'L2_1.P55_Korchma_Trader1',
            'inv009_armor_trader')
        self.assertEqual(reference, 'inv009_armor_trader')
        self.assertEqual(len(records), 19)
        self.assertEqual(records[0]['amount'], 4395)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p55-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 11', 'trade-buy 11',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l2_1', '--x', '233', '--y', '155',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p55'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L2_1.P55_Korchma_Trader1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=11 '
            'ref=261 x1 for 450.', history)
        self.assertIn('Wallets: Hero 1000->550; merchant 642->1092.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L2_1.P55_Korchma_Trader1',
                      history2)
        self.assertIn('Hero owner=171 wallet=550', history2)
        self.assertIn('merchant owner=145 wallet=1092', history2)
        # Save-derived arm from slot1: buyer capacity derives from the
        # BT_HERO wallet (124 items + headroom), buy reconciles the
        # fresh Hero owner to the captured baseline.
        from replay.save_merchant import load_trade_snapshot
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap1 = load_trade_snapshot(slot1_copy, generation_merchant='p55')
        self.assertEqual(snap1.seller.money, 4395)
        self.assertEqual(snap1.buyer.money, 64846)
        self.assertEqual(snap1.buyer.capacity, 134)
        self.assertEqual(len(snap1.instances), 17)
        checkpoint1 = out_dir / 'p55-saved-checkpoint.json'
        checkpoint1.unlink(missing_ok=True)
        proc3 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l2_1', '--x', '233', '--y', '155',
             '--trade-snapshot', str(slot1_copy),
             '--trade-generation-merchant', 'p55'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script3 = '\n'.join([
            'choose 1', 'trade-buy 581',
            'save ' + str(checkpoint1), 'quit', '',
        ])
        history3, _ = proc3.communicate(script3, timeout=300)
        self.assertEqual(proc3.returncode, 0, history3[-3000:])
        self.assertIn(
            'Bound captured merchant ledger: revision=0 '
            'merchant=L2_1.P55_Korchma_Trader1 buyer_wallet=64846 '
            'seller_wallet=4395.', history3)
        self.assertIn(
            'PORT_ONLY captured merchant purchase: instance=581 '
            'ref=1203 x1 for 625.', history3)
        self.assertIn('Wallets: Hero 64846->64221; merchant 4395->5020.',
                      history3)
        self.assertTrue(checkpoint1.exists())
        proc4 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint1)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history4, _ = proc4.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc4.returncode, 0, history4[-3000:])
        self.assertIn('Hero owner=171 wallet=64221', history4)
        self.assertIn('merchant owner=145 wallet=5020', history4)
        # Walk arm: l2_2_1 -> exit-select -> l2_1 entry handoff, schema-34
        # save/resume with the generalized entry/walker validators.
        walk_checkpoint = out_dir / 'p55-walk-checkpoint.json'
        walk_checkpoint.unlink(missing_ok=True)
        proc5 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l2_2_1', '--x', '110', '--y', '85',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p55'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script5 = '\n'.join([
            'exit-select tg_exit_L2_1.scr 294 844',
            'go 233 155', 'open', 'choose 1',
            'trade-quote 11', 'trade-buy 11',
            'save ' + str(walk_checkpoint), 'quit', '',
        ])
        history5, _ = proc5.communicate(script5, timeout=300)
        self.assertEqual(proc5.returncode, 0, history5[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L2_1.P55_Korchma_Trader1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history5)
        self.assertIn('Wallets: Hero 1000->550; merchant 642->1092.',
                      history5)
        self.assertTrue(walk_checkpoint.exists())
        proc6 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(walk_checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history6, _ = proc6.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc6.returncode, 0, history6[-3000:])
        self.assertIn('revision=1 merchant=L2_1.P55_Korchma_Trader1',
                      history6)
        self.assertIn('Hero owner=171 wallet=550', history6)
        self.assertIn('merchant owner=145 wallet=1092', history6)
        self.assertIn('nearest=L2_1.P55_Korchma_Trader1@233,155 '
                      'distance=6', history6)
        # Direct-start walk (no exit handoff): entry=None document,
        # lattice origin adopted from the stored walker start on resume.
        direct_checkpoint = out_dir / 'p55-direct-walk-checkpoint.json'
        direct_checkpoint.unlink(missing_ok=True)
        proc7 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l2_1', '--x', '233', '--y', '155',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p55'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script7 = '\n'.join([
            'go 233 155', 'open', 'choose 1',
            'trade-buy 11',
            'save ' + str(direct_checkpoint), 'quit', '',
        ])
        history7, _ = proc7.communicate(script7, timeout=300)
        self.assertEqual(proc7.returncode, 0, history7[-3000:])
        self.assertIn('Wallets: Hero 1000->550; merchant 642->1092.',
                      history7)
        self.assertTrue(direct_checkpoint.exists())
        proc8 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(direct_checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history8, _ = proc8.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc8.returncode, 0, history8[-3000:])
        self.assertIn('Hero owner=171 wallet=550', history8)
        self.assertIn('merchant owner=145 wallet=1092', history8)
        self.assertIn('nearest=L2_1.P55_Korchma_Trader1@233,155 '
                      'distance=6', history8)

    def test_terminal_p56_p57_korchma_generated(self):
        # Remaining Korchma traders on the generalized l2_1 path.
        # P56 slot1 stock has no singleton records, so its
        # save-derived snapshot refuses (singleton rule); P57's builds.
        from replay.save_merchant import (
            load_person_inventory, load_trade_snapshot, snapshot_from_save)
        from replay.trade_snapshot import (
            MERCHANT_REGISTRY, TradeSnapshotError)
        cases = [
            # key, slot1 records, wallet, singletons, instance, ref,
            # price, hero after, merchant after
            ('p56', 22, 3874, 0, 9, 939, 175, 825, 817),
            ('p57', 57, 4106, 27, 69, 1583, 125, 875, 767),
        ]
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        for (key, n_rec, wallet, n_single, inst_id, ref, price,
             hero_after, merch_after) in cases:
            entry = MERCHANT_REGISTRY[key]
            _r, records = load_person_inventory(
                _save('slot1.sav'), 'L2_1', entry['person_id'],
                entry['inventory_reference'])
            self.assertEqual(len(records), n_rec, key)
            self.assertEqual(records[0]['amount'], wallet, key)
            self.assertEqual(
                sum(1 for r in records if r['amount'] == 1), n_single,
                key)
            if key == 'p56':
                with self.assertRaises(TradeSnapshotError):
                    snapshot_from_save(
                        _save('slot1.sav'),
                        merchant_person_id=entry['person_id'],
                        merchant_position=entry['position'],
                        inventory_reference=entry['inventory_reference'],
                        seller_owner_key=entry['seller_owner_key'],
                        chunk='L2_1')
            else:
                snap1 = load_trade_snapshot(
                    slot1_copy, generation_merchant=key)
                self.assertEqual(snap1.seller.money, wallet, key)
                self.assertEqual(len(snap1.instances), n_single, key)
            checkpoint = out_dir / ('%s-checkpoint.json' % key)
            checkpoint.unlink(missing_ok=True)
            x, y = entry['position']
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l2_1', '--x', str(x), '--y', str(y),
                 '--trade-snapshot', str(save_copy),
                 '--trade-generation-level', '10',
                 '--trade-generation-seed', '3',
                 '--trade-generation-merchant', key],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound generated merchant ledger: revision=0 '
                'merchant=%s buyer_wallet=1000 seller_wallet=%d '
                '(seller wallet approximate).'
                % (entry['person_id'], merch_after - price), history, key)
            self.assertIn(
                'PORT_ONLY generated merchant purchase: instance=%d '
                'ref=%d x1 for %d.' % (inst_id, ref, price), history, key)
            self.assertIn(
                'Wallets: Hero 1000->%d; merchant %d->%d.'
                % (hero_after, merch_after - price, merch_after), history,
                key)
            self.assertTrue(checkpoint.exists(), key)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, key)
            self.assertIn(
                'merchant owner=%d wallet=%d'
                % (entry['seller_owner_key'], merch_after), history2, key)

    def test_terminal_p353_mafia_generated_and_saved(self):
        # Two-step dialogue (5742 -> 5745 -> universal close 4456).
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L2_1',
            'L2_1.P353_Krutaya_Mafia_Trader', 'inv008_weapon_trader')
        self.assertEqual(len(records), 82)
        self.assertEqual(records[0]['amount'], 8926)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 54)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            # label, extra argv, instance, ref, price, hero after,
            # merchant after, bound verb
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 107, 824, 37, 963, 679,
             'generated'),
            ('saved', [], 453, 742, 477, 64369, 9403, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p353-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1', 'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l2_1', '--x', '202', '--y', '130',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p353'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L2_1.P353_Krutaya_Mafia_Trader buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 8926), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=148 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p725_l33_generated_and_saved(self):
        # Universal-script trader in l3_3. Slot1 stock carries two
        # owned records outside the inv008 template preview; bind
        # admits save-derived ledgers per-quote instead.
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L3_3', 'L0.P725_weapontraider2',
            'inv008_weapon_trader')
        self.assertEqual(len(records), 83)
        self.assertEqual(records[0]['amount'], 5365)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 59)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 107, 824, 37, 963, 679,
             'generated'),
            ('saved', [], 743, 532, 587, 64259, 5952, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p725-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l3_3', '--x', '175', '--y', '341',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p725'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P725_weapontraider2 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 5365), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=149 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p654_l33_generated_and_saved(self):
        # Second L3_3 placement of P654 (191,342)/inv020; the
        # (190,265)/inv019 placement is not uniquely carried in
        # slot1 (shared person_id), so only this placement is wired.
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L3_3', 'L0.P654_spelltraider1',
            'inv020_caster_trader')
        self.assertEqual(len(records), 48)
        self.assertEqual(records[0]['amount'], 5514)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 18)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 69, 1583, 125, 875, 767,
             'generated'),
            ('saved', [], 1081, 1574, 1125, 63721, 6639, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p654-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l3_3', '--x', '191', '--y', '342',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p654'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P654_spelltraider1 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 5514), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=150 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p707_l7_2_generated_and_saved(self):
        # Second placement of P707 (203,206) in l7_2, same person_id
        # as the L1_2 trader; registry join is by (person, position).
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L7_2', 'L0.P707_spelltraider2',
            'inv020_caster_trader')
        self.assertEqual(len(records), 56)
        self.assertEqual(records[0]['amount'], 5701)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 22)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 69, 1583, 125, 875, 767,
             'generated'),
            ('saved', [], 2374, 1466, 1250, 63596, 6951, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p707l7-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l7_2', '--x', '203', '--y', '206',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p707l7'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P707_spelltraider2 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 5701), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=151 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p662_l4_1_generated_and_saved(self):
        # Second placement of P662 (86,97) in l4_1, same person_id
        # as the L1_2 trader; registry join is by (person, position).
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L4_1', 'L0.P662_potiontraider1',
            'inv019_alchemist_trader')
        self.assertEqual(len(records), 21)
        self.assertEqual(records[0]['amount'], 4697)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 1)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 9, 939, 175, 825, 817,
             'generated'),
            ('saved', [], 200, 946, 1375, 63471, 6072, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p662l4-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l4_1', '--x', '86', '--y', '97',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p662l4'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P662_potiontraider1 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 4697), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=152 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p735_l7_1_generated_and_saved(self):
        # Custom-script trader: page 3910, choice 3 reaches the
        # TRADE close with inv009_armor_trader.
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L7_1', 'L0.P735_weapontraider3',
            'inv009_armor_trader')
        self.assertEqual(len(records), 19)
        self.assertEqual(records[0]['amount'], 5612)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 16)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 11, 261, 450, 550, 1092,
             'generated'),
            ('saved', [], 1618, 1258, 625, 64221, 6237, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p735-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 3',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l7_1', '--x', '72', '--y', '140',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p735'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P735_weapontraider3 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 5612), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=153 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p725_l7_2_generated_and_saved(self):
        # Second placement of P725 (119,233) in l7_2, same person_id
        # as the l3_3 trader; registry join is by (person, position).
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L7_2', 'L0.P725_weapontraider2',
            'inv008_weapon_trader')
        self.assertEqual(len(records), 72)
        self.assertEqual(records[0]['amount'], 4475)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 39)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 107, 824, 37, 963, 679,
             'generated'),
            ('saved', [], 2573, 1182, 625, 64221, 5100, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p725l7-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l7_2', '--x', '119', '--y', '233',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p725l7'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P725_weapontraider2 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 4475), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=154 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p654_l4_1_generated_and_saved(self):
        # Second placement of P654 (49,113) in l4_1, same person_id
        # as the l3_3 trader; registry join is by (person, position).
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L4_1', 'L0.P654_spelltraider1',
            'inv020_caster_trader')
        self.assertEqual(len(records), 59)
        self.assertEqual(records[0]['amount'], 5411)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 24)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 69, 1583, 125, 875, 767,
             'generated'),
            ('saved', [], 591, 1582, 125, 64721, 5536, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p654l4-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l4_1', '--x', '49', '--y', '113',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p654l4'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P654_spelltraider1 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 5411), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=155 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p662_l5_1_generated_and_saved(self):
        # Third placement of P662 (65,129) in l5_1, same person_id
        # as the L1_2/l4_1 trader; registry join is by (person, position).
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L5_1', 'L0.P662_potiontraider1',
            'inv019_alchemist_trader')
        self.assertEqual(len(records), 18)
        self.assertEqual(records[0]['amount'], 4136)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 5)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 9, 939, 175, 825, 817,
             'generated'),
            ('saved', [], 394, 443, 175, 64671, 4311, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p662l5-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l5_1', '--x', '65', '--y', '129',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p662l5'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P662_potiontraider1 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 4136), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=156 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p662_l3_2_generated_and_saved(self):
        # Fourth placement of P662 (152,201) in l3_2, same person_id
        # as the L1_2/l4_1/l5_1 trader; registry join by (person, position).
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L3_2', 'L0.P662_potiontraider1',
            'inv019_alchemist_trader')
        self.assertEqual(len(records), 23)
        self.assertEqual(records[0]['amount'], 3483)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 3)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 9, 939, 175, 825, 817,
             'generated'),
            ('saved', [], 300, 938, 250, 64596, 3733, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p662l3-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l3_2', '--x', '152', '--y', '201',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p662l3'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P662_potiontraider1 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 3483), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=157 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p707_l11_1_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L11_1 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p707l11')
        self.assertIn('0 L11_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p707l11-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 69',
            'trade-buy 69',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l11_1', '--x', '81', '--y', '153',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p707l11'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=158 wallet=767', history2)

    def test_terminal_p736_l10_2_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L10_2 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p736')
        self.assertIn('0 L10_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p736-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 69',
            'trade-buy 69',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l10_2', '--x', '169', '--y', '172',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p736'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P736_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=159 wallet=767', history2)

    def test_terminal_p448_l10_2_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L10_2 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p448l10')
        self.assertIn('0 L10_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p448l10-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 12',
            'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l10_2', '--x', '256', '--y', '252',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p448l10'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P448_Life_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=607', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=160 wallet=707', history2)

    def test_terminal_p725_l11_2_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L11_2 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p725l11')
        self.assertIn('0 L11_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p725l11-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 107',
            'trade-buy 107',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l11_2', '--x', '56', '--y', '116',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p725l11'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=963', history2)
        self.assertIn('merchant owner=161 wallet=679', history2)

    def test_terminal_p662_l11_2_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L11_2 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p662l11')
        self.assertIn('0 L11_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p662l11-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 9',
            'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l11_2', '--x', '47', '--y', '125',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p662l11'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=162 wallet=817', history2)

    def test_terminal_p707_l13_1_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L13_1 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p707l13')
        self.assertIn('0 L13_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p707l13-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 69',
            'trade-buy 69',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l13_1', '--x', '68', '--y', '46',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p707l13'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=163 wallet=767', history2)

    def test_terminal_p735_l12_1_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L12_1 chunk, so the save-derived arm refuses honestly.
        # (Universal script in l12_1, unlike the custom l7_1 one.)
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p735l12')
        self.assertIn('0 L12_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p735l12-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 11',
            'trade-buy 11',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l12_1', '--x', '107', '--y', '60',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p735l12'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P735_weapontraider3 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=11 '
            'ref=261 x1 for 450.', history)
        self.assertIn('Wallets: Hero 1000->550; merchant 642->1092.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=550', history2)
        self.assertIn('merchant owner=164 wallet=1092', history2)

    def test_terminal_p662_l12_1_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L12_1 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p662l12')
        self.assertIn('0 L12_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p662l12-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 9',
            'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l12_1', '--x', '97', '--y', '67',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p662l12'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=165 wallet=817', history2)

    def test_terminal_p736_l14_1_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L14_1 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p736l14')
        self.assertIn('0 L14_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p736l14-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 69',
            'trade-buy 69',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l14_1', '--x', '159', '--y', '193',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p736l14'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P736_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=166 wallet=767', history2)

    def test_terminal_p388_l14_2_generated_only(self):
        # Generated-only placement: Gryn's person_id in l14_2 with
        # inv009; no configured save carries the L14_2 chunk, so the
        # save-derived arm refuses honestly. Registry join by
        # (person, position) keeps it distinct from the L1_2 Gryn.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p388l14')
        self.assertIn('0 L14_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p388l14-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 11',
            'trade-buy 11',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l14_2', '--x', '95', '--y', '193',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p388l14'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated Gryn ledger: revision=0 '
            'merchant=L1_2.P388_Kojemyaka buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated Gryn purchase: instance=11 '
            'ref=261 x1 for 450.', history)
        self.assertIn('Wallets: Hero 1000->550; Gryn 642->1092.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=550', history2)
        self.assertIn('Gryn owner=167 wallet=1092', history2)

    def test_terminal_p707_l6_2_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L6_2 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p707l6')
        self.assertIn('0 L6_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p707l6-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 69',
            'trade-buy 69',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l6_2', '--x', '164', '--y', '9',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p707l6'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=168 wallet=767', history2)

    def test_terminal_p448_l9_1_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L9_1 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p448l9')
        self.assertIn('0 L9_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p448l9-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 12',
            'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l9_1', '--x', '168', '--y', '32',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p448l9'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P448_Life_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=607', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=169 wallet=707', history2)

    def test_terminal_p448_l9_2_mid_dialogue_trade(self):
        # Mid-dialogue PassToTradePanel: reply 4871 opens page 5252 with
        # the trade request but no close; the farewell (2426) closes after.
        # The preview-time bind must make quote/buy work on the open page.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p448l92-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 2',
            'trade-quote 59',
            'trade-buy 59',
            'choose 1',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l9_2', '--x', '140', '--y', '226',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p448l92'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn('Page 5252 (L0.P448_Life_Potion_Trader)', history)
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P448_Life_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=59 '
            'ref=436 x1 for 562.', history)
        self.assertIn('Wallets: Hero 1000->438; merchant 642->1204.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=438', history2)
        self.assertIn('merchant owner=227 wallet=1204', history2)

    def test_terminal_p655_l9_2_generated_only(self):
        # Generated-only placement: no configured save carries the
        # L9_2 chunk, so the save-derived arm refuses honestly.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p655l9')
        self.assertIn('0 L9_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p655l9-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 107',
            'trade-buy 107',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l9_2', '--x', '67', '--y', '224',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p655l9'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P655_weapontraides1 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=963', history2)
        self.assertIn('merchant owner=170 wallet=679', history2)

    def test_terminal_p725_l4_2_2_generated_and_saved(self):
        # Sub-level placement without its own .lvl member; both arms
        # pin the parent-.lvl fallback in resource_blobs.
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L4_2_2', 'L0.P725_weapontraider2',
            'inv009_armor_trader')
        self.assertEqual(len(records), 33)
        self.assertEqual(records[0]['amount'], 3216)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 30)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 11, 261, 450, 550, 1092,
             'generated'),
            ('saved', [], 1117, 375, 600, 64246, 3816, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p725l42-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l4_2_2', '--x', '35', '--y', '54',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p725l42'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P725_weapontraider2 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 3216), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=171 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p725_l10_1_1_generated_only(self):
        # Generated-only sub-level placement (parent-.lvl fallback);
        # no configured save carries the L10_1_1 chunk.
        from replay.save_merchant import (SaveMerchantError,
                                         load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(str(slot1_copy),
                                generation_merchant='p725l10')
        self.assertIn('0 L10_1_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p725l10-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 107',
            'trade-buy 107',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l10_1_1', '--x', '47', '--y', '41',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p725l10'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=963', history2)
        self.assertIn('merchant owner=172 wallet=679', history2)

    def test_terminal_p736_l7_1_generated_and_saved(self):
        # Custom-script trader: page 10143, choice 3 reaches TRADE.
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L7_1', 'L0.P736_spelltraider2',
            'inv020_caster_trader')
        self.assertEqual(len(records), 67)
        self.assertEqual(records[0]['amount'], 3318)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 27)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 69, 1583, 125, 875, 767,
             'generated'),
            ('saved', [], 2013, 1543, 125, 64721, 3443, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p736l7-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 3',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l7_1', '--x', '98', '--y', '168',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p736l7'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P736_spelltraider2 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 3318), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=173 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p654_l7_1_generated_and_saved(self):
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L7_1', 'L0.P654_spelltraider1',
            'inv019_alchemist_trader')
        self.assertEqual(len(records), 29)
        self.assertEqual(records[0]['amount'], 41)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 7)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 9, 939, 175, 825, 817,
             'generated'),
            ('saved', [], 2144, 935, 1375, 63471, 1416, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p654l7-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l7_1', '--x', '139', '--y', '212',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p654l7'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P654_spelltraider1 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 41), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=174 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p654_l6_1_generated_only(self):
        # No configured save carries an L6_1 chunk: save-derived refuses.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p654l6')
        self.assertIn('0 L6_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p654l6-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 9',
            'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l6_1', '--x', '156', '--y', '124',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p654l6'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P654_spelltraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=175 wallet=817', history2)

    def test_terminal_p662_l3_3_generated_and_saved(self):
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L3_3', 'L0.P662_potiontraider1',
            'inv013_barman')
        self.assertEqual(len(records), 15)
        self.assertEqual(records[0]['amount'], 4210)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 2)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 9, 413, 187, 813, 829,
             'generated'),
            ('saved', [], 231, 419, 400, 64446, 4610, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p662l33-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l3_3', '--x', '111', '--y', '74',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p662l33'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P662_potiontraider1 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 4210), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=176 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p716_l5_1_generated_only(self):
        # Slot1 L5_1 chunk carries P716 inventory non-uniquely: save-derived
        # honestly refuses; generated arm works.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p716l5')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p716l5-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 12',
            'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l5_1', '--x', '131', '--y', '43',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p716l5'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P716_traider1 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=177 wallet=707', history2)

    def test_terminal_p716_l7_2_generated_and_saved(self):
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot1.sav'), 'L7_2', 'L0.P716_traider1',
            'inv009_armor_trader')
        self.assertEqual(len(records), 17)
        self.assertEqual(records[0]['amount'], 3501)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 13)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        cases = [
            ('generated',
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], 11, 261, 450, 550, 1092,
             'generated'),
            ('saved', [], 2303, 1372, 625, 64221, 4126, 'captured'),
        ]
        for label, extra, inst_id, ref, price, hero_after, merch_after, \
                verb in cases:
            source = save_copy if label == 'generated' else slot1_copy
            checkpoint = out_dir / ('p716l7-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l7_2', '--x', '160', '--y', '193',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p716l7'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L0.P716_traider1 buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, 1000 if label == 'generated' else 64846,
                   642 if label == 'generated' else 3501), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_after + price, hero_after,
                   merch_after - price, merch_after), history, label)
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=178 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p300_l4_1_generated_and_saved(self):
        # Custom-script trader (d300.age): entry gate vars are 0 in the
        # slot0/slot2 sources, so the session runs under --area-key L3_1
        # (unique configured save carrying both gate vars at 0).
        from replay.save_merchant import load_person_inventory
        _r, records = load_person_inventory(
            _save('slot2.sav'), 'L4_1', 'L4_1.P300_Marvian_Trader',
            'inv009_armor_trader')
        self.assertEqual(len(records), 36)
        self.assertEqual(records[0]['amount'], 1101)
        self.assertEqual(records[0]['reference'], 812)
        self.assertEqual(
            sum(1 for r in records if r['amount'] == 1), 34)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot2_copy = out_dir / 'slot2-copy.sav'
        slot2_copy.write_bytes(_save('slot2.sav'))
        cases = [
            ('generated', save_copy,
             ['--trade-generation-level', '10',
              '--trade-generation-seed', '3'], '10 3 p300l4',
             11, 261, 450, 1000, 550, 642, 1092, 'generated'),
            ('saved', slot2_copy, [], 'p300l4',
             2199, 251, 975, 19964, 18989, 1101, 2076, 'captured'),
        ]
        for label, source, extra, bind_args, inst_id, ref, price, \
                hero_before, hero_after, merch_before, merch_after, \
                verb in cases:
            checkpoint = out_dir / ('p300l4-%s-checkpoint.json' % label)
            checkpoint.unlink(missing_ok=True)
            script = '\n'.join([
                'choose 1',
                'choose 1',
                'trade-bind %s %s' % (source, bind_args),
                'trade-quote %d' % inst_id,
                'trade-buy %d' % inst_id,
                'save ' + str(checkpoint), 'quit', '',
            ])
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--level', 'l4_1', '--x', '98', '--y', '141',
                 '--area-key', 'L3_1',
                 '--trade-snapshot', str(source),
                 '--trade-generation-merchant', 'p300l4'] + extra,
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'Trade request from Абдульхак ибн Акбар '
                '(L4_1.P300_Marvian_Trader) -> '
                'scripts\\inventory\\inv009_armor_trader.inv', history,
                label)
            self.assertIn(
                'Bound %s merchant ledger: revision=0 '
                'merchant=L4_1.P300_Marvian_Trader buyer_wallet=%d '
                'seller_wallet=%d'
                % (verb, hero_before, merch_before), history, label)
            self.assertIn(
                'PORT_ONLY %s merchant purchase: instance=%d ref=%d x1 '
                'for %d.' % (verb, inst_id, ref, price), history, label)
            self.assertIn(
                'Wallets: Hero %d->%d; merchant %d->%d.'
                % (hero_before, hero_after, merch_before, merch_after),
                history, label)
            # Save/resume: exact P300 context (l4_1 @98,141 in L3_1)
            # admitted to the trade-purchase profile.
            self.assertTrue(checkpoint.exists(), label)
            proc2 = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', str(checkpoint)],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            history2, _ = proc2.communicate('trade-state\nquit\n',
                                            timeout=180)
            self.assertEqual(proc2.returncode, 0, history2[-3000:])
            self.assertIn('Hero owner=171 wallet=%d' % hero_after,
                          history2, label)
            self.assertIn('merchant owner=182 wallet=%d' % merch_after,
                          history2, label)

    def test_terminal_p662_l11_1_generated_only(self):
        # No configured save carries an L11_1 chunk: save-derived refuses.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p662l111')
        self.assertIn('0 L11_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p662l111-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 9',
            'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l11_1', '--x', '90', '--y', '157',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p662l111'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=179 wallet=817', history2)

    def test_terminal_p472_l10_2_generated_only(self):
        # No configured save carries an L10_2 chunk: save-derived refuses.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p472l10')
        self.assertIn('0 L10_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p472l10-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 9',
            'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l10_2', '--x', '174', '--y', '266',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p472l10'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L6_2.P472_Marvian_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=183 wallet=817', history2)

    def test_terminal_p166_l10_2_generated_only(self):
        # Varuh (l10_2 (278,269), inv009_armor_trader, universal-traider
        # dialogue): no configured save carries an L10_2 chunk, so the
        # save-derived arm refuses; generated arm verified headless first
        # (runs/trader-probe-20261214/probe2.py: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p166l10')
        self.assertIn('0 L10_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p166l10-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 59',
            'trade-buy 59',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l10_2', '--x', '278', '--y', '269',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p166l10'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L50.P166_Varuh buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=59 ref=436 '
            'x1 for 562.', history)
        self.assertIn('Wallets: Hero 1000->438; merchant 642->1204.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=438', history2)
        self.assertIn('merchant owner=192 wallet=1204', history2)

    def test_terminal_p724_l11_1_generated_only(self):
        # Smith1 (l11_1 (80,164), inv009_armor_trader, universal-traider
        # dialogue): no configured save carries an L11_1 chunk, so the
        # save-derived arm refuses; generated arm verified headless first
        # (runs/trader-probe-20261214/probe2.py: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p724l11')
        self.assertIn('0 L11_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p724l11-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        # Generation level follows the all-merchant convention (10, the
        # traced first-entry control); first version used 11 — corrected.
        script = '\n'.join([
            'choose 1',
            'trade-quote 59',
            'trade-buy 59',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l11_1', '--x', '80', '--y', '164',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p724l11'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P724_smith1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=59 ref=436 '
            'x1 for 562.', history)
        self.assertIn('Wallets: Hero 1000->438; merchant 642->1204.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=438', history2)
        self.assertIn('merchant owner=193 wallet=1204', history2)

    def test_terminal_p617_l11_2_generated_only(self):
        # SilkManufacturer (l11_2 (61,161), inv020_caster_trader,
        # universal-traider dialogue): no configured save carries an
        # L11_2 chunk, so the save-derived arm refuses; generated arm
        # verified headless first (probe2: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p617l112')
        self.assertIn('0 L11_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p617l112-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 12',
            'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l11_2', '--x', '61', '--y', '161',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p617l112'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L3.P617_SilkManufacturer buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=766 '
            'x1 for 750.', history)
        self.assertIn('Wallets: Hero 1000->250; merchant 642->1392.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=250', history2)
        self.assertIn('merchant owner=194 wallet=1392', history2)

    def test_terminal_p318_l12_1_generated_only(self):
        # Bugs_Trader (l12_1 (36,170), inv019_jeveler, universal-traider
        # dialogue): no configured save carries an L12_1 chunk, so the
        # save-derived arm refuses; generated arm verified headless first
        # (probe2: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p318l121')
        self.assertIn('0 L12_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p318l121-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 12',
            'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l12_1', '--x', '36', '--y', '170',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p318l121'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L3_3.P318_Bugs_Trader buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=195 wallet=707', history2)

    def test_terminal_p166_l19_4_generated_only(self):
        # Varuh l19_4 (19,50), inv009_armor_trader, custom d166.age
        # dialogue: slot1 carries an L19_4 chunk but Varuh is not uniquely
        # carried by it, so the save-derived arm refuses (pinned text);
        # generated arm verified headless first (probe2: TRADE via reply
        # 313 on page 12334, i.e. choose 2).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p166l194')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p166l194-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 2',
            'trade-quote 59',
            'trade-buy 59',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l19_4', '--x', '19', '--y', '50',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p166l194'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L50.P166_Varuh buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=59 ref=436 '
            'x1 for 562.', history)
        self.assertIn('Wallets: Hero 1000->438; merchant 642->1204.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=438', history2)
        self.assertIn('merchant owner=196 wallet=1204', history2)

    def test_terminal_p876_l2_1_generated_and_saved(self):
        # Old_wizard (l2_1 (185,157), inv020_caster_trader, universal
        # traider): slot1 carries L2_1 uniquely — decode + save-derived
        # snapshot pins, plus the generated first-entry pipe (level 10).
        from replay.save_merchant import (load_person_inventory,
                                          load_trade_snapshot)
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L2_1', 'L0.P876_Old_wizard',
            'inv020_caster_trader')
        self.assertEqual(reference, 'inv020_caster_trader')
        self.assertEqual(len(records), 52)
        self.assertEqual(records[0]['amount'], 5785)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap = load_trade_snapshot(slot1_copy, generation_merchant='p876l21')
        self.assertEqual(snap.seller.money, 5785)
        self.assertEqual(len(snap.instances), 21)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p876l21-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l2_1', '--x', '185', '--y', '157',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p876l21'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=766 '
            'x1 for 750.', history)
        self.assertIn('Wallets: Hero 1000->250; merchant 642->1392.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=250', history2)
        self.assertIn('merchant owner=197 wallet=1392', history2)

    def test_terminal_p696_l2_1_generated_and_saved(self):
        # Citizen9 (l2_1 (264,197), inv013_barman, universal traider):
        # slot1 carries L2_1 uniquely — decode + save-derived snapshot
        # pins (14 records, single save singleton), plus generated pipe.
        from replay.save_merchant import (load_person_inventory,
                                          load_trade_snapshot)
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L2_1', 'L0.P696_citizen9',
            'inv013_barman')
        self.assertEqual(reference, 'inv013_barman')
        self.assertEqual(len(records), 14)
        self.assertEqual(records[0]['amount'], 3374)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap = load_trade_snapshot(slot1_copy, generation_merchant='p696l21')
        self.assertEqual(snap.seller.money, 3374)
        self.assertEqual(len(snap.instances), 1)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p696l21-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l2_1', '--x', '264', '--y', '197',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p696l21'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=198 wallet=829', history2)

    def test_terminal_p777_l11_1_generated_only(self):
        # Sister1 (l11_1 (62,167), inv013_barman, universal traider):
        # no configured save carries an L11_1 chunk, so the save-derived
        # arm refuses; generated arm verified headless first (probe3:
        # TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p777l11')
        self.assertIn('0 L11_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p777l11-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l11_1', '--x', '62', '--y', '167',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p777l11'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=199 wallet=829', history2)

    def test_terminal_p584_l6_2_generated_only(self):
        # Caravaner2 (l6_2 (185,36), inv008_weapon_trader, universal
        # traider): no configured save carries an L6_2 chunk, so the
        # save-derived arm refuses; generated arm verified headless
        # first (probe3: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p584l62')
        self.assertIn('0 L6_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p584l62-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 107', 'trade-buy 107',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l6_2', '--x', '185', '--y', '36',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p584l62'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=963', history2)
        self.assertIn('merchant owner=200 wallet=679', history2)

    def test_terminal_p543_l14_1_generated_only(self):
        # Anarchists_Agent (l14_1 (120,89), inv019_alchemist_trader,
        # universal traider): no configured save carries an L14_1
        # chunk, so the save-derived arm refuses; generated arm
        # verified headless first (probe3: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p543l141')
        self.assertIn('0 L14_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p543l141-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l14_1', '--x', '120', '--y', '89',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p543l141'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=201 wallet=817', history2)

    def test_terminal_p787_l3_3_generated_and_saved(self):
        # Lekar5 (l3_3 (234,330), inv019_alchemist_trader, universal
        # traider): slot1 carries L3_3 uniquely — decode + save-derived
        # snapshot pins, plus the generated first-entry pipe (level 10).
        from replay.save_merchant import (load_person_inventory,
                                          load_trade_snapshot)
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L3_3', 'L0.P787_lekar5',
            'inv019_alchemist_trader')
        self.assertEqual(reference, 'inv019_alchemist_trader')
        self.assertEqual(len(records), 28)
        self.assertEqual(records[0]['amount'], 3548)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap = load_trade_snapshot(slot1_copy, generation_merchant='p787l33')
        self.assertEqual(snap.seller.money, 3548)
        self.assertEqual(len(snap.instances), 4)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p787l33-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l3_3', '--x', '234', '--y', '330',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p787l33'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=202 wallet=817', history2)

    def test_terminal_p231_l42_generated_only(self):
        # Old_Man (l42 (102,43), inv019_jeveler, universal traider):
        # no configured save carries an L42 chunk, so the save-derived
        # arm refuses; generated arm verified headless first (probe3:
        # TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p231l42')
        self.assertIn('0 L42 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p231l42-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l42', '--x', '102', '--y', '43',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p231l42'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=203 wallet=707', history2)

    def test_terminal_p654_l3_3_second_generated_only(self):
        # P654 second placement (l3_3 (190,265), inv019_jeveler,
        # universal traider): shares person_id+chunk L3_3 with the
        # wired p654 (191,342), so slot1 save-derived refuses
        # 'not uniquely carried' (pinned); generated arm verified
        # headless first (probe3: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p654l33')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p654l33-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l3_3', '--x', '190', '--y', '265',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p654l33'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=204 wallet=707', history2)

    def test_terminal_p787_l7_2_generated_and_saved(self):
        # Lekar5 second placement (l7_2 (154,255), inv019_alchemist,
        # universal traider): slot1 carries L7_2 uniquely — decode +
        # save-derived snapshot pins, plus the generated pipe.
        from replay.save_merchant import (load_person_inventory,
                                          load_trade_snapshot)
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L7_2', 'L0.P787_lekar5',
            'inv019_alchemist_trader')
        self.assertEqual(reference, 'inv019_alchemist_trader')
        self.assertEqual(len(records), 24)
        self.assertEqual(records[0]['amount'], 1357)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap = load_trade_snapshot(slot1_copy, generation_merchant='p787l72')
        self.assertEqual(snap.seller.money, 1357)
        self.assertEqual(len(snap.instances), 4)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p787l72-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l7_2', '--x', '154', '--y', '255',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p787l72'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=205 wallet=817', history2)

    def test_terminal_p729_l4_2_2_generated_only(self):
        # Smith2 (l4_2_2 (28,48), sub-level inside l4_2,
        # inv008_weapon_trader, universal traider): slot1 save-derived
        # refuses 'not uniquely carried' (pinned); generated arm
        # verified headless first (probe4: TRADE via reply 803+close).
        # Sub-level checkpoint save exercises the parent-.lvl fallback.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p729l422')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p729l422-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 107', 'trade-buy 107',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l4_2_2', '--x', '28', '--y', '48',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p729l422'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=963', history2)
        self.assertIn('merchant owner=206 wallet=679', history2)

    def test_terminal_p570_l42_generated_only(self):
        # Marvia civil2 (l42 (70,61), inv009_armor_trader, universal
        # traider): no configured save carries an L42 chunk, so the
        # save-derived arm refuses; generated arm verified headless
        # first (probe4: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p570l42')
        self.assertIn('0 L42 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p570l42-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 59', 'trade-buy 59',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l42', '--x', '70', '--y', '61',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p570l42'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=59 ref=436 '
            'x1 for 562.', history)
        self.assertIn('Wallets: Hero 1000->438; merchant 642->1204.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=438', history2)
        self.assertIn('merchant owner=207 wallet=1204', history2)

    def test_terminal_p348_l42_1_generated_only(self):
        # Tipograf3 (l42_1 (79,63), inv020_caster_trader, universal
        # traider): no configured save carries an L42_1 chunk, so the
        # save-derived arm refuses; generated arm verified headless
        # first (probe4: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p348l421')
        self.assertIn('0 L42_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p348l421-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l42_1', '--x', '79', '--y', '63',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p348l421'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=766 '
            'x1 for 750.', history)
        self.assertIn('Wallets: Hero 1000->250; merchant 642->1392.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=250', history2)
        self.assertIn('merchant owner=208 wallet=1392', history2)

    def test_terminal_p677_l5_2_generated_and_saved(self):
        # Citizen3 (l5_2 (156,139), inv019_alchemist, universal
        # traider): slot1 carries L5_2 uniquely — decode + save-derived
        # snapshot pins, plus the generated first-entry pipe.
        from replay.save_merchant import (load_person_inventory,
                                          load_trade_snapshot)
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L5_2', 'L0.P677_citizen3',
            'inv019_alchemist_trader')
        self.assertEqual(reference, 'inv019_alchemist_trader')
        self.assertEqual(len(records), 21)
        self.assertEqual(records[0]['amount'], 5121)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap = load_trade_snapshot(slot1_copy, generation_merchant='p677l52')
        self.assertEqual(snap.seller.money, 5121)
        self.assertEqual(len(snap.instances), 1)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p677l52-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l5_2', '--x', '156', '--y', '139',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p677l52'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=209 wallet=817', history2)

    def test_terminal_p675_l6_2_generated_only(self):
        # Citizen1 (l6_2 (223,52), inv019_jeveler, universal traider):
        # no configured save carries an L6_2 chunk, so the save-derived
        # arm refuses; generated arm verified headless first (probe4:
        # TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p675l62')
        self.assertIn('0 L6_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p675l62-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l6_2', '--x', '223', '--y', '52',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p675l62'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=210 wallet=707', history2)

    def test_terminal_p648_l6_2_generated_only(self):
        # Monk1 (l6_2 (114,211), inv019_alchemist, universal traider):
        # no configured save carries an L6_2 chunk, so the save-derived
        # arm refuses; generated arm verified headless first (probe4:
        # TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p648l62')
        self.assertIn('0 L6_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p648l62-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l6_2', '--x', '114', '--y', '211',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p648l62'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=211 wallet=817', history2)

    def test_terminal_p708_l7_2_generated_and_saved(self):
        # Richwoman5 (l7_2 (203,226), inv019_jeveler, universal
        # traider): slot1 carries L7_2 uniquely — decode + save-derived
        # snapshot pins, plus the generated first-entry pipe.
        from replay.save_merchant import (load_person_inventory,
                                          load_trade_snapshot)
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L7_2', 'L0.P708_richwoman5',
            'inv019_jeveler')
        self.assertEqual(reference, 'inv019_jeveler')
        self.assertEqual(len(records), 26)
        self.assertEqual(records[0]['amount'], 4216)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap = load_trade_snapshot(slot1_copy, generation_merchant='p708l72')
        self.assertEqual(snap.seller.money, 4216)
        self.assertEqual(len(snap.instances), 25)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p708l72-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l7_2', '--x', '203', '--y', '226',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p708l72'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=212 wallet=707', history2)

    def test_terminal_p648_l9_1_generated_only(self):
        # Monk1 second placement (l9_1 (81,35), inv019_alchemist,
        # universal traider): no configured save carries an L9_1
        # chunk, so the save-derived arm refuses; generated arm
        # verified headless first (probe4: TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p648l91')
        self.assertIn('0 L9_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p648l91-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l9_1', '--x', '81', '--y', '35',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p648l91'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=213 wallet=817', history2)

    def test_terminal_p671_l9_2_generated_only(self):
        # Caravaner2 (l9_2 (16,92), inv013_barman, universal traider):
        # no configured save carries an L9_2 chunk, so the save-derived
        # arm refuses; generated arm verified headless first (probe4:
        # TRADE via reply 803+close).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p671l92')
        self.assertIn('0 L9_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p671l92-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l9_2', '--x', '16', '--y', '92',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p671l92'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=214 wallet=829', history2)

    def test_terminal_p174_l9_2_1_generated_only(self):
        # Documents_Maker (l9_2_1 (149,120), inv013_barman, generic
        # barman dialogue): no configured save carries an L9_2_1
        # chunk, so the save-derived arm refuses; generated arm
        # verified headless first (probe5: TRADE via reply 9895).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p174l921')
        self.assertIn('0 L9_2_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p174l921-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l9_2_1', '--x', '149', '--y', '120',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p174l921'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=215 wallet=829', history2)

    def test_terminal_p589_l2_1_generated_only(self):
        # Kor_AferistFriend (l2_1 (149,126), inv019_jeveler, custom
        # d589 dialogue): slot1 save-derived refuses 'not uniquely
        # carried' (pinned); generated arm verified headless first
        # (probe5: TRADE via reply 10575, i.e. choose 3).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p589l21')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p589l21-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 3', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l2_1', '--x', '149', '--y', '126',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p589l21'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=216 wallet=707', history2)

    def test_terminal_p324_l19_generated_and_saved(self):
        # Bugs_Traders_Concurent1 (l19 (253,120), inv019_jeveler,
        # custom d89_1_diimer dialogue): slot1 carries L19 uniquely —
        # decode + save-derived snapshot pins, plus the generated pipe
        # (TRADE via reply 6666, i.e. choose 4).
        from replay.save_merchant import (load_person_inventory,
                                          load_trade_snapshot)
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L19', 'L0.P324_Bugs_Traders_Concurent1',
            'inv019_jeveler')
        self.assertEqual(reference, 'inv019_jeveler')
        self.assertEqual(len(records), 27)
        self.assertEqual(records[0]['amount'], 3254)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap = load_trade_snapshot(slot1_copy, generation_merchant='p324l19')
        self.assertEqual(snap.seller.money, 3254)
        self.assertEqual(len(snap.instances), 26)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p324l19-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 4', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l19', '--x', '253', '--y', '120',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p324l19'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=217 wallet=707', history2)

    def test_terminal_p167_l53_generated_only(self):
        # Smith_Hermit (l53 (24,69), inv008_weapon, custom d167):
        # slot1 save-derived refuses 'not uniquely carried' (pinned).
        # Generated buy verified headless first (probe5: slot1-gated
        # entry, TRADE via reply 357 = choose 2). l53 has no own .lvl;
        # its geometry parent binds via the SEF pack (L94 -> l94.lvl),
        # so the checkpoint save/resume round-trips here.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p167l53')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p167l53-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 2', 'trade-quote 107', 'trade-buy 107',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l53', '--x', '24', '--y', '69',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p167l53'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L53_2.P167_Smith_Hermit buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=963', history2)
        self.assertIn('merchant owner=218 wallet=679', history2)

    def test_terminal_p418_l12_2_2_generated_only(self):
        # Prolem_Ustranitel (l12_2_2 (146,117), inv013_barman,
        # generic barman dialogue): no configured save carries an
        # L12_2_2 chunk, so the save-derived arm refuses; generated
        # arm verified headless first (probe6: TRADE via reply 9895).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p418l122')
        self.assertIn('0 L12_2_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p418l122-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l12_2_2', '--x', '146', '--y', '117',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p418l122'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=219 wallet=829', history2)

    def test_terminal_p114_l19_2_generated_only(self):
        # Volkodlak_Human (l19_2 (52,41), inv013_barman, custom d114):
        # slot1 save-derived refuses 'not uniquely carried' (pinned);
        # generated arm verified headless first (probe6: TRADE via
        # reply 312; terminal session rows show it as choose 3).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p114l192')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p114l192-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 3', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l19_2', '--x', '52', '--y', '41',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p114l192'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=220 wallet=829', history2)

    def test_terminal_p570_l1_2_2_generated_only(self):
        # Marvia civil2 second placement (l1_2_2 (39,51),
        # inv013_barman, generic barman dialogue): slot1 save-derived
        # refuses 'not uniquely carried' (pinned); generated arm
        # verified headless first (probe6: TRADE via reply 9895).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p570l122')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p570l122-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l1_2_2', '--x', '39', '--y', '51',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p570l122'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=221 wallet=829', history2)

    def test_terminal_p74_l2_2_1_generated_and_saved(self):
        # Piven (l2_2_1 (134,58), inv013_barman, custom d74): slot1
        # carries L2_2_1 uniquely — decode + save-derived snapshot
        # pins, plus the generated pipe. Trade reply differs by save
        # rows (slot1: 13632 = choose 2; slot8 probe: 13628).
        from replay.save_merchant import (load_person_inventory,
                                          load_trade_snapshot)
        reference, records = load_person_inventory(
            _save('slot1.sav'), 'L2_2_1', 'L2_2.P74_Piven',
            'inv013_barman')
        self.assertEqual(reference, 'inv013_barman')
        self.assertEqual(len(records), 16)
        self.assertEqual(records[0]['amount'], 5170)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        snap = load_trade_snapshot(slot1_copy, generation_merchant='p74l221')
        self.assertEqual(snap.seller.money, 5170)
        self.assertEqual(len(snap.instances), 1)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p74l221-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 2', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l2_2_1', '--x', '134', '--y', '58',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p74l221'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=222 wallet=829', history2)

    def test_terminal_p88_l3_1_2_generated_only(self):
        # Ra_Town_Jeveler (l3_1_2 (53,40), inv019_jeveler, custom
        # d88): slot1 save-derived refuses 'not uniquely carried'
        # (pinned); generated arm verified headless first (slot1 rows:
        # TRADE via reply 13389 = choose 2; slot8 probe: 13382).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p88l312')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p88l312-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 2', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l3_1_2', '--x', '53', '--y', '40',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p88l312'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=223 wallet=707', history2)

    def test_terminal_p231_l42_1_generated_only(self):
        # Old_Man second placement (l42_1 (47,45), inv013_barman,
        # custom d231): no configured save carries an L42_1 chunk, so
        # the save-derived arm refuses; generated arm verified
        # headless first (probe7: TRADE via reply 16024 = choose 1).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p231l421')
        self.assertIn('0 L42_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p231l421-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l42_1', '--x', '47', '--y', '45',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p231l421'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=224 wallet=829', history2)

    def test_terminal_p567_l7_2_1_generated_only(self):
        # Baloon_Trader (l7_2_1 (34,54), inv013_barman, custom d568):
        # slot1 save-derived refuses 'not uniquely carried' (pinned);
        # generated arm verified headless first (slot1 rows: TRADE via
        # reply 5586 = choose 2; slot8 probe: 16038).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p567l721')
        self.assertIn('not uniquely carried', str(ctx.exception))
        checkpoint = out_dir / 'p567l721-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 2', 'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l7_2_1', '--x', '34', '--y', '54',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p567l721'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=225 wallet=829', history2)

    def test_terminal_p567_l9_2_generated_only(self):
        # Baloon_Trader second placement (l9_2 (185,160),
        # inv020_caster_trader, custom d447): no configured save
        # carries an L9_2 chunk, so the save-derived arm refuses;
        # generated arm verified headless first (probe7: TRADE via
        # reply 3498 = choose 1 in terminal rows too).
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p567l92')
        self.assertIn('0 L9_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p567l92-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1', 'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l9_2', '--x', '185', '--y', '160',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p567l92'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=766 '
            'x1 for 750.', history)
        self.assertIn('Wallets: Hero 1000->250; merchant 642->1392.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=250', history2)
        self.assertIn('merchant owner=226 wallet=1392', history2)

    def test_terminal_p517_l13_1_generated_only(self):
        # No configured save carries an L13_1 chunk: save-derived refuses.
        # Custom d517.age script: page 8868, choice 1 reaches TRADE.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p517l13')
        self.assertIn('0 L13_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p517l13-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 9',
            'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l13_1', '--x', '81', '--y', '46',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p517l13'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L13_1.P517_Boat_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=184 wallet=829', history2)

    def test_terminal_p517_l14_2_generated_only(self):
        # No configured save carries an L14_2 chunk: save-derived refuses.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p517l14')
        self.assertIn('0 L14_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p517l14-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 12',
            'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l14_2', '--x', '115', '--y', '150',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p517l14'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L13_1.P517_Boat_Trader buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=185 wallet=707', history2)

    def test_terminal_p195_l6_1_generated_only(self):
        # No configured save carries an L6_1 chunk: save-derived refuses.
        # Custom d195.age script: page 15738, choice 1 reaches TRADE.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p195l6')
        self.assertIn('0 L6_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p195l6-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 9',
            'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l6_1', '--x', '147', '--y', '168',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p195l6'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L6_2.P195_Capital_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=186 wallet=829', history2)

    def test_terminal_p447_l9_2_generated_only(self):
        # No configured save carries an L9_2 chunk: save-derived refuses.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p447l9')
        self.assertIn('0 L9_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p447l9-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 9',
            'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l9_2', '--x', '82', '--y', '212',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p447l9'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L9_2.P447_Trash_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=187 wallet=817', history2)

    def _check_p779_trade(self, level, target, key, seller, template, *,
                          generated_item, saved_item=None):
        def terminal(args, script):
            result = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', *args],
                cwd=ROOT, input=script, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout[-3000:])
            return result.stdout

        runs = assert_writable_target(ROOT / 'runs')
        runs.mkdir(exist_ok=True)
        with TemporaryDirectory(prefix=f'{key}-', dir=runs) as directory:
            slot0, slot1 = (Path(directory) / f'slot{i}.sav' for i in (0, 1))
            for path in (slot0, slot1):
                path.write_bytes(_save(path.name))
            cases = [('generated', slot0, generated_item, 1000, 642,
                      ['--trade-generation-level', '10',
                       '--trade-generation-seed', '3'])]
            if saved_item is None:
                with self.assertRaisesRegex(
                        SaveMerchantError, f'0 {level.upper()} chunks'):
                    load_trade_snapshot(str(slot1), generation_merchant=key)
            else:
                cases.append(('captured', slot1, saved_item, 64846, 5516, []))
            x, y = target
            for arm, source, item, buyer_before, seller_before, args in cases:
                with self.subTest(arm=arm):
                    instance, ref, price = item
                    buyer_after = buyer_before - price
                    seller_after = seller_before + price
                    checkpoint = str(Path(directory) / f'{arm}.json')
                    history = terminal(
                        ['--level', level, '--x', str(x), '--y', str(y),
                         '--trade-snapshot', str(source),
                         '--trade-generation-merchant', key, *args],
                        f'choose 1\ntrade-quote {instance}\n'
                        f'trade-buy {instance}\nsave {checkpoint}\nquit\n')
                    self.assertIn('Choice 1 -> reply 4456.', history)
                    self.assertIn(
                        f'(L0.P779_smith3) -> scripts\\inventory\\{template}.inv',
                        history)
                    wallet_note = (' (seller wallet approximate)'
                                   if arm == 'generated' else '')
                    self.assertIn(
                        f'Bound {arm} merchant ledger: revision=0 '
                        f'merchant=L0.P779_smith3 buyer_wallet={buyer_before} '
                        f'seller_wallet={seller_before}{wallet_note}.', history)
                    self.assertIn(f'unit_price={price} total={price} ', history)
                    self.assertIn(
                        f'PORT_ONLY {arm} merchant purchase: instance={instance} '
                        f'ref={ref} x1 for {price}.', history)
                    document = json.loads(Path(checkpoint).read_bytes())
                    self.assertEqual(document['schema'], 33)
                    self.assertEqual(
                        (document['identity']['level'], document['identity']['target']),
                        (level, [x, y]))
                    restored = terminal(['--resume-checkpoint', checkpoint],
                                        'trade-state\nquit\n')
                    self.assertIn('revision=1 merchant=L0.P779_smith3', restored)
                    self.assertIn(f'Hero owner=171 wallet={buyer_after} ', restored)
                    self.assertIn(f'merchant owner={seller} wallet={seller_after} ',
                                  restored)
                    self.assertIn(
                        f'last transfer: instance={instance} ref={ref} x1 '
                        f'price={price}; wallets Hero {buyer_before}->{buyer_after}, '
                        f'merchant {seller_before}->{seller_after}{wallet_note}',
                        restored)

    def test_terminal_p779_l12_3_generated_only(self):
        self._check_p779_trade(
            'l12_3', (95, 155), 'p779l123', 188, 'inv008_weapon_trader',
            generated_item=(107, 824, 37))

    def test_terminal_p779_l5_2_generated_and_saved(self):
        self._check_p779_trade(
            'l5_2', (180, 123), 'p779l52', 189, 'inv009_armor_trader',
            generated_item=(11, 261, 450), saved_item=(286, 264, 2157))

    def test_terminal_p779_l6_2_generated_only(self):
        self._check_p779_trade(
            'l6_2', (207, 25), 'p779l62', 190, 'inv009_armor_trader',
            generated_item=(11, 261, 450))

    def test_terminal_p661_l6_1_generated_only(self):
        # No configured save carries an L6_1 chunk: save-derived refuses.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p661l6')
        self.assertIn('0 L6_1 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p661l6-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 12',
            'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l6_1', '--x', '181', '--y', '34',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p661l6'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P661_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=180 wallet=707', history2)

    def test_terminal_p716_l11_2_generated_only(self):
        # No configured save carries an L11_2 chunk: save-derived refuses.
        from replay.save_merchant import (SaveMerchantError,
                                          load_trade_snapshot)
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        slot1_copy = out_dir / 'slot1-copy.sav'
        slot1_copy.write_bytes(_save('slot1.sav'))
        with self.assertRaises(SaveMerchantError) as ctx:
            load_trade_snapshot(
                str(slot1_copy), generation_merchant='p716l112')
        self.assertIn('0 L11_2 chunks', str(ctx.exception))
        checkpoint = out_dir / 'p716l112-generated-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'choose 1',
            'trade-quote 12',
            'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l11_2', '--x', '30', '--y', '141',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p716l112'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P716_traider1 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=181 wallet=707', history2)

    def test_walk_p56_l2_1_generated(self):
        # Walk arm for a second l2_1 merchant: l2_2_1 exit handoff into
        # l2_1, generalized schema-34 entry/walker validators.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p56-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L2_1.scr 294 844',
            'go 196 175', 'open', 'choose 1',
            'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l2_2_1', '--x', '110', '--y', '85',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p56'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L2_1.P56_Korchma_Trader2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L2_1.P56_Korchma_Trader2',
                      history2)
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=146 wallet=817', history2)
        self.assertIn('nearest=L2_1.P56_Korchma_Trader2@196,175 '
                      'distance=6', history2)

    def test_walk_p57_l2_1_generated(self):
        # Walk arm for the third l2_1 merchant: same l2_2_1 exit handoff
        # into l2_1, generalized schema-34 entry/walker validators.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p57-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L2_1.scr 294 844',
            'go 96 160', 'open', 'choose 1',
            'trade-quote 69', 'trade-buy 69',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l2_2_1', '--x', '110', '--y', '85',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p57'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L2_1.P57_Korchma_Trader3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L2_1.P57_Korchma_Trader3',
                      history2)
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=147 wallet=767', history2)
        self.assertIn('nearest=L2_1.P57_Korchma_Trader3@96,160 '
                      'distance=6', history2)

    def test_walk_p353_l2_1_generated(self):
        # Walk arm for the fourth l2_1 merchant: same l2_2_1 exit handoff
        # into l2_1; two-step dialogue 5742->5745->universal close.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p353-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L2_1.scr 294 844',
            'go 202 130', 'open', 'choose 1', 'choose 1',
            'trade-quote 107', 'trade-buy 107',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l2_2_1', '--x', '110', '--y', '85',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p353'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L2_1.P353_Krutaya_Mafia_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn(
            'revision=1 merchant=L2_1.P353_Krutaya_Mafia_Trader',
            history2)
        self.assertIn('Hero owner=171 wallet=963', history2)
        self.assertIn('merchant owner=148 wallet=679', history2)
        self.assertIn('nearest=L2_1.P353_Krutaya_Mafia_Trader@202,130 '
                      'distance=6', history2)

    def test_walk_p662_l3_2_generated(self):
        # Walk arm beyond l2_1: l3_1 fresh anchor -> exact tg_exit_L3_2
        # edge into l3_2 (pinned entry L3_2_e_L3_1 24,154,7; mask pixel
        # 2355,529 is the nearest active point to the stored trigger).
        # The direct l3_1->l3_3 edge needs a configured l3_1 save (absent);
        # l3_3 walk arm chains via l3_2 (test_walk_p662l33..._chained).
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p662l3-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L3_2.scr 2355 529',
            'go 152 201', 'open', 'choose 1',
            'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l3_1', '--x', '187', '--y', '93',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p662l3'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=939 '
            'x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L0.P662_potiontraider1',
                      history2)
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=157 wallet=817', history2)
        self.assertIn('nearest=L0.P662_potiontraider1@152,201 '
                      'distance=6', history2)

    def test_walk_p662l33_loopback_generated(self):
        # Loopback via sub-level l3_3_3: l3_1 start (187,93) ->
        # tg_exit_L3_2 (2355,529) -> l3_2 -> tg_exit_L3_3
        # (2425,1865) -> l3_3 -> tg_exit_L3_3_3 (4768,680) ->
        # l3_3_3 -> return tg_exit_L3_3 (646,610) via the exact
        # admitted edge ('l3_3_3','tg_exit_L3_3.scr','l3_3'), then
        # the same p662l33 purchase as the direct chained pin.
        self._walk_anchor_run(
            'l3_1', 187, 93,
            ['exit-select tg_exit_L3_2.scr 2355 529',
             'exit-select tg_exit_L3_3.scr 2425 1865',
             'exit-select tg_exit_L3_3_3.scr 4768 680',
             'exit-select tg_exit_L3_3.scr 646 610'],
            'p662l33', '111 74', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p662l33-loopback-walk-checkpoint.json', 813, 829, 176,
            'merchant',
            'nearest=L0.P662_potiontraider1@111,74 distance=6')

    def test_walk_p662l33_l3_3_4_loopback_generated(self):
        # Loopback via sub-level l3_3_4: l3_1 start (187,93) ->
        # tg_exit_L3_2 (2355,529) -> l3_2 -> tg_exit_L3_3
        # (2425,1865) -> l3_3 -> tg_exit_L3_3_4 (3582,1280) ->
        # l3_3_4 -> return tg_exit_L3_3 (819,505) via the exact
        # admitted edge ('l3_3_4','tg_exit_L3_3.scr','l3_3'), then
        # the same p662l33 purchase as the direct chained pin.
        self._walk_anchor_run(
            'l3_1', 187, 93,
            ['exit-select tg_exit_L3_2.scr 2355 529',
             'exit-select tg_exit_L3_3.scr 2425 1865',
             'exit-select tg_exit_L3_3_4.scr 3582 1280',
             'exit-select tg_exit_L3_3.scr 819 505'],
            'p662l33', '111 74', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p662l33-l3_3_4-loopback-walk-checkpoint.json', 813, 829, 176,
            'merchant',
            'nearest=L0.P662_potiontraider1@111,74 distance=6')

    def test_walk_p662l33_l3_3_5_loopback_generated(self):
        # Loopback via sub-level l3_3_5: l3_1 start (187,93) ->
        # tg_exit_L3_2 (2355,529) -> l3_2 -> tg_exit_L3_3
        # (2425,1865) -> l3_3 -> tg_exit_L3_3_5 (2483,1102) ->
        # l3_3_5 -> return tg_exit_L3_3 (671,575) via the exact
        # admitted edge ('l3_3_5','tg_exit_L3_3.scr','l3_3'), then
        # the same p662l33 purchase as the direct chained pin.
        self._walk_anchor_run(
            'l3_1', 187, 93,
            ['exit-select tg_exit_L3_2.scr 2355 529',
             'exit-select tg_exit_L3_3.scr 2425 1865',
             'exit-select tg_exit_L3_3_5.scr 2483 1102',
             'exit-select tg_exit_L3_3.scr 671 575'],
            'p662l33', '111 74', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p662l33-l3_3_5-loopback-walk-checkpoint.json', 813, 829, 176,
            'merchant',
            'nearest=L0.P662_potiontraider1@111,74 distance=6')

    def test_walk_p662_l3_2_2_loopback_generated(self):
        # Loopback via sub-level l3_2_2: l3_1 start (187,93) ->
        # tg_exit_L3_2 (2355,529) -> l3_2 -> tg_exit_L3_2_2
        # (1003,283) -> l3_2_2 -> return tg_exit_L3_2 (208,562)
        # via the exact admitted edge
        # ('l3_2_2','tg_exit_L3_2.scr','l3_2'), then the same
        # p662l3 purchase as the direct walk pin.
        self._walk_anchor_run(
            'l3_1', 187, 93,
            ['exit-select tg_exit_L3_2.scr 2355 529',
             'exit-select tg_exit_L3_2_2.scr 1003 283',
             'exit-select tg_exit_L3_2.scr 208 562'],
            'p662l3', '152 201', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p662l3-l3_2_2-loopback-checkpoint.json', 825, 817, 157,
            'merchant',
            'nearest=L0.P662_potiontraider1@152,201 distance=6')

    def test_walk_p662_l3_2_3_loopback_generated(self):
        # Loopback via sub-level l3_2_3: l3_1 start (187,93) ->
        # tg_exit_L3_2 (2355,529) -> l3_2 -> tg_exit_L3_2_3
        # (1641,841) -> l3_2_3 -> return tg_exit_L3_2 (191,418)
        # via the exact admitted edge
        # ('l3_2_3','tg_exit_L3_2.scr','l3_2'), then the same
        # p662l3 purchase as the direct walk pin.
        self._walk_anchor_run(
            'l3_1', 187, 93,
            ['exit-select tg_exit_L3_2.scr 2355 529',
             'exit-select tg_exit_L3_2_3.scr 1641 841',
             'exit-select tg_exit_L3_2.scr 191 418'],
            'p662l3', '152 201', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p662l3-l3_2_3-loopback-checkpoint.json', 825, 817, 157,
            'merchant',
            'nearest=L0.P662_potiontraider1@152,201 distance=6')

    def test_walk_p662_l3_2_loopback_generated(self):
        # Loopback: l3_1 start (187,93) -> tg_exit_L3_2 (2355,529)
        # -> l3_2 -> tg_exit_L3_2_1 (417,1072) -> l3_2_1 -> return
        # tg_exit_L3_2 (843,728) via the exact admitted edge
        # ('l3_2_1','tg_exit_L3_2.scr','l3_2') to entry
        # L3_2_e_L3_2_1 -> p662l3 purchase + resume.
        self._walk_anchor_run(
            'l3_1', 187, 93,
            ['exit-select tg_exit_L3_2.scr 2355 529',
             'exit-select tg_exit_L3_2_1.scr 417 1072',
             'exit-select tg_exit_L3_2.scr 843 728'],
            'p662l3', '152 201', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p662l3-loopback-checkpoint.json', 825, 817, 157, 'merchant',
            'nearest=L0.P662_potiontraider1@152,201 distance=6')

    def test_walk_p662l33_l3_3_generated_chained(self):
        # Chained walk arm into l3_3: fresh l3_1 anchor -> exit-select
        # tg_exit_L3_2 (2355,529) into l3_2 -> exit-select tg_exit_L3_3
        # (2425,1865, nearest active point to stored trigger 2378,1811)
        # into l3_3 (entry L3_3_e_L3_2). No configured l3_1 save needed.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p662l33-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L3_2.scr 2355 529',
            'exit-select tg_exit_L3_3.scr 2425 1865',
            'go 111 74', 'open', 'choose 1',
            'trade-quote 9', 'trade-buy 9',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l3_1', '--x', '187', '--y', '93',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p662l33'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 ref=413 '
            'x1 for 187.', history)
        self.assertIn('Wallets: Hero 1000->813; merchant 642->829.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L0.P662_potiontraider1',
                      history2)
        self.assertIn('Hero owner=171 wallet=813', history2)
        self.assertIn('merchant owner=176 wallet=829', history2)
        self.assertIn('nearest=L0.P662_potiontraider1@111,74 '
                      'distance=6', history2)

    def _walk_chain_run(self, merchant, extra_hops, go_target, buy_id,
                        bound_line, purchase_line, wallets_line,
                        checkpoint_name, hero_wallet, merch_wallet,
                        merch_owner, merch_label, nearest_line, *,
                        expected_committed=None):
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / checkpoint_name
        checkpoint.unlink(missing_ok=True)
        lines = ['exit-select tg_exit_RL_24.scr 2586 1974',
                 'exit-select tg_exit_RL_40.scr 923 0',
                 'exit-select tg_exit_L41.scr 1704 0',
                 'exit-select tg_exit_L14_1.scr 1946 1007']
        lines += extra_hops
        lines += ['go %s' % go_target, 'open', 'choose 1',
                  'trade-quote %d' % buy_id, 'trade-buy %d' % buy_id,
                  'save ' + str(checkpoint), 'quit', '']
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l10_1', '--x', '210', '--y', '125',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', merchant],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate('\n'.join(lines), timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(bound_line, history)
        self.assertIn(purchase_line, history)
        self.assertIn(wallets_line, history)
        self.assertTrue(checkpoint.exists(), history[-3000:])
        if expected_committed is not None:
            payload = checkpoint.read_bytes()
            document = json.loads(payload)
            self.assertEqual(document['schema'], 34)
            self.assertEqual(document['committed'], expected_committed)
            roundtrip = out_dir / f'{checkpoint.stem}-roundtrip.json'
            roundtrip.unlink(missing_ok=True)
            next_commands = f'trade-state\nstatus\nsave {roundtrip}\nquit\n'
        else:
            next_commands = 'trade-state\nstatus\nquit\n'
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate(next_commands, timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=%d' % hero_wallet, history2)
        self.assertIn('%s owner=%d wallet=%d'
                      % (merch_label, merch_owner, merch_wallet), history2)
        self.assertIn(nearest_line, history2)
        if expected_committed is not None:
            self.assertTrue(roundtrip.exists(), history2[-3000:])
            self.assertEqual(roundtrip.read_bytes(), payload)

    def test_walk_p736l14_l14_1_generated_chained(self):
        # 4-hop chain l10_1 -> RL_24 -> RL_40 -> L41 -> L14_1; L41
        # geometry binds rl_31 (no own .lvl), entries for rl_24/rl_40/
        # l41/l14_1 resolve from the multiplayer SEFs.
        self._walk_chain_run(
            'p736l14', [], '159 193', 69,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P736_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.',
            'Wallets: Hero 1000->875; merchant 642->767.',
            'p736l14-walk-checkpoint.json', 875, 767, 166,
            'merchant',
            'nearest=L0.P736_spelltraider2@159,193 distance=6')

    def test_walk_p736l14_loopback_l14_2_generated(self):
        # Loopback: l10_1 chain to L14_1, tg_exit_L14_2 (1468,0)
        # into l14_2, return tg_exit_L14_1 (0,1843) via the exact
        # admitted edge ('l14_2','tg_exit_L14_1.scr','l14_1') to
        # entry L14_1_e_L14_2, then generated purchase at
        # p736l14. The return entry centre is void-blocked but
        # native-admissible, so the walker stays on the cell lattice
        # and walk checkpoint save succeeds (purchase lines bind).
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p736l14-loopback-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        lines = [
            'exit-select tg_exit_RL_24.scr 2586 1974',
            'exit-select tg_exit_RL_40.scr 923 0',
            'exit-select tg_exit_L41.scr 1704 0',
            'exit-select tg_exit_L14_1.scr 1946 1007',
            'exit-select tg_exit_L14_2.scr 1468 0',
            'exit-select tg_exit_L14_1.scr 0 1843',
            'go 159 193', 'open', 'choose 1',
            'trade-quote 69', 'trade-buy 69', 'status',
            'save ' + str(checkpoint), 'quit', '',
        ]
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l10_1', '--x', '210', '--y', '125',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p736l14'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate('\n'.join(lines), timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L14_2.scr', history)
        self.assertIn(
            'Exit point selected: script=tg_exit_L14_1.scr '
            'resource=levels\\pack\\l14_2\\bitmaps\\triggers\\'
            'trigger_13.csx point=[0, 1843]', history)
        self.assertIn('target=L14_1 entry=L14_1_e_L14_2', history)
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P736_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertIn(
            'nearest=L0.P736_spelltraider2@159,193 distance=6', history)
        self.assertIn('Saved', history)
        self.assertTrue(checkpoint.exists())

    def test_walk_p526l14_l14_1_generated_chained(self):
        # The repeated P526 ID in l11_1_2 is a quest NPC, not this trader.
        self._walk_chain_run(
            'p526l14', [], '118 205', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L11.P526_Literate_Smith buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p526l14-walk-checkpoint.json', 963, 679, 191,
            'merchant',
            'nearest=L11.P526_Literate_Smith@118,205 distance=6',
            expected_committed={'L10_smith_povtor': 1.0})

    def test_walk_p388l14_l14_2_generated_chained(self):
        # 5-hop chain, one more tg_exit_L14_2 hop into l14_2 (Gryn
        # person_id placement with inv009).
        self._walk_chain_run(
            'p388l14', ['exit-select tg_exit_L14_2.scr 1468 0'],
            '95 193', 11,
            'Bound generated Gryn ledger: revision=0 '
            'merchant=L1_2.P388_Kojemyaka buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated Gryn purchase: instance=11 '
            'ref=261 x1 for 450.',
            'Wallets: Hero 1000->550; Gryn 642->1092.',
            'p388l14-walk-checkpoint.json', 550, 1092, 167, 'Gryn',
            'nearest=L1_2.P388_Kojemyaka@95,193 distance=6')

    def test_walk_p472l10_l10_2_generated_direct(self):
        # Direct admitted edge l10_1 -> tg_exit_L10_2.scr -> l10_2
        # (representative point from native_trigger_domain); P472
        # alchemist purchase pinned on the reached level.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p472l10-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        lines = ['exit-select tg_exit_L10_2.scr 2880 262', 'go 174 266',
                 'open', 'choose 1', 'trade-quote 9', 'trade-buy 9',
                 'save ' + str(checkpoint), 'quit', '']
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l10_1', '--x', '210', '--y', '125',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p472l10'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate('\n'.join(lines), timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L6_2.P472_Marvian_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.', history)
        self.assertIn('Wallets: Hero 1000->825; merchant 642->817.',
                      history)
        self.assertTrue(checkpoint.exists(), history[-3000:])
        payload = checkpoint.read_bytes()
        document = json.loads(payload)
        self.assertEqual(document['schema'], 34)
        self.assertEqual(document['committed'], {'traider_povtor': 1.0})
        roundtrip = out_dir / 'p472l10-walk-roundtrip.json'
        roundtrip.unlink(missing_ok=True)
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate(
            'trade-state\nstatus\nsave %s\nquit\n' % roundtrip,
            timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=825', history2)
        self.assertIn('merchant owner=183 wallet=817', history2)
        self.assertIn(
            'nearest=L6_2.P472_Marvian_Potion_Trader@174,266 distance=6',
            history2)
        self.assertTrue(roundtrip.exists(), history2[-3000:])
        self.assertEqual(roundtrip.read_bytes(), payload)

    def test_walk_p707l11_loopback_generated(self):
        # Loopback via l11_2: l11_1 anchor (194,128) ->
        # tg_exit_L11_2 (2548,0) -> l11_2 -> return tg_exit_L11_1
        # (2107,1455) via the exact admitted edge
        # ('l11_2','tg_exit_L11_1.scr','l11_1') to entry
        # L11_1_e_L11_2, then the same p707l11 purchase as the
        # direct anchor pin. The return entry centre is void-blocked
        # but native-admissible, so the walker stays on the cell
        # lattice and walk checkpoint save succeeds (purchase lines bind).
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p707l11-loopback-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        lines = [
            'exit-select tg_exit_L11_2.scr 2548 0',
            'exit-select tg_exit_L11_1.scr 2107 1455',
            'go 81 153', 'open', 'choose 1',
            'trade-quote 69', 'trade-buy 69', 'status',
            'save ' + str(checkpoint), 'quit', '',
        ]
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l11_1', '--x', '194', '--y', '128',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p707l11'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate('\n'.join(lines), timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L11_2.scr', history)
        self.assertIn(
            'Exit point selected: script=tg_exit_L11_1.scr', history)
        self.assertIn('target=L11_1 entry=L11_1_e_L11_2', history)
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertIn(
            'nearest=L0.P707_spelltraider2@81,153 distance=6', history)
        self.assertIn('Saved', history)
        self.assertTrue(checkpoint.exists())

    def test_walk_p707l11_l11_1_generated_anchor(self):
        # Fresh-anchor walk arm into l11_1 (no tg_exit chain reaches it):
        # anchor cell (194,128) is the packaged entry L11_1_e_L11_1_2;
        # the L11_1_e_L11_2 entry cell (232,19) origin is blocked.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p707l11-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'go 81 153', 'open', 'choose 1',
            'trade-quote 69', 'trade-buy 69',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l11_1', '--x', '194', '--y', '128',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p707l11'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L0.P707_spelltraider2',
                      history2)
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=158 wallet=767', history2)
        self.assertIn('nearest=L0.P707_spelltraider2@81,153 '
                      'distance=6', history2)  # native 8-dir anchor approach

    def _walk_anchor_run(self, level, x, y, hops, merchant, go_target,
                         buy_id, bound_line, purchase_line, wallets_line,
                         checkpoint_name, hero_wallet, merch_wallet,
                         merch_owner, merch_label, nearest_line,
                         choice='1'):
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / checkpoint_name
        checkpoint.unlink(missing_ok=True)
        lines = list(hops)
        lines += ['go %s' % go_target, 'open', 'choose %s' % choice,
                  'trade-quote %d' % buy_id, 'trade-buy %d' % buy_id,
                  'save ' + str(checkpoint), 'quit', '']
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', level, '--x', str(x), '--y', str(y),
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', merchant],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate('\n'.join(lines), timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(bound_line, history)
        self.assertIn(purchase_line, history)
        self.assertIn(wallets_line, history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=%d' % hero_wallet, history2)
        self.assertIn('%s owner=%d wallet=%d'
                      % (merch_label, merch_owner, merch_wallet), history2)
        self.assertIn(nearest_line, history2)

    def test_walk_p876_l2_1_generated_chained(self):
        # Old_wizard (l2_1 (185,157)) via the l2_2_1 anchor chain.
        self._walk_anchor_run(
            'l2_2_1', 110, 85, ['exit-select tg_exit_L2_1.scr 294 844'],
            'p876l21', '185 157', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P876_Old_wizard buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=766 x1 for 750.',
            'Wallets: Hero 1000->250; merchant 642->1392.',
            'p876l21-walk-checkpoint.json', 250, 1392, 197, 'merchant',
            'nearest=L0.P876_Old_wizard@185,157 distance=6')

    def test_walk_p696_l2_1_generated_chained(self):
        # Citizen9 (l2_1 (264,197)) via the l2_2_1 anchor chain.
        self._walk_anchor_run(
            'l2_2_1', 110, 85, ['exit-select tg_exit_L2_1.scr 294 844'],
            'p696l21', '264 197', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P696_citizen9 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p696l21-walk-checkpoint.json', 813, 829, 198, 'merchant',
            'nearest=L0.P696_citizen9@264,197 distance=6')

    def test_walk_p589_l2_1_generated_chained(self):
        # Kor_AferistFriend (l2_1 (149,126)) via the l2_2_1 anchor
        # chain; custom d589 trade reply is choose 3.
        self._walk_anchor_run(
            'l2_2_1', 110, 85, ['exit-select tg_exit_L2_1.scr 294 844'],
            'p589l21', '149 126', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L2.P589_Kor_AferistFriend buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p589l21-walk-checkpoint.json', 900, 707, 216, 'merchant',
            'nearest=L2.P589_Kor_AferistFriend@149,126 distance=6',
            choice='3')

    def test_walk_p662_l1_2_generated_chained(self):
        # Potiontraider1 inside l1_2 via the l1_1 anchor chain
        # (tg_exit_L1_2 pixel 408,443).
        self._walk_anchor_run(
            'l1_1', 36, 60, ['exit-select tg_exit_L1_2.scr 408 443'],
            'p662', '155 123', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p662l1_2-walk-checkpoint.json', 825, 817, 140, 'merchant',
            'nearest=L0.P662_potiontraider1@155,123 distance=6')

    def test_walk_p707_l1_2_generated_chained(self):
        # Spelltraider2 inside l1_2 via the l1_1 anchor chain.
        self._walk_anchor_run(
            'l1_1', 36, 60, ['exit-select tg_exit_L1_2.scr 408 443'],
            'p707', '140 135', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=766 x1 for 750.',
            'Wallets: Hero 1000->250; merchant 642->1392.',
            'p707l1_2-walk-checkpoint.json', 250, 1392, 141, 'merchant',
            'nearest=L0.P707_spelltraider2@140,135 distance=6')

    def test_walk_p655_l1_2_generated_chained(self):
        # Weapontraides1 inside l1_2 via the l1_1 anchor chain.
        self._walk_anchor_run(
            'l1_1', 36, 60, ['exit-select tg_exit_L1_2.scr 408 443'],
            'p655', '221 173', 10,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P655_weapontraides1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=10 '
            'ref=256 x1 for 850.',
            'Wallets: Hero 1000->150; merchant 642->1492.',
            'p655l1_2-walk-checkpoint.json', 150, 1492, 142, 'merchant',
            'nearest=L0.P655_weapontraides1@221,173 distance=6')

    def test_walk_p448_l1_2_generated_chained(self):
        # Life Potion Trader inside l1_2 via the l1_1 anchor chain.
        self._walk_anchor_run(
            'l1_1', 36, 60, ['exit-select tg_exit_L1_2.scr 408 443'],
            'p448', '200 149', 1,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P448_Life_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=1 '
            'ref=439 x1 for 250.',
            'Wallets: Hero 1000->750; merchant 607->857.',
            'p448l1_2-walk-checkpoint.json', 750, 857, 143, 'merchant',
            'nearest=L0.P448_Life_Potion_Trader@200,149 distance=6')

    def test_walk_p711_l1_2_generated_chained(self):
        # Citizen8 inside l1_2 via the l1_1 anchor chain.
        self._walk_anchor_run(
            'l1_1', 36, 60, ['exit-select tg_exit_L1_2.scr 408 443'],
            'p711', '157 144', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P711_citizen8 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p711l1_2-walk-checkpoint.json', 813, 829, 144, 'merchant',
            'nearest=L0.P711_citizen8@157,144 distance=6')

    def test_walk_p88_l3_1_2_generated_chained(self):
        # Ra_Town_Jeveler (l3_1_2 (53,40)) via the l3_1 anchor chain;
        # custom d88 trade reply is choose 2.
        self._walk_anchor_run(
            'l3_1', 194, 64, ['exit-select tg_exit_L3_1_2.scr 777 135'],
            'p88l312', '53 40', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L3.P88_Ra_Town_Jeveler buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p88l312-walk-checkpoint.json', 900, 707, 223, 'merchant',
            'nearest=L3.P88_Ra_Town_Jeveler@53,40 distance=6',
            choice='2')

    def test_walk_p174_l9_2_1_generated_chained(self):
        # Documents_Maker (l9_2_1 (149,120)) via the l9_1 anchor chain
        # through l9_2; generic barman dialogue trade reply is choose 1.
        self._walk_anchor_run(
            'l9_1', 199, 76,
            ['exit-select tg_exit_L9_2.scr 2596 627',
             'exit-select tg_exit_L9_2_1.scr 597 1198'],
            'p174l921', '149 120', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L7_2.P174_Documents_Maker buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p174l921-walk-checkpoint.json', 813, 829, 215, 'merchant',
            'nearest=L7_2.P174_Documents_Maker@149,120 distance=6')

    def test_walk_p418_l12_2_2_generated_chained(self):
        # Prolem_Ustranitel (l12_2_2 (146,117)) via the l12_1 anchor
        # chain through l12_2 and l12_3; generic barman dialogue.
        self._walk_anchor_run(
            'l12_1', 37, 43,
            ['exit-select tg_exit_L12_2.scr 387 323',
             'exit-select tg_exit_L12_3.scr 0 818',
             'exit-select tg_exit_L12_2_2.scr 1784 94'],
            'p418l122', '146 117', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L7_2.P418_Prolem_Ustranitel buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p418l122-walk-checkpoint.json', 813, 829, 219, 'merchant',
            'nearest=L7_2.P418_Prolem_Ustranitel@146,117 distance=6')

    def test_walk_p570_l42_generated_anchor(self):
        # Marvia civil2 (l42 (70,61)) at the fresh l42 anchor itself
        # (entry L42_e_L42_1 (50,69); the GM entry origin is blocked);
        # universal traider dialogue trade reply is choose 1.
        self._walk_anchor_run(
            'l42', 50, 69, [],
            'p570l42', '70 61', 59,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P570_Marvia_civil2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=59 '
            'ref=436 x1 for 562.',
            'Wallets: Hero 1000->438; merchant 642->1204.',
            'p570l42-walk-checkpoint.json', 438, 1204, 207, 'merchant',
            'nearest=L0.P570_Marvia_civil2@70,61 distance=6')

    def test_walk_p570_l42_loopback_generated(self):
        # Loopback: l42 anchor -> tg_exit_L42_1 (569,537) -> l42_1
        # -> return tg_exit_L42 (287,654) via the exact admitted
        # edge ('l42_1','tg_exit_L42.scr','l42') to entry
        # L42_e_L42_1 -> p570l42 purchase + schema-34 resume.
        self._walk_anchor_run(
            'l42', 50, 69,
            ['exit-select tg_exit_L42_1.scr 569 537',
             'exit-select tg_exit_L42.scr 287 654'],
            'p570l42', '70 61', 59,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P570_Marvia_civil2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=59 '
            'ref=436 x1 for 562.',
            'Wallets: Hero 1000->438; merchant 642->1204.',
            'p570l42-loopback-checkpoint.json', 438, 1204, 207, 'merchant',
            'nearest=L0.P570_Marvia_civil2@70,61 distance=6')

    def test_walk_p348_l42_1_generated_chained(self):
        # Marvian_Tipograf3 (l42_1 (79,63)) via the fresh l42 anchor
        # and tg_exit_L42_1; universal traider dialogue trade reply.
        self._walk_anchor_run(
            'l42', 50, 69, ['exit-select tg_exit_L42_1.scr 569 537'],
            'p348l421', '79 63', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L3_2.P348_Marvian_Tipograf3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=766 x1 for 750.',
            'Wallets: Hero 1000->250; merchant 642->1392.',
            'p348l421-walk-checkpoint.json', 250, 1392, 208, 'merchant',
            'nearest=L3_2.P348_Marvian_Tipograf3@79,63 distance=6')

    def test_walk_p324_l19_generated_anchor(self):
        # Bugs_Traders_Concurent1 (l19 (253,120)) at the fresh l19
        # anchor itself (partner entry L19_e_L19_2 (186,98); all four
        # l19 entrance origins are unblocked); custom d89_1 trade
        # reply is choose 4.
        self._walk_anchor_run(
            'l19', 186, 98, [],
            'p324l19', '253 120', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P324_Bugs_Traders_Concurent1 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p324l19-walk-checkpoint.json', 900, 707, 217, 'merchant',
            'nearest=L0.P324_Bugs_Traders_Concurent1@253,120 distance=6',
            choice='4')

    def test_walk_p324_l19_loopback_generated(self):
        # Loopback: l19 anchor -> tg_exit_L19_2 (2252,784) ->
        # l19_2 -> return tg_exit_L19 (208,562) via the exact
        # admitted edge ('l19_2','tg_exit_L19.scr','l19') to entry
        # L19_e_L19_2 -> p324l19 purchase (choose 4) + resume.
        self._walk_anchor_run(
            'l19', 186, 98,
            ['exit-select tg_exit_L19_2.scr 2252 784',
             'exit-select tg_exit_L19.scr 208 562'],
            'p324l19', '253 120', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P324_Bugs_Traders_Concurent1 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p324l19-loopback-checkpoint.json', 900, 707, 217, 'merchant',
            'nearest=L0.P324_Bugs_Traders_Concurent1@253,120 distance=6',
            choice='4')

    def test_walk_p324_l19_4_loopback_generated(self):
        # Loopback via sub-level l19_4: l19 anchor (186,98) ->
        # tg_exit_L19_4 (1431,461) -> l19_4 -> return tg_exit_L19
        # (646,610) via the exact admitted edge
        # ('l19_4','tg_exit_L19.scr','l19'), then the same p324l19
        # purchase (choose 4) as the direct anchor pin.
        self._walk_anchor_run(
            'l19', 186, 98,
            ['exit-select tg_exit_L19_4.scr 1431 461',
             'exit-select tg_exit_L19.scr 646 610'],
            'p324l19', '253 120', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P324_Bugs_Traders_Concurent1 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p324l19-l19_4-loopback-checkpoint.json', 900, 707, 217,
            'merchant',
            'nearest=L0.P324_Bugs_Traders_Concurent1@253,120 distance=6',
            choice='4')

    def test_walk_p166_l19_4_generated_chained(self):
        # Varuh (l19_4 (19,50)) via the fresh l19 anchor and
        # tg_exit_L19_4; custom d166 trade reply is choose 2.
        self._walk_anchor_run(
            'l19', 186, 98, ['exit-select tg_exit_L19_4.scr 1431 461'],
            'p166l194', '19 50', 59,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L50.P166_Varuh buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=59 '
            'ref=436 x1 for 562.',
            'Wallets: Hero 1000->438; merchant 642->1204.',
            'p166l194-walk-checkpoint.json', 438, 1204, 196, 'merchant',
            'nearest=L50.P166_Varuh@19,50 distance=6',
            choice='2')

    def test_walk_p114_l19_2_generated_chained(self):
        # Volkodlak_Human (l19_2 (52,41)) via the fresh l19 anchor and
        # tg_exit_L19_2; the destination entry origin is blocked and
        # the arrival adjustment lands at offset (+7,-8); custom d114
        # trade reply is choose 3.
        self._walk_anchor_run(
            'l19', 186, 98, ['exit-select tg_exit_L19_2.scr 2252 784'],
            'p114l192', '52 41', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L62.P114_Volkodlak_Human buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p114l192-walk-checkpoint.json', 813, 829, 220, 'merchant',
            'nearest=L62.P114_Volkodlak_Human@52,41 distance=6',
            choice='3')

    def test_walk_gryn_l1_1_anchor_generated(self):
        # Gryn (l1_2 (238,266)) via the fresh l1_1 anchor (partner
        # entry L1_1_e_L1_2 (36,60)) and tg_exit_L1_2 (supported by
        # WALK_DESTINATIONS); Gryn dialogue needs choose 2 then 1.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'gryn-l1_1walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L1_2.scr 408 443',
            'go L1_2.P388_Kojemyaka',
            'open', 'choose 2', 'choose 1',
            'trade-quote 106', 'trade-buy 106', 'trade-state',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_1', '--x', '36', '--y', '60',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertEqual(history.count(
            'Bound generated Gryn ledger: revision=0 '
            'merchant=L1_2.P388_Kojemyaka buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).'), 1)
        self.assertIn(
            'PORT_ONLY generated Gryn purchase: instance=106 ref=824 x1 '
            'for 112.', history)
        self.assertIn('Wallets: Hero 1000->888; Gryn 642->754.', history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        history2, _ = proc2.communicate('trade-state\nquit\n', timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L1_2.P388_Kojemyaka', history2)
        self.assertIn('Hero owner=171 wallet=888', history2)
        self.assertIn('Gryn owner=138 wallet=754', history2)
        self.assertIn(
            'seller wallet approximate (first generated 812 stack).',
            history2)

    def test_walk_town_circuit_arrival_l1_3(self):
        # Town circuit subset: fresh l1_1 anchor -> exit-select
        # tg_exit_L1_2 (408,443) -> l1_2 -> exit-select
        # tg_exit_L1_3 (3843,281) -> arrival on l1_3 at the
        # packaged entry cell (8,324). Both edges are supported by
        # the destination-level walk gate (l1_2/l1_3 in
        # WALK_DESTINATIONS). Under native admission the priest at
        # (152,34) is reachable (void footprint segmented the route);
        # arrival opens his page.
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_1', '--x', '36', '--y', '60'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script = '\n'.join([
            'exit-select tg_exit_L1_2.scr 408 443',
            'exit-select tg_exit_L1_3.scr 3843 281',
            'go 152 34', 'open', 'status', 'quit', '',
        ])
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L1_2.scr', history)
        self.assertIn('target=L1_2 entry=L1_2_e_L1_1', history)
        self.assertIn(
            'Exit point selected: script=tg_exit_L1_3.scr', history)
        self.assertIn('target=L1_3 entry=L1_3_e_L1_2', history)
        self.assertIn('Arrived: speaker=L0.P741_priest1@152,34', history)
        self.assertIn('Page 3791 (L0.P741_priest1)', history)
        self.assertIn('cell=158,40 blocked=False '
                      'nearest=L0.P741_priest1@152,34 distance=6', history)

    def test_walk_asset36_arrival_l1_2_6(self):
        # RE-C665 r2 (2986): asset36 tg_exit_L1_2_6 native trip bound
        # (anchor-offset carrier click + door_supracseno sprite/feet
        # legs, arrival grid (83,77) pos (1002,697)). Port arrival-only
        # pin (no merchant on l1_2_6): l1_1 anchor -> tg_exit_L1_2 ->
        # tg_exit_L1_2_6 (1458,2623) -> cell (83,77) + save/resume.
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_1', '--x', '36', '--y', '60'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script = '\n'.join([
            'exit-select tg_exit_L1_2.scr 408 443',
            'exit-select tg_exit_L1_2_6.scr 1458 2623',
            'status',
            'quit', '',
        ])
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L1_2_6.scr '
            'resource=levels\\pack\\l1_2\\bitmaps\\triggers\\'
            'trigger_36.csx point=[1458, 2623]', history)
        self.assertIn('target=L1_2_6 entry=L1_2_6_e_L1_2', history)
        self.assertIn(
            'Exit handoff: L1_2_6 entry=L1_2_6_e_L1_2 '
            'x=83 y=77 direction=1', history)
        self.assertIn('cell=83,77 blocked=False', history)
        # Save/resume not pinned here: this walk context refuses
        # save ('no earned calculated Hero owner is available to save',
        # observed 2986); arrival-only pin like town circuit.

    def test_walk_asset45_arrival_l1_2_10(self):
        # RE-C665 r2 (2987): asset45 tg_exit_L1_2_10 native trip bound
        # (door_reshetka sprite+feet1, arrival grid (59,69) pos
        # (714,625)). Port arrival-only pin (no merchant): l1_1 anchor
        # -> tg_exit_L1_2 -> tg_exit_L1_2_10 (2397,2796) -> (59,69).
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_1', '--x', '36', '--y', '60'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script = '\n'.join([
            'exit-select tg_exit_L1_2.scr 408 443',
            'exit-select tg_exit_L1_2_10.scr 2397 2796',
            'status',
            'quit', '',
        ])
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L1_2_10.scr '
            'resource=levels\\pack\\l1_2\\bitmaps\\triggers\\'
            'trigger_45.csx point=[2397, 2796]', history)
        self.assertIn('target=L1_2_10 entry=L1_2_10_e_L1_2', history)
        self.assertIn(
            'Exit handoff: L1_2_10 entry=L1_2_10_e_L1_2 '
            'x=59 y=69 direction=1', history)
        self.assertIn('x=714 y=625 cell=59,69 blocked=False', history)

    def test_walk_asset26_arrival_l1_2_1(self):
        # RE-C665 r2 (2988): asset26 tg_exit_L1_2_1 native trip bound
        # (door_high sprite + feet3 (1188,586), arrival grid (64,76)
        # pos (774,688)). Port arrival-only pin (no merchant): l1_1
        # anchor -> tg_exit_L1_2 -> tg_exit_L1_2_1 -> (64,76).
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_1', '--x', '36', '--y', '60'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script = '\n'.join([
            'exit-select tg_exit_L1_2.scr 408 443',
            'exit-select tg_exit_L1_2_1.scr 1188 586',
            'status',
            'quit', '',
        ])
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L1_2_1.scr '
            'resource=levels\\pack\\l1_2\\bitmaps\\triggers\\'
            'trigger_26.csx point=[1188, 586]', history)
        self.assertIn('target=L1_2_1 entry=L1_2_1_e_L1_2', history)
        self.assertIn(
            'Exit handoff: L1_2_1 entry=L1_2_1_e_L1_2 '
            'x=64 y=76 direction=1', history)
        self.assertIn('x=774 y=688 cell=64,76 blocked=False', history)

    def test_walk_exit_go_feet_goals_c665_edges(self):
        # RE-C666 (2990): ordinary exit-go consumer for the four C665
        # L1_2 interior edges must goal an ACTIVE mask pixel (native
        # rule 2989: hero point on active pixel fires). Assets 36/45
        # previously goaled inactive cell centers (1434,2605) /
        # (2382,2776); feet flags now restrict to active-center cells.
        from replay.travel import native_trigger_domain, _levels_pak
        levels_pak = _levels_pak()
        cases = [
            ('tg_exit_L1_2_6.scr', (1446, 2605), '83,77'),
            ('tg_exit_L1_2_10.scr', (2394, 2776), '59,69'),
            ('tg_exit_L1_2_1.scr', (1182, 580), '64,76'),
            ('tg_exit_L1_2_2.scr', (1098, 1732), '29,71'),
        ]
        for script_name, endpoint, arrival in cases:
            active = set(native_trigger_domain(
                levels_pak, 'L1_2', script_name)['active_points'])
            self.assertIn(endpoint, active, script_name)
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--walk', '--level', 'l1_1', '--x', '36', '--y', '60'],
                cwd=str(ROOT), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            script = '\n'.join([
                'exit-select tg_exit_L1_2.scr 408 443',
                f'exit-go {script_name}',
                'status',
                'quit', '',
            ])
            history, _ = proc.communicate(script, timeout=300)
            self.assertEqual(proc.returncode, 0, history[-3000:])
            self.assertIn(
                'endpoint=%d,%d' % endpoint, history)
            self.assertIn(f'cell={arrival} blocked=False', history)

    def test_walk_return_asset45_l1_2_10_to_l1_2(self):
        # RE-C666 (2991): on-foot return L1_2_10 -> L1_2 bound
        # natively (interior door_to_street passage, step onto active
        # pixel (720,650) fired; arrival grid (203,313) pos
        # (2442,2821)). Port round-trip pin: outbound exit-select
        # then reverse exit-select back to the packaged entry.
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_1', '--x', '36', '--y', '60'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script = '\n'.join([
            'exit-select tg_exit_L1_2.scr 408 443',
            'exit-select tg_exit_L1_2_10.scr 2397 2796',
            'exit-select tg_exit_L1_2.scr 720 650',
            'status',
            'quit', '',
        ])
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L1_2.scr '
            'resource=levels\\pack\\tl29\\bitmaps\\triggers\\'
            'trigger_5.csx point=[720, 650]', history)
        self.assertIn('target=L1_2 entry=L1_2_e_L1_2_10', history)
        self.assertIn(
            'Exit handoff: L1_2 entry=L1_2_e_L1_2_10 '
            'x=203 y=313 direction=5', history)
        self.assertIn('x=2442 y=2821 cell=203,313 blocked=False', history)

    def test_walk_return_asset26_l1_2_1_to_l1_2(self):
        # RE-C666 (2992): on-foot return L1_2_1 -> L1_2 bound
        # natively (interior door_1 passage, step onto active pixel
        # (774,704) fired; arrival grid (101,68) pos (1218,616)).
        # Port round-trip pin: outbound then reverse exit-select.
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_1', '--x', '36', '--y', '60'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script = '\n'.join([
            'exit-select tg_exit_L1_2.scr 408 443',
            'exit-select tg_exit_L1_2_1.scr 1188 586',
            'exit-select tg_exit_L1_2.scr 774 704',
            'status',
            'quit', '',
        ])
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L1_2.scr '
            'resource=levels\\pack\\tl19\\bitmaps\\triggers\\'
            'trigger_4.csx point=[774, 704]', history)
        self.assertIn('target=L1_2 entry=L1_2_e_L1_2_1', history)
        self.assertIn(
            'Exit handoff: L1_2 entry=L1_2_e_L1_2_1 '
            'x=101 y=68 direction=5', history)
        self.assertIn('x=1218 y=616 cell=101,68 blocked=False', history)

    def test_walk_return_asset33_l1_2_2_to_l1_2(self):
        # RE-C666 (2993): on-foot return L1_2_2 -> L1_2 bound
        # natively (closed-phase feet control fired directly from
        # the shop-interior landing; arrival grid (89,196) pos
        # (1074,1768)). Port round-trip pin: outbound then reverse.
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l1_1', '--x', '36', '--y', '60'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        script = '\n'.join([
            'exit-select tg_exit_L1_2.scr 408 443',
            'exit-select tg_exit_L1_2_2.scr 1112 1723',
            'exit-select tg_exit_L1_2.scr 322 664',
            'status',
            'quit', '',
        ])
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L1_2.scr '
            'resource=levels\\pack\\l7_2_1\\bitmaps\\triggers\\'
            'trigger_0.csx point=[322, 664]', history)
        self.assertIn('target=L1_2 entry=L1_2_e_L1_2_2', history)
        self.assertIn(
            'Exit handoff: L1_2 entry=L1_2_e_L1_2_2 '
            'x=89 y=196 direction=3', history)
        self.assertIn('x=1074 y=1768 cell=89,196 blocked=False', history)

    def test_walk_p570_l1_2_2_generated_chained(self):
        # Marvia civil2 second placement (l1_2_2 (39,51)) via the
        # fresh l1_1 anchor through l1_2 and tg_exit_L1_2_2.
        self._walk_anchor_run(
            'l1_1', 36, 60,
            ['exit-select tg_exit_L1_2.scr 408 443',
             'exit-select tg_exit_L1_2_2.scr 1112 1723'],
            'p570l122', '39 51', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P570_Marvia_civil2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p570l122-walk-checkpoint.json', 813, 829, 221, 'merchant',
            'nearest=L0.P570_Marvia_civil2@39,51 distance=6')

    def test_walk_p167_l53_generated_anchor(self):
        # Smith_Hermit (l53 (24,69)) at the fresh l53 anchor itself
        # (sole GM entrance (32,130); l53 geometry binds parent l94);
        # custom d167 trade reply is choose 2.
        self._walk_anchor_run(
            'l53', 32, 130, [],
            'p167l53', '24 69', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L53_2.P167_Smith_Hermit buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p167l53-walk-checkpoint.json', 963, 679, 218, 'merchant',
            'nearest=L53_2.P167_Smith_Hermit@24,69 distance=6',
            choice='2')

    def test_walk_p74_l2_2_1_generated_anchor(self):
        # Piven inside the l2_2_1 fresh anchor itself (no hop);
        # slot1-rows trade reply 13632 is choose 2.
        self._walk_anchor_run(
            'l2_2_1', 110, 85, [],
            'p74l221', '134 58', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L2_2.P74_Piven buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p74l221-walk-checkpoint.json', 813, 829, 222, 'merchant',
            'nearest=L2_2.P74_Piven@134,58 distance=6',
            choice='2')

    def test_walk_p724_l11_1_generated_anchor(self):
        # Smith1 inside the l11_1 fresh anchor (arrival distance=4).
        self._walk_anchor_run(
            'l11_1', 194, 128, [],
            'p724l11', '80 164', 59,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P724_smith1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=59 '
            'ref=436 x1 for 562.',
            'Wallets: Hero 1000->438; merchant 642->1204.',
            'p724l11-walk-checkpoint.json', 438, 1204, 193, 'merchant',
            'nearest=L0.P724_smith1@80,164 distance=5')

    def test_walk_p777_l11_1_generated_anchor(self):
        # Sister1 inside the l11_1 fresh anchor.
        self._walk_anchor_run(
            'l11_1', 194, 128, [],
            'p777l11', '62 167', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P777_sister1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p777l11-walk-checkpoint.json', 813, 829, 199, 'merchant',
            'nearest=L0.P777_sister1@62,167 distance=6')

    def test_walk_p617_l11_2_generated_chained(self):
        # SilkManufacturer (l11_2 (61,161)) via the l11_1 anchor chain.
        self._walk_anchor_run(
            'l11_1', 194, 128, ['exit-select tg_exit_L11_2.scr 2548 0'],
            'p617l112', '61 161', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L3.P617_SilkManufacturer buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=766 x1 for 750.',
            'Wallets: Hero 1000->250; merchant 642->1392.',
            'p617l112-walk-checkpoint.json', 250, 1392, 194, 'merchant',
            'nearest=L3.P617_SilkManufacturer@61,161 distance=6')

    def test_walk_p318_l12_1_generated_anchor(self):
        # Bugs_Trader inside the l12_1 fresh anchor (37,43).
        self._walk_anchor_run(
            'l12_1', 37, 43, [],
            'p318l121', '36 170', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L3_3.P318_Bugs_Trader buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p318l121-walk-checkpoint.json', 900, 707, 195, 'merchant',
            'nearest=L3_3.P318_Bugs_Trader@36,170 distance=6')

    def test_walk_p708_l7_2_generated_anchor(self):
        # Richwoman5 inside the l7_2 fresh anchor (287,142).
        self._walk_anchor_run(
            'l7_2', 287, 142, [],
            'p708l72', '203 226', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P708_richwoman5 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p708l72-walk-checkpoint.json', 900, 707, 212, 'merchant',
            'nearest=L0.P708_richwoman5@203,226 distance=6')

    def test_walk_p787l72_l7_2_generated_anchor(self):
        # Lekar5 second placement inside the l7_2 fresh anchor.
        self._walk_anchor_run(
            'l7_2', 287, 142, [],
            'p787l72', '154 255', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P787_lekar5 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p787l72-walk-checkpoint.json', 825, 817, 205, 'merchant',
            'nearest=L0.P787_lekar5@154,255 distance=6')

    def test_walk_p725l11_l11_2_generated_chained(self):
        # l11_1 fresh anchor -> tg_exit_L11_2 (2548,0) into l11_2.
        self._walk_anchor_run(
            'l11_1', 194, 128, ['exit-select tg_exit_L11_2.scr 2548 0'],
            'p725l11', '56 116', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p725l11-walk-checkpoint.json', 963, 679, 161, 'merchant',
            'nearest=L0.P725_weapontraider2@56,116 distance=6')

    def test_walk_p735l12_l12_1_generated_anchor(self):
        # l12_1 fresh anchor at packaged entry L12_1_e_L12_2 (37,43).
        self._walk_anchor_run(
            'l12_1', 37, 43, [],
            'p735l12', '107 60', 11,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P735_weapontraider3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=11 '
            'ref=261 x1 for 450.',
            'Wallets: Hero 1000->550; merchant 642->1092.',
            'p735l12-walk-checkpoint.json', 550, 1092, 164, 'merchant',
            'nearest=L0.P735_weapontraider3@107,60 distance=6')  # native 8-dir

    def test_walk_p707l13_l13_1_generated_anchor(self):
        # l13_1 fresh anchor at packaged entry L13_1_e_L13_1_2 (34,33);
        # partner entries e_L13_1_1/e_L13_2 have blocked origins.
        self._walk_anchor_run(
            'l13_1', 34, 33, [],
            'p707l13', '68 46', 69,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.',
            'Wallets: Hero 1000->875; merchant 642->767.',
            'p707l13-walk-checkpoint.json', 875, 767, 163, 'merchant',
            'nearest=L0.P707_spelltraider2@68,46 distance=6')

    def test_walk_p707l13_loopback_generated(self):
        # Loopback: l13_1 anchor (34,33) -> tg_exit_L13_1_1
        # (78,503) -> l13_1_1 -> return tg_exit_L13_1 (804,603)
        # via the exact admitted edge
        # ('l13_1_1','tg_exit_L13_1.scr','l13_1') to entry
        # L13_1_e_L13_1_1 -> p707l13 purchase + resume.
        self._walk_anchor_run(
            'l13_1', 34, 33,
            ['exit-select tg_exit_L13_1_1.scr 78 503',
             'exit-select tg_exit_L13_1.scr 804 603'],
            'p707l13', '68 46', 69,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.',
            'Wallets: Hero 1000->875; merchant 642->767.',
            'p707l13-loopback-checkpoint.json', 875, 767, 163, 'merchant',
            'nearest=L0.P707_spelltraider2@68,46 distance=6')

    def test_walk_p707l13_l13_1_2_loopback_generated(self):
        # Loopback via sub-level l13_1_2: l13_1 anchor (34,33) ->
        # tg_exit_L13_1_2 (365,205) -> l13_1_2 -> return
        # tg_exit_L13_1 (671,575) via the exact admitted edge
        # ('l13_1_2','tg_exit_L13_1.scr','l13_1'), then the same
        # p707l13 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l13_1', 34, 33,
            ['exit-select tg_exit_L13_1_2.scr 365 205',
             'exit-select tg_exit_L13_1.scr 671 575'],
            'p707l13', '68 46', 69,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.',
            'Wallets: Hero 1000->875; merchant 642->767.',
            'p707l13-l13_1_2-loopback-checkpoint.json', 875, 767, 163,
            'merchant',
            'nearest=L0.P707_spelltraider2@68,46 distance=6')

    def test_walk_p707l13_l13_2_loopback_generated(self):
        # Loopback via l13_2: l13_1 anchor (34,33) -> tg_exit_L13_2
        # (0,1005) -> l13_2 -> return tg_exit_L13_1 (1006,309) via
        # the exact admitted edge
        # ('l13_2','tg_exit_L13_1.scr','l13_1'), then the same
        # p707l13 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l13_1', 34, 33,
            ['exit-select tg_exit_L13_2.scr 0 1005',
             'exit-select tg_exit_L13_1.scr 1006 309'],
            'p707l13', '68 46', 69,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P707_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.',
            'Wallets: Hero 1000->875; merchant 642->767.',
            'p707l13-l13_2-loopback-checkpoint.json', 875, 767, 163,
            'merchant',
            'nearest=L0.P707_spelltraider2@68,46 distance=6')

    def test_walk_p448l9_l9_1_generated_anchor(self):
        # l9_1 fresh anchor at packaged entry L9_1_e_L9_2 (199,76).
        self._walk_anchor_run(
            'l9_1', 199, 76, [],
            'p448l9', '168 32', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P448_Life_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p448l9-walk-checkpoint.json', 900, 707, 169, 'merchant',
            'nearest=L0.P448_Life_Potion_Trader@168,32 distance=6')

    def test_walk_p725l7_l7_2_generated_anchor(self):
        # l7_2 fresh anchor at packaged entry L7_2_e_L7_1 (287,142).
        self._walk_anchor_run(
            'l7_2', 287, 142, [],
            'p725l7', '119 233', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p725l7-walk-checkpoint.json', 963, 679, 154, 'merchant',
            'nearest=L0.P725_weapontraider2@119,233 distance=6')  # native 8-dir

    def test_walk_p716l5_l5_1_generated_anchor(self):
        # l5_1 fresh anchor at packaged entry L5_1_e_L5_1_2 (141,31);
        # entries L5_1_e_L5_2/a have blocked origins.
        self._walk_anchor_run(
            'l5_1', 141, 31, [],
            'p716l5', '131 43', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P716_traider1 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p716l5-walk-checkpoint.json', 900, 707, 177, 'merchant',
            'nearest=L0.P716_traider1@131,43 distance=6')

    def test_walk_p716l5_loopback_generated(self):
        # Loopback via l5_2: l5_1 anchor (141,31) -> tg_exit_L5_2
        # (1955,-1) -> l5_2 -> return tg_exit_L5_1 (2717,1843) via
        # the exact admitted edge ('l5_2','tg_exit_L5_1.scr','l5_1')
        # to entry L5_1_e_L5_2, then the same p716l5 purchase as
        # the direct anchor pin. The return entry lands the walker
        # on the cell lattice (native-admissible entry centre), so
        # walk checkpoint save succeeds (pinned; purchase lines bind).
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p716l5-loopback-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        lines = [
            'exit-select tg_exit_L5_2.scr 1955 -1',
            'exit-select tg_exit_L5_1.scr 2717 1843',
            'go 131 43', 'open', 'choose 1',
            'trade-quote 12', 'trade-buy 12', 'status',
            'save ' + str(checkpoint), 'quit', '',
        ]
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l5_1', '--x', '141', '--y', '31',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p716l5'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate('\n'.join(lines), timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L5_2.scr', history)
        self.assertIn(
            'Exit point selected: script=tg_exit_L5_1.scr', history)
        self.assertIn('target=L5_1 entry=L5_1_e_L5_2', history)
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P716_traider1 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertIn(
            'nearest=L0.P716_traider1@131,43 distance=6', history)
        self.assertIn('Saved', history)
        self.assertTrue(checkpoint.exists())

    def test_walk_p654l6_l6_1_generated_anchor(self):
        # l6_1 fresh anchor at packaged entry L6_1_e_L6_1_1 (167,29);
        # partner entry e_L6_2 origin is blocked. l6_2 anchor refused:
        # no cardinal route from any entry origin to P707@164,9.
        self._walk_anchor_run(
            'l6_1', 167, 29, [],
            'p654l6', '156 124', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P654_spelltraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p654l6-walk-checkpoint.json', 825, 817, 175, 'merchant',
            'nearest=L0.P654_spelltraider1@156,124 distance=6')

    def test_walk_p654l6_loopback_generated(self):
        # Loopback via l6_2: l6_1 anchor (167,29) -> tg_exit_L6_2
        # (350,0) -> l6_2 -> return tg_exit_L6_1 (2285,2059) via
        # the exact admitted edge ('l6_2','tg_exit_L6_1.scr','l6_1'),
        # then the same p654l6 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l6_1', 167, 29,
            ['exit-select tg_exit_L6_2.scr 350 0',
             'exit-select tg_exit_L6_1.scr 2285 2059'],
            'p654l6', '156 124', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P654_spelltraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p654l6-loopback-walk-checkpoint.json', 825, 817, 175,
            'merchant',
            'nearest=L0.P654_spelltraider1@156,124 distance=6')

    def test_walk_p654l7_l7_1_2_loopback_generated(self):
        # Loopback via sub-level: l7_1 anchor (19,152) -> forward
        # exit -> return via the exact admitted tuple, then the
        # same p654l7 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l7_1', 19, 152,
            [
             'exit-select tg_exit_L7_1_2.scr 1885 524',
             'exit-select tg_exit_L7_1_2.scr 804 603',
            ],
            'p654l7', '139 212', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P654_spelltraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p654l7-l7_1_2-loopback-walk-checkpoint.json', 825, 817, 174, 'merchant',
            'nearest=L0.P654_spelltraider1@139,212 distance=6')

    def test_walk_p654l7_l7_2_1_loopback_generated(self):
        # Loopback via sub-level: l7_1 anchor (19,152) -> forward
        # exit -> return via the exact admitted tuple, then the
        # same p654l7 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l7_1', 19, 152,
            [
             'exit-select tg_exit_L7_2_1.scr 360 829',
             'exit-select tg_exit_L7_1.scr 287 654',
            ],
            'p654l7', '139 212', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P654_spelltraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p654l7-l7_2_1-loopback-walk-checkpoint.json', 825, 817, 174, 'merchant',
            'nearest=L0.P654_spelltraider1@139,212 distance=6')

    def test_walk_p654l7_l7_2_9_loopback_generated(self):
        # Loopback via sub-level: l7_1 anchor (19,152) -> forward
        # exit -> return via the exact admitted tuple, then the
        # same p654l7 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l7_1', 19, 152,
            [
             'exit-select tg_exit_L7_2_9.scr 619 2085',
             'exit-select tg_exit_L7_1.scr 1148 583',
            ],
            'p654l7', '139 212', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P654_spelltraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p654l7-l7_2_9-loopback-walk-checkpoint.json', 825, 817, 174, 'merchant',
            'nearest=L0.P654_spelltraider1@139,212 distance=6')

    def test_walk_p654l7_l7_1_generated_anchor(self):
        # l7_1 fresh anchor at packaged entry L7_1_e_L7_2 (19,152).
        # (P736 in l7_1 uses the custom page-10143 script, not this arm.)
        self._walk_anchor_run(
            'l7_1', 19, 152, [],
            'p654l7', '139 212', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P654_spelltraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p654l7-walk-checkpoint.json', 825, 817, 174, 'merchant',
            'nearest=L0.P654_spelltraider1@139,212 distance=6')

    def test_walk_p655l9_l9_2_generated_chained(self):
        # l9_1 fresh anchor -> tg_exit_L9_2 (2596,627) into l9_2.
        self._walk_anchor_run(
            'l9_1', 199, 76, ['exit-select tg_exit_L9_2.scr 2596 627'],
            'p655l9', '67 224', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P655_weapontraides1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p655l9-walk-checkpoint.json', 963, 679, 170, 'merchant',
            'nearest=L0.P655_weapontraides1@67,224 distance=6')

    def test_walk_p655l9_l9_2_loopback_generated(self):
        # Loop-back pin for the newly admitted l9_3 -> tg_exit_L9_2
        # edge: anchor l9_1 -> l9_2 -> l9_3 -> (new edge) l9_2, then
        # the same P655 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l9_1', 199, 76,
            ['exit-select tg_exit_L9_2.scr 2596 627',
             'exit-select tg_exit_L9_3.scr 2878 1181',
             'exit-select tg_exit_L9_2.scr 0 1152'],
            'p655l9', '67 224', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P655_weapontraides1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p655l9-loopback-walk-checkpoint.json', 963, 679, 170,
            'merchant',
            'nearest=L0.P655_weapontraides1@67,224 distance=6')

    def test_walk_p655l9_l9_2_1_loopback_generated(self):
        # Loop-back via sub-level l9_2_1: anchor l9_1 -> l9_2 ->
        # tg_exit_L9_2_1 (597,1198) -> l9_2_1 -> return
        # tg_exit_L9_2 (2187,1717) via the exact admitted edge
        # ('l9_2_1','tg_exit_L9_2.scr','l9_2'), then the same P655
        # purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l9_1', 199, 76,
            ['exit-select tg_exit_L9_2.scr 2596 627',
             'exit-select tg_exit_L9_2_1.scr 597 1198',
             'exit-select tg_exit_L9_2.scr 2187 1717'],
            'p655l9', '67 224', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P655_weapontraides1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p655l9-l9_2_1-loopback-walk-checkpoint.json', 963, 679, 170,
            'merchant',
            'nearest=L0.P655_weapontraides1@67,224 distance=6')

    def test_walk_p655l9_l9_2_3_loopback_generated(self):
        # Loop-back via sub-level l9_2_3: anchor l9_1 -> l9_2 ->
        # tg_exit_L9_2_3 (2333,649) -> l9_2_3 -> return
        # tg_exit_L9_2 (381,1564) via the exact admitted edge
        # ('l9_2_3','tg_exit_L9_2.scr','l9_2'), then the same P655
        # purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l9_1', 199, 76,
            ['exit-select tg_exit_L9_2.scr 2596 627',
             'exit-select tg_exit_L9_2_3.scr 2333 649',
             'exit-select tg_exit_L9_2.scr 381 1564'],
            'p655l9', '67 224', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P655_weapontraides1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p655l9-l9_2_3-loopback-walk-checkpoint.json', 963, 679, 170,
            'merchant',
            'nearest=L0.P655_weapontraides1@67,224 distance=6')

    def test_walk_p448l9_l9_1_loopback_generated(self):
        # Loop-back pin for the newly admitted l9_2 -> tg_exit_L9_1
        # edge: anchor l9_1 -> l9_2 -> (new edge) l9_1, purchase on
        # the start level. Also pins the walk_enable entry-before-
        # anchor origin precedence (resumed entry docs on anchor
        # levels keep entry-centre walk_start; bare resume works).
        self._walk_anchor_run(
            'l9_1', 199, 76,
            ['exit-select tg_exit_L9_2.scr 2596 627',
             'exit-select tg_exit_L9_1.scr 0 1872'],
            'p448l9', '168 32', 1,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P448_Life_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=1 '
            'ref=439 x1 for 250.',
            'Wallets: Hero 1000->750; merchant 607->857.',
            'p448l9-loopback-walk-checkpoint.json', 750, 857, 169,
            'merchant',
            'nearest=L0.P448_Life_Potion_Trader@168,32 distance=6')

    def test_walk_p447l9_l9_2_generated_chained(self):
        # Second l9_2 merchant via the l9_1 anchor chain.
        self._walk_anchor_run(
            'l9_1', 199, 76, ['exit-select tg_exit_L9_2.scr 2596 627'],
            'p447l9', '82 212', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L9_2.P447_Trash_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p447l9-walk-checkpoint.json', 825, 817, 187, 'merchant',
            'nearest=L9_2.P447_Trash_Trader@82,212 distance=5')

    def test_walk_p472l10_l10_2_generated_chained(self):
        # Third l10_2 merchant over the l10_1 anchor edge.
        self._walk_anchor_run(
            'l10_1', 210, 125, ['exit-select tg_exit_L10_2.scr 2538 374'],
            'p472l10', '174 266', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L6_2.P472_Marvian_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p472l10-walk-checkpoint.json', 825, 817, 183, 'merchant',
            'nearest=L6_2.P472_Marvian_Potion_Trader@174,266 distance=6')

    def test_walk_p517l13_l13_1_generated_anchor(self):
        # Second l13_1 merchant from the fresh anchor (34,33).
        self._walk_anchor_run(
            'l13_1', 34, 33, [],
            'p517l13', '81 46', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L13_1.P517_Boat_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p517l13-walk-checkpoint.json', 813, 829, 184, 'merchant',
            'nearest=L13_1.P517_Boat_Trader@81,46 distance=4')

    def test_walk_p517l14_l14_2_generated_chained(self):
        # Second l14_2 merchant via the L14_1 chain plus L14_2 hop.
        self._walk_chain_run(
            'p517l14', ['exit-select tg_exit_L14_2.scr 1468 0'],
            '115 150', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L13_1.P517_Boat_Trader buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p517l14-walk-checkpoint.json', 900, 707, 185, 'merchant',
            'nearest=L13_1.P517_Boat_Trader@115,150 distance=6')

    def test_walk_p779l52_l5_2_generated_chained(self):
        # l5_1 fresh anchor -> tg_exit_L5_2 (representative mask
        # pixel 1955,-1) into l5_2.
        self._walk_anchor_run(
            'l5_1', 141, 31, ['exit-select tg_exit_L5_2.scr 1955 -1'],
            'p779l52', '180 123', 11,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P779_smith3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=11 '
            'ref=261 x1 for 450.',
            'Wallets: Hero 1000->550; merchant 642->1092.',
            'p779l52-walk-checkpoint.json', 550, 1092, 189, 'merchant',
            'nearest=L0.P779_smith3@180,123 distance=6')

    def test_walk_p779l62_l6_2_generated_chained(self):
        # l6_1 fresh anchor -> tg_exit_L6_2 (representative mask
        # pixel 350,0) into l6_2; P779 cell (207,25) is within reach
        # 6 of entry L6_2_e_L6_1 component (unlike P707 at 164,9).
        self._walk_anchor_run(
            'l6_1', 167, 29, ['exit-select tg_exit_L6_2.scr 350 0'],
            'p779l62', '207 25', 11,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P779_smith3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=11 '
            'ref=261 x1 for 450.',
            'Wallets: Hero 1000->550; merchant 642->1092.',
            'p779l62-walk-checkpoint.json', 550, 1092, 190, 'merchant',
            'nearest=L0.P779_smith3@207,25 distance=6')

    def test_walk_p779l123_l12_3_generated_chained(self):
        # l12_1 fresh anchor -> tg_exit_L12_2 (387,323) -> l12_2 ->
        # tg_exit_L12_3 (0,818) into l12_3.
        self._walk_anchor_run(
            'l12_1', 37, 43,
            ['exit-select tg_exit_L12_2.scr 387 323',
             'exit-select tg_exit_L12_3.scr 0 818'],
            'p779l123', '95 155', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P779_smith3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p779l123-walk-checkpoint.json', 963, 679, 188, 'merchant',
            'nearest=L0.P779_smith3@95,155 distance=5')  # native 8-dir

    def test_walk_p779l123_loopback_generated(self):
        # Loopback via sub-level l12_3_1: l12_1 anchor (37,43) ->
        # tg_exit_L12_2 (387,323) -> l12_2 -> tg_exit_L12_3 (0,818)
        # -> l12_3 -> tg_exit_L12_3_1 (818,803) -> l12_3_1 ->
        # return tg_exit_L12_3 (581,771) via the exact admitted
        # edge ('l12_3_1','tg_exit_L12_3.scr','l12_3'), then the
        # same p779l123 purchase as the direct chained pin.
        self._walk_anchor_run(
            'l12_1', 37, 43,
            ['exit-select tg_exit_L12_2.scr 387 323',
             'exit-select tg_exit_L12_3.scr 0 818',
             'exit-select tg_exit_L12_3_1.scr 818 803',
             'exit-select tg_exit_L12_3.scr 581 771'],
            'p779l123', '95 155', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P779_smith3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p779l123-loopback-walk-checkpoint.json', 963, 679, 188,
            'merchant',
            'nearest=L0.P779_smith3@95,155 distance=6')

    def test_walk_p779l123_l12_3_2_loopback_generated(self):
        # Loopback via sub-level l12_3_2: l12_1 anchor (37,43) ->
        # tg_exit_L12_2 (387,323) -> l12_2 -> tg_exit_L12_3 (0,818)
        # -> l12_3 -> tg_exit_L12_3_2 (462,1398) -> l12_3_2 ->
        # return tg_exit_L12_3 (804,603) via the exact admitted
        # edge ('l12_3_2','tg_exit_L12_3.scr','l12_3'), then the
        # same p779l123 purchase as the direct chained pin.
        self._walk_anchor_run(
            'l12_1', 37, 43,
            ['exit-select tg_exit_L12_2.scr 387 323',
             'exit-select tg_exit_L12_3.scr 0 818',
             'exit-select tg_exit_L12_3_2.scr 462 1398',
             'exit-select tg_exit_L12_3.scr 804 603'],
            'p779l123', '95 155', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P779_smith3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p779l123-l12_3_2-loopback-walk-checkpoint.json', 963, 679,
            188, 'merchant',
            'nearest=L0.P779_smith3@95,155 distance=6')

    def test_walk_p779l123_l12_2_2_loopback_generated(self):
        # Loopback via l12_2_2: l12_1 anchor (37,43) ->
        # tg_exit_L12_2 (387,323) -> l12_2 -> tg_exit_L12_3 (0,818)
        # -> l12_3 -> tg_exit_L12_2_2 (1784,94) -> l12_2_2 ->
        # return tg_exit_L12_3 (2187,1717) via the exact admitted
        # edge ('l12_2_2','tg_exit_L12_3.scr','l12_3') to entry
        # L12_3_e_L12_2_2, then the same p779l123 purchase as the
        # direct chained pin. The return entry lands the walker
        # on the cell lattice (native-admissible entry centre), so
        # walk checkpoint save succeeds (pinned; purchase lines bind).
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p779l123-l12_2_2-loopback-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        lines = [
            'exit-select tg_exit_L12_2.scr 387 323',
            'exit-select tg_exit_L12_3.scr 0 818',
            'exit-select tg_exit_L12_2_2.scr 1784 94',
            'exit-select tg_exit_L12_3.scr 2187 1717',
            'go 95 155', 'open', 'choose 1',
            'trade-quote 107', 'trade-buy 107', 'status',
            'save ' + str(checkpoint), 'quit', '',
        ]
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l12_1', '--x', '37', '--y', '43',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p779l123'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate('\n'.join(lines), timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Exit point selected: script=tg_exit_L12_2_2.scr', history)
        self.assertIn(
            'Exit point selected: script=tg_exit_L12_3.scr '
            'resource=levels\\pack\\l9_2_1\\bitmaps\\triggers\\'
            'trigger_13.csx point=[2187, 1717]', history)
        self.assertIn('target=L12_3 entry=L12_3_e_L12_2_2', history)
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P779_smith3 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertIn(
            'nearest=L0.P779_smith3@95,155 distance=6', history)
        self.assertIn('Saved', history)
        self.assertTrue(checkpoint.exists())

    def test_walk_p300l4_l4_1_generated_anchor(self):
        # Walk arm for the custom-script P300 trader from the l4_1
        # fresh anchor (170,41): entry gate needs --area-key L3_1
        # vars, so binding is explicit trade-bind (auto-bind is
        # gated to RL_5).
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p300l4-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'go 98 141', 'open', 'choose 1', 'choose 1',
            'trade-bind %s 10 3 p300l4' % save_copy,
            'trade-quote 11', 'trade-buy 11',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l4_1', '--x', '170', '--y', '41',
             '--area-key', 'L3_1',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p300l4'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L4_1.P300_Marvian_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=11 '
            'ref=261 x1 for 450.', history)
        self.assertIn('Wallets: Hero 1000->550; merchant 642->1092.',
                      history)
        self.assertTrue(checkpoint.exists(), history[-3000:])
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('Hero owner=171 wallet=550', history2)
        self.assertIn('merchant owner=182 wallet=1092', history2)
        self.assertIn(
            'nearest=L4_1.P300_Marvian_Trader@98,141 distance=6',  # native 8-dir
            history2)

    def test_walk_p662l4_l4_1_generated_anchor(self):
        # l4_1 fresh anchor at packaged entry L4_1_e_L4_2 (170,41):
        # the L4 cluster is isolated in the LoadArea graph, so no
        # tg_exit chain from the original anchors reaches it.
        self._walk_anchor_run(
            'l4_1', 170, 41, [],
            'p662l4', '86 97', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p662l4-walk-checkpoint.json', 825, 817, 152, 'merchant',
            'nearest=L0.P662_potiontraider1@86,97 distance=6')

    def test_walk_p725l42_l4_2_2_generated_chained(self):
        # l4_1 fresh anchor -> tg_exit_L4_2 (2027,310) -> tg_exit_L4_2_2
        # (720,289) into the l4_2_2 sub-area (parent l4_2 geometry).
        self._walk_anchor_run(
            'l4_1', 170, 41,
            ['exit-select tg_exit_L4_2.scr 2027 310',
             'exit-select tg_exit_L4_2_2.scr 720 289'],
            'p725l42', '35 54', 11,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=11 '
            'ref=261 x1 for 450.',
            'Wallets: Hero 1000->550; merchant 642->1092.',
            'p725l42-walk-checkpoint.json', 550, 1092, 171, 'merchant',
            'nearest=L0.P725_weapontraider2@35,54 distance=6')

    def test_walk_p736l7_l7_1_generated_custom(self):
        # Custom-script arm: page 10143, choice 3 reaches TRADE.
        self._walk_anchor_run(
            'l7_1', 19, 152, [],
            'p736l7', '98 168', 69,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P736_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.',
            'Wallets: Hero 1000->875; merchant 642->767.',
            'p736l7-walk-checkpoint.json', 875, 767, 173, 'merchant',
            'nearest=L0.P736_spelltraider2@98,168 distance=6',
            choice='3')

    def test_walk_p654l4_l4_1_generated_anchor(self):
        # Second l4_1 merchant from the fresh anchor (nearest 5).
        self._walk_anchor_run(
            'l4_1', 170, 41, [],
            'p654l4', '49 113', 69,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P654_spelltraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.',
            'Wallets: Hero 1000->875; merchant 642->767.',
            'p654l4-walk-checkpoint.json', 875, 767, 155, 'merchant',
            'nearest=L0.P654_spelltraider1@49,113 distance=5')

    def test_walk_p662l111_l11_1_generated_anchor(self):
        # Second l11_1 merchant from the fresh anchor.
        self._walk_anchor_run(
            'l11_1', 194, 128, [],
            'p662l111', '90 157', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p662l111-walk-checkpoint.json', 825, 817, 179, 'merchant',
            'nearest=L0.P662_potiontraider1@90,157 distance=6')

    def test_walk_p725l7_loopback_generated(self):
        # Loopback via l7_2_3: l7_2 anchor (287,142) ->
        # tg_exit_L7_2_3 (2131,902) -> l7_2_3 -> return
        # tg_exit_L7_2 (754,636) via the exact admitted edge
        # ('l7_2_3','tg_exit_L7_2.scr','l7_2'), then the same
        # p725l7 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l7_2', 287, 142,
            ['exit-select tg_exit_L7_2_3.scr 2131 902',
             'exit-select tg_exit_L7_2.scr 754 636'],
            'p725l7', '119 233', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p725l7-loopback-walk-checkpoint.json', 963, 679, 154,
            'merchant',
            'nearest=L0.P725_weapontraider2@119,233 distance=3')  # native 8-dir

    def test_walk_p725l7_l7_2_4_loopback_generated(self):
        # Loopback via l7_2_4: l7_2 anchor (287,142) ->
        # tg_exit_L7_2_4 (3241,1085) -> l7_2_4 -> return
        # tg_exit_L7_2 (323,717) via the exact admitted edge
        # ('l7_2_4','tg_exit_L7_2.scr','l7_2'), then the same
        # p725l7 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l7_2', 287, 142,
            ['exit-select tg_exit_L7_2_4.scr 3241 1085',
             'exit-select tg_exit_L7_2.scr 323 717'],
            'p725l7', '119 233', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p725l7-l7_2_4-loopback-walk-checkpoint.json', 963, 679, 154,
            'merchant',
            'nearest=L0.P725_weapontraider2@119,233 distance=6')  # native 8-dir

    def test_walk_p725l7_l7_2_5_loopback_generated(self):
        # Loopback via l7_2_5: l7_2 anchor (287,142) ->
        # tg_exit_L7_2_5 (3389,295) -> l7_2_5 -> return
        # tg_exit_L7_2 (581,771) via the exact admitted edge
        # ('l7_2_5','tg_exit_L7_2.scr','l7_2'), then the same
        # p725l7 purchase as the direct anchor pin.
        self._walk_anchor_run(
            'l7_2', 287, 142,
            ['exit-select tg_exit_L7_2_5.scr 3389 295',
             'exit-select tg_exit_L7_2.scr 581 771'],
            'p725l7', '119 233', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p725l7-l7_2_5-loopback-walk-checkpoint.json', 963, 679, 154,
            'merchant',
            'nearest=L0.P725_weapontraider2@119,233 distance=3')  # native 8-dir

    def test_walk_p725l7_l7_2_10_loopback_generated(self):
        # Loopback via l7_2_10: l7_2 anchor (287,142) ->
        # tg_exit_L7_2_10 (504,1696) -> l7_2_10 -> return
        # tg_exit_L7_2 (752,308) via the exact admitted edge
        # ('l7_2_10','tg_exit_L7_2.scr','l7_2'), then the same
        # p725l7 purchase as the direct anchor pin (resume
        # distance=6 from the return entry, direct pin was 2).
        self._walk_anchor_run(
            'l7_2', 287, 142,
            ['exit-select tg_exit_L7_2_10.scr 504 1696',
             'exit-select tg_exit_L7_2.scr 752 308'],
            'p725l7', '119 233', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p725l7-l7_2_10-loopback-walk-checkpoint.json', 963, 679, 154,
            'merchant',
            'nearest=L0.P725_weapontraider2@119,233 distance=6')

    def test_walk_p725l7_l7_2_2_loopback_generated(self):
        # Loopback via l7_2_2: l7_2 anchor (287,142) ->
        # tg_exit_L7_2_2 (2105,234) -> l7_2_2 -> return
        # tg_exit_L7_1 (671,575) via the exact admitted edge
        # ('l7_2_2','tg_exit_L7_1.scr','l7_2') (packaged script
        # name), then the same p725l7 purchase as the direct pin.
        self._walk_anchor_run(
            'l7_2', 287, 142,
            ['exit-select tg_exit_L7_2_2.scr 2105 234',
             'exit-select tg_exit_L7_1.scr 671 575'],
            'p725l7', '119 233', 107,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.',
            'Wallets: Hero 1000->963; merchant 642->679.',
            'p725l7-l7_2_2-loopback-walk-checkpoint.json', 963, 679, 154,
            'merchant',
            'nearest=L0.P725_weapontraider2@119,233 distance=3')  # native 8-dir

    def test_walk_p716l7_l7_2_generated_anchor(self):
        # Second l7_2 merchant from the fresh anchor.
        self._walk_anchor_run(
            'l7_2', 287, 142, [],
            'p716l7', '160 193', 11,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P716_traider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=11 '
            'ref=261 x1 for 450.',
            'Wallets: Hero 1000->550; merchant 642->1092.',
            'p716l7-walk-checkpoint.json', 550, 1092, 178, 'merchant',
            'nearest=L0.P716_traider1@160,193 distance=6')

    def test_walk_p662l12_l12_1_generated_anchor(self):
        # Second l12_1 merchant from the fresh anchor.
        self._walk_anchor_run(
            'l12_1', 37, 43, [],
            'p662l12', '97 67', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p662l12-walk-checkpoint.json', 825, 817, 165, 'merchant',
            'nearest=L0.P662_potiontraider1@97,67 distance=6')

    def test_walk_p661l6_l6_1_generated_anchor(self):
        # Second l6_1 merchant from the fresh anchor.
        self._walk_anchor_run(
            'l6_1', 167, 29, [],
            'p661l6', '181 34', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P661_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p661l6-walk-checkpoint.json', 900, 707, 180, 'merchant',
            'nearest=L0.P661_spelltraider2@181,34 distance=6')

    def test_walk_p195l6_l6_1_generated_anchor(self):
        # Third l6_1 merchant from the fresh anchor; custom d195.age
        # script (page 15738, choice 1) reaches TRADE.
        self._walk_anchor_run(
            'l6_1', 167, 29, [],
            'p195l6', '147 168', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L6_2.P195_Capital_Trader buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=413 x1 for 187.',
            'Wallets: Hero 1000->813; merchant 642->829.',
            'p195l6-walk-checkpoint.json', 813, 829, 186, 'merchant',
            'nearest=L6_2.P195_Capital_Trader@147,168 distance=6')

    def test_walk_p662l11_l11_2_generated_chained(self):
        # Second l11_2 merchant via the l11_1 anchor chain.
        self._walk_anchor_run(
            'l11_1', 194, 128, ['exit-select tg_exit_L11_2.scr 2548 0'],
            'p662l11', '47 125', 9,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P662_potiontraider1 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=9 '
            'ref=939 x1 for 175.',
            'Wallets: Hero 1000->825; merchant 642->817.',
            'p662l11-walk-checkpoint.json', 825, 817, 162, 'merchant',
            'nearest=L0.P662_potiontraider1@47,125 distance=6')

    def test_walk_p716l112_l11_2_generated_chained(self):
        # Third l11_2 merchant via the l11_1 anchor chain.
        self._walk_anchor_run(
            'l11_1', 194, 128, ['exit-select tg_exit_L11_2.scr 2548 0'],
            'p716l112', '30 141', 12,
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P716_traider1 buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).',
            'PORT_ONLY generated merchant purchase: instance=12 '
            'ref=1 x1 for 100.',
            'Wallets: Hero 1000->900; merchant 607->707.',
            'p716l112-walk-checkpoint.json', 900, 707, 181, 'merchant',
            'nearest=L0.P716_traider1@30,141 distance=6')

    def test_walk_p736_l10_2_generated(self):
        # Walk arm into a WALK_DESTINATIONS level: l10_1 fresh anchor ->
        # tg_exit_L10_2 edge into l10_2 (mask pixel 2538,374 is the
        # nearest active point to the stored trigger 2528,261).
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p736-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L10_2.scr 2538 374',
            'go 169 172', 'open', 'choose 1',
            'trade-quote 69', 'trade-buy 69',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l10_1', '--x', '210', '--y', '125',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p736'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P736_spelltraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=69 '
            'ref=1583 x1 for 125.', history)
        self.assertIn('Wallets: Hero 1000->875; merchant 642->767.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L0.P736_spelltraider2',
                      history2)
        self.assertIn('Hero owner=171 wallet=875', history2)
        self.assertIn('merchant owner=159 wallet=767', history2)
        self.assertIn('nearest=L0.P736_spelltraider2@169,172 '
                      'distance=6', history2)

    def test_walk_p448_l10_2_generated(self):
        # Second l10_2 merchant over the same l10_1 anchor edge:
        # tg_exit_L10_2 (mask pixel 2538,374) into l10_2.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p448l10-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L10_2.scr 2538 374',
            'go 256 252', 'open', 'choose 1',
            'trade-quote 12', 'trade-buy 12',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l10_1', '--x', '210', '--y', '125',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p448l10'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P448_Life_Potion_Trader buyer_wallet=1000 '
            'seller_wallet=607 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=12 ref=1 '
            'x1 for 100.', history)
        self.assertIn('Wallets: Hero 1000->900; merchant 607->707.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L0.P448_Life_Potion_Trader',
                      history2)
        self.assertIn('Hero owner=171 wallet=900', history2)
        self.assertIn('merchant owner=160 wallet=707', history2)
        self.assertIn('nearest=L0.P448_Life_Potion_Trader@256,252 '
                      'distance=6', history2)

    def test_walk_p166_l10_2_generated(self):
        # Varuh (l10_2 (278,269)) over the same l10_1 anchor edge:
        # tg_exit_L10_2 (mask pixel 2538,374) into l10_2, go 278 269
        # (arrival distance=3), universal-traider choose 1.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p166l10-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L10_2.scr 2538 374',
            'go 278 269', 'open', 'choose 1',
            'trade-quote 59', 'trade-buy 59',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l10_1', '--x', '210', '--y', '125',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p166l10'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L50.P166_Varuh buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=59 '
            'ref=436 x1 for 562.', history)
        self.assertIn('Wallets: Hero 1000->438; merchant 642->1204.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L50.P166_Varuh', history2)
        self.assertIn('Hero owner=171 wallet=438', history2)
        self.assertIn('merchant owner=192 wallet=1204', history2)
        self.assertIn('nearest=L50.P166_Varuh@278,269 distance=3',  # native 8-dir
                      history2)

    def test_walk_p725_l10_1_1_generated(self):
        # Walk arm into a sub-area without its own .lvl: l10_1 anchor ->
        # tg_exit_L10_1_1 (mask pixel 338,1711); parent geometry/lightmap
        # bound by scene_render.load_scene fallback and the walk_parent
        # admission in PlacedSession.travel_to.
        out_dir = ROOT / 'runs' / 'gryn-terminal-generation'
        out_dir.mkdir(parents=True, exist_ok=True)
        save_copy = out_dir / 'slot0-generated-copy.sav'
        save_copy.write_bytes(_save('slot0.sav'))
        checkpoint = out_dir / 'p725l10-walk-checkpoint.json'
        checkpoint.unlink(missing_ok=True)
        script = '\n'.join([
            'exit-select tg_exit_L10_1_1.scr 338 1711',
            'go 47 41', 'open', 'choose 1',
            'trade-quote 107', 'trade-buy 107',
            'save ' + str(checkpoint), 'quit', '',
        ])
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--level', 'l10_1', '--x', '210', '--y', '125',
             '--trade-snapshot', str(save_copy),
             '--trade-generation-level', '10',
             '--trade-generation-seed', '3',
             '--trade-generation-merchant', 'p725l10'],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history, _ = proc.communicate(script, timeout=300)
        self.assertEqual(proc.returncode, 0, history[-3000:])
        self.assertIn(
            'Bound generated merchant ledger: revision=0 '
            'merchant=L0.P725_weapontraider2 buyer_wallet=1000 '
            'seller_wallet=642 (seller wallet approximate).', history)
        self.assertIn(
            'PORT_ONLY generated merchant purchase: instance=107 '
            'ref=824 x1 for 37.', history)
        self.assertIn('Wallets: Hero 1000->963; merchant 642->679.',
                      history)
        self.assertTrue(checkpoint.exists())
        proc2 = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--walk', '--resume-checkpoint', str(checkpoint)],
            cwd=str(ROOT), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        history2, _ = proc2.communicate('trade-state\nstatus\nquit\n',
                                        timeout=180)
        self.assertEqual(proc2.returncode, 0, history2[-3000:])
        self.assertIn('revision=1 merchant=L0.P725_weapontraider2',
                      history2)
        self.assertIn('Hero owner=171 wallet=963', history2)
        self.assertIn('merchant owner=172 wallet=679', history2)
        self.assertIn('nearest=L0.P725_weapontraider2@47,41 '
                      'distance=6', history2)

    def test_repeat_is_deterministic(self):
        first = generated_seller_records(
            _save('slot0.sav'), level=10, rng=MsvcRand(3))
        second = generated_seller_records(
            _save('slot0.sav'), level=10, rng=MsvcRand(3))
        self.assertEqual(first, second)


if __name__ == '__main__':
    unittest.main()
