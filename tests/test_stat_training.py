import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.stat_training import (BANK_OFFSET, GATE_OFFSET,
                                  SCRIPT_PARAM_ORDER, SPILL_OFFSET,
                                  STAT_SETTERS, apply_reputation_change,
                                  apply_training_param, reputation_value,
                                  set_stat_target)

# Default LUCK-shaped calculator slots (offsets are the native fields):
# base +0x68 = 10, own delta +0x184 = 2 (effective 12), spill +0x16c = 4.
def luck_slots(bank=100, gate=0, over=None):
    slots = {0x68: 10, 0x184: 2, SPILL_OFFSET: 4,
             BANK_OFFSET: bank, GATE_OFFSET: gate}
    slots.update(over or {})
    return slots


def call(stat='LUCK', slots=None, **kw):
    kw.setdefault('key', 7)
    kw.setdefault('selected_key', 7)
    kw.setdefault('cap', 20)
    kw.setdefault('target', 12)
    kw.setdefault('mode', 0)
    return set_stat_target(stat, luck_slots() if slots is None else slots, **kw)


def boom(key):
    raise AssertionError('reload must not be called')


class TrainingParamDispatchTest(unittest.TestCase):
    # FUN_140409d4 dispatch (decompiled 2026-12-15): exact name match,
    # mode=1 setters, ENERGY/LIFE/REPUTATION handled outside slots.
    def test_dispatch_order(self):
        self.assertEqual(
            SCRIPT_PARAM_ORDER,
            ('ENERGY', 'LIFE', 'REPUTATION', 'STRENGTH', 'CONSTITUTION',
             'DEXTERITY', 'LUCK', 'PERCEPTION', 'INTELLIGENCE', 'WISDOM'))

    def test_stat_names_route_mode1_with_spill_anomaly(self):
        out = apply_training_param('LUCK', 15, luck_slots(), key=7,
                                   selected_key=7, cap=20)
        self.assertTrue(out['handled'])
        self.assertEqual(out['kind'], 'stat')
        # mode-1 spill lands on +0x16c, NOT luck's own delta +0x184.
        self.assertEqual(out['result'].slots[SPILL_OFFSET], 4 + 3)
        self.assertEqual(out['result'].slots[0x184], 2)
        s = apply_training_param('STRENGTH', 15,
                                 {0x50: 10, 0x16c: 2}, key=7,
                                 selected_key=7, cap=20)
        self.assertEqual(s['result'].slots[0x16c], 2 + 3)

    def test_actor_field_names_and_unknown(self):
        for name in ('ENERGY', 'LIFE', 'REPUTATION'):
            out = apply_training_param(name, 42, luck_slots(), key=7,
                                       selected_key=7, cap=20)
            self.assertTrue(out['handled'])
            self.assertEqual(out['value'], 42)
        miss = apply_training_param('MANA', 42, luck_slots(), key=7,
                                    selected_key=7, cap=20)
        self.assertFalse(miss['handled'])


