"""Gryn panel fed directly from a .sav person inventory (slot8 source)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path  # noqa: E402
from replay.save_merchant import (  # noqa: E402
    load_person_inventory, snapshot_from_save)

PREVIEW = {
    'person_id': 'L1_2.P388_Kojemyaka',
    'position': [238, 266],
    'inventory_reference': 'inv008_weapon_trader',
    'rows': [{'item_reference': 491, 'id': 'AXE_2_1_1'}],
}


def _slot8():
    return (Path(resolve_host_path('authoritative_zlato2'))
            / 'Saves' / 'slot8.sav')


class GrynSaveSnapshotTest(unittest.TestCase):
    def test_decoder_matches_captured_container(self):
        data = _slot8().read_bytes()
        reference, records = load_person_inventory(data)
        self.assertEqual(reference, 'inv008_weapon_trader')
        self.assertEqual(len(records), 70)
        self.assertEqual((records[0]['reference'], records[0]['amount']),
                         (812, 822))
        axes = [r for r in records if r['reference'] == 491]
        self.assertEqual(len(axes), 2)
        self.assertEqual(axes[0]['effects'],
                         [{'special_id': 9, 'amount': 2, 'flags': 65},
                          {'special_id': 36, 'amount': 1, 'flags': 65}])
        self.assertEqual(axes[0]['flags'], 516)
        self.assertEqual(axes[1]['effects'], [])
        self.assertEqual(axes[1]['flags'], 4)
        snapshot = snapshot_from_save(data)
        self.assertEqual(snapshot.quote(PREVIEW, 291).unit_price, 855)
        self.assertEqual(snapshot.quote(PREVIEW, 292).unit_price, 280)

    def test_route_from_save_copy_buys_modified_axe(self):
        tmpdir = tempfile.mkdtemp(prefix='gryn-save-', dir=str(ROOT / 'runs'))
        try:
            copy_rel = (Path(tmpdir).relative_to(ROOT)
                        / 'slot8.sav').as_posix()
            shutil.copyfile(_slot8(), ROOT / copy_rel)
            script = '\n'.join([
                'choose 1', 'choose 1', 'choose 1',
                'travel l1_2 tg_exit_L1_2.scr',
                'speaker 238 266', 'choose 2', 'choose 1',
                'trade-quote 292', 'trade-quote 291',
                'trade-buy 291', 'trade-state', 'inventory', 'quit', '',
            ])
            proc = subprocess.run(
                [sys.executable, '-B', '-m', 'replay.placed_terminal',
                 '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--trade-snapshot', copy_rel],
                input=script.encode('ascii'), stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, cwd=str(ROOT), timeout=300)
            out = proc.stdout
            self.assertEqual(proc.returncode, 0, proc.stderr[-2000:])
            self.assertIn(b'Bound captured Gryn ledger', out)
            self.assertIn(b'unit_price=280 total=280 Hero_wallet=1000', out)
            self.assertIn(b'unit_price=855 total=855 Hero_wallet=1000', out)
            self.assertIn(b'instance=291 ref=491 x1 for 855', out)
            self.assertIn(b'Wallets: Hero 1000->145; Gryn 822->1677.', out)
            self.assertIn(b'ids=353,354,291', out)
            self.assertIn(b'283@812 x1677', out)
            self.assertIn(b'292@491 x1', out)
            self.assertEqual(
                out.count(b'  kind=18 reference=812 amount=145'), 1)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
