"""First-entry Gryn stock generation from a save without the L1_2 chunk.

Verifiable without the game: the RNG state at the loader's first roll
and the generated records are pinned exactly (level=10, MsvcRand(3)
are explicit control inputs, not native entry values). Draw 1 from
seed 3 is the prologue entry roll against threshold 0.75 (inv008
regenerate_chance 75): rand value 48 passes.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path  # noqa: E402
from replay.merchant_generation import MsvcRand, chance_roll  # noqa: E402
from replay.save_merchant import (  # noqa: E402
    SaveMerchantError, generated_seller_records)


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
        self.assertTrue(all(r['durability'] == 100 for r in records))
        # base_price = .itm tail dword 2 (slot8 join 70/70).
        self.assertTrue(all(isinstance(r['base_price'], int)
                            for r in records))
        self.assertEqual(records[0]['base_price'], 1)
        self.assertEqual(modded[0]['base_price'], 440)

    def test_rejects_save_with_l1_2_chunk(self):
        with self.assertRaises(SaveMerchantError):
            generated_seller_records(
                _save('slot8.sav'), level=10, rng=MsvcRand(3))

    def test_repeat_is_deterministic(self):
        first = generated_seller_records(
            _save('slot0.sav'), level=10, rng=MsvcRand(3))
        second = generated_seller_records(
            _save('slot0.sav'), level=10, rng=MsvcRand(3))
        self.assertEqual(first, second)


if __name__ == '__main__':
    unittest.main()
