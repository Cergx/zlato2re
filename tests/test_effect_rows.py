import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.effect_rows import (entry_allowed, modifier_value, expand_amount,
                                transfer_health, transfer_energy,
                                pool_read_delta, pool_write_back,
                                resist_roll, row_damage,
                                physical_resist_gate_pct,
                                physical_resist_pct, immunity_resist_pct,
                                immunity_factor_pct, status_append,
                                status_remove_at, has_silence, tick_poison,
                                tick_elapsed, tick_timed_durations,
                                tail_out_value, summon_case, status_clear,
                                global_flag_case, effect_battery,
                                idspec_id01_records,
                                spawn_search, grid_spawn_probe,
                                frontier_expand, frontier_insert,
                                frontier_key, summon_descriptor,
                                summon_enqueue, summon_copy)


class EffectRowsTests(TestCase):
    def test_entry_gates(self):
        self.assertTrue(entry_allowed(0, 0.5))
        self.assertTrue(entry_allowed(0x02, 1.0))
        self.assertFalse(entry_allowed(0x02, 0.0))
        self.assertTrue(entry_allowed(0x04, 0.0))
        self.assertFalse(entry_allowed(0x04, 1.0))
        self.assertFalse(entry_allowed(0x06, 0.5))

    def test_expand_amount(self):
        # Plain small value: no range bits, returned as-is.
        self.assertEqual(expand_amount(42, None), 42)
        # Range pattern lo=10 hi=20 (bits 12..27 nonzero): draws.
        field = (20 << 16) | 10
        self.assertEqual(expand_amount(field, 0), 10)
        self.assertEqual(expand_amount(field, 16384), 15)
        # Range bits set with sign bit: draws over [-11, -1].
        self.assertEqual(expand_amount(0xFFFFFFF5, 0), -11)

    def test_transfer_health(self):
        # Flat +5 on target 20: transformed 25, delta 5.
        self.assertEqual(transfer_health((0, 50), 20, 5, 0x40), (5, 5))
        # Attacker capped at max.
        self.assertEqual(transfer_health((48, 50), 20, 5, 0x40), (5, 50))
        # Getter failure: delta reported, no write.
        self.assertEqual(transfer_health(None, 20, 5, 0x40), (5, None))
        # Percent transform shrinks: delta clamped to minimum 1... but
        # capped by current: target 0 -> delta 0.
        self.assertEqual(transfer_health((0, 50), 0, 5, 0x40), (0, None))

    def test_transfer_energy(self):
        self.assertEqual(transfer_energy((0, 100), 30, 5, 0x40), (5, 25))
        self.assertEqual(transfer_energy((98, 100), 30, 5, 0x40), (100, 25))
        self.assertIsNone(transfer_energy(None, 30, 5, 0x40))
        self.assertIsNone(transfer_energy((0, 100), 0, 5, 0x40))

    def test_pool_read_and_write(self):
        self.assertEqual(pool_read_delta(20, 5, 0x40), -5)
        self.assertEqual(pool_write_back(20, 5, 0x40), 25)
        self.assertEqual(pool_write_back(20, 5, 0x100), 5)

    def test_physical_resist_pct(self):
        def skills(overrides=None):
            out = {i: 0 for i in range(27)}
            out.update(overrides or {})
            return out

        self.assertEqual(physical_resist_pct(skills(), 20, 7.0), 7)
        self.assertEqual(
            physical_resist_pct(skills({17: 5, 1: 5, 20: 5}), 20, 7.0), 37)
        self.assertEqual(
            physical_resist_pct(skills({17: 4, 1: 4, 20: 4}), 20, 7.0), 7)
        self.assertEqual(
            physical_resist_pct(skills({1: 15}), 20, 7.0, addon=True), 47)
        self.assertEqual(
            physical_resist_pct(skills({1: 15}), 20, 7.0), 17)
        self.assertEqual(physical_resist_pct(skills(), 20, 95.0), 90)

    def test_immunity_getters(self):
        def skills(overrides=None):
            out = {i: 0 for i in range(27)}
            out.update(overrides or {})
            return out

        self.assertEqual(immunity_resist_pct(skills(), 0, 12.0), 12)
        self.assertEqual(
            immunity_resist_pct(skills({2: 15}), 2, 12.0, addon=True), 32)
        self.assertEqual(
            immunity_resist_pct(skills({2: 15}), 2, 12.0), 12)
        self.assertEqual(immunity_resist_pct(skills(), 5, 95.0), 90)
        self.assertEqual(immunity_factor_pct(skills(), 3, 44.0), 44)
        self.assertEqual(immunity_factor_pct(skills(), 3, 0.0), 0)

    def test_status_append_and_tail(self):
        rec = (0x50, 1, 2, 3, 4)
        self.assertEqual(status_append([], 10, rec), [rec])
        self.assertEqual(status_append([rec] * 10, 10, rec), [rec] * 10)
        self.assertEqual(status_append([rec] * 50, 99, rec), [rec] * 50)
        self.assertEqual(status_append([], 10, None), [])
        self.assertEqual(tail_out_value(0x21, 17), 17)
        self.assertEqual(tail_out_value(2, 17, draw_rng=0), 1)
        self.assertEqual(tail_out_value(5, 17, draw_rng=0), 8)
        self.assertEqual(tail_out_value(5, 17, addon=True), 17)

    def test_physical_resist_gate_pct(self):
        # FUN_1400ca4c: round619c, clamp [0,50]; addon x1.35f first.
        self.assertEqual(physical_resist_gate_pct(30.0), 30)
        self.assertEqual(physical_resist_gate_pct(30.6), 31)
        self.assertEqual(physical_resist_gate_pct(75.0), 50)
        self.assertEqual(physical_resist_gate_pct(-3.0), 0)
        self.assertEqual(physical_resist_gate_pct(30.0, addon=True), 41)

    def test_dmg_factor_pct(self):
        # FUN_1400a4f8/a870/a6b4 tail: round619c + clamp [0,90].
        from replay.effect_rows import DMG_FACTOR_MODIFIERS, dmg_factor_pct
        self.assertEqual(DMG_FACTOR_MODIFIERS, {0x21: 0x13, 0x22: 0x14,
                                                0x23: 0x15})
        self.assertEqual(dmg_factor_pct(0x21, 42.4), 42)
        self.assertEqual(dmg_factor_pct(0x22, 42.5), 43)
        self.assertEqual(dmg_factor_pct(0x23, -3.0), 0)
        self.assertEqual(dmg_factor_pct(0x21, 140.0), 90)
        with self.assertRaises(ValueError):
            dmg_factor_pct(0x30, 10.0)

    def test_summon_clear_flag(self):
        self.assertEqual(summon_case(0x4A), 'SUMMONED_L0_M59_Demishadow')
        self.assertEqual(summon_case(0x4D), 'SUMMONED_L0_M10_Violia')
        self.assertIsNone(summon_case(0x21))
        self.assertEqual(status_clear([(1, 2, 3, 4, 5)]), [])
        self.assertTrue(global_flag_case(0x48))
        self.assertFalse(global_flag_case(0x47))

    def test_effect_battery(self):
        # f980 handles everything with out=0: flags gain 0x800 (no
        # positive), total 0, no statuses.
        handled = lambda rec, base: (True, 0)
        flags, total, statuses = effect_battery(
            [(0x21, 1, 2, 0, 0, 0)], 1.0, handled, resist_draw=None)
        self.assertEqual((flags, total, statuses), (0x420 | 0x800, 0, []))
        # Positive handled row: no 0x800.
        flags, total, _ = effect_battery(
            [(0x21, 1, 2, 0, 0, 0)], 1.0, lambda r, b: (True, 7),
            resist_draw=None)
        self.assertEqual((flags, total), (0x420, 7))
        # Unhandled row appends a status record (amount scaled).
        flags, total, statuses = effect_battery(
            [(5, 3, 4, 0, 0, 0)], 2.0, lambda r, b: (False, 0),
            resist_draw=None)
        self.assertEqual(statuses, [(5, 11, 0x400, 0, -1)])
        self.assertEqual(flags, 0x420 | 0x800)
        # Timed unhandled row (flags 0x38) packs duration and marks.
        flags, total, statuses = effect_battery(
            [(5, 0, 0, 10, 20, 0x38)], 1.0, lambda r, b: (False, 0),
            resist_draw=None, atk_type=2)
        self.assertEqual(statuses[0][3], (30 % 60) * 0x100 | (30 // 60))
        self.assertEqual(statuses[1][0], 0x44)
        # Resolver fistpl sites are CW-chop trunc, not 619c round:
        # amount trunc(0 + 7*0.5) = 3 (round would give 4), and
        # trunc toward zero for negatives: trunc(-3.5) = -3.
        _, _, statuses = effect_battery(
            [(5, 0, 7, 0, 0, 0)], 0.5, lambda r, b: (False, 0),
            resist_draw=None)
        self.assertEqual(statuses, [(5, 3, 0x400, 0, -1)])
        _, _, statuses = effect_battery(
            [(5, -3, -1, 0, 0, 0)], 0.5, lambda r, b: (False, 0),
            resist_draw=None)
        self.assertEqual(statuses[0][1], -3)
        # Summon base_damage likewise trunc: int(7*0.5 + 1) = 4.
        seen = []

        def capture(rec, base):
            seen.append(base)
            return True, 0

        effect_battery([(0x4A, 0, 0, 1, 7, 0)], 0.5, capture,
                       resist_draw=None)
        self.assertEqual(seen, [4])
        # Pre-gate resist roll fires: early exit, total 0.
        flags, total, statuses = effect_battery(
            [(5, 0, 0, 0, 0, 0)], 1.0, handled, resist_pct=100,
            resist_draw=0)
        self.assertEqual((flags, total), (0x420 | 0x800, 0))

    def test_idspec_id01_records(self):
        roll4 = lambda lo, hi: 4
        # id0 live mode: Mirror-of-Pain live shape (s39/s40)
        recs, out, early = idspec_id01_records(
            0, 0, 12, mode_global=0, roll=roll4, rate=1)
        self.assertEqual(recs, [(0, 4, 0x50, 8, -1)])
        self.assertIsNone(out)
        self.assertFalse(early)
        # id0 battery mode: value direct, flags bit0 selects 0x41
        recs, out, early = idspec_id01_records(
            0, 1, 9, mode_global=1, roll=roll4, rate=1)
        self.assertEqual(recs, [(0, 9, 0x41, 8, -1)])
        recs, _, _ = idspec_id01_records(
            0, 0, 9, mode_global=1, roll=roll4, rate=1)
        self.assertEqual(recs, [(0, 9, 0x50, 8, -1)])
        # id0 early return: mode set + flags & 0x10 -> no append
        recs, out, early = idspec_id01_records(
            0, 0x10, 9, mode_global=1, roll=roll4, rate=1)
        self.assertEqual((recs, out, early), ([], None, True))
        # id1 live mode: status record + 0x40 marker, packed hours/min
        recs, out, early = idspec_id01_records(
            1, 0, 5000, mode_global=0, roll=lambda lo, hi: 5000, rate=1)
        self.assertEqual(recs, [(0x1B, -1, 0x50, 5889, -1),
                                (0x40, -1, 0x50, 5889, -1)])
        self.assertIsNone(out)
        # id1 battery mode: packed raw = rate*5, out = value
        recs, out, early = idspec_id01_records(
            1, 0, 30, mode_global=1, roll=roll4, rate=2)
        self.assertEqual(recs, [(0x1B, -1, 0x50, 0, -1),
                                (0x40, -1, 0x50, 0, -1)])
        self.assertEqual(out, 30)
        # Other ids: no appends
        self.assertEqual(idspec_id01_records(
            2, 0, 5, mode_global=0, roll=roll4, rate=1), ([], None, False))

    def test_battery_id01_wiring(self):
        handled99 = lambda rec, base: (True, 99)
        # id0 live mode: native append, f980 out preserved (out01 None)
        flags, total, statuses = effect_battery(
            [(0, 0, 0, 0, 0, 0)], 1.0, handled99, resist_draw=None,
            id01={'values': {0: 12}, 'mode_global': 0,
                  'roll': lambda lo, hi: 4, 'rate': 1})
        self.assertEqual(statuses, [(0, 4, 0x50, 8, -1)])
        self.assertEqual(total, 99)
        # id1 battery mode: out overrides f980 out
        flags, total, statuses = effect_battery(
            [(1, 0, 0, 0, 0, 0)], 1.0, handled99, resist_draw=None,
            id01={'values': {0: 30}, 'mode_global': 1,
                  'roll': lambda lo, hi: 4, 'rate': 2})
        self.assertEqual(statuses, [(0x1B, -1, 0x50, 0, -1),
                                    (0x40, -1, 0x50, 0, -1)])
        self.assertEqual(total, 30)
        # id0 early return: no append, out zeroed
        flags, total, statuses = effect_battery(
            [(0, 0, 0, 0, 0, 0x10)], 1.0, handled99, resist_draw=None,
            id01={'values': {0: 12}, 'mode_global': 1,
                  'roll': lambda lo, hi: 4, 'rate': 1})
        self.assertEqual(statuses, [])
        self.assertEqual(total, 0)

    def test_spawn_search(self):
        calls = []

        def probe(dx, dy):
            calls.append((dx, dy))
            return (10, 20) if (dx, dy) == (0, 1) else None

        self.assertEqual(spawn_search((0, 0), probe, lambda: True),
                         (10, 20))
        self.assertEqual(calls, [(-1, 0), (0, -1), (1, 0), (0, 1)])
        # Exhausted expansion falls back to the origin.
        self.assertEqual(
            spawn_search((3, 4), lambda dx, dy: None, lambda: False),
            (3, 4))

        state = {'rings': 0}

        def expand():
            state['rings'] += 1
            return state['rings'] < 2

        def probe2(dx, dy):
            return (7, 8) if state['rings'] >= 1 and (dx, dy) == (-1, 0) \
                else None

        self.assertEqual(spawn_search((0, 0), probe2, expand), (7, 8))

    def test_grid_spawn_probe(self):
        center = [5, 5]
        visited = [0] * 100
        probe = grid_spawn_probe(center, visited, 10, 10, 10,
                                 lambda x, y: (x, y) == (4, 5))
        # (-1,0) is blocked by the predicate and gets marked.
        self.assertIsNone(probe(-1, 0))
        self.assertEqual(visited[4 + 10 * 5], 2)
        # (0,-1) is free.
        self.assertEqual(probe(0, -1), (5, 4))
        # Moving the center via the frontier changes the probe base.
        expand = frontier_expand([(8, 9)], center)
        self.assertTrue(expand())
        self.assertEqual(probe(0, 0), (8, 9))
        self.assertFalse(expand())
        # Out-of-bounds candidate is rejected.
        center[0], center[1] = 0, 0
        self.assertIsNone(probe(-1, 0))

    def test_frontier_insert(self):
        frontier = []
        frontier_insert(frontier, (3, 0), (0, 0))
        frontier_insert(frontier, (1, 0), (0, 0))
        frontier_insert(frontier, (2, 2), (0, 0))
        # Keys: (1,0):1*12=12; (2,2): round(2*.375+2)=3 ->36;
        # (3,0): 3*12=36 (stable after (2,2)).
        self.assertEqual([cell for _k, cell in frontier],
                         [(1, 0), (2, 2), (3, 0)])
        self.assertEqual(frontier_key((1, 1), (0, 0), 100, 0), 112)
        self.assertEqual(frontier_key((1, 1), (0, 0), 100, 1),
                         100 + 0xE100 - 0x60)

    def test_summon_descriptor(self):
        desc = summon_descriptor('SUMMONED_L0_M60_Beast', 10, 20, 3,
                                 (1, 2, 3))
        self.assertEqual(desc['strings'],
                         ('SUMMONED_L0_M60_Beast', '', 'hero', '', ''))
        self.assertEqual(desc['kind'], 0x11)
        self.assertEqual(desc['value'], 9000)
        self.assertEqual((desc['x'], desc['y'], desc['draw']), (10, 20, 3))
        self.assertEqual(desc['time8'], (1, 2, 3, 0, 0, 0, 0, 0))
        queue = []
        self.assertTrue(summon_enqueue(queue, 1, desc))
        self.assertFalse(summon_enqueue(queue, 1, desc))
        self.assertEqual(queue, [desc])

    def test_summon_copy(self):
        self.assertEqual(summon_copy([1, 2, 3])[:3], [1, 2, 3])
        self.assertEqual(len(summon_copy([1, 2, 3])), 0x578 // 4)
        self.assertEqual(summon_copy([]), [0] * (0x578 // 4))

    def test_resist_roll(self):
        self.assertTrue(resist_roll(50.0, 49))
        self.assertFalse(resist_roll(50.0, 50))
        self.assertFalse(resist_roll(0.0, 0))

    def test_row_damage(self):
        # factor 0: (0*-0.01+1)*amount = amount (0x40 branch).
        self.assertEqual(row_damage(0, 10, 0x40, 999), 10)
        # factor 50: (50*-0.01f+1)*10 = 5.
        self.assertEqual(row_damage(50, 10, 0x40, 999), 5)
        # 0x80 branch scales by base damage * 0.01f: 10*100*0.01=10.
        self.assertEqual(row_damage(0, 10, 0x80, 100), 10)
        # Unknown dispatch bits deal the 1 minimum.
        self.assertEqual(row_damage(0, 10, 0x20, 100), 1)
        # Add-on variance between 0.8 and 1.1 bounds.
        got = row_damage(0, 100, 0x40, 0, addon=True, draw_rng=16384)
        self.assertEqual(got, 95)
        # Skill bonus id 0x27 with attacker skill3 > 14: x1.2f.
        self.assertEqual(
            row_damage(0, 10, 0x40, 0, addon=True, effect_id=0x27,
                       attacker_skill3=15, draw_rng=0),
            10)

    def test_status_remove_at(self):
        recs = [(0, 1, 2, 3, 4), (5, 6, 7, 8, 9), (10, 11, 12, 13, 14)]
        self.assertEqual(status_remove_at(recs, 1), [recs[0], recs[2]])
        self.assertEqual(status_remove_at(recs, 3), recs)
        self.assertEqual(status_remove_at(recs, -1), recs)

    def test_has_silence(self):
        self.assertTrue(has_silence([(0x49, 1, 2, 3, 4)]))
        self.assertFalse(has_silence([(0x48, 1, 2, 3, 4), (0, 9, 9, 9, 9)]))
        self.assertFalse(has_silence([]))

    def test_tick_poison_decrement_and_expiry(self):
        # field0==0 records tick down by elapsed (taken capped by
        # the remaining pool); expired records are removed and
        # other ids are untouched regardless of pool.
        recs = [(0, 10, 0x50, 8, -1), (0x21, 7, 0, 0, 0),
                (0, 3, 0x50, 8, -1)]
        out, damage = tick_poison(recs, 4, False)
        self.assertEqual(damage, 7)
        self.assertEqual(out, [(0, 6, 0x50, 8, -1), (0x21, 7, 0, 0, 0)])
        # Exact exhaustion removes the record.
        out, damage = tick_poison([(0, 4, 0, 0, 0)], 4, False)
        self.assertEqual((out, damage), ([], 4))

    def test_tick_poison_multiplicative_addon(self):
        # Add-on on + flags&0x10: damage += pool * elapsed, pool
        # unchanged (record survives); flags&0x10 clear decrements.
        recs = [(0, 10, 0x50, 8, -1), (0, 5, 0x40, 8, -1)]
        out, damage = tick_poison(recs, 3, True)
        self.assertEqual(damage, 10 * 3 + 3)
        self.assertEqual(out, [(0, 10, 0x50, 8, -1), (0, 2, 0x40, 8, -1)])

    def test_tick_elapsed(self):
        # (((1*24 + 2)*60 + 3)*60 + 4) / 2 = 93784/2.
        self.assertEqual(tick_elapsed(1, 2, 3, 4, 2), 46892)
        self.assertEqual(tick_elapsed(1, 2, 3, 4, 0), 93784)
        self.assertEqual(tick_elapsed(0, 0, 0, 5, 2), 2)

    def test_tick_timed_durations(self):
        # Packed duration 90s: high=30 (sec), low=1 (min).
        packed = (30 << 8) | 1
        recs = [(0x1B, -1, 0x50, packed, -1), (0, 5, 0x40, packed, -1)]
        out = tick_timed_durations(recs, 80)
        # 90-80=10s left repacked (10%60)<<8 | 0 = 2560; flags&0x10
        # clear record untouched.
        self.assertEqual(out, [(0x1B, -1, 0x50, 2560, -1),
                               (0, 5, 0x40, packed, -1)])
        # elapsed >= duration expires the flagged record.
        self.assertEqual(tick_timed_durations(recs, 90),
                         [(0, 5, 0x40, packed, -1)])

    def test_tick_timed_durations_two_halves(self):
        packed90 = (30 << 8) | 1
        # 0x20 with zero low halfword: high-halfword duration.
        recs = [(0x21, 1, 0x20, 1 << 16, 0)]
        self.assertEqual(tick_timed_durations(recs, 10),
                         [(0x21, 1, 0x20, 50 << 24, 0)])
        self.assertEqual(tick_timed_durations(recs, 60), [])
        # 0x20 with nonzero low halfword: decrement preserves the
        # high halfword; expiry clears only the low halfword.
        recs = [(0x21, 1, 0x20, 0xABCD0000 | packed90, 0)]
        self.assertEqual(tick_timed_durations(recs, 80),
                         [(0x21, 1, 0x20, 0xABCD0000 | 2560, 0)])
        self.assertEqual(tick_timed_durations(recs, 90),
                         [(0x21, 1, 0x20, 0xABCD0000, 0)])
        # 0x10 removal at index 1 re-applies the 0x20 branch to
        # the previous record this tick (native index dance):
        # rec0 decrements 90->40, rec1 (dur10) expires, rec0's
        # 0x20 branch runs again with elapsed 50 >= 40: cleared.
        recs = [(0x21, 1, 0x20, packed90, 0),
                (0x22, 1, 0x10, (10 << 8), 0)]
        self.assertEqual(tick_timed_durations(recs, 50),
                         [(0x21, 1, 0x20, 0, 0)])

    def test_tick_timed_durations_mixed_walk(self):
        # Expected lists hand-computed from the documented native walk
        # (the tick_timed_durations docstring), never from the port's own
        # output. A 0x20 record then an expiring 0x10: the successor is
        # not skipped and the predecessor is re-processed by the 0x20
        # branch, which clears its low halfword (the record stays).
        a = (0x13, 16, 0x20, 0x200, 0)
        b = (0x14, 5, 0x10, 0x100, 0)
        self.assertEqual(tick_timed_durations([a, b], 1),
                         [(0x13, 16, 0x20, 0, 0)])
        # Deletion at index 0 with a successor: the wrapped path skips the
        # garbage re-read and the shifted record is processed fully.
        self.assertEqual(tick_timed_durations([b, a], 1),
                         [(0x13, 16, 0x20, 0x100, 0)])
        # 0x20 with a zero low halfword takes the minute/hour branch.
        high = (0x15, 5, 0x20, 0x02000000, 0)
        self.assertEqual(tick_timed_durations([high], 1),
                         [(0x15, 5, 0x20, 0x01000000, 0)])
        self.assertEqual(tick_timed_durations([high], 2), [])
        # Two 0x20 records: each is processed with its own duration.
        self.assertEqual(tick_timed_durations(
            [a, (0x15, 5, 0x20, 0x300, 0)], 1),
            [(0x13, 16, 0x20, 0x100, 0), (0x15, 5, 0x20, 0x200, 0)])
        # An expired 0x20 followed by an expiring 0x10: the cleared low
        # word then engages the 0x20 high branch and removes it too.
        self.assertEqual(tick_timed_durations([a, b], 2), [])
        self.assertEqual(tick_timed_durations([a, b], 3), [])
        # A high-halfword 0x20 record followed by an expiring 0x10: the
        # same re-application removes it on the wrapped path.
        self.assertEqual(tick_timed_durations(
            [(0x16, 5, 0x20, 0x02000000, 0), b], 1), [])


class EffectClockTest(TestCase):
    def test_clock_gated_status_rows(self):
        # The row gate uses the caller's phase for 0x02/0x04 and the
        # container's level/sub-level for the 0x08 level range.
        from replay.hero_card import effect_totals
        from replay.effect_rows import combined_totals
        day = (19, 5, 0x42, 0, 0)
        night = (19, 5, 0x44, 0, 0)
        self.assertEqual(effect_totals([], status_records=[day]), {19: 0})
        self.assertEqual(effect_totals(
            [], status_records=[day], phase=1.0), {19: 5})
        self.assertEqual(effect_totals([], status_records=[night]), {19: 5})
        self.assertEqual(effect_totals(
            [], status_records=[night], phase=1.0), {19: 0})
        # level range 10..12 (min_level 10, min_sub 0, max_level 12,
        # max_sub 0); the check is the lexicographic range
        # (min_level, min_sub) <= (level, sub) <= (max_level, max_sub)
        # (0x1400df1e..0x1400df48, AT&T operand order)
        window = (19, 5, 0x48, 0x0C000A00, 0)
        self.assertEqual(effect_totals(
            [], status_records=[window], level=11), {19: 5})
        self.assertEqual(effect_totals(
            [], status_records=[window], level=9), {19: 0})
        self.assertEqual(effect_totals(
            [], status_records=[window], level=13), {19: 0})
        self.assertEqual(effect_totals(
            [], status_records=[window], level=10, sublevel=0), {19: 5})
        self.assertEqual(effect_totals(
            [], status_records=[window], level=10, sublevel=1), {19: 5})
        self.assertEqual(effect_totals(
            [], status_records=[window], level=12, sublevel=0), {19: 5})
        self.assertEqual(effect_totals(
            [], status_records=[window], level=12, sublevel=1), {19: 0})
        # an ungated row is identical at every level
        plain = (19, 5, 0x40, 0, 0)
        self.assertEqual(effect_totals(
            [], status_records=[plain], phase=1.0, level=5), {19: 5})
        # the combined entry point forwards the same clock
        self.assertEqual(
            combined_totals([], [day], phase=1.0),
            effect_totals([], status_records=[day], phase=1.0))
        self.assertEqual(
            combined_totals([], [night], phase=1.0),
            effect_totals([], status_records=[night], phase=1.0))


class ModifierValueTest(TestCase):
    def test_absolute_sum_and_base(self):
        rows = [(7, 5, 0x40, 0, 0), (7, -2, 0x40, 0, 0),
                (8, 100, 0x40, 0, 0)]
        self.assertEqual(modifier_value(10.0, rows, 7), 13.0)
        self.assertEqual(modifier_value(10.0, [], 7), 10.0)
        self.assertEqual(modifier_value(10.0, rows, 9), 10.0)

    def test_relative_prescale_by_base(self):
        # amount * 0.01f * base: 50 * 0.01 * 100 = 50.
        rows = [(7, 50, 0x80, 0, 0)]
        self.assertAlmostEqual(modifier_value(100.0, rows, 7), 150.0,
                               places=4)
        rows = [(7, 50, 0x80, 0, 0), (7, 5, 0x40, 0, 0)]
        self.assertAlmostEqual(modifier_value(100.0, rows, 7), 155.0,
                               places=4)

    def test_replace_dominates_additive(self):
        rows = [(7, 5, 0x40, 0, 0), (7, 42, 0x100, 0, 0),
                (7, 1, 0x40, 0, 0)]
        self.assertEqual(modifier_value(10.0, rows, 7), 42.0)
        rows = [(7, 5, 0x100, 0, 0), (7, -9, 0x100, 0, 0),
                (7, 3, 0x100, 0, 0)]
        self.assertEqual(modifier_value(10.0, rows, 7), -9.0)

    def test_no_mode_bits_contributes_nothing(self):
        rows = [(7, 5, 0x01, 0, 0)]
        self.assertEqual(modifier_value(10.0, rows, 7), 10.0)

    def test_gates(self):
        # bit2 day-only: phase 0.0 rejects, 1.0 accepts.
        rows = [(7, 5, 0x42, 0, 0)]
        self.assertEqual(modifier_value(10.0, rows, 7, phase=0.0), 10.0)
        self.assertEqual(modifier_value(10.0, rows, 7, phase=1.0), 15.0)
        # bit4 night-only.
        rows = [(7, 5, 0x44, 0, 0)]
        self.assertEqual(modifier_value(10.0, rows, 7, phase=1.0), 10.0)
        self.assertEqual(modifier_value(10.0, rows, 7, phase=0.0), 15.0)
        # bit0x200 always invalid.
        rows = [(7, 5, 0x240, 0, 0)]
        self.assertEqual(modifier_value(10.0, rows, 7), 10.0)
        # level range: nibbles are 4-bit raw units: min_level=8
        # min_sub=14 max_level=15 max_sub=15.
        packed = (15 << 24) | (15 << 16) | (8 << 8) | 14
        rows = [(7, 5, 0x48, packed, 0)]
        self.assertEqual(modifier_value(10.0, rows, 7, level=7), 10.0)
        self.assertEqual(modifier_value(10.0, rows, 7, level=8,
                                         sublevel=13), 10.0)
        self.assertEqual(modifier_value(10.0, rows, 7, level=8,
                                         sublevel=15), 15.0)
        self.assertEqual(modifier_value(10.0, rows, 7, level=15,
                                         sublevel=14), 15.0)
        self.assertEqual(modifier_value(10.0, rows, 7, level=15,
                                         sublevel=15), 15.0)
        self.assertEqual(modifier_value(10.0, rows, 7, level=15,
                                         sublevel=16), 10.0)
        self.assertEqual(modifier_value(10.0, rows, 7, level=16), 10.0)


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
