import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.life_regen import LifeRegen, regen_interval_seconds
from replay.hero_record import read_hero_sheet
from replay.save_reader import load_world
from automation.host_paths import resolve_host_path

BASE = resolve_host_path('runtime_base') / 'game' / 'Saves'


class LifeRegenTest(unittest.TestCase):
    def test_measured_intervals(self):
        # Live controlled measurements, guardhouse idle (see life_regen.py).
        cases = [((7, 2), 306), ((20, 2), 228), ((50, 2), 168),
                 ((99, 2), 168), ((1, 2), 342), ((7, 15), 114)]
        for (constitution, skill20), expected in cases:
            with self.subTest(constitution=constitution, skill20=skill20):
                self.assertEqual(
                    regen_interval_seconds(constitution, skill20), expected)

    def test_gate_and_sheet_params(self):
        self.assertIsNone(regen_interval_seconds(7, 0))
        world = load_world((BASE / 'slot4.sav').read_bytes())[1]
        sheet = read_hero_sheet(world)
        self.assertEqual((sheet[1], sheet[31]), (7, 2))
        regen = LifeRegen.from_sheet(sheet, life=3)
        self.assertEqual(regen.interval(), 306)
        self.assertEqual(regen.advance(305), 0)
        self.assertEqual(regen.advance(1), 1)
        self.assertEqual(regen.life, 4)

    def test_rest_factor_and_cap(self):
        regen = LifeRegen(7, 2, life=3, maximum_life=30)
        # 3600 game-seconds at rest credit 3060 -> 10 healed (306 each).
        self.assertEqual(regen.advance_rest_hours(1), 10)
        self.assertEqual(regen.life, 13)
        capped = LifeRegen(7, 2, life=29, maximum_life=30)
        self.assertEqual(capped.advance(3600), 1)
        self.assertEqual(capped.life, 30)
        self.assertEqual(capped.advance(3600), 0)
        gated = LifeRegen(7, 0, life=3)
        self.assertEqual(gated.advance(86400), 0)


if __name__ == '__main__':
    unittest.main()