class StatTrainingTest(unittest.TestCase):
    def test_family_table_offsets(self):
        # Decompiled clones + asm spot-checks (see replay/stat_training.py).
        expected = {
            'STRENGTH': (0x1400b824, 0x50, 0x16c),
            'CONSTITUTION': (0x1400b5e8, 0x54, 0x170),
            'DEXTERITY': (0x1400b3ac, 0x58, 0x174),
            'PERCEPTION': (0x1400b170, 0x5c, 0x178),
            'INTELLIGENCE': (0x1400acf8, 0x60, 0x17c),
            'WISDOM': (0x1400af34, 0x64, 0x180),
            'LUCK': (0x1400aabc, 0x68, 0x184),
        }
        self.assertEqual(
            {k: (v.address, v.base_offset, v.delta_offset)
             for k, v in STAT_SETTERS.items()}, expected)

    def test_cap_and_target_guards_precede_reload(self):
        slots = luck_slots()
        for target in (0, 21):
            with self.subTest(target=target):
                r = call(slots=slots, key=9, selected_key=3, target=target,
                         reload=boom)
                self.assertFalse(r.ok)
                self.assertFalse(r.reloaded)
                self.assertEqual(r.slots, slots)
        # target == cap is admitted (mode 1: spill 4 + (20 - 12)).
        r = call(target=20, mode=1, reload=boom)
        self.assertTrue(r.ok)
        self.assertEqual(r.slots[SPILL_OFFSET], 12)

    def test_reload_supplies_fields_and_persists_on_noop(self):
        calls = []

        def reload(key):
            calls.append(key)
            return luck_slots(bank=55)   # effective 12

        stale = luck_slots(bank=1, over={0x184: 0})  # stale effective 10
        r = call(slots=stale, key=9, selected_key=3, target=12, reload=reload)
        self.assertTrue(r.ok)            # target == reloaded top: no-op
        self.assertTrue(r.reloaded)
        self.assertEqual(calls, [9])
        self.assertEqual(r.slots, luck_slots(bank=55))  # reload persisted

    def test_reload_required_only_on_mismatch(self):
        with self.assertRaises(ValueError):
            call(key=9, selected_key=3, target=13)
        r = call(key=9, selected_key=9, target=13, reload=boom)
        self.assertTrue(r.ok)

    def test_mode1_spill_lands_on_16c_for_non_strength(self):
        r = call(target=15, mode=1)
        self.assertTrue(r.ok)
        self.assertEqual(r.slots[SPILL_OFFSET], 7)   # 4 + (15 - 12)
        self.assertEqual(r.slots[0x184], 2)          # own LUCK delta untouched
        self.assertEqual(r.slots[BANK_OFFSET], 100)
        con = {0x54: 10, 0x170: 2, SPILL_OFFSET: 4, BANK_OFFSET: 100,
               GATE_OFFSET: 0}
        r = call('CONSTITUTION', slots=con, target=15, mode=1)
        self.assertEqual(r.slots[SPILL_OFFSET], 7)
        self.assertEqual(r.slots[0x170], 2)

    def test_mode1_strength_spill_is_own_delta(self):
        slots = {0x50: 10, SPILL_OFFSET: 4, BANK_OFFSET: 100, GATE_OFFSET: 0}
        r = call('STRENGTH', slots=slots, target=15, mode=1)
        self.assertEqual(r.slots[SPILL_OFFSET], 5)   # top 14, +1

    def test_mode1_negative_spill_below_base(self):
        # Mode 1 has no target<base guard; dispatcher passes mode=1 always.
        r = call(target=5, mode=1)
        self.assertTrue(r.ok)
        self.assertEqual(r.slots[SPILL_OFFSET], -3)  # 4 + (5 - 12)
        self.assertEqual(r.slots[0x184], 2)

    def test_mode0_buy_exact_costs(self):
        r = call(target=15)
        self.assertTrue(r.ok)
        self.assertEqual(r.slots[0x184], 5)
        self.assertEqual(r.slots[BANK_OFFSET], 58)   # 100 - (13+14+15)
        self.assertEqual(r.slots[SPILL_OFFSET], 4)   # untouched in mode 0

    def test_mode0_buy_partial_when_unaffordable(self):
        r = call(slots=luck_slots(bank=20), target=15)
        self.assertTrue(r.ok)                        # partial buy still ok
        self.assertEqual((r.slots[0x184], r.slots[BANK_OFFSET]), (3, 7))

    def test_mode0_buy_gate_counts_but_is_not_deducted(self):
        # bank 7 + gate 6 affords step 13; bank goes to -6, gate intact.
        r = call(slots=luck_slots(bank=7, gate=6), target=15)
        self.assertEqual((r.slots[0x184], r.slots[BANK_OFFSET]), (3, -6))
        self.assertEqual(r.slots[GATE_OFFSET], 6)

    def test_mode0_buy_equality_boundary(self):
        r = call(slots=luck_slots(bank=13), target=13)
        self.assertEqual((r.slots[0x184], r.slots[BANK_OFFSET]), (3, 0))

    def test_mode0_refund(self):
        slots = luck_slots(bank=58, over={0x184: 5})    # effective 15
        r = call(slots=slots, target=12)
        self.assertEqual((r.slots[0x184], r.slots[BANK_OFFSET]), (2, 100))

    def test_mode0_target_below_base_refuses(self):
        slots = luck_slots()
        r = call(slots=slots, target=9)
        self.assertFalse(r.ok)
        self.assertEqual(r.slots, slots)

    def test_long_buy_and_refund_across_unrolled_groups(self):
        # 8 steps crosses the native unrolled groups (4 buy / 5 refund).
        r = call(slots=luck_slots(bank=1000, over={0x184: 0}), target=18)
        self.assertEqual((r.slots[0x184], r.slots[BANK_OFFSET]), (8, 884))
        r = call(slots=r.slots, target=10)           # refund down to base
        self.assertEqual((r.slots[0x184], r.slots[BANK_OFFSET]), (0, 1000))

    def test_reputation_value_clamps(self):
        # FUN_1400cc0c: raw +0x6c clamped to [lo,hi] with writeback
        # value, modifier result rounded, clamped again.
        slots = {0x04: -10, 0x08: 10, 0x6C: 25}
        self.assertEqual(reputation_value(slots, 8.0), (8, 10))
        self.assertEqual(reputation_value(slots, -30.0), (-10, 10))
        self.assertEqual(reputation_value({0x04: -10, 0x08: 10,
                                           0x6C: 3}, 3.4), (3, 3))

    def test_reputation_change_doubling_and_halving(self):
        # FUN_1400aa18: delta>0 doubles when stat2>4; settings +
        # flags&0x400000 halves (arithmetic); delta<0 doubles
        # when stat3>4; publish iff delta != 0; +0x6c accumulates.
        slots = {0x04: -10, 0x08: 10, 0x6C: 3}
        out = apply_reputation_change(
            slots, key=7, selected_key=7, target=7, current_rep=3,
            stat2=5, stat3=0)
        self.assertEqual((out['delta'], out['published'],
                          out['slots'][0x6C]), (8, True, 11))
        self.assertEqual(slots[0x6C], 3)  # input untouched
        out = apply_reputation_change(
            slots, key=7, selected_key=7, target=8, current_rep=3,
            stat2=0, stat3=0, settings_on=True, flags_f8=0x400000)
        self.assertEqual(out['delta'], 2)  # 5 >> 1
        out = apply_reputation_change(
            slots, key=7, selected_key=7, target=-2, current_rep=3,
            stat2=0, stat3=9)
        self.assertEqual((out['delta'], out['slots'][0x6C]), (-10, -7))
        out = apply_reputation_change(
            slots, key=7, selected_key=7, target=3, current_rep=3,
            stat2=0, stat3=0)
        self.assertEqual((out['delta'], out['published']), (0, False))

    def test_reputation_clamp_uses_pre_reload_bounds(self):
        # Native order: target clamped with the OLD slots' bounds
        # before the reload replaces them.
        slots = {0x04: -10, 0x08: 5, 0x6C: 0}
        fresh = {0x04: -100, 0x08: 100, 0x6C: 0}
        out = apply_reputation_change(
            slots, key=9, selected_key=7, target=50, current_rep=0,
            stat2=0, stat3=0, reload=lambda key: dict(fresh))
        self.assertTrue(out['reloaded'])
        self.assertEqual(out['delta'], 5)  # clamped to pre-reload hi

    def test_input_slots_not_mutated(self):
        slots = luck_slots()
        snapshot = dict(slots)
        call(slots=slots, target=15)
        call(slots=slots, target=15, mode=1)
        self.assertEqual(slots, snapshot)


if __name__ == '__main__':
    unittest.main()
