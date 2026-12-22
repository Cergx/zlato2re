import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.life_regen import LifeRegen, maximum_life_from_sheet, regen_interval_seconds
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

    def test_maximum_life_from_sheet(self):
        # Observed native HUD maxima of the base heroes (identity modifiers).
        for slot, observed in (('slot4', 36), ('slot8', 21), ('slot3', 42)):
            with self.subTest(slot=slot):
                world = load_world((BASE / (slot + '.sav')).read_bytes())[1]
                self.assertEqual(maximum_life_from_sheet(read_hero_sheet(world)), observed)
        # Equipped slot1 hero: identity modifiers underestimate (63);
        # with the worn modifier rows the native c304 composition
        # gives the live-observed sheet maximum 80.
        raw = (BASE / 'slot1.sav').read_bytes()
        world = load_world(raw)[1]
        sheet1 = read_hero_sheet(world)
        self.assertEqual(maximum_life_from_sheet(sheet1), 63)
        from replay.slice_inputs import applicable_for, hero_slice_inputs
        inputs = hero_slice_inputs(raw)
        self.assertEqual(
            maximum_life_from_sheet(sheet1, inputs['modifier_rows'],
                                    applicable_for(inputs)), 80)
        # from_sheet now caps by default (terminal overheal regression).
        world = load_world((BASE / 'slot4.sav').read_bytes())[1]
        regen = LifeRegen.from_sheet(read_hero_sheet(world), life=36)
        self.assertEqual(regen.maximum_life, 36)
        self.assertEqual(regen.advance(7200), 0)

    def test_rest_tick_quantization(self):
        # Accelerated rest advances in 120s world ticks; a heal discards
        # the remainder past the divisor. Live-measured per-hour counts:
        # edi 306 -> 10, 228 -> ~13-15, 168 -> 15, 114 -> ~30.
        cases = [((7, 2), 10), ((20, 2), 15), ((50, 2), 15), ((7, 15), 30)]
        for (constitution, skill20), expected in cases:
            with self.subTest(constitution=constitution, skill20=skill20):
                regen = LifeRegen(constitution, skill20, life=0)
                self.assertEqual(regen.advance_rest_hours(1), expected)
        # Remainder discarded at heal: edi 168 heals on ticks 2,4,6...
        regen = LifeRegen(50, 2, life=0)
        self.assertEqual(regen.advance_rest_seconds(240), 1)
        self.assertEqual(regen.advance_rest_seconds(120), 0)
        self.assertEqual(regen.advance_rest_seconds(120), 1)

    def test_native2967_idle_rest_and_terminal(self):
        # RE-C651 successor leg (2967): one wounded native slot4 hero
        # (con 7, skill20 2, edi 306, installed LIFE 4, cap 36).
        # Pending credit at first sample derived from the first heal
        # offset (76 game-s to heal 4->5) is ~230; counts are robust
        # for any pending in [215, 245]. Native: idle window +12,
        # rest 1h +10 with uniform ~360 spacings, LIFE 11->21 there.
        regen = LifeRegen(7, 2, life=4, maximum_life=36)
        regen.credit = 230.0
        self.assertEqual(regen.advance(3600), 12)
        self.assertEqual(regen.life, 16)
        self.assertEqual(regen.advance_rest_hours(1), 10)
        self.assertEqual(regen.life, 26)

        # The same bound state through the kotar_terminal rest
        # consumer (its _rest path: finish_rest clock + LifeRegen).
        import io
        from unittest.mock import patch
        import replay.kotar_terminal as terminal

        regen = LifeRegen(7, 2, life=4, maximum_life=36)
        regen.credit = 230.0
        self.assertEqual(regen.advance(3600), 12)
        out = io.StringIO()
        with patch.object(terminal, '_tick_ms', return_value=100):
            session = terminal.KotarTerminalSession(
                checkpoint_path='runs/re-2967/test-checkpoint.json')
            session.phase = 'closed_initial'
            session.life_regen = regen
            session.clock = session.clock.start(100)
            session._rest('rest 1', out)
        self.assertIn('LIFE regen: +10 (now 26).', out.getvalue())
        self.assertEqual(regen.life, 26)
    def test_rest_factor_and_cap(self):
        regen = LifeRegen(7, 2, life=3, maximum_life=30)
        # 120s ticks, edi 306: heals every 3rd tick -> 10 per hour.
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
