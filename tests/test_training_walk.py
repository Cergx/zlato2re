"""The stepped training walk: one executor, one route, one finish.

The synchronous skirmish_move (begin + a fixed 16 ms clock loop + one
finish) is the reference. The viewer's --training-walk advances the SAME
command through movement_tick with the real clock; with the same clock
sequence both paths must produce identical positions, AP, remainder and
heading, tick for tick. No Tk window is opened here.
"""
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

RL5_SAVE = HERE / 'fixtures' / 'skirmish' / 'rl5-viewer-slot1.sav'
TARGET = (69, 86)          # ends heading 3, straight stance row
MIRROR_TARGET = (74, 83)   # ends heading 5, mirrored stance row


class _Label:
    def __init__(self):
        self.texts = []

    def configure(self, **kwargs):
        self.texts.append(kwargs.get('text'))

    @property
    def text(self):
        return self.texts[-1] if self.texts else ''


class TrainingWalkTest(unittest.TestCase):
    def _ui(self):
        from replay.ground_movement import GroundMovement
        from replay.input_play import read_save_state
        from replay.skirmish_ui import SkirmishUI
        self.state = read_save_state(RL5_SAVE)
        self.movement = GroundMovement(use_native_occupancy=True)
        self.label = _Label()
        self.refreshes = []
        return SkirmishUI(self.state, self.movement, label=self.label,
                          training_button=_Label(),
                          refresh=lambda: self.refreshes.append(1))

    def _screen_of(self, cell):
        world = (cell[0] * 12 + 6, cell[1] * 9 + 4)
        return (world[0] - self.movement.camera[0],
                world[1] - self.movement.camera[1])

    def _sync_trace(self, ui, target=TARGET, now=1000):
        from replay.ground_movement import GroundMovement
        mv = self.movement
        trace = []
        real = GroundMovement.advance

        def recording(executor, now_ms):
            out = real(executor, now_ms)
            # Only the live executor is a walk to publish; the forecast runs
            # on an isolated copy, which must not enter the trace.
            if executor is mv:
                trace.append({'now': now_ms, 'cell': tuple(mv.current_cell),
                              'float': tuple(mv.controlled.float_world),
                              'heading': mv.heading,
                              'ap': mv.combat.ap,
                              'acc': mv.combat.accumulator})
            return out
        GroundMovement.advance = recording
        try:
            ui._move(*self._screen_of(target), now_ms=now)
        finally:
            GroundMovement.advance = real
        return trace

    def test_the_click_publishes_no_intermediate_state_without_the_flag(self):
        # The documented pre-change behaviour: the synchronous loop advances
        # the executor many times, but only the finish reaches the UI.
        ui = self._ui()
        ui.toggle_training()
        refreshes = len(self.refreshes)
        trace = self._sync_trace(ui)
        cells = []
        for entry in trace:
            if not cells or cells[-1] != entry['cell']:
                cells.append(entry['cell'])
        self.assertGreater(len(cells), 3, 'the executor really walks')
        self.assertEqual(cells[-1], TARGET)
        # one refresh, from finish: no intermediate position is shown
        self.assertEqual(len(self.refreshes) - refreshes, 1)
        self.assertEqual(self.state['skirmish']['state']['positions']['hero'],
                         TARGET)

    def _equivalence(self, target):
        sync_ui = self._ui()
        sync_ui.toggle_training()
        sync_trace = self._sync_trace(sync_ui, target)
        sync_sk = sync_ui.state['skirmish']
        sync_state = sync_sk['state']
        sync_final = (tuple(sync_state['positions']['hero']),
                      tuple(sync_state['pools']['hero']),
                      sync_state['turn_ap'].get('hero'),
                      sync_sk.get('current'), sync_sk.get('round'),
                      dict(sync_state['life']),
                      {k: list(v) for k, v in (sync_state['ammo'] or {}).items()},
                      sync_sk['rng'].getstate(),
                      sync_sk['arm_rng'].getstate(),
                      tuple(sync_ui.state.get('saved_cast') or ()),
                      tuple(sync_ui.movement.current_cell))

        stepped_ui = self._ui()
        stepped_ui.state['training_walk'] = True
        stepped_ui.toggle_training()
        stepped_ui._move(*self._screen_of(target), now_ms=1000)
        command = stepped_ui.state.get('walk_command')
        self.assertIsNotNone(command)
        cursor = 1000
        while stepped_ui.state.get('walk_command') is not None:
            cursor += 16
            stepped_ui.walk_tick(cursor)
        steps = command['steps']
        self.assertEqual(len(steps), len(sync_trace))
        for step, ref in zip(steps, sync_trace):
            self.assertEqual(step['cell'], ref['cell'])
            self.assertEqual(step['float'], ref['float'])
            self.assertEqual(step['heading'], ref['heading'])
            self.assertEqual(step['ap'], ref['ap'])
            self.assertEqual(step['acc'], ref['acc'])
        stepped_sk = stepped_ui.state['skirmish']
        stepped_state = stepped_sk['state']
        self.assertEqual((tuple(stepped_state['positions']['hero']),
                          tuple(stepped_state['pools']['hero']),
                          stepped_state['turn_ap'].get('hero'),
                          stepped_sk.get('current'), stepped_sk.get('round'),
                          dict(stepped_state['life']),
                          {k: list(v) for k, v in
                           (stepped_state['ammo'] or {}).items()},
                          stepped_sk['rng'].getstate(),
                          stepped_sk['arm_rng'].getstate(),
                          tuple(stepped_ui.state.get('saved_cast') or ()),
                          tuple(stepped_ui.movement.current_cell)),
                         sync_final)

    def test_stepped_and_synchronous_paths_match_tick_for_tick(self):
        self._equivalence(TARGET)

    def test_the_mirrored_route_matches_too(self):
        # the same equivalence on a route that ends in a mirrored stance
        self._equivalence(MIRROR_TARGET)

    def test_each_stepped_tick_refreshes_the_intermediate_position(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        refreshes = len(self.refreshes)
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        positions = []
        cursor = 1000
        # movement_tick behaviour: one advance per tick, refresh on change
        while ui.state.get('walk_command') is not None:
            cursor += 16
            if ui.walk_tick(cursor):
                ui._refresh()
            positions.append(tuple(
                ui.state['skirmish']['state']['positions']['hero']))
        distinct = []
        for cell in positions:
            if not distinct or distinct[-1] != cell:
                distinct.append(cell)
        self.assertGreaterEqual(len(distinct), 3)
        self.assertEqual(distinct[-1], TARGET)
        # every intermediate cell reached the skirmish state, and each
        # changed one asked the widget for a repaint
        self.assertGreaterEqual(len(self.refreshes) - refreshes,
                                len(distinct))

    def test_repeated_click_attack_and_end_turn_refuse_while_walking(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        command = ui.state['walk_command']
        ui.walk_tick(1016)
        self.assertIs(ui.state['walk_command'], command)
        ap = ui.state['skirmish']['state']['pools']['hero'][1]
        ui._move(*self._screen_of((72, 80)), now_ms=1032)
        self.assertIs(ui.state['walk_command'], command)
        ui._attack()
        ui._end_turn()
        self.assertIs(ui.state['walk_command'], command)
        self.assertEqual(ui.state['skirmish']['state']['pools']['hero'][1], ap)
        self.assertEqual(ui.state['skirmish']['round'], 1)
        self.assertIn('in progress', ui.label.text)

    def test_off_cancels_the_pending_walk_without_a_deferred_finish(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        start = tuple(ui.state['skirmish']['state']['positions']['hero'])
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        cursor = 1000
        float_before = ui.movement.controlled.float_world
        # tick until the walk really moved (the first ticks are the turn)
        for _ in range(400):
            cursor += 16
            ui.walk_tick(cursor)
            if ui.movement.controlled.float_world != float_before:
                break
        cell_before_off = ui.movement.controlled.float_world
        ui.toggle_training()  # OFF restores the snapshot whole
        self.assertFalse(ui.state['skirmish_training'])
        self.assertIsNone(ui.state.get('walk_command'))
        self.assertEqual(ui.movement.current_cell, start)
        self.assertEqual(ui.movement.controlled.float_world, float_before)
        # a later tick does nothing: no deferred completion rewrites it
        self.assertFalse(ui.walk_tick(cursor + 16))
        self.assertEqual(ui.movement.current_cell, start)
        self.assertEqual(ui.movement.controlled.float_world, float_before)
        self.assertNotEqual(float_before, cell_before_off)

    def test_a_route_refusal_starts_no_walk_cycle(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        refreshes = len(self.refreshes)
        ui._move(*self._screen_of((0, 0)), now_ms=1000)
        self.assertIsNone(ui.state.get('walk_command'))
        # the refused move still reports once through finish
        self.assertEqual(len(self.refreshes) - refreshes, 1)
        self.assertIn('refused', ui.label.text.lower())

    def test_a_large_clock_jump_processes_several_ticks_and_the_stop(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        command = ui.state['walk_command']
        ticks = command['ticks']
        ui.walk_tick(1000 + 16 + 71 * 4 + 70)
        self.assertGreater(command['ticks'], ticks + 1)
        ui.walk_tick(200000)
        self.assertIsNone(ui.state.get('walk_command'))
        self.assertEqual(ui.state['skirmish']['state']['positions']['hero'],
                         TARGET)

    def test_ap_exhaustion_hands_the_turn_over_exactly_once(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        sk = ui.state['skirmish']
        # a short pool: the walk drains it to 0 mid-route
        sk['state']['pools']['hero'][1] = 3
        sk['state']['turn_ap']['hero'] = 3
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        command = ui.state['walk_command']
        self.assertIsNotNone(command)
        rounds = [sk.get('round')]
        cursor = 1000
        while ui.state.get('walk_command') is not None:
            cursor += 16
            ui.walk_tick(cursor)
            rounds.append(sk.get('round'))
        final = command['final']
        # exactly one completion event; the turn handover ran once
        handovers = [ev for ev in final if ev.get('move') == 'executed']
        self.assertEqual(len(handovers), 1, final[0])
        self.assertEqual(sk['state']['pools']['hero'][1],
                         sk['state']['turn_ap']['hero'])
        self.assertEqual(sk.get('round'), rounds[0] + 1)

    def test_save_change_discards_the_pending_walk(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        start = tuple(ui.movement.current_cell)
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        for k in range(3):
            ui.walk_tick(1016 + 16 * k)
        self.assertIsNotNone(ui.state.get('walk_command'))
        ui.discard('Save loaded: training discarded')
        self.assertIsNone(ui.state.get('walk_command'))
        self.assertFalse(ui.state['skirmish_training'])
        # the movement keeps its last synced arrangement; a late tick
        # cannot rewrite the restored state
        before = (ui.movement.controlled.float_world,
                  ui.movement.current_cell)
        self.assertFalse(ui.walk_tick(1999))
        self.assertEqual((ui.movement.controlled.float_world,
                          ui.movement.current_cell), before)

    def test_discard_cancels_the_executor_route(self):
        # After discard the command is gone, but the executor must own no
        # cancelled route either: a plain movement.advance (what the viewer
        # does with no command) may not continue the old path. Checked at
        # the first ticks, after the first published step and mid-route,
        # against the no-command control.
        control = self._ui()
        control.toggle_training()
        control_before = (control.movement.controlled.float_world,
                          control.movement.current_cell)
        control.movement.advance(1999)
        control.movement.advance(2400)
        self.assertEqual((control.movement.controlled.float_world,
                          control.movement.current_cell), control_before)
        for cut in (3, 12, 40):
            ui = self._ui()
            ui.state['training_walk'] = True
            ui.toggle_training()
            ui._move(*self._screen_of(TARGET), now_ms=1000)
            for k in range(cut):
                ui.walk_tick(1016 + 16 * k)
            m = ui.movement
            command = ui.state['walk_command']
            sk = ui.state['skirmish']
            cast_ap = ui.state['saved_cast'][0][2]
            round_before = sk.get('round')
            ui.discard('Save loaded: training discarded')
            self.assertIsNone(ui.state.get('walk_command'))
            self.assertFalse(m.moving, cut)
            self.assertFalse(m.turning, cut)
            settled = (m.controlled.float_world, m.current_cell, m.heading)
            self.assertLessEqual(settled[2], 7, cut)  # settled idle heading
            m.advance(1999)
            m.advance(2400)
            self.assertEqual((m.controlled.float_world, m.current_cell),
                             settled[:2], cut)
            self.assertEqual(m.heading, settled[2], cut)
            self.assertEqual(m.combat.ap, cast_ap, cut)
            self.assertEqual(sk['state']['pools']['hero'][1], cast_ap, cut)
            self.assertEqual(ui.state['saved_cast'][0][2], cast_ap, cut)
            self.assertFalse(command.get('finished'), cut)
            self.assertEqual(sk.get('round'), round_before, cut)
            self.assertEqual(sk.get('current'), 'hero', cut)

    def test_each_published_step_syncs_saved_cast(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        sk = ui.state['skirmish']
        rest = tuple(ui.state['saved_cast'][1:])
        cursor = 1000
        seen = []
        while ui.state.get('walk_command') is not None:
            cursor += 16
            ui.walk_tick(cursor)
            ap_exec = ui.movement.combat.ap
            self.assertEqual(sk['state']['pools']['hero'][1], ap_exec)
            self.assertEqual(ui.state['saved_cast'][0][2], ap_exec)
            self.assertEqual(tuple(ui.state['saved_cast'][1:]), rest)
            if self.label.text and self.label.text.startswith('Walking'):
                self.assertIn('AP %d' % ap_exec, self.label.text)
            seen.append(ap_exec)
        self.assertLess(min(seen), 38)
        self.assertEqual(ui.state['saved_cast'][0][2], 30)

    def test_the_phase_binds_to_the_walk_start_not_the_turn(self):
        # Two routes with different turn durations: the first published
        # walking step is walk_ticks 1 in both, whatever the turn length.
        firsts = []
        for target in (TARGET, MIRROR_TARGET):
            ui = self._ui()
            ui.state['training_walk'] = True
            ui.toggle_training()
            ui._move(*self._screen_of(target), now_ms=1000)
            command = ui.state['walk_command']
            cursor = 1000
            while ui.state.get('walk_command') is not None:
                cursor += 16
                ui.walk_tick(cursor)
                if command['walk_ticks'] >= 1:
                    break
            self.assertEqual(command['walk_ticks'], 1)
            firsts.append(command['ticks'])
        self.assertNotEqual(firsts[0], firsts[1])

    def test_walk_ticks_count_published_steps_only(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        command = ui.state['walk_command']
        cursor = 1000
        while ui.state.get('walk_command') is not None:
            cursor += 16
            ui.walk_tick(cursor)
        steps = [s for s in command['steps'] if s['walk_ticks'] > 0]
        # one published step at a time, from the walk start, no reset on a
        # segment change
        self.assertEqual(steps[0]['walk_ticks'], 1)
        for before, after in zip(steps, steps[1:]):
            self.assertLessEqual(after['walk_ticks'] - before['walk_ticks'], 1)
        self.assertEqual(steps[-1]['walk_ticks'],
                         max(s['walk_ticks'] for s in steps))
        # one event per advance call, but not every call publishes a step
        self.assertGreater(len(steps), steps[-1]['walk_ticks'])
        self.assertGreater(steps[-1]['ticks'], steps[-1]['walk_ticks'])
        self.assertGreater(len({s['heading'] for s in steps}), 1)
        # a big clock jump processes several steps in one advance
        ui._move(*self._screen_of(MIRROR_TARGET), now_ms=cursor)
        command = ui.state['walk_command']
        start = command['walk_ticks']
        ui.walk_tick(cursor + 900)
        self.assertGreaterEqual(command['walk_ticks'], start + 3)
        self.assertGreater(command['ticks'], command['walk_ticks'])
        # a repeated command restarts the phase at its own walk start
        while ui.state.get('walk_command') is not None:
            cursor += 16
            ui.walk_tick(cursor)
        ui._move(*self._screen_of(TARGET), now_ms=cursor)
        command = ui.state['walk_command']
        for _ in range(200):
            cursor += 16
            ui.walk_tick(cursor)
            if command['walk_ticks'] >= 1:
                break
        self.assertEqual(command['walk_ticks'], 1)

    def test_two_orders_in_one_turn_match_the_sync_path(self):
        second = (71, 84)
        sync_ui = self._ui()
        sync_ui.toggle_training()
        trace = self._sync_trace(sync_ui, TARGET)
        cursor = trace[-1]['now']
        trace += self._sync_trace(sync_ui, second, now=cursor)
        sync_sk = sync_ui.state['skirmish']

        stepped_ui = self._ui()
        stepped_ui.state['training_walk'] = True
        stepped_ui.toggle_training()
        steps = []
        cursor = 1000
        for target in (TARGET, second):
            stepped_ui._move(*self._screen_of(target), now_ms=cursor)
            command = stepped_ui.state.get('walk_command')
            self.assertIsNotNone(command)
            while stepped_ui.state.get('walk_command') is not None:
                cursor += 16
                stepped_ui.walk_tick(cursor)
            steps.extend(command['steps'])
        self.assertEqual(len(steps), len(trace))
        for step, ref in zip(steps, trace):
            self.assertEqual((step['cell'], step['float'], step['heading'],
                              step['ap'], step['acc']),
                             (ref['cell'], ref['float'], ref['heading'],
                              ref['ap'], ref['acc']))
        stepped_sk = stepped_ui.state['skirmish']
        self.assertEqual(stepped_sk['state']['positions'],
                         sync_sk['state']['positions'])
        self.assertEqual(stepped_sk['state']['pools'],
                         sync_sk['state']['pools'])
        self.assertEqual((stepped_sk.get('current'), stepped_sk.get('round')),
                         (sync_sk.get('current'), sync_sk.get('round')))

    def test_the_base_case_route_and_turn_cycle(self):
        # (73,81) -> (69,86): AP 38 -> 30; a separate End turn: Ilon
        # approaches (73,78) -> (73,81) and the hero's AP is 38 again.
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        sk = ui.state['skirmish']
        scenario = self.movement.scenario['command_timing']
        self.assertEqual(self.movement.heading,
                         scenario['initial_idle_heading'])
        self.assertEqual(tuple(sk['state']['positions']['hero']), (73, 81))
        self.assertEqual(sk['state']['pools']['hero'][1], 38)
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        cursor = 1000
        while ui.state.get('walk_command') is not None:
            cursor += 16
            ui.walk_tick(cursor)
        self.assertEqual(tuple(sk['state']['positions']['hero']), (69, 86))
        self.assertEqual(sk['state']['pools']['hero'][1], 30)
        ui._end_turn()
        self.assertEqual(tuple(sk['state']['positions']['ilon']), (73, 81))
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk.get('current'), 'hero')
        self.assertEqual(sk['state']['pools']['hero'][1], 38)
        self.assertEqual(sk['state']['turn_ap']['hero'], 38)

    def test_a_second_order_after_arrival_uses_the_remainder(self):
        from replay.combat_sim import skirmish_move
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        cursor = 1000
        while ui.state.get('walk_command') is not None:
            cursor += 16
            ui.walk_tick(cursor)
        sk = ui.state['skirmish']
        ap_after_first = sk['state']['pools']['hero'][1]
        # the same second order through the synchronous API on the same
        # executor reads the carried remainder and AP
        events = skirmish_move(sk, (71, 84), cursor, movement=self.movement)
        self.assertEqual(events[0]['move'], 'executed')
        self.assertLessEqual(events[0]['ap_after'], ap_after_first)
        self.assertEqual(sk['state']['positions']['hero'],
                         tuple(self.movement.current_cell))


    def test_end_turn_steps_ilon_visibly_when_enabled(self):
        # Reference numbers are the walker's own output, verified once by
        # hand (runs/npc-approach); the product is not told any of them.
        from replay.ground_movement import ParticipantWalker
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.state['training_npc_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        for k in range(65):
            ui.walk_tick(1016 + 16 * k)
        sk = ui.state['skirmish']
        self.assertEqual(sk['state']['life']['hero'], 80)
        self.assertEqual(sk['state']['pools']['hero'][1], 30)
        steps = []
        real = ParticipantWalker.advance

        def recording(walker, now_ms):
            was = walker.steps
            out = real(walker, now_ms)
            # The placement forecast walks an isolated copy: only the live
            # walker's executed steps are the visible sequence.
            if walker.steps != was and walker is (
                    sk.get('npc_movement') or {}).get('ilon'):
                steps.append({'step': walker.steps,
                              'float': tuple(walker.float_world),
                              'cell': tuple(walker.cell),
                              'ap': walker.ap,
                              'acc': walker.accumulator})
            return out
        ParticipantWalker.advance = recording
        self.addCleanup(setattr, ParticipantWalker, 'advance', real)
        shown = []
        ui.end_turn()
        # End turn returned with the approach still running: nothing is
        # computed to the end before the first redraw.
        self.assertIsNotNone(ui.state.get('npc_turn'))
        while ui.state.get('npc_turn') is not None:
            ui.npc_turn_tick()
            walker = (sk.get('npc_movement') or {}).get('ilon')
            shown.append({
                'float': tuple(walker.float_world) if walker else None,
                'cell': tuple(walker.cell) if walker else None,
                'ap': walker.ap if walker else None,
                'hero_ap': sk['state']['pools']['hero'][1],
                'hero_life': sk['state']['life']['hero'],
                'ilon_ap': sk['state']['pools']['ilon'][1],
                'label': ui.label.text,
            })
        # The walker's own step sequence (Y +2 per tick, cell at a
        # segment step, one AP per accumulator wrap).
        self.assertEqual([s['float'] for s in steps],
                         [(882.0, float(708 + 2 * k)) for k in range(12)])
        self.assertEqual([s['cell'] for s in steps],
                         [(73, 78)] * 2 + [(73, 79)] * 4
                         + [(73, 80)] * 5 + [(73, 81)])
        self.assertEqual([s['ap'] for s in steps],
                         [20, 20, 20, 19, 19, 19, 19, 18, 18, 18, 18, 17])
        self.assertEqual([s['acc'] for s in steps],
                         [2, 4, 6, 0] * 3)
        # Visibility: at least three distinct intermediate world positions
        # strictly between the start (882,706) and the stop (882,730), each
        # one published to the widget before the next tick.
        middle = sorted({s['float'] for s in shown
                         if s['float'] and 706 < s['float'][1] < 730})
        self.assertGreaterEqual(len(middle), 3, middle)
        self.assertTrue(all(x == 882.0 for x, _y in middle))
        # The arrival frame is shown before the first attack: the hero's
        # LIFE is still 80 at the tick the walker stands at 730.
        arrival = [i for i, s in enumerate(shown)
                   if s['float'] == (882.0, 730.0)]
        first_hit = [i for i, s in enumerate(shown) if s['hero_life'] < 80]
        self.assertTrue(arrival and first_hit)
        self.assertLess(arrival[0], first_hit[0])
        # The hero's AP is not restored before control returns.
        for entry in shown[:first_hit[0]]:
            self.assertEqual(entry['hero_ap'], 30)
        self.assertEqual(sk['state']['life']['hero'], 35)
        self.assertEqual(sk['state']['pools']['hero'][1], 38)
        self.assertEqual(sk['state']['pools']['ilon'][1], 0)
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk.get('current'), 'hero')


    def test_cancelling_between_the_approach_and_the_attack_runs_no_attack(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.state['training_npc_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        for k in range(65):
            ui.walk_tick(1016 + 16 * k)
        sk = ui.state['skirmish']
        ui.end_turn()
        while True:
            ui.npc_turn_tick()
            walker = (sk.get('npc_movement') or {}).get('ilon')
            if walker is not None and walker.stopped:
                break
        life = sk['state']['life']['hero']
        self.assertEqual(sk['state']['pools']['ilon'][1], 17)
        self.assertEqual(walker.stopped, 'in-range')
        # OFF right after the last step, before the attack
        ui.toggle_training()
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertFalse(ui.state['skirmish_training'])
        self.assertIsNot(ui.state['skirmish'], sk)
        for _ in range(50):
            self.assertFalse(ui.npc_turn_tick())
        self.assertEqual(sk['state']['life']['hero'], life)
        self.assertEqual(sk['state']['pools']['ilon'][1], 17)


    def test_every_step_publishes_the_model_position_and_ap(self):
        # The single source publishes position/AP with the step it executed:
        # the model, the pool and the drawn body never lag the walker.
        from input_play import skirmish_participant_bodies
        import scene_render as sr
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.state['training_npc_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        for k in range(65):
            ui.walk_tick(1016 + 16 * k)
        sk = ui.state['skirmish']
        scripts, persons = sr._appearance_paks()
        ui.end_turn()
        rows = []
        last_steps = 0
        while ui.state.get('npc_turn') is not None:
            ui.npc_turn_tick()
            walker = (sk.get('npc_movement') or {}).get('ilon')
            if walker is None or walker.steps == last_steps:
                continue
            last_steps = walker.steps
            bodies, _refusals = skirmish_participant_bodies(
                self.state, sk, persons, scripts)
            rows.append({'cell': tuple(walker.cell),
                         'model': tuple(sk['state']['positions']['ilon']),
                         'float': tuple(walker.float_world),
                         'ap': walker.ap,
                         'pool': sk['state']['pools']['ilon'][1],
                         'world': (tuple(bodies['ilon']['world_position'])
                                   if 'ilon' in bodies else None)})
        self.assertEqual(len(rows), 12, rows)
        for entry in rows:
            self.assertEqual(entry['cell'], entry['model'], entry)
            self.assertEqual(entry['ap'], entry['pool'], entry)
            self.assertEqual(entry['world'], entry['float'], entry)


    def _walk_and_end_turn(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.state['training_npc_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        for k in range(65):
            ui.walk_tick(1016 + 16 * k)
        ui.end_turn()
        return ui, ui.state['skirmish']

    def test_a_paused_clock_executes_no_step(self):
        from unittest import mock
        ui, sk = self._walk_and_end_turn()
        with mock.patch('time.monotonic', return_value=42.0):
            for _ in range(20):
                ui.npc_turn_tick()
        walker = (sk.get('npc_movement') or {}).get('ilon')
        self.assertIsNotNone(ui.state.get('npc_turn'))
        self.assertEqual(walker.steps, 0)
        self.assertEqual(tuple(walker.float_world), (882.0, 706.0))
        self.assertEqual(sk['state']['life']['hero'], 80)
        self.assertEqual(sk['state']['pools']['ilon'][1], 20)

    def _run_turn(self, attacks, base=5000, life=None):
        """Tick one NPC turn to its end; (ui, sk, turn, staged lines)."""
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = attacks
        ui.state['skirmish_report_label'] = _Label()
        if life is not None:
            sk['state']['life']['hero'] = life
        turn = ui.state['npc_turn']
        lines = []
        for d in range(0, 6000):
            ui.npc_turn_tick(base + d)
            line = ui.state.get('npc_attack_line') or ''
            if line and (not lines or lines[-1][1] != line):
                lines.append((d, line))
            if ui.state.get('npc_turn') is not turn:
                break
        return ui, sk, turn, lines

    def test_three_turns_classify_the_hero_reactions(self):
        # The hero reaction is classified per complete packet from the
        # packet's own src/tgt/hit/dmg/death at its publication - never by
        # reading the next decision: turn 1 hits twice, turn 2 misses twice,
        # turn 3 hits and then kills. A miss is an executed attempt but no
        # reaction; the killing packet yields exactly one die.
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        ui.state['skirmish_report_label'] = _Label()
        results, reactions = [], []
        for turn_no in range(3):
            turn = ui.state['npc_turn']
            for d in range(0, 8000):
                ui.npc_turn_tick(5000 + turn_no * 10000 + d)
                line = ui.state.get('npc_attack_line') or ''
                if not line or (results and results[-1] == line):
                    continue
                if ' hit ' in line or ' miss ' in line or 'DOWN' in line:
                    results.append(line)
                    if 'DOWN' in line:
                        reactions.append('die')
                    elif ' hit ' in line:
                        reactions.append('suffer')
                    else:
                        reactions.append(None)
                if ui.state.get('npc_turn') is not turn:
                    break
            if sk['state']['life']['hero'] <= 0:
                break
            ui.end_turn()
        self.assertEqual(reactions,
                         ['suffer', 'suffer', None, None, 'suffer', 'die'],
                         results)
        self.assertEqual(reactions.count('die'), 1)
        # LIFE at publication: the hits lower it, the misses keep it
        for line, life in zip(results, (56, 35, 35, 35, 11, 0)):
            self.assertIn('LIFE %d' % life, line)
        self.assertIn('Ilon -> Hero', results[0])

    def test_packets_classify_the_hero_reaction_structurally(self):
        # Independent of the attack label text: the real packet stream of
        # the three turns is recorded structurally and the PRODUCT
        # classifier is called on each complete packet. The route is
        # _walk_and_end_turn() plus two _end_turn() with no LIFE, RNG or
        # outcome substitution.
        from skirmish_ui import hero_reaction
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        ui.state['training_hero_reactions'] = True
        ui.state['skirmish_report_label'] = _Label()
        packets, reactions = [], []
        for turn_no in range(3):
            turn = ui.state['npc_turn']
            run = turn['run']
            recorded = []

            def recording(run=run, recorded=recorded):
                for item in run:
                    recorded.append(item)
                    yield item

            turn['run'] = recording()
            for d in range(0, 8000):
                ui.npc_turn_tick(5000 + turn_no * 10000 + d)
                reaction = turn.get('hero_reaction')
                if reaction and (not reactions
                                 or reactions[-1][0] is not reaction):
                    reactions.append((reaction, 5000 + turn_no * 10000 + d))
                if ui.state.get('npc_turn') is not turn:
                    break
            packet, inside = [], False
            for kind, payload in recorded:
                if kind == 'packet_end':
                    if inside:
                        packets.append(packet)
                    packet, inside = [], False
                    continue
                if kind != 'event':
                    continue
                if not inside and (payload.get('via') in ('mean', 'chain')
                                   or 'death' in payload):
                    inside = True
                if inside:
                    packet.append(payload)
            if sk['state']['life']['hero'] <= 0:
                break
            ui.end_turn()
        # the real packets: via, dmg, target, death - the sequence the
        # run produces with no substitution
        self.assertEqual(
            [(p[0].get('via'), [e.get('dmg') for e in p if e.get('hit')],
              [e.get('tgt') for e in p if e.get('hit')],
              [e.get('death') for e in p if e.get('death')])
             for p in packets],
            [('mean', [24], ['hero'], []), ('chain', [21], ['hero'], []),
             ('chain', [], [], []), ('mean', [], [], []),
             ('mean', [24], ['hero'], []), ('chain', [22], ['hero'],
                                            ['hero'])])
        death = [e for e in packets[-1] if e.get('death')][0]
        self.assertNotIn('src', death)
        self.assertNotIn('tgt', death)
        # the product classifier on the same packets, no text parsing
        self.assertEqual([hero_reaction(p) for p in packets],
                         ['suffer', 'suffer', None, None, 'suffer', 'die'])
        # one reaction record per striking packet, created at publication
        self.assertEqual([r[0].get('action') for r in reactions],
                         ['suffer', 'suffer', 'suffer', 'die'])
        for reaction, published in reactions:
            self.assertEqual(reaction.get('started'), published)
        # an arbitrary label change cannot move the classification
        for packet in packets:
            before = hero_reaction(packet)
            ui.state['npc_attack_line'] = 'arbitrary label text'
            self.assertEqual(hero_reaction(packet), before)

    def test_hero_reaction_columns_follow_its_800ms_window(self):
        # The hero's reaction is independent of Ilon's pose and frame:
        # with one entry per publication its column is (elapsed*12)//800
        # for 0 <= elapsed < 800, the record keeps its identity and it is
        # cleared at +800 - all relative to the actual publication.
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        ui.state['training_hero_reactions'] = True
        turn = ui.state['npc_turn']
        records, columns = {}, {}
        for d in range(0, 4000):
            ui.npc_turn_tick(5000 + d)
            reaction = turn.get('hero_reaction')
            key = id(reaction) if reaction is not None else None
            if reaction is not None:
                records[key] = reaction
                elapsed = 5000 + d - reaction['started']
                columns.setdefault(key, {})[elapsed] = reaction.get('column')
            if ui.state.get('npc_turn') is not turn:
                break
        self.assertTrue(columns)
        boundaries = (0, 66, 67, 133, 134, 199, 200, 266, 267, 333, 334,
                      399, 400, 466, 467, 533, 534, 599, 600, 666, 667,
                      733, 734, 799)
        for key, seen in columns.items():
            self.assertEqual(seen[0], 0, key)
            for elapsed in boundaries:
                self.assertIn(elapsed, seen, (key, elapsed))
                self.assertEqual(seen[elapsed], (elapsed * 12) // 800,
                                 (key, elapsed, seen))
            # Ilon is standing again from +595: the hero still reaches c11
            self.assertGreaterEqual(max(seen), 734, (key, max(seen)))

    def _plain(self, value):
        # Canonical comparable form: containers are walked, the two
        # skirmish RNGs compare by their full state, and any other object
        # counts by its type only (no identity or address).
        import random
        if isinstance(value, dict):
            return {key: self._plain(item)
                    for key, item in sorted(value.items(), key=lambda kv: str(kv[0]))}
        if isinstance(value, (list, tuple)):
            return (type(value).__name__,
                    tuple(self._plain(item) for item in value))
        if isinstance(value, random.Random):
            return ('Random', value.getstate())
        if isinstance(value, (int, float, str, bool)) or value is None:
            return value
        return '<%s>' % type(value).__name__

    def _plain_state(self, ui):
        snapshot = self._plain(ui.state)
        snapshot.pop('training_hero_reactions', None)
        snapshot.pop('training_hero_attacks', None)
        snapshot.pop('hero_attack', None)
        turn = snapshot.get('npc_turn')
        if isinstance(turn, dict):
            turn.pop('hero_reaction', None)
        return snapshot

    def test_hero_reactions_do_not_change_the_skirmish_outcome(self):
        # Same clocks with and off the flag: at EVERY tick the events,
        # both RNG states, LIFE/AP, the saved cast, the pose and hold,
        # ammo, round, positions, camera, occupancy and the final
        # restoration agree, while the reactions really appear.
        off, _ = self._walk_and_end_turn()
        off.state['training_npc_attacks'] = True
        on, _ = self._walk_and_end_turn()
        on.state['training_npc_attacks'] = True
        on.state['training_hero_reactions'] = True
        before = self._plain_state(off)
        self.assertEqual(before, self._plain_state(on))
        reactions = 0
        for d in range(0, 4000):
            off.npc_turn_tick(5000 + d)
            on.npc_turn_tick(5000 + d)
            if ((on.state.get('npc_turn') or {}).get('hero_reaction')
                    is not None):
                reactions += 1
            self.assertEqual(self._plain_state(on), self._plain_state(off),
                             d)
            if (on.state.get('npc_turn') is None
                    and off.state.get('npc_turn') is None):
                break
        self.assertGreater(reactions, 0)
        # the killed hero's training state is restored like the flagless run
        self.assertEqual(self._plain_state(on), self._plain_state(off))

    def test_reaction_off_and_late_ticks_drop_the_record(self):
        # OFF between hits drops the record on the next tick, ON again does
        # not resurrect it, and a late tick past +800 clears it - no stale
        # frame survives outside its window.
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        ui.state['training_hero_reactions'] = True
        turn = ui.state['npc_turn']
        started = None
        for d in range(0, 4000):
            ui.npc_turn_tick(5000 + d)
            reaction = turn.get('hero_reaction')
            if reaction is not None:
                started = reaction['started']
                break
        self.assertIsNotNone(started)
        ui.state['training_hero_reactions'] = False
        ui.npc_turn_tick(started + 6)
        self.assertIsNone(turn.get('hero_reaction'))
        ui.state['training_hero_reactions'] = True
        ui.npc_turn_tick(started + 7)
        self.assertIsNone(turn.get('hero_reaction'))
        for d in range(started + 8, 8000):
            ui.npc_turn_tick(d)
            reaction = turn.get('hero_reaction')
            if reaction is not None:
                ui.npc_turn_tick(reaction['started'] + 900)
                self.assertIsNot(turn.get('hero_reaction'), reaction)
                break
        else:
            self.fail('no second reaction')

    def _attack_route(self):
        """The reference route: walk, one End turn, then control is back.

        Training ON -> (69, 86) -> one End turn, the NPC turn stepped from
        5000 in 10 ms increments until it returns the hero, exactly as the
        reference procedure. Nothing is substituted: no LIFE, RNG or
        equipment override.
        """
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        ui.state['training_hero_reactions'] = True
        ui.state['training_hero_attacks'] = True
        ui.state['skirmish_report_label'] = _Label()
        turn = ui.state['npc_turn']
        for d in range(0, 8000):
            ui.npc_turn_tick(5000 + d)
            if ui.state.get('npc_turn') is not turn:
                break
        return ui, sk

    def _attack_four(self, ui, sk, advance=None):
        """Four Attacks, one spy record of the single skirmish_action call.

        ``advance`` moves the caller's controlled clock past the active
        presentation between two attacks - the presentation locks a new
        order while it is shown, so the clock, not the test, releases it.
        """
        import combat_sim
        real = combat_sim.skirmish_action
        calls = []

        def spy(s, *args, **kwargs):
            out = real(s, *args, **kwargs)
            calls.append(out)
            return out

        before = {'ammo': [list(e) for e in sk['state']['ammo']['hero']],
                  'pools': {k: list(v) for k, v in
                            sk['state']['pools'].items()},
                  'life': dict(sk['state']['life']),
                  'round': sk.get('round'), 'current': sk.get('current'),
                  'rng': sk['rng'].getstate(),
                  'arm_rng': sk['arm_rng'].getstate()}
        combat_sim.skirmish_action = spy
        results = []
        try:
            for _n in range(4):
                if advance is not None:
                    advance(ui)
                ui._attack()
                st = sk['state']
                results.append({
                    'events': calls[-1] if calls else None,
                    'calls': len(calls),
                    'life': dict(st['life']),
                    'pools': {k: list(v) for k, v in st['pools'].items()},
                    'ammo': {k: [list(e) for e in v]
                             for k, v in st['ammo'].items()},
                    'round': sk.get('round'), 'current': sk.get('current'),
                    'rng': sk['rng'].getstate(),
                    'arm_rng': sk['arm_rng'].getstate(),
                    'attack': (None if ui.state.get('hero_attack') is None
                               else dict(ui.state['hero_attack'])),
                    'line': ui.state.get('npc_attack_line'),
                    'label': self.label.text,
                    'saved_cast': ui.state.get('saved_cast')})
        finally:
            combat_sim.skirmish_action = real
        return before, results

    def test_hero_attacks_show_the_executed_attempt(self):
        # The reference route of the counter-attack presentation: the
        # numbers are the route's own (round 2, hero LIFE 35 EP 50 AP 38,
        # ammo 729, Ilon 99), each Attack is ONE skirmish_action call and
        # its result is presented as the ss_attack row of the frozen
        # hero->Ilon direction (51, -49): five-row model k=7, r1 mirrored,
        # support W-ax = 69-40 = 29.
        from unittest import mock
        ui, sk = self._attack_route()
        st = sk['state']
        self.assertEqual(sk.get('round'), 2)
        self.assertEqual(sk.get('current'), 'hero')
        self.assertEqual(st['life']['hero'], 35)
        self.assertEqual(st['pools']['hero'], [50, 38])
        self.assertEqual(st['life']['ilon'], 99)
        self.assertEqual(sum(left for _uid, left in st['ammo']['hero']), 729)
        clock = [int(time.monotonic() * 1000)]

        def advance(ui):
            # the presentation locks a new order while it is shown: the
            # clock (and its tick), never the test, releases it
            clock[0] += 1020
            ui.hero_attack_tick(clock[0])
            ui.hero_attack_tick(clock[0])

        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            before, results = self._attack_four(ui, sk, advance)
        # one call per accepted button, never a deferred or repeated debit
        self.assertEqual([r['calls'] for r in results], [1, 2, 3, 4])
        self.assertEqual([r['pools']['hero'][1] for r in results],
                         [26, 14, 2, 2])
        self.assertEqual([sum(left for _uid, left in r['ammo']['hero'])
                          for r in results], [728, 727, 726, 726])
        self.assertEqual([r['life']['ilon'] for r in results],
                         [99, 99, 79, 79])
        self.assertEqual([(r['events'][0]['hit'],
                           r['events'][0]['dmg']) for r in results],
                         [(False, 0), (False, 0), (True, 20), (False, 0)])
        # every stack, not only the total: only the first stack spends
        first = before['ammo']
        for index, r in enumerate(results[:3]):
            expected = [[uid, left - (1 if n == 0 else 0)]
                        for n, (uid, left) in enumerate(first)]
            self.assertEqual(r['ammo']['hero'], expected, index)
            first = expected
        self.assertEqual(results[3]['ammo']['hero'], first)
        # the refused fourth: no presentation, no spend, the hero's turn
        self.assertEqual(results[3]['events'][0].get('refused'), 'no-ap')
        self.assertIsNone(results[3]['attack'])
        self.assertEqual(results[3]['current'], 'hero')
        self.assertIn('no-ap', results[3]['label'])
        # the three executed attempts each present, frozen direction
        for r in results[:3]:
            self.assertIsNotNone(r['attack'], r['label'])
            self.assertEqual(r['attack']['vector'], (51, -49))
            self.assertEqual((r['attack']['row'], r['attack']['mirrored']),
                             (1, True))
            self.assertEqual(r['attack']['column'], 0)
            self.assertEqual(r['attack']['line'].split(' (')[0],
                             'Hero -> Ilon: %s' % ('hit 20' if r['events'][0]
                                                   ['hit'] else 'miss'))
        # the model and the pools agree from the start of the show
        self.assertEqual(results[0]['saved_cast'][0], (35, 50, 26))
        self.assertEqual(results[2]['saved_cast'][0], (35, 50, 2))
        self.assertEqual(results[2]['line'], 'Hero -> Ilon: hit 20 (AP 2) '
                                            '| Ilon LIFE 79')

    def test_hero_attacks_freeze_the_target_reaction_once(self):
        # The reaction is created only from the executed positive-damage
        # hit on the living target, frozen at the attempt start with the
        # reversed vector (target -> shooter); a miss, the refusal and a
        # repeated refresh never create or replace it, and Ilon's own six
        # attacks during the turn never create a hero-attack reaction.
        from unittest import mock
        ui, sk = self._attack_route()
        clock = [int(time.monotonic() * 1000)]
        with mock.patch.object(time, 'monotonic', lambda: clock[0] / 1000.0):
            for n in range(4):
                clock[0] += 1020
                ui.hero_attack_tick(clock[0])
                ui._attack()
                record = ui.state.get('hero_attack')
                if n == 2:
                    self.assertIsNotNone(record, n)
                    self.assertEqual(record['reaction_target'], 'ilon')
                    self.assertEqual(tuple(record['reaction_vector']),
                                     (-51, 49))
                    # a repeated refresh keeps the same record
                    ui.hero_attack_tick(record['started'] + 10)
                    self.assertIs(ui.state['hero_attack'], record)
                    self.assertEqual(record['reaction_target'], 'ilon')
                else:
                    self.assertIsNone((record or {}).get('reaction_target'),
                                      n)
        # Ilon's own attacks are the hero's reaction (the existing record),
        # never a hero-attack reaction
        ui, sk = self._attack_route_before_turn()
        turn = ui.state['npc_turn']
        attacks = 0
        for d in range(0, 8000):
            ui.npc_turn_tick(5000 + d)
            if ui.state.get('hero_attack') is not None:
                attacks += 1
            if ui.state.get('npc_turn') is not turn:
                break
        self.assertEqual(attacks, 0)
        # Ilon's own step_attack packets happened and created nothing
        self.assertTrue(any(e.get('src') == 'ilon' and 'hit' in e
                            for e in turn['events']))

    def test_off_and_discard_drop_the_reaction_without_revival(self):
        # OFF during the third attempt clears the record on the next tick,
        # ON again never brings the old frame back, and a save change
        # (discard) clears it immediately: no stale reaction survives its
        # command.
        from unittest import mock
        ui, sk = self._attack_route()
        clock = [int(time.monotonic() * 1000)]
        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            for _n in range(3):
                clock[0] += 1020
                ui.hero_attack_tick(clock[0])
                ui._attack()
            record = ui.state['hero_attack']
            self.assertEqual(record['reaction_target'], 'ilon')
            ui.state['training_hero_attacks'] = False
            ui.hero_attack_tick(clock[0] + 10)
            self.assertIsNone(ui.state['hero_attack'])
            ui.state['training_hero_attacks'] = True
            ui.hero_attack_tick(clock[0] + 20)
            self.assertIsNone(ui.state['hero_attack'])
        # a save change drops an ACTIVE reaction immediately
        ui, sk = self._attack_route()
        clock = [int(time.monotonic() * 1000)]
        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            for _n in range(3):
                clock[0] += 1020
                ui.hero_attack_tick(clock[0])
                ui._attack()
            self.assertIsNotNone(ui.state['hero_attack'])
            ui.discard('Save loaded: training discarded')
            self.assertIsNone(ui.state['hero_attack'])
            self.assertFalse(ui.training())

    def _victory_route(self, before_last=None, enabled=None):
        """Training ON, Attack x3, End turn, x3, End turn, x2 - no click.

        The save's own start (hero (73,81), Ilon (73,78)), nothing
        substituted; the NPC turns are stepped between the hero's turns.
        Returns (ui, sk, last) with the clocked record of every shot.
        """
        from unittest import mock
        ui = self._ui()
        for name in ('training_walk', 'training_npc_walk',
                     'training_npc_attacks', 'training_hero_reactions',
                     'training_hero_attacks', 'training_wear'):
            ui.state[name] = True
        ui.toggle_training()
        if enabled is not None:
            ui.state['training_hero_attacks'] = enabled
        ui.state['skirmish_report_label'] = _Label()
        sk = ui.state['skirmish']
        clock = [100000]
        shots = []
        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            def step_turn():
                turn = ui.state['npc_turn']
                for d in range(0, 20000):
                    ui.npc_turn_tick(clock[0] + d)
                    if ui.state.get('npc_turn') is not turn:
                        break
                clock[0] += 20000

            for round_no in range(3):
                for _n in range(3 if round_no < 2 else 2):
                    ui._attack()
                    st = sk['state']
                    shots.append({
                        'life': dict(st['life']),
                        'pools': {k: list(v) for k, v in st['pools'].items()},
                        'ammo': [list(e) for e in st['ammo']['hero']],
                        'round': sk.get('round'),
                        'attack': (None if ui.state.get('hero_attack') is None
                                   else dict(ui.state['hero_attack'])),
                        'training': ui.state['skirmish_training'],
                        'saved_cast': ui.state.get('saved_cast'),
                        'line': ui.state.get('npc_attack_line')})
                    if (ui.state.get('hero_attack') is not None
                            and before_last is not None
                            and len(shots) == 8):
                        before_last.append(sk)
                        before_last.append(clock)
                        return ui, sk, shots, True
                    if ui.state.get('hero_attack') is not None:
                        ui.hero_attack_tick(clock[0] + 2000)
                    clock[0] += 2000
                if round_no < 2:
                    ui.end_turn()
                    step_turn()
        return ui, sk, shots, False

    def test_victory_route_eight_shots(self):
        # The route of the victory: the round table is the route's own
        # (never fitted): three 20-damage hits, then misses and one hit,
        # then a miss and the killing hit whose dmg (20) differs from the
        # LIFE actually lost (19 -> 0).
        ui, sk, shots, _returned = self._victory_route()
        self.assertEqual([s['pools']['hero'][1] for s in shots],
                         [26, 14, 2, 26, 14, 2, 26, 14])
        self.assertEqual([s['life']['ilon'] for s in shots],
                         [79, 59, 39, 39, 39, 19, 19, 0])
        self.assertEqual([s['life']['hero'] for s in shots],
                         [80, 80, 80, 56, 56, 56, 10, 10])
        self.assertEqual([sum(l for _u, l in s['ammo']) for s in shots],
                         [728, 727, 726, 725, 724, 723, 722, 721])
        self.assertEqual([s['round'] for s in shots],
                         [1, 1, 1, 2, 2, 2, 3, 3])
        # the killing packet: dmg 20 recorded, 19 LIFE lost
        self.assertEqual(shots[7]['life']['ilon'], 0)
        self.assertEqual(sk['state']['alive']['ilon'], False)
        self.assertFalse(ui.training())

    def test_the_killing_shot_is_shown_before_the_restore(self):
        # The eighth shot decides the battle inside the same skirmish_action
        # call. With --training-hero-attacks the fight is published once and
        # SHOWN: the hero's row to 1020, then the continuing death of Ilon
        # (16 columns, c15 from 1275), the restore exactly once at 1360 with
        # the Ilon-down reason and the hero's battle LIFE 10.
        from unittest import mock
        keeper = []
        ui, sk, shots, returned = self._victory_route(before_last=keeper)
        self.assertTrue(returned)
        old_sk, clock = keeper
        last = shots[7]
        self.assertTrue(last['training'])
        self.assertIsNotNone(last['attack'])
        # the death's own column count comes from the declared PORT_ONLY
        # profile at publication, never written by this test
        record = ui.state['hero_attack']
        self.assertEqual(record.get('target_columns'), 16)
        self.assertEqual(record['reaction_target'], 'ilon')
        self.assertEqual(tuple(record['reaction_vector']), (0, 27))
        self.assertEqual((record['row'], record['mirrored']), (0, False))
        self.assertEqual(last['saved_cast'][0], (10, 50, 14))
        self.assertEqual(sk['state']['life']['hero'], 10)
        self.assertEqual(sk['state']['life']['ilon'], 0)
        # the old battle object stays for the comparison after the restore
        self.assertEqual(old_sk['state']['life']['ilon'], 0)

        def tick(offset):
            ui.hero_attack_tick(clock[0] + offset)

        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            # new orders are blocked while it shows
            ui._attack()
            ui.end_turn()
            self.assertIs(ui.state['skirmish'], sk)
            tick(1019)
            self.assertEqual(ui.state['hero_attack']['column'], 11)
            tick(1020)
            self.assertIsNone(ui.state['hero_attack']['column'])
            self.assertEqual(ui.state['hero_attack']['target_column'], 12)
            tick(1274)
            self.assertEqual(ui.state['hero_attack']['target_column'], 14)
            tick(1275)
            self.assertEqual(ui.state['hero_attack']['target_column'], 15)
            self.assertTrue(ui.training())
            tick(1359)
            self.assertIsNotNone(ui.state['hero_attack'])
            tick(1360)
            self.assertIsNone(ui.state['hero_attack'])
            # the ordinary restore, exactly once
            self.assertFalse(ui.training())
            self.assertIsNone(ui.state['skirmish'])
            self.assertEqual(ui.state['saved_cast'][0], (80, 50, 38))
            self.assertIn('Ilon down', self.label.text)
            self.assertIn('hero LIFE 10', self.label.text)
            tick(1400)
            self.assertFalse(ui.training())

    def test_victory_parity_with_the_flagless_path(self):
        # The same route and clocks with and off the flag: every shot's
        # events, both RNG states, all ammo stacks, AP of the executor and
        # the model, LIFE, positions and round agree. The eighth shot is the
        # one intended difference: the flag holds the published battle
        # state (saved cast) until the presentation ends.
        from unittest import mock
        import combat_sim
        results = {}
        for enabled in (False, True):
            real = combat_sim.skirmish_action
            calls = []

            def spy(sk, _real=real, **kwargs):
                out = _real(sk, **kwargs)
                calls.append(out)
                return out
            combat_sim.skirmish_action = spy
            try:
                ui, sk, shots, _r = self._victory_route(enabled=enabled)
            finally:
                combat_sim.skirmish_action = real
            results[enabled] = (ui, sk, shots, calls)
        for index in range(7):
            on, off = results[True][2][index], results[False][2][index]
            self.assertEqual(results[True][3][index],
                             results[False][3][index], index)
            self.assertEqual(on['life'], off['life'], index)
            self.assertEqual(on['pools'], off['pools'], index)
            self.assertEqual(on['ammo'], off['ammo'], index)
            self.assertEqual(on['round'], off['round'], index)
        self.assertEqual([e for e in results[True][3]],
                         [e for e in results[False][3]])
        # the eighth: the model numbers equal, the cast differs on purpose
        on, off = results[True][2][7], results[False][2][7]
        self.assertEqual(on['life'], off['life'])
        self.assertEqual(on['pools'], off['pools'])
        self.assertEqual(on['ammo'], off['ammo'])
        self.assertEqual(results[True][3][7], results[False][3][7])
        self.assertEqual(on['saved_cast'][0], (10, 50, 14))
        self.assertEqual(off['saved_cast'][0], (80, 50, 38))
        # both RNG final states agree after the whole route
        self.assertEqual(results[True][1]['rng'].getstate(),
                         results[False][1]['rng'].getstate())
        self.assertEqual(results[True][1]['arm_rng'].getstate(),
                         results[False][1]['arm_rng'].getstate())

    def test_the_victory_timeline_is_fixed_at_publication(self):
        # The declared PORT_ONLY profile gives the death's column count
        # before the first refresh; with no declaration the record keeps
        # the shot window only: a safe final end with the ordinary restore,
        # never a late extension.
        from unittest import mock
        import participant_body
        keeper = []
        ui, sk, shots, returned = self._victory_route(before_last=keeper)
        self.assertTrue(returned)
        record = ui.state['hero_attack']
        self.assertEqual(record.get('target_columns'), 16)
        ui.hero_attack_tick(record['started'] + 1020)
        self.assertEqual(ui.state['hero_attack']['target_column'], 12)
        with mock.patch.dict(participant_body.DECLARED_ACTION_PROFILE,
                             clear=True):
            ui2, sk2, shots2, returned2 = self._victory_route(
                before_last=[])
            rec2 = ui2.state['hero_attack']
            self.assertIsNone(rec2.get('target_columns'))
            ui2.hero_attack_tick(rec2['started'] + 1019)
            self.assertTrue(ui2.training())
            ui2.hero_attack_tick(rec2['started'] + 1020)
            self.assertIsNone(ui2.state['hero_attack'])
            self.assertFalse(ui2.training())
            self.assertEqual(ui2.state['saved_cast'][0], (80, 50, 38))
            # a late tick of the old record is safe
            self.assertFalse(ui2.hero_attack_tick(rec2['started'] + 5000))
            self.assertFalse(ui2.training())

    def _execute(self, ui, target, now=2000):
        """The real stepped execution: begin, one advance per 16 ms, finish."""
        from replay.combat_sim import (skirmish_move_advance,
                                       skirmish_move_begin)
        sk = ui.state['skirmish']
        command = skirmish_move_begin(
            sk, target, now, movement=ui.movement, record=True)
        cursor = now
        while not command.get('finished'):
            cursor += 16
            skirmish_move_advance(sk, command, cursor)
        return command

    def _walk_state(self, ui):
        """Every mutable object a preview must leave untouched, by identity."""
        import copy
        mv = ui.movement
        combat = mv.combat
        entities = dict(mv.entities)
        occupancy = mv.route_world.occupancy
        return {
            'entities': {eid: (ent, tuple(ent.float_world))
                         for eid, ent in entities.items()},
            'occupancy_obj': occupancy,
            'occupancy': dict(occupancy),
            'control_cell': getattr(mv.route_world, 'control_cell', None),
            'combat_obj': combat,
            'combat': None if combat is None else dict(vars(combat)),
            'movement': {name: copy.deepcopy(getattr(mv, name))
                         for name in (
                             'camera', 'destination', 'route', 'route_index',
                             'intermediate_target', 'route_retry',
                             'route_error', 'moving', 'turning', 'heading',
                             'velocity', '_next_world', '_stop_world',
                             'tick_ms', '_last_tick', 'processed_ticks',
                             'published_steps', 'current_cell', 'next_cell',
                             '_cell_pending', '_turn_target', '_turn_sign')},
            'skirmish_state': copy.deepcopy(
                (ui.state.get('skirmish') or {}).get('state')),
            'rng': (ui.state['skirmish']['rng'].getstate(),
                    ui.state['skirmish']['arm_rng'].getstate()),
            'cast': ui.state.get('saved_cast'),
            'pools_obj': (ui.state['skirmish']['state']['pools']['hero']),
        }

    def _assert_walk_state_untouched(self, ui, before):
        after = self._walk_state(ui)
        for eid, (ent, float_world) in before['entities'].items():
            self.assertIs(ui.movement.entities[eid], ent)
            self.assertEqual(tuple(ent.float_world), float_world)
        self.assertIs(ui.movement.route_world.occupancy,
                      before['occupancy_obj'])
        self.assertEqual(ui.movement.route_world.occupancy,
                         before['occupancy'])
        self.assertEqual(getattr(ui.movement.route_world, 'control_cell',
                                 None), before['control_cell'])
        self.assertIs(ui.movement.combat, before['combat_obj'])
        if before['combat'] is not None:
            self.assertEqual(vars(ui.movement.combat), before['combat'])
        for name, value in before['movement'].items():
            self.assertEqual(getattr(ui.movement, name), value, name)
        self.assertEqual(ui.state.get('skirmish')['state'],
                         before['skirmish_state'])
        self.assertEqual((ui.state['skirmish']['rng'].getstate(),
                          ui.state['skirmish']['arm_rng'].getstate()),
                         before['rng'])
        self.assertEqual(ui.state.get('saved_cast'), before['cast'])
        self.assertIs(ui.state['skirmish']['state']['pools']['hero'],
                      before['pools_obj'])

    def _trace_preview(self, ui, target):
        from itertools import groupby
        from replay.combat_sim import skirmish_move_begin, skirmish_move_advance
        mv, sk = ui.movement, ui.state['skirmish']
        start = mv.current_cell
        ap = sk['state']['pools']['hero'][1]
        before = self._walk_state(ui)
        prediction = ui.move_preview(target)
        self._assert_walk_state_untouched(ui, before)
        command = skirmish_move_begin(sk, target, (mv.tick_clock or 1000) + 1,
                                      movement=mv, record=True)
        for _ in range(500):
            if command['finished']:
                break
            # Independent regular clock. Verify no published step is missed.
            skirmish_move_advance(sk, command, mv.tick_clock + 1 + mv.tick_ms)
        self.assertTrue(command['finished'])
        steps = command['steps']
        self.assertEqual([s['ticks'] for s in steps],
                         list(range(1, command['ticks'] + 1)))
        cells = tuple(k for k, _ in groupby([start] + [s['cell'] for s in steps]))
        self.assertEqual(prediction['cells'], cells)
        event = command['final'][0]  # before automatic turn refill
        self.assertEqual(prediction['float'], steps[-1]['float'])
        self.assertEqual(prediction['ap_before'], ap)
        self.assertEqual((prediction['stop_cell'], prediction['cost'],
                          prediction['left'], prediction['accumulator']),
                         (event['cell'], ap - event['ap_after'],
                          event['ap_after'], event['acc_after']))
        self.assertEqual(cells[-1], event['cell'])
        return prediction

    def test_three_successive_moves_stop_before_the_refill(self):
        ui = self._ui()
        ui.toggle_training()
        for target, stop, cost, left, acc in (
                ((69, 86), (69, 86), 8, 30, 6),
                ((66, 86), (66, 86), 4, 26, 4)):
            p = self._trace_preview(ui, target)
            self.assertEqual((p['stop_cell'], p['cost'], p['left'],
                              p['accumulator']), (stop, cost, left, acc))
            if target == TARGET:
                self.assertEqual(p['route'], ((73, 83), TARGET, TARGET))
                self.assertEqual(p['cells'], (
                    (73, 81), (73, 82), (73, 83), (72, 84),
                    (71, 84), (71, 85), (70, 85), TARGET))
        # The third order stops at (56,66) with no AP left, but its footprint
        # cannot be placed there: it is refused before moving. The executor
        # trajectory, exhaustion point, cost and float stay pinned by
        # test_original_ap_exhaustion_trajectory_and_unplaceable_stop.
        p = ui.move_preview((55, 65))
        self.assertFalse(p['ok'])
        self.assertEqual(p['stop_cell'], (56, 66))
        self.assertEqual(p['placement']['kind'], 'terrain')
        self.assertEqual(p['placement']['point'], (55, 67))

    def test_detour_and_incomplete_preview_cells(self):
        ui = self._ui()
        ui.toggle_training()
        mv = ui.movement
        target = (76, 77)
        self.assertIsNone(mv.route_world.direct_route(mv.current_cell, target))
        blocked = mv.preview_command((54, 67), 1000, ap=38)
        self.assertFalse(blocked['accepted'])
        self.assertEqual(blocked['cells'], ())
        limit = mv.preview_command(target, 1000, ap=38, max_ticks=5)
        self.assertTrue(limit['bounded'])
        self.assertEqual(limit['cells'], ())
        self.assertFalse(limit['target_reached'])
        self.assertEqual(self._trace_preview(ui, target)['stop_cell'], target)

    def test_route_preview_requires_rl5_and_hero_attacks(self):
        import contextlib
        import io
        from replay.input_play import main
        for args, reason in (([], '--play rl_5'),
                             (['--play', 'l1_3'], '--play rl_5'),
                             (['--play', 'rl_5'], '--training-hero-attacks')):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as ex:
                main(args + ['--training-route-preview'])
            self.assertEqual(ex.exception.code, 2)
            self.assertIn('--training-route-preview requires ' + reason, err.getvalue())

    def _full_state(self, ui):
        sk = ui.state['skirmish']
        st = sk['state']
        mv = ui.movement
        return {
            'cell': tuple(mv.current_cell),
            'positions': {k: tuple(v) for k, v in st['positions'].items()},
            'float': tuple(mv.controlled.float_world),
            'heading': mv.heading, 'route': tuple(mv.route),
            'destination': mv.destination,
            'occupancy': sorted(mv.route_world.occupancy.items()),
            'control': mv.route_world.control_cell,
            'ap': mv.combat.ap, 'acc': mv.combat.accumulator,
            'saved_cast': ui.state.get('saved_cast'),
            'life': dict(st['life']),
            'pools': {k: list(v) for k, v in st['pools'].items()},
            'round': sk['round'], 'current': sk['current'],
            'ammo': repr(st.get('ammo')),
            'rng': sk['rng'].getstate(), 'arm_rng': sk['arm_rng'].getstate(),
            'walk_command': ui.state.get('walk_command')}

    def _walk_orders(self, ui, orders):
        """Execute orders through the controller; record each finish."""
        import combat_sim
        mv = ui.movement
        real = combat_sim.skirmish_move_finish
        runs = []

        def recording(sk, command):
            events = real(sk, command)
            runs.append({'steps': list(command.get('steps') or ()),
                         'final': events})
            return events
        combat_sim.skirmish_move_finish = recording
        try:
            for target in orders:
                ui.move(*self._screen_of(target),
                        now_ms=(mv.tick_clock or 1000) + 1)
                seen = len(runs)
                ticks = 0
                while ui.state.get('walk_command') and ticks < 500:
                    ui.walk_tick(mv.tick_clock + mv.tick_ms + 1)
                    ticks += 1
                self.assertEqual(len(runs), seen + 1)
                runs[-1].update(target=target, ticks=ticks)
        finally:
            combat_sim.skirmish_move_finish = real
        return runs

    def _two_orders(self):
        ui = self._ui()
        ui.toggle_training()
        ui.state['training_walk'] = True
        self._walk_orders(ui, [(69, 86), (66, 86)])
        return ui

    def _handover_order(self, target, stepped=True, attacks=True):
        ui = self._two_orders()
        mv = ui.movement
        self.assertEqual((mv.combat.ap, mv.combat.accumulator), (26, 4))
        ui.state.update(training_npc_walk=stepped,
                        training_npc_attacks=stepped and attacks,
                        training_hero_reactions=stepped and attacks,
                        skirmish_report_label=_Label())
        ui.move(*self._screen_of(target), now_ms=mv.tick_clock + 1)
        command = ui.state['walk_command']
        for _ in range(500):
            if not ui.walk_pending():
                break
            ui.walk_tick(mv.tick_clock + mv.tick_ms + 1)
        self.assertFalse(ui.walk_pending())
        self.assertTrue(command['finished'])
        return ui, command

    def _turn_drive(self, ui, attacks=True, sample=None):
        """Tick the pending NPC turn with a monotone clock to its end.

        Returns the turn journal in publication order; sample(now) runs
        before every tick. The clock is the turn's own input, so a
        repeated or frozen reading can be tested without touching Tk.
        """
        turn = ui.state['npc_turn']
        now = (ui.movement.tick_clock or 1000) + 1000
        for d in range(0, 30000):
            if ui.state.get('npc_turn') is not turn:
                break
            if sample is not None:
                sample(now)
            ui.npc_turn_tick(now)
            now += 1
        self.assertIsNone(ui.state.get('npc_turn'))
        return list(turn['events'])

    def _final_model(self, ui):
        sk = ui.state['skirmish']
        st = sk['state']
        walker = (sk.get('npc_movement') or {}).get('ilon')
        return {
            'positions': {k: tuple(v) for k, v in st['positions'].items()},
            'life': dict(st['life']),
            'pools': {k: list(v) for k, v in st['pools'].items()},
            'ammo': repr(st.get('ammo')), 'alive': dict(st['alive']),
            'round': sk['round'], 'current': sk['current'],
            'rng': sk['rng'].getstate(),
            'arm_rng': sk['arm_rng'].getstate(),
            'cast': ui.state['saved_cast'],
            'hero': (tuple(ui.movement.current_cell),
                     ui.movement.combat.ap,
                     ui.movement.combat.accumulator),
            'occupancy': sorted(ui.movement.route_world.occupancy.items()),
            'control': ui.movement.route_world.control_cell,
            'walker': None if walker is None else (
                tuple(walker.cell), walker.ap, walker.stopped),
            'training': ui.training(),
        }

    def test_walk_handover_before_first_npc_tick(self):
        # RED before the fix: the AP-exhausting order drained the whole NPC
        # turn inside its last walk tick (all events at once, Ilon already
        # at her stop, round 2). Now the walk publishes its final position
        # and hands the turn to the ONE End turn run, stepped per tick.
        for target, stop, ap in (((74, 65), (73, 66), 0),
                                 ((57, 65), (57, 65), 0),
                                 ((58, 66), (58, 66), 2)):
            with self.subTest(target=target):
                ui, command = self._handover_order(target)
                sk = ui.state['skirmish']
                mv = ui.movement
                event = command['final'][0]
                self.assertEqual((event['cell'], event['ap_after']),
                                 (stop, ap))
                self.assertEqual(command['final'], [event])
                self.assertEqual(
                    (len(command['final']), sk['round'],
                     sk['state']['positions']['ilon'],
                     ui.state['saved_cast'][0], ui.npc_turn_pending()),
                    (1, 1, (73, 78), (80, 50, ap), ap == 0))
                self.assertEqual((mv.route_world.control_cell,
                                  mv.current_cell,
                                  sk['state']['positions']['hero']), (stop,) * 3)
                self.assertEqual((mv.combat.ap,
                                  sk['state']['pools']['hero'][1]), (ap, ap))
                if ap:
                    ui.end_turn()
                    self.assertTrue(ui.npc_turn_pending())
                    continue
                self.assertEqual(event['acc_after'], 1)
                self.assertEqual(mv.combat.accumulator, 1)
                self.assertEqual(tuple(mv.controlled.float_world),
                                 command['steps'][-1]['float'])
                turn = ui.state['npc_turn']
                self.assertEqual(turn['events'], [event])
                # The turn is occupied: no new order, no attack, no end
                # turn, and a repeat/frozen clock advances no approach step
                # and deals no damage.
                before = self._full_state(ui)
                ui.attack()
                ui.end_turn()
                ui.move(*self._screen_of((69, 86)))
                ui.refresh()
                self.assertFalse(ui.walk_tick(mv.tick_clock + 1000))
                self.assertIs(ui.state['npc_turn'], turn)
                self.assertEqual(before, self._full_state(ui))
                self.assertFalse(ui.attack_preview()['allowed'])
                now = (mv.tick_clock or 1000) + 1000
                for _ in range(4000):
                    if (sk.get('npc_movement') or {}).get('ilon') is not None:
                        break
                    ui.npc_turn_tick(now)
                    now += 7
                walker = sk['npc_movement']['ilon']
                held = (walker.steps, dict(sk['state']['life']),
                        list(sk['state']['pools']['ilon']))
                for _ in range(20):
                    ui.npc_turn_tick(now)
                    ui.npc_turn_tick(now - 50)
                self.assertEqual(held, (walker.steps,
                                        dict(sk['state']['life']),
                                        list(sk['state']['pools']['ilon'])))
                # The stepped turn ends exactly like the synchronous pass.
                lives = []
                events = self._turn_drive(
                    ui, sample=lambda t: lives.append(
                        sk['state']['life']['hero']))
                ref_ui, ref_command = self._handover_order(target,
                                                          stepped=False)
                self.assertEqual(events, ref_command['final'])
                self.assertEqual(self._final_model(ui),
                                 self._final_model(ref_ui))
                if target == (74, 65):
                    self.assertEqual(max(lives), 80)  # held before the hit
                    self.assertEqual(sk['state']['life']['hero'], 56)
                else:
                    self.assertEqual(sk['state']['life']['hero'], 80)

    def _twelve_ap_route(self, stepped=True):
        """A real walk leaving exactly the shot cost (12 AP), shot ready."""
        ui = self._two_orders()
        mv, sk = ui.movement, ui.state['skirmish']
        ui.state.update(training_npc_walk=stepped,
                        training_npc_attacks=stepped,
                        training_hero_reactions=stepped,
                        training_hero_attacks=stepped,
                        skirmish_report_label=_Label())
        self._walk_orders(ui, [(77, 85)])
        self.assertEqual((mv.combat.ap, sk['round'], mv.current_cell),
                         (12, 1, (77, 85)))
        self.assertTrue(ui.attack_preview()['allowed'])
        return ui, sk

    def _journal_of(self, ui, action):
        import combat_sim
        real = combat_sim.skirmish_action
        journal = []

        def recording(sk, *a, **k):
            out = real(sk, *a, **k)
            journal.extend(out)
            return out
        combat_sim.skirmish_action = recording
        try:
            action()
        finally:
            combat_sim.skirmish_action = real
        return journal

    def test_last_ap_shot_hands_the_turn_to_the_stepped_run(self):
        # The shot spends the last AP: the zero-AP state, the shot and the
        # target reaction are shown, and only then the same End turn run
        # executes the NPC turn step by step (RED before: the whole turn ran
        # synchronously inside skirmish_action, round 2 at once).
        from unittest import mock
        ui, sk = self._twelve_ap_route()
        mv = ui.movement
        life = sk['state']['life']['ilon']
        with mock.patch.object(time, 'monotonic', lambda: 5.0):
            journal = self._journal_of(ui, ui._attack)
        self.assertEqual(sk['round'], 1)
        self.assertEqual((mv.combat.ap, sk['state']['pools']['hero'][1]),
                         (0, 0))
        self.assertEqual(ui.state['saved_cast'][0], (80, 50, 0))
        self.assertEqual(sk['state']['positions']['ilon'], (73, 78))
        self.assertIsNone(ui.state.get('npc_turn'))
        record = ui.state['hero_attack']
        self.assertIsNotNone(record)
        self.assertEqual(record['handover'], journal)
        # the reaction of the target is frozen with the shot, before any
        # NPC step; the NPC LIFE may only drop by the shot itself
        self.assertLessEqual(sk['state']['life']['ilon'], life)
        for d in (0, 500, 1019):
            self.assertTrue(ui.hero_attack_tick(5000 + d) or d == 0)
        self.assertIsNone(ui.state.get('npc_turn'))
        ui.hero_attack_tick(5000 + 1020)
        self.assertTrue(ui.npc_turn_pending())
        turn = ui.state['npc_turn']
        now = 6000
        for _ in range(30000):
            if ui.state.get('npc_turn') is not turn:
                break
            ui.npc_turn_tick(now)
            now += 10
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertEqual(sk['round'], 2)
        # the turn journal starts with the shot and is the synchronous
        # journal of the identical state, in the same order
        self.assertEqual(turn['events'][:len(journal)], journal)
        ref_ui, ref_sk = self._twelve_ap_route(stepped=False)
        with mock.patch.object(time, 'monotonic', lambda: 5.0):
            ref_journal = self._journal_of(ref_ui, ref_ui._attack)
        self.assertEqual(turn['events'], ref_journal)
        self.assertEqual(self._final_model(ui), self._final_model(ref_ui))

    def test_last_ap_shot_presents_the_hero_attack_once(self):
        # RED before: the turn's final finish re-processed the shot event
        # that the shot's own finish had already presented, so the hero's
        # attack frame was drawn twice (once after the NPC turn).
        class _Presentation:
            def __init__(self):
                self.calls = []

            def update(self, moving, turning, heading, tick, action=None):
                self.calls.append((tick, action))
                return True

        counts = {}
        for stepped in (True, False):
            ui, sk = self._twelve_ap_route(stepped=stepped)
            pres = _Presentation()
            ui.presentation = pres
            ui._attack()
            record = ui.state.get('hero_attack')
            if record is not None:
                for d in range(0, 1100):
                    ui.hero_attack_tick(record['started'] + d)
            turn = ui.state.get('npc_turn')
            if turn is not None:
                now = 7000
                for _ in range(30000):
                    if ui.state.get('npc_turn') is not turn:
                        break
                    ui.npc_turn_tick(now)
                    now += 10
            counts[stepped] = [c for c in pres.calls if c[1] == 'ss_attack']
        self.assertEqual(counts[True], counts[False])
        self.assertEqual(len(counts[True]), 1)

    def test_busy_last_ap_shot_matches_the_undisturbed_one(self):
        # Attempts to attack, move, end the turn or tick the walk while the
        # shot's presentation and the NPC run are pending change nothing:
        # the final model and the turn journal equal the undisturbed run.
        runs = {}
        for busy in (False, True):
            ui, sk = self._twelve_ap_route()
            ui._attack()
            record = ui.state.get('hero_attack')
            attempts = []
            for d in range(0, 1200):
                if busy and d % 100 == 0:
                    before = self._full_state(ui)
                    ui.attack()
                    ui.end_turn()
                    ui.move(*self._screen_of((69, 86)))
                    ui.walk_tick(9000 + d)
                    attempts.append(self._full_state(ui) == before)
                ui.hero_attack_tick(record['started'] + d)
            turn = ui.state.get('npc_turn')
            self.assertIsNotNone(turn)
            now = 12000
            for _ in range(30000):
                if busy and now % 500 == 0:
                    before = self._full_state(ui)
                    ui.attack()
                    ui.end_turn()
                    ui.move(*self._screen_of((69, 86)))
                    attempts.append(self._full_state(ui) == before)
                if ui.state.get('npc_turn') is not turn:
                    break
                ui.npc_turn_tick(now)
                now += 10
            self.assertIsNone(ui.state.get('npc_turn'))
            if busy:
                self.assertTrue(attempts)
                self.assertTrue(all(attempts))
            runs[busy] = (self._final_model(ui), list(turn['events']))
        self.assertEqual(runs[True], runs[False])

    def test_busy_message_during_the_defeat_hold_names_the_defeat(self):
        # RED before r5: a click while the hero's death result was still held
        # replaced the compact status with a promise that control would
        # return to a dead hero.
        import combat_sim
        ui, sk = self._walk_and_end_turn()
        self.assertTrue(ui.npc_turn_pending())
        combat_sim.set_life(sk['state'], 'hero', 0)  # synthetic defeat
        ui.move(*self._screen_of((69, 86)))
        text = str(ui.label.text)
        self.assertIn('hero down', text.casefold())
        self.assertNotIn('wait for control', text)
        self.assertNotIn('return to the hero', text)

    def test_training_mode_full_requires_rl5_play(self):
        import contextlib
        import io
        from replay.input_play import main
        err = io.StringIO()
        with contextlib.redirect_stderr(err), \
                self.assertRaises(SystemExit) as ex:
            main(['--training-mode', 'full'])
        self.assertEqual(ex.exception.code, 2)
        self.assertIn('--training-mode requires --play rl_5', err.getvalue())

    def test_off_mid_shot_leaves_no_stale_handover_in_a_new_session(self):
        # OFF during the shot's presentation (the handover is pending) and
        # ON again: a late tick of the old record must not start a turn in
        # the new session.
        ui, sk = self._twelve_ap_route()
        ui._attack()
        record = ui.state.get('hero_attack')
        self.assertIsNotNone(record)
        self.assertIn('handover', record)
        ui.toggle_training()          # OFF mid-presentation
        self.assertFalse(ui.training())
        ui.toggle_training()          # ON again: a new session
        self.assertTrue(ui.training())
        ui.hero_attack_tick(record['started'] + 5000)
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertIsNone(ui.state.get('hero_attack'))

    def test_last_ap_shot_without_the_flag_keeps_the_synchronous_path(self):
        from unittest import mock
        ui, sk = self._twelve_ap_route(stepped=False)
        ui.state['training_npc_walk'] = False
        round_before = sk['round']
        with mock.patch.object(time, 'monotonic', lambda: 5.0):
            ui._attack()
        self.assertIsNone(ui.state.get('hero_attack'))
        self.assertNotEqual(sk['round'], round_before)

    def test_walk_handover_without_attack_staging(self):
        # Only --training-npc-walk: the same generator runs without the
        # staged attack display and the model still matches the reference.
        ui, command = self._handover_order((74, 65), attacks=False)
        self.assertFalse(ui.state.get('training_npc_attacks'))
        self.assertTrue(ui.npc_turn_pending())
        events = self._turn_drive(ui)
        ref_ui, ref_command = self._handover_order((74, 65), stepped=False)
        self.assertEqual(events, ref_command['final'])
        self.assertEqual(self._final_model(ui), self._final_model(ref_ui))

    def test_walk_handover_off_and_discard_mid_approach(self):
        ui, _command = self._handover_order((74, 65))
        sk = ui.state['skirmish']
        turn = ui.state['npc_turn']
        now = (ui.movement.tick_clock or 1000) + 1000
        walker = None
        for _ in range(6000):
            ui.npc_turn_tick(now)
            now += 7
            walker = (sk.get('npc_movement') or {}).get('ilon')
            if walker is not None and walker.steps > 0 and walker.moving:
                break
        self.assertGreater(walker.steps, 0)
        self.assertTrue(walker.moving)
        life = sk['state']['life']['hero']
        ui.toggle_training()  # OFF in the middle
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertTrue(turn.get('cancelled'))
        for _ in range(20):
            self.assertFalse(ui.npc_turn_tick(now + 400))
        self.assertEqual(sk['state']['life']['hero'], life)
        # a repeat ON starts a new turn, never the cancelled one
        ui.toggle_training()
        ui.end_turn()
        self.assertIsNot(ui.state.get('npc_turn'), turn)

        ui, _command = self._handover_order((74, 65))
        sk = ui.state['skirmish']
        now = (ui.movement.tick_clock or 1000) + 1000
        for _ in range(400):
            ui.npc_turn_tick(now)
            now += 7
        life = sk['state']['life']['hero']
        ui.discard('Save loaded: training discarded')
        self.assertIsNone(ui.state.get('npc_turn'))
        for _ in range(10):
            ui.npc_turn_tick(now + 400)
        self.assertEqual(sk['state']['life']['hero'], life)

    def test_walk_handover_external_death_aborts_the_turn(self):
        import combat_sim
        ui, _command = self._handover_order((74, 65))
        sk = ui.state['skirmish']
        turn = ui.state['npc_turn']
        now = (ui.movement.tick_clock or 1000) + 1000
        ui.npc_turn_tick(now)
        combat_sim.set_life(sk['state'], 'hero', 0)
        for d in range(1, 400):
            ui.npc_turn_tick(now + d)
            if ui.state.get('npc_turn') is None:
                break
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertTrue(turn.get('cancelled'))
        self.assertFalse(ui.state['skirmish_training'])

    def test_ap_exhaustion_stop_with_blocked_footprint_is_refused(self):
        # RED before the fix: the third order walked to (56,66), the executor
        # handed the turn over (round 2, AP refilled) and the mandatory
        # placement then raised UnsupportedRoute. Now it refuses first.
        ui = self._two_orders()
        mv = ui.movement
        self.assertEqual((mv.combat.ap, mv.combat.accumulator), (26, 4))
        hint = ui.move_preview((55, 65))
        self.assertFalse(hint['ok'])
        self.assertEqual(hint['stop_cell'], (56, 66))
        self.assertEqual((hint['placement']['kind'],
                          hint['placement']['participant'],
                          hint['placement']['point']), ('terrain', 1, (55, 67)))
        self.assertIn('cannot be placed', hint['reason'])
        before = self._full_state(ui)
        ui.move(*self._screen_of((55, 65)),
                now_ms=(mv.tick_clock or 1000) + 1)
        self.assertIsNone(ui.state.get('walk_command'))
        self.assertIn('Move (55,65) refused: the stop cell (56, 66) cannot '
                      'be placed', str(ui.label.text))
        self.assertIn('blocked terrain', str(ui.label.text))
        self.assertEqual(before, self._full_state(ui))
        # The synchronous training path takes the same decision.
        ui.state['training_walk'] = False
        before = self._full_state(ui)
        ui._move(*self._screen_of((55, 65)), now_ms=5000)
        self.assertEqual(before, self._full_state(ui))
        self.assertIn('refused', str(ui.label.text))

    def test_original_ap_exhaustion_trajectory_and_unplaceable_stop(self):
        ui = self._two_orders()
        mv, sk = ui.movement, ui.state['skirmish']
        start = tuple(mv.current_cell)
        forecast = mv.preview_command((55, 65), 1000, ap=26, max_ap=38)
        self.assertEqual((forecast['accepted'], forecast['cell'],
                          forecast['cost'], forecast['stopped']),
                         (True, (56, 66), 26, 'ap-exhausted'))
        self.assertEqual(len(forecast['cells']), 24)
        self.assertEqual(forecast['cells'][0], start)
        self.assertEqual(forecast['cells'][-1], (56, 66))
        from replay.combat_sim import skirmish_move_begin, skirmish_move_advance
        command = skirmish_move_begin(sk, (55, 65),
                                      (mv.tick_clock or 1000) + 1,
                                      movement=mv, record=True)
        while not command['finished']:
            skirmish_move_advance(sk, command, mv.tick_clock + mv.tick_ms + 1)
        cells = []
        for step in command['steps']:
            if not cells or cells[-1] != step['cell']:
                cells.append(step['cell'])
        self.assertEqual(tuple(cells), forecast['cells'])
        event = command['final'][0]
        self.assertEqual((event['cell'], event['ap_after'],
                          event['acc_after'], event['stopped']),
                         ((56, 66), 0, 1, 'ap-exhausted'))
        self.assertNotIn((55, 65), forecast['cells'])
        self.assertAlmostEqual(forecast['float'][0], 674.467, places=3)
        self.assertAlmostEqual(forecast['float'][1], 600.121, places=3)
        problem = mv.placement_problem(sk['state']['positions'],
                                       hero_cell=(56, 66))
        self.assertEqual((problem['kind'], problem['participant'],
                          problem['point']), ('terrain', 1, (55, 67)))
        from ground_routes import UnsupportedRoute
        with self.assertRaises(UnsupportedRoute) as caught:
            mv.sync_participants(dict(sk['state']['positions']))
        self.assertEqual(str(caught.exception),
                         'participant 1 footprint at (56, 66) is blocked '
                         'terrain')

    def test_final_placement_boundaries(self):
        import copy
        from ground_routes import UnsupportedRoute
        from replay.ground_movement import GroundMovement
        ui = self._two_orders()
        mv = ui.movement
        # Free centre, blocked edge: refused by the placement rule.
        p = ui.move_preview((55, 65))
        self.assertEqual((p['stop_cell'], p['placement']['kind'],
                          p['placement']['point']), ((56, 66), 'terrain',
                                                     (55, 67)))
        # A real obstacle in the CENTRE is the route's own refusal.
        centre = ui.move_preview((54, 67))
        self.assertFalse(centre['ok'])
        self.assertIsNone(centre.get('placement'))
        self.assertIn('blocked', centre['reason'])
        # Exact remainder of the admissible control.
        q = ui.move_preview((74, 65))
        self.assertEqual((q['stop_cell'], q['cost'], q['left'],
                          q['accumulator']), ((73, 66), 26, 0, 1))
        self.assertIsNone(q['placement'])
        # The hero's own previous footprint is never a conflict...
        self.assertIsNone(mv.placement_problem({'hero': (73, 66)},
                                              hero_cell=(73, 66)))
        # ...but another participant standing on the stop is.
        other = mv.placement_problem({'hero': (73, 66), 'zem': (74, 66)},
                                     hero_cell=(73, 66))
        self.assertEqual((other['kind'], other['participant'],
                          other['point'], other['other']),
                         ('overlap', 2, (73, 65), 1))

        # Independent check on a copy through the REAL sync rule.
        for target in list(sorted(mv.supported_cells))[::7][:20]:
            preview = ui.move_preview(target)
            if preview is None or preview.get('stop_cell') is None:
                continue
            shim = copy.copy(mv)
            shim.route_world = copy.deepcopy(mv.route_world)
            shim.current_cell = tuple(preview['stop_cell'])
            try:
                GroundMovement.sync_participants(
                    shim, {k: tuple(v) for k, v in
                           ui.state['skirmish']['state']['positions'].items()})
                refused = None
            except (UnsupportedRoute, ValueError) as exc:
                refused = str(exc)
            self.assertEqual(preview['ok'], refused is None,
                             (target, preview, refused))

    def test_allowed_exhaustion_stop_after_refusal_matches_the_direct_control(self):
        from itertools import groupby

        def run(with_refusal):
            ui = self._two_orders()
            mv = ui.movement
            if with_refusal:
                ui.move(*self._screen_of((55, 65)),
                        now_ms=(mv.tick_clock or 1000) + 1)
                self.assertIsNone(ui.state.get('walk_command'))
            preview = ui.move_preview((74, 65))
            runs = self._walk_orders(ui, [(74, 65)])
            return ui, preview, runs

        direct_ui, direct_preview, direct_runs = run(False)
        again_ui, again_preview, again_runs = run(True)
        self.assertEqual(direct_preview, again_preview)
        self.assertEqual(direct_runs, again_runs)
        self.assertEqual(self._full_state(direct_ui),
                         self._full_state(again_ui))
        mv = again_ui.movement
        st = again_ui.state['skirmish']['state']
        self.assertEqual((mv.current_cell, st['positions']['hero'],
                          mv.route_world.control_cell),
                         ((73, 66), (73, 66), (73, 66)))
        self.assertEqual(st['positions']['ilon'], (73, 72))
        self.assertEqual(again_ui.state['skirmish']['round'], 2)
        self.assertEqual(again_ui.state['saved_cast'][0], (56, 50, 38))
        event = again_runs[-1]['final'][0]
        self.assertEqual((event['cell'], event['ap_after'],
                          event['acc_after'], event['stopped']),
                         ((73, 66), 0, 1, 'ap-exhausted'))
        cells = [c for c, _ in groupby([(66, 86)] + [
            s['cell'] for s in again_runs[-1]['steps']])]
        self.assertEqual(tuple(cells), again_preview['cells'])
        # The next order in the new round is accepted and executed.
        again_ui.move(*self._screen_of((70, 70)),
                      now_ms=(mv.tick_clock or 1000) + 1)
        ticks = 0
        while again_ui.state.get('walk_command') and ticks < 500:
            again_ui.walk_tick(mv.tick_clock + mv.tick_ms + 1)
            ticks += 1
        self.assertEqual(tuple(mv.current_cell), (70, 70))
        # OFF/ON drops the old route and its forecast.
        again_ui.toggle_training()
        again_ui.toggle_training()
        self.assertEqual(tuple(mv.route), ())
        self.assertIsNone(again_ui.state.get('walk_command'))
        self.assertIsNone(again_ui.state.get('move_preview_cache'))

    def test_move_preview_matches_the_execution_and_writes_nothing(self):
        # The forecast is the executor's own code on an isolated copy:
        # every case is compared against the REAL command executed on
        # the identical starting state, and the live state is proven
        # untouched (nested objects by identity) before that click.
        ui = self._ui()
        ui.toggle_training()
        mv = ui.movement
        start = tuple(mv.current_cell)

        def check(name, target):
            with self.subTest(name):
                before = self._walk_state(ui)
                preview = ui.move_preview(target)
                self._assert_walk_state_untouched(ui, before)
                command = self._execute(ui, target)
                final = command.get('final') or command['events']
                executed = final[0]
                if preview['ok']:
                    self.assertEqual(executed.get('move'), 'executed', final)
                    self.assertEqual(tuple(executed['cell']),
                                     tuple(preview['stop_cell']))
                    self.assertEqual(executed['ap_after'], preview['left'])
                    self.assertEqual(executed.get('stopped'),
                                     ('ap-exhausted'
                                      if preview['stop_reason']
                                      == 'AP exhausted' else None))
                    self.assertEqual(tuple(mv.controlled.float_world),
                                     tuple(preview['float']))
                    if preview['stop_reason'] == 'AP exhausted':
                        # the walk's own readout, before the next turn's
                        # refill resets the live remainder
                        self.assertEqual(executed['acc_after'],
                                         preview['accumulator'])
                    else:
                        self.assertEqual(mv.combat.accumulator,
                                         preview['accumulator'])
                else:
                    self.assertEqual(executed.get('move'), 'refused')
                    self.assertEqual(executed.get('refused'), 'route')
                    self.assertEqual(executed.get('detail'),
                                     preview['reason'])
                if preview.get('stop_reason') == 'AP exhausted':
                    # compared before the next turn's refill: the executed
                    # event carries AP 0 and the remainder; the live state
                    # is then the refilled next turn (AP restored, remainder
                    # cleared), never a late drain of the old walk
                    self.assertEqual(executed['ap_after'], 0)
                    self.assertGreater(
                        (ui.state['skirmish']['state'].get('pools') or {})
                        .get('hero', [0, 0])[1], 0)
                    self.assertEqual(mv.combat.accumulator, 0)
                return preview

        check('start route', TARGET)
        check('other side', MIRROR_TARGET)
        check('current cell', start)
        # a blocked destination: a captured terrain cell
        blocked = next(cell for cell in sorted(mv.route_world.terrain)
                       if mv.route_world.known(cell))
        check('blocked', tuple(blocked))
        # an indirect detour through the captured occupancy, if any
        hero = tuple(mv.current_cell)
        detour = None
        for cell in sorted(mv.supported_cells):
            if abs(cell[0] - hero[0]) + abs(cell[1] - hero[1]) > 8:
                continue
            preview = ui.move_preview(cell)
            if (preview is not None and preview['ok']
                    and preview['reached']
                    and len(preview.get('route') or ()) > 2):
                detour = cell
                break
        self.assertIsNotNone(detour, 'no indirect detour found nearby')
        check('detour', detour)
        # the AP boundary with an explicitly limited pool: the walk stops
        # early, and the comparison is made before the next turn's refill
        pool = ui.state['skirmish']['state']['pools']['hero']
        pool[1] = 10
        exhausted = None
        for cell in sorted(mv.supported_cells):
            preview = ui.move_preview(cell)
            if (preview is not None and preview['ok']
                    and not preview['reached']):
                exhausted = cell
                break
        self.assertIsNotNone(exhausted, 'no AP-exhausting route found')
        check('ap exhausted', exhausted)

    def test_move_preview_remainder_is_discriminating(self):
        # A deliberately naive model (zero remainder, cell-centre start)
        # must be WRONG on the chosen second command while the preview is
        # right: the carried accumulator and the fractional start matter.
        ui = self._ui()
        ui.toggle_training()
        mv = ui.movement
        self._execute(ui, TARGET)
        hero = tuple(mv.current_cell)
        self.assertEqual(hero, TARGET)
        self.assertNotEqual(tuple(mv.controlled.float_world),
                            (hero[0] * 12 + 6, hero[1] * 9 + 4))
        pool_ap = ui.state['skirmish']['state']['pools']['hero'][1]
        chosen = None
        for cell in sorted(mv.supported_cells):
            if cell == hero:
                continue
            preview = ui.move_preview(cell)
            if (preview is None or not preview['ok']
                    or not preview['reached']):
                continue
            naive = mv._isolated_copy()
            naive.controlled.float_world = (hero[0] * 12 + 6,
                                           hero[1] * 9 + 4)
            if naive.combat is not None:
                naive.combat.accumulator = 0
            nf = naive.preview_command(cell, 2000, ap=pool_ap,
                                      max_ap=pool_ap)
            if nf['cost'] != preview['cost']:
                chosen = (cell, preview, nf)
                break
        self.assertIsNotNone(
            chosen, 'no target where the naive remainder model differs')
        cell, preview, naive = chosen
        command = self._execute(ui, cell)
        executed = command['final'][0]
        self.assertEqual(tuple(executed['cell']), tuple(preview['stop_cell']))
        self.assertEqual(executed['ap_after'], preview['left'])
        self.assertNotEqual(naive['cost'], preview['cost'])
        self.assertNotEqual(naive['ap_after'], preview['left'])

    def test_hovering_between_commands_changes_nothing(self):
        # One command series with interleaved previews and the same series
        # without: events, both RNG streams, positions, fractional
        # coordinates, pools, occupancy, cast, actor and round must be
        # identical - a hover can never write the battle.
        def play(with_previews):
            ui = self._ui()
            ui.toggle_training()
            events = []
            for target in (TARGET, MIRROR_TARGET):
                if with_previews:
                    for cell in (target, (target[0] + 1, target[1]),
                                 tuple(ui.movement.current_cell)):
                        ui.move_preview(cell)
                command = self._execute(ui, target)
                events.append(command.get('final')
                              or command['events'])
            sk = ui.state['skirmish']
            return (events,
                    sk['rng'].getstate(), sk['arm_rng'].getstate(),
                    sk['round'], sk['current'],
                    dict(sk['state']['positions']),
                    dict(sk['state']['life']),
                    {key: list(value)
                     for key, value in sk['state']['pools'].items()},
                    tuple(ui.movement.controlled.float_world),
                    tuple(ui.movement.current_cell),
                    sorted(ui.movement.route_world.occupancy.items()),
                    ui.state.get('saved_cast'))
        self.assertEqual(play(True), play(False))

    def test_move_preview_is_cached_per_cell_and_state(self):
        from unittest import mock
        import replay.skirmish_ui as skirmish_module
        ui = self._ui()
        ui.toggle_training()
        mv = ui.movement
        cell = next(cell for cell in sorted(mv.supported_cells)
                    if cell != tuple(mv.current_cell))
        real = skirmish_module.SkirmishUI._compute_move_preview
        calls = []

        def counting(instance, target):
            calls.append(tuple(target))
            return real(instance, target)
        with mock.patch.object(skirmish_module.SkirmishUI,
                               '_compute_move_preview', counting):
            # 200 hovers over the same cell and state: one calculation
            for _n in range(200):
                ui.move_preview(cell)
            self.assertEqual(len(calls), 1, calls)
            # a state change (AP) invalidates it at once
            ui.state['skirmish']['state']['pools']['hero'][1] -= 1
            ui.move_preview(cell)
            self.assertEqual(len(calls), 2, calls)
            # a new cell is its own entry
            other = next(c for c in sorted(mv.supported_cells)
                         if c not in (cell, tuple(mv.current_cell)))
            ui.move_preview(other)
            self.assertEqual(len(calls), 3, calls)

    def test_the_victory_clock_is_independent_of_rendering(self):
        # The same eighth shot with no show at all, a repeated redraw and
        # one jump straight to +1275: the record's own clock answers, the
        # column is a pure function of the elapsed time.
        keeper = []
        ui, sk, shots, returned = self._victory_route(before_last=keeper)
        self.assertTrue(returned)
        record = ui.state['hero_attack']
        self.assertEqual(record.get('target_columns'), 16)
        # repeated refresh (the controller's redraw callback) is inert
        redraws = len(self.refreshes)
        for _n in range(5):
            ui.refresh()
        self.assertEqual(len(self.refreshes) - redraws, 5)
        self.assertEqual(record['target_column'], 0)
        self.assertEqual(record['column'], 0)
        # the first show is skipped entirely: one jump lands on c15
        ui.hero_attack_tick(record['started'] + 1275)
        self.assertEqual(record['target_column'], 15)
        self.assertIsNone(record['column'])
        # still held one millisecond before the end, one restore at 1360
        ui.hero_attack_tick(record['started'] + 1359)
        self.assertIsNotNone(ui.state['hero_attack'])
        ui.hero_attack_tick(record['started'] + 1360)
        self.assertIsNone(ui.state['hero_attack'])
        self.assertFalse(ui.training())
        self.assertEqual(ui.state['saved_cast'][0], (80, 50, 38))

    def test_victory_off_discard_and_stale_ticks(self):
        # OFF during the victory presentation restores the snapshot once,
        # a discard drops it without restoring, and a tick of the old
        # record never finishes a later battle.
        from unittest import mock
        keeper = []
        ui, sk, shots, _returned = self._victory_route(before_last=keeper)
        clock = keeper[1]
        record = ui.state['hero_attack']
        ui.state['training_hero_attacks'] = False
        ui.hero_attack_tick(record['started'] + 10)
        self.assertIsNone(ui.state['hero_attack'])
        self.assertFalse(ui.training())
        self.assertEqual(ui.state['saved_cast'][0], (80, 50, 38))
        # a second tick restores nothing more
        ui.hero_attack_tick(record['started'] + 20)
        self.assertFalse(ui.training())
        # discard: the record and the snapshot are dropped, no restore
        ui2 = self._ui()
        for name in ('training_walk', 'training_npc_walk',
                     'training_npc_attacks', 'training_hero_reactions',
                     'training_hero_attacks', 'training_wear'):
            ui2.state[name] = True
        ui2.toggle_training()
        sk2 = ui2.state['skirmish']
        with mock.patch.object(time, 'monotonic', lambda: 200000.0):
            for _n in range(8):
                if ui2.state.get('hero_attack') is not None:
                    ui2.hero_attack_tick(201020)
                if ui2.state.get('npc_turn') is not None:
                    turn = ui2.state['npc_turn']
                    for d in range(0, 20000):
                        ui2.npc_turn_tick(202000 + d)
                        if ui2.state.get('npc_turn') is not turn:
                            break
                ui2._attack()
        self.assertIsNotNone(ui2.state.get('hero_attack'))
        old_record = ui2.state['hero_attack']
        ui2.discard('Save loaded: training discarded')
        self.assertIsNone(ui2.state['hero_attack'])
        self.assertIsNone(ui2.state['skirmish'])
        # a new ON after the discard: the old record's clock cannot end it
        ui2.toggle_training()
        self.assertTrue(ui2.training())
        ui2.hero_attack_tick(old_record['started'] + 5000)
        self.assertTrue(ui2.training())
        self.assertIsNone(ui2.state.get('hero_attack'))

    def _attack_route_before_turn(self):
        """The walk and End turn without stepping the turn."""
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        ui.state['training_hero_reactions'] = True
        ui.state['training_hero_attacks'] = True
        ui.state['skirmish_report_label'] = _Label()
        return ui, sk

    def test_hero_attack_presentation_boundaries(self):
        # 0/84/85/934/935/1019/1020 of the one command's monotonic clock,
        # every column, a repeated tick and a big jump: the column is a
        # pure function of the elapsed time, never of the number of ticks.
        from unittest import mock
        ui, sk = self._attack_route()
        clock = [int(time.monotonic() * 1000)]
        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            ui._attack()
            record = ui.state['hero_attack']
            started = record['started']
            cases = {0: 0, 84: 0, 85: 1, 934: 10, 935: 11, 1019: 11}
            for elapsed, column in cases.items():
                ui.hero_attack_tick(started + elapsed)
                self.assertEqual(ui.state['hero_attack']['column'], column,
                                 elapsed)
                # a repeated reading changes nothing
                self.assertFalse(ui.hero_attack_tick(started + elapsed))
            for column in range(12):
                ui.hero_attack_tick(started + column * 85)
                self.assertEqual(ui.state['hero_attack']['column'], column)
            # a big jump lands on its column, no scrolling in between
            ui.hero_attack_tick(started + 700)
            self.assertEqual(ui.state['hero_attack']['column'], 8)
            ui.hero_attack_tick(started + 1019)
            self.assertEqual(ui.state['hero_attack']['column'], 11)
            ui.hero_attack_tick(started + 1020)
            self.assertIsNone(ui.state['hero_attack'])
            # a late tick after the end is safe
            self.assertFalse(ui.hero_attack_tick(started + 5000))

    def test_hero_attacks_lock_commands_while_presenting(self):
        # While the presentation is active, a repeated Attack, End turn
        # and a map click execute no new order; OFF drops the record.
        from unittest import mock
        ui, sk = self._attack_route()
        clock = [int(time.monotonic() * 1000)]
        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            ui._attack()
            ap = sk['state']['pools']['hero'][1]
            ammo = sum(left for _uid, left in sk['state']['ammo']['hero'])
            ui._attack()
            self.assertEqual(sk['state']['pools']['hero'][1], ap)
            self.assertEqual(
                sum(left for _uid, left in sk['state']['ammo']['hero']),
                ammo)
            ui.end_turn()
            self.assertIsNotNone(ui.state.get('hero_attack'))
            ui.move(655, 485)
            self.assertIsNotNone(ui.state.get('hero_attack'))
            ui.state['training_hero_attacks'] = False
            ui.hero_attack_tick(clock[0])
            self.assertIsNone(ui.state['hero_attack'])

    def test_hero_attacks_do_not_change_the_skirmish_outcome(self):
        # Same route and clocks with and off the flag, attack by attack:
        # the events, both RNG states, the executor's and the model's AP,
        # saved_cast, LIFE, ammo, positions, round, the current actor, the
        # route and occupancy agree at every step - while the flag really
        # presents frames that the flagless path never creates.
        from unittest import mock
        off, sk_off = self._attack_route()
        off.state['training_hero_attacks'] = False
        on, sk_on = self._attack_route()
        clock = [int(time.monotonic() * 1000)]

        def advance(ui):
            # the presentation locks a new order while it is shown: the
            # clock (and its tick), never the test, releases it
            clock[0] += 1020
            ui.hero_attack_tick(clock[0])

        def movement_state(ui):
            mv = ui.movement
            return (tuple(mv.current_cell), mv.heading, mv.combat.ap,
                    tuple(mv.route or ()), dict(mv.route_world.occupancy),
                    tuple(mv.controlled.world_position))

        def model_state(ui):
            # the attempt line is the presentation's readout, like the
            # reaction record: asserted on the ON side, not part of the
            # model parity
            snapshot = self._plain_state(ui)
            snapshot.pop('npc_attack_line', None)
            return snapshot

        self.assertEqual(model_state(off), model_state(on))
        self.assertEqual(movement_state(off), movement_state(on))
        presented = 0
        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            for n in range(4):
                advance(off)
                off._attack()
                advance(on)
                on._attack()
                if on.state.get('hero_attack') is not None:
                    presented += 1
                self.assertIsNone(off.state.get('hero_attack'))
                self.assertEqual(model_state(on), model_state(off), n)
                self.assertEqual(movement_state(on),
                                 movement_state(off), n)
        self.assertEqual(presented, 3)

    def test_last_ap_attack_under_the_flag_is_stepped(self):
        # An attack that spends the last AP under --training-npc-walk is
        # the End turn run, stepped: the shot keeps its presentation and
        # the round passes only when the run executes (the pre-fix code
        # cycled the whole turn inside the same skirmish_action call).
        from unittest import mock
        ui, sk = self._attack_route()
        sk['state']['pools']['hero'][1] = 12
        round_before = sk.get('round')
        clock = [int(time.monotonic() * 1000)]
        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            ui._attack()
        record = ui.state.get('hero_attack')
        self.assertIsNotNone(record)
        self.assertEqual(sk.get('round'), round_before)
        self.assertIsNone(ui.state.get('npc_turn'))
        ui.hero_attack_tick(clock[0] + 1020)
        self.assertTrue(ui.npc_turn_pending())
        turn = ui.state['npc_turn']
        for d in range(0, 30000):
            if ui.state.get('npc_turn') is not turn:
                break
            ui.npc_turn_tick(clock[0] + 1020 + d)
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertNotEqual(sk.get('round'), round_before)

    def test_killing_attack_without_the_flag_finishes_at_once(self):
        # Without --training-hero-attacks a hit that kills Ilon still ends
        # the training inside finish: no presentation is started (no stale
        # pose over the restored scene). With the flag the same kill shows
        # first - see test_the_killing_shot_is_shown_before_the_restore.
        from unittest import mock
        ui, sk = self._attack_route()
        ui.state['training_hero_attacks'] = False
        sk['state']['life']['ilon'] = 1
        clock = [int(time.monotonic() * 1000)]
        with mock.patch.object(time, 'monotonic',
                               lambda: clock[0] / 1000.0):
            for _n in range(3):
                clock[0] += 1020
                ui.hero_attack_tick(clock[0])
                ui._attack()
            self.assertFalse(sk['state']['alive']['ilon'])
            self.assertFalse(ui.training())
            self.assertIsNone(ui.state.get('hero_attack'))

    def test_hero_attacks_flag_requires_hero_reactions(self):
        # The whole dependency chain stays: the new flag alone is refused
        # by the parser before anything is loaded.
        import subprocess
        root = Path(__file__).resolve().parent.parent
        out = subprocess.run(
            [sys.executable, str(root / 'replay' / 'input_play.py'),
             '--training-hero-attacks'],
            capture_output=True, text=True)
        self.assertEqual(out.returncode, 2)
        self.assertIn('--training-hero-attacks requires '
                      '--training-hero-reactions', out.stderr)

    def test_hero_reactions_flag_requires_npc_attacks(self):
        # The whole dependency chain stays: the new flag alone is refused
        # by the parser before anything is loaded.
        import subprocess
        import sys
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent
        out = subprocess.run(
            [sys.executable, str(root / 'replay' / 'input_play.py'),
             '--training-hero-reactions'],
            capture_output=True, text=True)
        self.assertEqual(out.returncode, 2)
        self.assertIn('--training-hero-reactions requires '
                      '--training-npc-attacks', out.stderr)

    def test_npc_attacks_are_staged_for_display(self):
        ui, sk, turn, lines = self._run_turn(True)
        text = [line for _d, line in lines]
        joined = ' | '.join(text)
        # the decision, both executed attacks and the return are separate
        # visible stages, each with the live AP/LIFE
        self.assertTrue(any('decide' in t for t in text), joined)
        hits = [t for t in text if ' hit ' in t]
        self.assertEqual(len(hits), 2, joined)
        self.assertIn('hit 24', hits[0])
        self.assertIn('LIFE 56', hits[0])
        self.assertIn('AP 9', hits[0])
        self.assertIn('hit 21', hits[1])
        self.assertIn('LIFE 35', hits[1])
        self.assertIn('AP 1', hits[1])
        # the handoff rides in the details: the visible main line stays the
        # status of the finished turn (round, LIFE, AP), never a bare return
        self.assertIn('Skirmish r2', ui.label.texts[-1])
        self.assertIn('LIFE 35', ui.label.texts[-1])
        self.assertIn('control returned', ui.state['skirmish_report_label'].text)
        # the stages are held: a repeated tick at the same time changes
        # nothing and does not pull the generator ahead
        ui2, sk2 = self._walk_and_end_turn()
        ui2.state['training_npc_attacks'] = True
        for d in range(0, 640):
            ui2.npc_turn_tick(5000 + d)
        first = ui2.state.get('npc_attack_line')
        before = (sk2['state']['life']['hero'],
                  sk2['state']['pools']['ilon'][1])
        ui2.npc_turn_tick(5000 + 639)
        self.assertEqual(ui2.state.get('npc_attack_line'), first)
        self.assertEqual((sk2['state']['life']['hero'],
                          sk2['state']['pools']['ilon'][1]), before)

    def test_npc_attacks_match_the_baseline_model(self):
        _ui_a, sk_a, turn_a, _ = self._run_turn(False)
        _ui_b, sk_b, turn_b, _ = self._run_turn(True)
        # the same generator, the same journal and the same model: the
        # staging only paces the readout
        self.assertEqual(turn_a['events'], turn_b['events'])
        self.assertEqual(sk_a['state']['life'], sk_b['state']['life'])
        self.assertEqual(sk_a['state']['pools'], sk_b['state']['pools'])
        self.assertEqual(sk_a['state']['positions'],
                         sk_b['state']['positions'])
        self.assertEqual(sk_a['state']['ammo'], sk_b['state']['ammo'])
        self.assertEqual(sk_a['round'], sk_b['round'])
        self.assertEqual(sk_a['rng'].getstate(), sk_b['rng'].getstate())
        self.assertEqual(sk_a['arm_rng'].getstate(),
                         sk_b['arm_rng'].getstate())

    def test_each_of_three_turns_matches_the_baseline_model(self):
        # The whole three-turn training compared with the run without the
        # pacing flag after EVERY turn: journal, both RNGs, ammo, AP, LIFE,
        # positions, round and the training status.
        runs = []
        for flag in (False, True):
            ui, sk = self._walk_and_end_turn()
            ui.state['training_npc_attacks'] = flag
            ui.state['skirmish_report_label'] = _Label()
            per_turn = []
            for i in range(3):
                if i:
                    ui._end_turn()
                turn = ui.state.get('npc_turn')
                for d in range(0, 20000, 10):
                    ui.npc_turn_tick(20000 + i * 20000 + d)
                    if ui.state.get('npc_turn') is None:
                        break
                per_turn.append({
                    'events': list(turn['events']),
                    'life': dict(sk['state']['life']),
                    'pools': {k: list(v)
                              for k, v in sk['state']['pools'].items()},
                    'positions': dict(sk['state']['positions']),
                    'ammo': dict(sk['state']['ammo']),
                    'round': sk['round'],
                    'rng': sk['rng'].getstate(),
                    'arm': sk['arm_rng'].getstate(),
                    'training': ui.training()})
                if not ui.training():
                    break
            runs.append(per_turn)
        self.assertEqual(len(runs[0]), 3)
        self.assertEqual(runs[0], runs[1])

    def test_the_details_report_every_executed_attempt_once(self):
        # Each step_attack attempt, hit or miss or death, appears in the
        # details exactly once, in journal order, with the values of the
        # event itself (never the last LIFE repeated over the report).
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        ui.state['skirmish_report_label'] = _Label()
        reports = []
        for i in range(3):
            if i:
                ui._end_turn()
            turn = ui.state['npc_turn']
            for d in range(0, 15000, 10):
                ui.npc_turn_tick(5000 + i * 10000 + d)
                if ui.state.get('npc_turn') is None:
                    break
            reports.append(ui.state['skirmish_report_label'].text)
            if not ui.training():
                break
        first = reports[0]
        self.assertEqual(first.count('hit 24'), 1, first)
        self.assertEqual(first.count('hit 21'), 1, first)
        self.assertIn('LIFE 56', first.split('hit 24')[1].split('\n')[0])
        self.assertIn('AP 9', first.split('hit 24')[1].split('\n')[0])
        self.assertIn('LIFE 35', first.split('hit 21')[1].split('\n')[0])
        self.assertIn('AP 1', first.split('hit 21')[1].split('\n')[0])
        second = reports[1]
        self.assertEqual(second.count('miss'), 2, second)
        self.assertIn('AP 12', second.split('miss')[1].split('\n')[0])
        last = reports[2]
        self.assertIn('hit 24', last)
        self.assertIn('death: hero down', last)
        self.assertIn('restored', ui.label.texts[-1])

    def test_attack_display_frame_schedule(self):
        from skirmish_ui import attack_display_frame as frame
        self.assertEqual([frame('decision', t) for t in (0, 84, 85, 170,
                                                         255, 340, 399)],
                         [0, 0, 1, 2, 3, 4, 4])
        self.assertEqual([frame('result', t) for t in (0, 84, 85, 510,
                                                       594, 595, 799)],
                         [5, 5, 6, 11, 11, None, None])
        self.assertIsNone(frame('approach', 0))

    def test_the_pose_frames_advance_without_pulling_the_generator(self):
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        turn = ui.state['npc_turn']
        frames = []
        for d in range(0, 15000, 10):
            now = 5000 + d
            ui.npc_turn_tick(now)
            pose = turn.get('pose')
            if (pose is not None
                    and (not frames or frames[-1][1] != pose['frame'])):
                frames.append((now, pose['frame'], pose['stage']))
            if ui.state.get('npc_turn') is None:
                break
        columns = [f for _t, f, s in frames if s == 'decision' and f is not None]
        self.assertGreaterEqual(len(set(columns)), 3, frames)  # 0..4 shown
        after = [f for _t, f, s in frames if s == 'result' and f is not None]
        self.assertGreaterEqual(len(set(after)), 4, frames)  # 5..11 then stand
        self.assertIn(None, [f for _t, f, s in frames if s == 'result'])
        # the vector is frozen at the attempt start, from the walker to the
        # hero cell: the hero is left and below (73,81) -> (69,86)
        first = [f for f in frames if f[2] == 'decision'][0]
        pose = turn.get('pose')
        if pose is not None:
            self.assertLess(pose['vector'][0], 0)
            self.assertGreater(pose['vector'][1], 0)
        # orientation rule: mirrored for a left-and-down vector, row 3
        import participant_body as pb
        self.assertEqual(pb.attack_direction((-100, 60), 5), (3, False))
        self.assertEqual(pb.attack_direction((100, 60), 5), (3, True))
        self.assertIsNone(pb.attack_direction((0, 0), 5))

    def test_stage_boundaries_same_clock_big_jump_and_repeat_command(self):
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        turn = ui.state['npc_turn']
        for d in range(0, 15000, 10):
            ui.npc_turn_tick(5000 + d)
            if (turn.get('pose') or {}).get('stage') == 'result':
                break
        pose = turn['pose']
        due = turn['due']
        start = pose['started']
        self.assertEqual(pose['frame'], 5)
        # frame boundaries inside the result hold: before/at 85 and 595
        ui.npc_turn_tick(start + 84)
        self.assertEqual(turn['pose']['frame'], 5)
        ui.npc_turn_tick(start + 85)
        self.assertEqual(turn['pose']['frame'], 6)
        ui.npc_turn_tick(start + 594)
        self.assertEqual(turn['pose']['frame'], 11)
        ui.npc_turn_tick(start + 595)
        self.assertIsNone(turn['pose']['frame'])
        # the same clock twice changes nothing
        before = dict(turn['pose'])
        ui.npc_turn_tick(start + 595)
        ui.npc_turn_tick(start + 595)
        self.assertEqual(turn['pose'], before)
        # a repeated End turn while the turn is pending starts no new order
        presses = len([t for t in ui.label.texts
                       if 'in progress' in t])
        ui.end_turn()
        self.assertEqual(len([t for t in ui.label.texts
                              if 'in progress' in t]), presses + 1)
        self.assertIs(ui.state['npc_turn'], turn)
        # a big jump publishes the next stage once - the result is never
        # skipped and the new window is not replayed
        count = len(turn['events'])
        ui.npc_turn_tick(due + 1000000)
        # exactly one stage was pulled; the new window starts at the jump
        self.assertGreaterEqual(len(turn['events']), count)
        self.assertGreater(turn['due'], due + 1000000)
        self.assertLessEqual(len(turn['events']) - count, 2)  # one packet

    def test_attack_cells_support_and_mirror_offline(self):
        # Negative controls at the sheet level (no hidden window needed):
        # the columns the display uses decode to DIFFERENT cells, the
        # attack support is not the standing support, and the mirrored
        # frame is the horizontal flip with the support W - ax.
        import hashlib
        import scene_render as sr
        import participant_body as pb
        scripts, persons = sr._appearance_paks()
        family = 'l0.m14_ghost_guard'
        record = sr.pad_record(persons, family, pb.ATTACK_ANIM)
        self.assertEqual(record[:4], (12, 5, 76, 101))
        self.assertEqual(record[4], 85)
        attack_pad = pb.pad_anchor(persons, family, pb.ATTACK_ANIM)
        stay_pad = pb.pad_anchor(persons, family, pb.STANDING_ANIM)
        self.assertEqual(attack_pad, (44, 87))
        self.assertNotEqual(attack_pad, stay_pad)  # never the old support
        row = pb.attack_direction((-100, 60), 5)[0]
        hashes = []
        for column in range(12):
            frame = sr.person_frame(persons, family, anim=pb.ATTACK_ANIM,
                                    cell=row * 12 + column)
            self.assertIsNotNone(frame, column)
            hashes.append(hashlib.sha1(frame.tobytes()).hexdigest())
        self.assertEqual(len(set(hashes)), 12)  # every column differs
        straight = sr.person_frame(persons, family, anim=pb.ATTACK_ANIM,
                                   cell=row * 12 + 6)
        mirrored = sr.person_frame(persons, family, anim=pb.ATTACK_ANIM,
                                   cell=row * 12 + 6).transpose(
                                       __import__('PIL.Image', fromlist=['Image']).FLIP_LEFT_RIGHT)
        self.assertNotEqual(straight.tobytes(), mirrored.tobytes())
        self.assertEqual(mirrored.width - attack_pad[0], 76 - 44)

    def test_the_pose_replaces_the_one_body_at_the_same_world_point(self):
        # double-body control: while the attack frame is shown there is
        # exactly ONE body for the participant, its sheet is ss_attack, and
        # its world position is still the walker's - the pose never adds a
        # body and never moves it.
        import scene_render as sr
        from input_play import skirmish_participant_bodies
        scripts, persons = sr._appearance_paks()
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        turn = ui.state['npc_turn']
        seen = []
        for d in range(0, 15000, 10):
            ui.npc_turn_tick(5000 + d)
            pose = turn.get('pose')
            if pose is not None and pose.get('frame') is not None:
                bodies, _refusals = skirmish_participant_bodies(
                    ui.state, sk, persons, scripts, pad_support=True)
                if bodies:
                    body = bodies[pose['actor']]
                    walker = sk['npc_movement'][pose['actor']]
                    self.assertEqual(tuple(body['world_position']),
                                     tuple(walker.float_world))
                    seen.append((body['action'], pose['frame']))
            if ui.state.get('npc_turn') is None:
                break
        self.assertTrue(any(anim == 'ss_attack' for anim, _f in seen),
                        seen[:4])
        self.assertTrue(all(anim == 'ss_attack' for anim, _f in seen
                            if _f is not None), seen[:4])

    def test_killing_packet_is_not_split(self):
        # the hero's LIFE is below the first hit: the packet carries the
        # hit AND the death, and must end the turn exactly once
        ui, sk, turn, lines = self._run_turn(True, life=10)
        deaths = [e for e in turn['events'] if e.get('death')]
        self.assertEqual(len(deaths), 1)
        self.assertEqual(sk['state']['life']['hero'], 0)
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertTrue(any('DOWN' in t for _d, t in lines), lines)
        # The death ends the run: finish shows the over/restore message and
        # no handoff line is printed after it (it used to overwrite it).
        self.assertIn('hero down', ui.label.texts[-1])
        self.assertIn('restored', ui.label.texts[-1])
        self.assertFalse(any('control returned' in t for _d, t in lines))

    def _turn_pauses(self, ui, sk, turn, now0):
        """Tick one NPC turn, returning the state seen at each held result."""
        holds = []
        seen = None
        for d in range(0, 15000, 10):
            now = now0 + d
            due = turn.get('due')
            if due is not None and now >= due and due != seen:
                # sampled at the LAST tick of the hold, before the next
                # stage is pulled
                seen = due
                holds.append({
                    'line': ui.state.get('npc_attack_line'),
                    'cast': ui.state['saved_cast'][0],
                    'tail': ui.state['saved_cast'][1:],
                    'model': (sk['state']['life']['hero'],
                              sk['state']['pools']['hero'][0],
                              sk['state']['pools']['hero'][1]),
                    'ilon_ap': sk['state']['pools']['ilon'][1],
                    'round': sk['round']})
            ui.npc_turn_tick(now)
            if ui.state.get('npc_turn') is None:
                break
        return holds

    def test_every_result_hold_publishes_the_live_pools(self):
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        detail = ui.state['skirmish_report_label'] = _Label()
        base = ui.state['saved_cast']
        seen = []
        for i in range(3):
            if i:
                ui._end_turn()
            turn = ui.state['npc_turn']
            holds = [hold for hold in
                     self._turn_pauses(ui, sk, turn, 5000 + i * 10000)
                     if 'hit' in hold['line'] or 'miss' in hold['line']
                     or 'DOWN' in hold['line'] or 'refused' in hold['line']]
            seen.extend((hold['cast'], hold['tail']) for hold in holds)
            if i == 0:
                self.assertEqual([h['cast'] for h in holds],
                                 [(56, 50, 30), (35, 50, 30)])
            if i == 1:
                self.assertEqual([h['ilon_ap'] for h in holds], [12, 4])
                self.assertEqual([h['model'][0] for h in holds], [35, 35])
            if i == 2:
                self.assertEqual([h['model'][0] for h in holds], [11, 0])
                self.assertEqual([h['cast'][0] for h in holds], [11, 0])
            if not ui.training():
                break
        for cast, tail in seen:
            self.assertEqual(tail, base[1:])
        self.assertFalse(ui.training())

    def test_the_finished_status_and_report_survive_the_handoff(self):
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        detail = ui.state['skirmish_report_label'] = _Label()
        texts = []
        for i in range(3):
            if i:
                ui._end_turn()
            turn = ui.state['npc_turn']
            self._turn_pauses(ui, sk, turn, 5000 + i * 10000)
            texts.append((ui.label.texts[-1], detail.text))
            if not ui.training():
                break
        first, report = texts[0]
        self.assertIn('Skirmish r2', first)
        self.assertIn('LIFE 35', first)
        self.assertIn('AP 38', first)
        self.assertIn('resolver', report)
        self.assertIn('approach', report)
        self.assertIn('Skirmish r3', texts[1][0])
        last, last_report = texts[-1]
        self.assertIn('hero down', last)
        self.assertIn('restored', last)
        self.assertNotIn('control returned', last)
        self.assertFalse(ui.training())

    def test_no_generator_step_runs_while_a_result_is_held(self):
        import combat_sim
        counts = {'decision': 0, 'target': 0, 'attack': 0, 'begin': 0}
        names = {'decision': '_resolver_decision', 'target': '_ai_target',
                 'attack': 'step_attack', 'begin': 'begin_turn'}
        originals = {key: getattr(combat_sim, name)
                     for key, name in names.items() if hasattr(combat_sim, name)}

        def wrap(key, fn):
            def inner(*args, **kwargs):
                counts[key] += 1
                return fn(*args, **kwargs)
            return inner
        try:
            for key, fn in originals.items():
                setattr(combat_sim, names[key], wrap(key, fn))
            ui, sk = self._walk_and_end_turn()
            ui.state['training_npc_attacks'] = True
            turn = ui.state['npc_turn']
            held = None
            for d in range(0, 12000, 10):
                now = 5000 + d
                due = turn.get('due')
                if due is not None and now < due:
                    if held is None:
                        held = dict(counts)
                    else:
                        self.assertEqual(
                            counts, held,
                            'generator advanced during the hold')
                else:
                    held = None
                ui.npc_turn_tick(now)
                if ui.state.get('npc_turn') is None:
                    break
        finally:
            for key, fn in originals.items():
                setattr(combat_sim, names[key], fn)

    def test_cancel_after_the_first_damage_stops_the_second_attack(self):
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        turn = ui.state['npc_turn']
        base = 5000
        for d in range(0, 6000):
            ui.npc_turn_tick(base + d)
            if sk['state']['life']['hero'] < 80:
                break
        self.assertEqual(sk['state']['life']['hero'], 56)  # one hit only
        ui._cancel_npc_turn()
        for d in range(d, d + 3000):
            ui.npc_turn_tick(base + d)
        self.assertEqual(sk['state']['life']['hero'], 56)
        hits = [e for e in turn['events'] if e.get('via') in ('mean', 'chain')]
        self.assertEqual(len(hits), 1)

    def test_off_clears_the_stage_line_and_late_ticks_change_nothing(self):
        ui, sk = self._walk_and_end_turn()
        ui.state['training_npc_attacks'] = True
        turn = ui.state['npc_turn']
        ui.npc_turn_tick(5000)
        ui.npc_turn_tick(5010)
        self.assertIsNotNone(ui.state.get('npc_attack_line'))
        ui._cancel_npc_turn()  # OFF / discard path
        self.assertIsNone(ui.state.get('npc_attack_line'))
        self.assertIsNone(ui.state.get('npc_turn'))
        texts = list(ui.label.texts)
        cast = ui.state['saved_cast']
        for now in range(5100, 9000, 10):
            ui.npc_turn_tick(now)
        self.assertEqual(ui.label.texts, texts)
        self.assertEqual(ui.state['saved_cast'], cast)

    def test_the_approach_sequence_is_clock_base_invariant(self):
        # The stepped approach works in a LOCAL clock: phase + (clock - start).
        # Changing the base of the caller's clock must change nothing - the
        # walker's sequence, LIFE and the round stay identical. This pins the
        # controller property that rules out an absolute-vs-local mismatch.
        sequence = [0, 0, 53, 54] + [53 * i + 1 for i in range(2, 12)]
        sequence += [636, 637, 638, 639, 640, 641]
        traces = []
        for base in (0, 10 ** 12):
            ui, sk = self._walk_and_end_turn()
            self.assertNotIn('ilon', sk.get('npc_movement') or {})
            trace = []
            for d in sequence:
                ui.npc_turn_tick(base + d)
                walker = sk['npc_movement']['ilon']
                trace.append((d, walker.last_tick, walker.steps,
                              sk['state']['life']['hero'], sk['round']))
            traces.append(trace)
        self.assertEqual(traces[0], traces[1])

    def test_the_approach_paces_by_the_monotonic_clock(self):
        ui, sk = self._walk_and_end_turn()
        base = 5000
        ui.npc_turn_tick(base)          # decisions, then the approach waits
        walker = (sk.get('npc_movement') or {}).get('ilon')
        ui.npc_turn_tick(base + 53)     # strict threshold: still none
        self.assertEqual(walker.steps, 0)
        ui.npc_turn_tick(base + 54)     # the first step
        self.assertEqual(walker.steps, 1)
        for now in range(base + 55, base + 637):
            ui.npc_turn_tick(now)
        self.assertEqual(walker.steps, 11)   # 11 x 53 = 583 < 636
        ui.npc_turn_tick(base + 637)         # > 12 x 53
        self.assertEqual(walker.steps, 12)
        ui.npc_turn_tick(base + 638)         # the arrival frame
        self.assertEqual(walker.stopped, 'in-range')
        self.assertEqual(sk['state']['life']['hero'], 80)
        self.assertEqual(sk['state']['pools']['ilon'][1], 17)
        for now in range(base + 639, base + 999):
            ui.npc_turn_tick(now)
            if ui.state.get('npc_turn') is None:
                break
        self.assertEqual(sk['state']['life']['hero'], 35)
        self.assertEqual(sk['state']['pools']['hero'][1], 38)
        self.assertEqual(sk['round'], 2)
        self.assertEqual(sk.get('current'), 'hero')


    def _stepped_turn(self):
        ui = self._ui()
        ui.state['training_walk'] = True
        ui.state['training_npc_walk'] = True
        ui.toggle_training()
        ui._move(*self._screen_of(TARGET), now_ms=1000)
        for k in range(65):
            ui.walk_tick(1016 + 16 * k)
        ui.end_turn()
        return ui, ui.state['skirmish']

    def test_off_restores_a_really_unfinished_approach(self):
        from unittest import mock
        ui, sk = self._stepped_turn()
        base = 7000
        ui.npc_turn_tick(base)
        for now in range(base + 1, base + 200):
            ui.npc_turn_tick(now)
        walker = sk['npc_movement']['ilon']
        # the approach is genuinely still running: moved, not stopped
        self.assertGreater(walker.steps, 0)
        self.assertLess(walker.steps, 12)
        self.assertTrue(walker.moving)
        self.assertIsNotNone(ui.state.get('npc_turn'))
        turn = ui.state['npc_turn']
        life = sk['state']['life']['hero']
        ui.toggle_training()          # OFF in the middle
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertTrue(turn.get('cancelled'))
        self.assertFalse(ui.state['skirmish_training'])
        # the iterator is closed: a late tick cannot resume it
        for _ in range(20):
            self.assertFalse(ui.npc_turn_tick(base + 400))
        self.assertEqual(sk['state']['life']['hero'], life)
        # OFF restored the pre-training battle object
        self.assertIsNot(ui.state['skirmish'], sk)
        # a repeated ON starts a NEW turn, never the old one
        ui.toggle_training()
        ui.end_turn()
        new_turn = ui.state.get('npc_turn')
        self.assertIsNotNone(new_turn)
        self.assertIsNot(new_turn, turn)
        self.assertFalse(new_turn.get('cancelled'))

    def test_wallet_discard_mid_approach_drops_the_walker(self):
        ui, sk = self._stepped_turn()
        base = 8000
        ui.npc_turn_tick(base)
        for now in range(base + 1, base + 120):
            ui.npc_turn_tick(now)
        walker = sk['npc_movement']['ilon']
        self.assertTrue(walker.moving)
        life = sk['state']['life']['hero']
        ui.discard('Save loaded: training discarded')
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertIsNone(ui.state.get('skirmish'))
        for _ in range(10):
            ui.npc_turn_tick(base + 300)
        self.assertEqual(sk['state']['life']['hero'], life)

    def test_step_limit_and_no_route_end_the_turn_without_looping(self):
        from unittest import mock
        ui, sk = self._stepped_turn()
        sk['npc_approach']['ilon']['max_ticks'] = 3
        base = 9000
        ui.npc_turn_tick(base)
        for now in range(base + 1, base + 600):
            ui.npc_turn_tick(now)
            if ui.state.get('npc_turn') is None:
                break
        walker = sk['npc_movement']['ilon']
        self.assertEqual(walker.command_steps, 3)
        self.assertEqual(walker.stopped, 'tick-limit')
        # a no-route outcome ends the turn cleanly too
        ui2, sk2 = self._stepped_turn()
        with mock.patch.object(type(sk2['route_world']),
                               'plan_approach_bounded', return_value=None):
            base = 9500
            ui2.npc_turn_tick(base)
            for now in range(base + 1, base + 600):
                ui2.npc_turn_tick(now)
                if ui2.state.get('npc_turn') is None:
                    break
        self.assertIsNone(ui2.state.get('npc_turn'))


    def test_a_finished_battle_stops_the_stepped_approach(self):
        # Synthetic LIFE changes between ticks (never claimed as an
        # ordinary UI possibility): a finished battle must not resume.
        import combat_sim
        for actor, other_life in (('ilon', 'hero'), ('hero', 'ilon')):
            ui, sk = self._walk_and_end_turn()
            st = sk['state']
            for i in (0, 54, 107, 160, 213):
                ui.npc_turn_tick(3000 + i)
            walker = sk['npc_movement']['ilon']
            self.assertEqual(tuple(walker.float_world), (882.0, 714.0))
            self.assertEqual(walker.ap, 19)
            combat_sim.set_life(st, actor, 0)
            for i in range(5, 18):
                ui.npc_turn_tick(3000 + i * 53 + 1)
            # nothing resumes: no step, debit, decision or attack
            self.assertFalse(walker.moving)
            self.assertEqual(tuple(walker.float_world), (882.0, 714.0))
            self.assertEqual(walker.ap, 19)
            self.assertIsNone(ui.state.get('npc_turn'))
            self.assertFalse(ui.state['skirmish_training'])
            self.assertIsNot(ui.state['skirmish'], sk)
            self.assertEqual(st['life'][other_life],
                             st['max_life'][other_life])
            # late ticks stay safe
            for i in range(18, 24):
                ui.npc_turn_tick(3000 + i * 53 + 1)
            self.assertFalse(ui.state['skirmish_training'])
            # a repeated training works on a fresh battle
            ui.toggle_training()
            self.assertTrue(ui.state['skirmish_training'])

    def test_zemfiras_death_alone_does_not_end_the_stepped_approach(self):
        import combat_sim
        ui, sk = self._walk_and_end_turn()
        for i in (0, 54, 107, 160):
            ui.npc_turn_tick(3000 + i)
        combat_sim.set_life(sk['state'], 'zem', 0)
        seen = []
        for i in range(5, 18):
            ui.npc_turn_tick(3000 + i * 53 + 1)
            walker = sk['npc_movement']['ilon']
            seen.append(tuple(walker.float_world))
        # the solo battle continues: Ilon walked to the stop and the turn
        # ran on to the attacks; nothing was aborted by Zemfira's death
        self.assertIn((882.0, 730.0), seen)
        self.assertTrue(ui.state['skirmish_training'])
        self.assertIs(ui.state['skirmish'], sk)


    def test_death_before_the_first_step_aborts_at_once(self):
        import combat_sim
        ui, sk = self._walk_and_end_turn()
        combat_sim.set_life(sk['state'], 'ilon', 0)
        self.assertFalse(ui.npc_turn_tick(3000))
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertFalse(ui.state['skirmish_training'])
        self.assertNotIn('ilon', sk.get('npc_movement') or {})

    def _walk_to_stop(self, ui, sk, base=3000):
        for i in range(0, 700):
            ui.npc_turn_tick(base + i)
            walker = sk['npc_movement']['ilon']
            if walker.stopped:
                return walker
        raise AssertionError('the approach never stopped')

    def test_death_after_the_last_step_prevents_the_attacks(self):
        import combat_sim
        ui, sk = self._walk_and_end_turn()
        walker = self._walk_to_stop(ui, sk)
        self.assertEqual(walker.stopped, 'in-range')
        self.assertEqual(sk['state']['life']['hero'], 80)
        ilon_life = sk['state']['life']['ilon']
        combat_sim.set_life(sk['state'], 'hero', 0)
        ui.npc_turn_tick(4000)
        self.assertIsNone(ui.state.get('npc_turn'))
        self.assertEqual(sk['state']['life']['ilon'], ilon_life)
        self.assertFalse(ui.state['skirmish_training'])

    def test_a_death_inside_an_attack_keeps_its_event(self):
        import combat_sim
        ui, sk = self._walk_and_end_turn()
        self._walk_to_stop(ui, sk)
        turn = ui.state['npc_turn']
        combat_sim.set_life(sk['state'], 'hero', 5)
        for i in range(700, 900):
            ui.npc_turn_tick(3000 + i)
            if ui.state.get('npc_turn') is None:
                break
        self.assertIn('hero', [e.get('death') for e in turn['events']
                               if 'death' in e])
        self.assertFalse(ui.state['skirmish_training'])
        self.assertIn('down', str(ui.label.text))

    # --- Ilon's approach stop after the hero's AP-exhausting order ---
    # RED before the fix: the hero's order handed the turn over, Ilon's
    # approach stopped in range at (60,70) and the mandatory placement then
    # raised UnsupportedRoute for its whole footprint on the way to the hero.

    def _approach_events(self, runs):
        return [e for run in runs for e in run['final']
                if e.get('via') == 'approach']

    def test_ilon_approach_stop_with_blocked_footprint_is_truncated(self):
        ui = self._two_orders()
        mv, sk = ui.movement, ui.state['skirmish']
        self.assertEqual((mv.combat.ap, mv.combat.accumulator), (26, 4))
        runs = self._walk_orders(ui, [(57, 65)])
        approaches = self._approach_events(runs)
        self.assertEqual(len(approaches), 2)
        first, second = approaches
        # The planned in-range stop is unplaceable: its footprint crosses a
        # terrain point. The walk ends at the last placeable prefix cell of
        # the same trajectory, and only executed steps were charged.
        self.assertEqual((first['move'], first['stopped']),
                         ('executed', 'placement-prefix'))
        self.assertEqual(first['planned_stop'], (60, 70))
        self.assertEqual((first['placement']['kind'],
                          first['placement']['participant'],
                          first['placement']['point']),
                         ('terrain', 3, (60, 69)))
        self.assertEqual(first['to'], (65, 74))
        self.assertEqual(first['ticks'], first['placement_stop'])
        # The re-decision from the prefix cell has no placeable progress:
        # it refuses before moving instead of repeating the same walk.
        self.assertEqual((second['move'], second['refused']),
                         ('refused', 'placement'))
        self.assertEqual(second['from'], (65, 74))
        st = sk['state']
        self.assertEqual(st['positions'],
                         {'hero': (57, 65), 'ilon': (65, 74),
                          'zem': (70, 81)})
        self.assertEqual(sk['round'], 2)
        self.assertEqual(mv.combat.ap, 38)  # hero turn restored
        self.assertEqual((mv.route_world.control_cell,
                          ui.state['saved_cast'][0]),
                         ((57, 65), (80, 50, 38)))
        self.assertIsNone(mv.placement_problem(st['positions']))
        self.assertNotIn((73, 78),
                         [c for c, e in mv.route_world.occupancy.items()
                          if e == 3])

    def test_ilon_approach_after_explicit_end_turn_is_truncated(self):
        ui = self._two_orders()
        mv, sk = ui.movement, ui.state['skirmish']
        self._walk_orders(ui, [(58, 66)])
        self.assertEqual((mv.combat.ap, sk['round']), (2, 1))
        ui.end_turn()  # the explicit handover drives the same approach
        self.assertEqual(sk['state']['positions'],
                         {'hero': (58, 66), 'ilon': (65, 74),
                          'zem': (70, 81)})
        self.assertEqual((sk['round'], mv.route_world.control_cell,
                          ui.state['saved_cast'][0]),
                         (2, (58, 66), (80, 50, 38)))
        self.assertIsNone(mv.placement_problem(sk['state']['positions']))

    def test_neighbour_targets_complete_the_turn(self):
        # Independent states: the turn completes and the arrangement stays
        # placeable for every neighbouring hero target.
        for target in ((58, 65), (57, 66)):
            with self.subTest(target=target):
                ui = self._two_orders()
                mv, sk = ui.movement, ui.state['skirmish']
                self._walk_orders(ui, [target])
                if sk['round'] == 1:
                    ui.end_turn()  # a target that leaves AP runs it explicitly
                self.assertEqual(sk['round'], 2)
                self.assertIsNone(
                    mv.placement_problem(sk['state']['positions']))
                walker = (sk.get('npc_movement') or {}).get('ilon')
                self.assertIsNotNone(walker)
                self.assertEqual(sk['state']['positions']['ilon'],
                                 tuple(walker.cell))

    def test_truncated_approach_then_next_order_and_off_on(self):
        ui = self._two_orders()
        mv, sk = ui.movement, ui.state['skirmish']
        self._walk_orders(ui, [(57, 65)])
        ilon = sk['state']['positions']['ilon']
        self._walk_orders(ui, [(68, 86)])
        ui.end_turn()  # the next AI turn approaches again from the prefix
        walker = sk['npc_movement']['ilon']
        # Every approach ends on a placeable arrangement and the published
        # cell is the walker's own: a repeat never stops off-placement.
        self.assertIsNone(mv.placement_problem(sk['state']['positions']))
        self.assertEqual(sk['state']['positions']['ilon'], tuple(walker.cell))
        self.assertFalse(walker.moving)
        self.assertNotEqual(tuple(walker.cell), ilon)  # it did progress
        self.assertGreater(walker.total_cost, 0)
        self.assertEqual(mv.current_cell, (68, 86))
        self.assertEqual(sk['round'], 3)
        ui.toggle_training()  # OFF restores the pre-training snapshot
        self.assertIsNone(ui.state.get('skirmish'))
        self.assertNotIn('skirmish_training_snapshot', ui.state)
        ui.toggle_training()  # ON again from the same save
        self.assertIsNotNone(ui.state.get('skirmish'))
        self.assertTrue(ui.state['skirmish_training'])

    def test_sync_and_stepped_truncated_approach_match(self):
        stepped = self._two_orders()
        self._walk_orders(stepped, [(57, 65)])
        stepped_state = self._full_state(stepped)
        synced = self._two_orders()
        synced.state['training_walk'] = False
        synced._move(*self._screen_of((57, 65)),
                     now_ms=(synced.movement.tick_clock or 1000) + 1)
        self.assertIsNone(synced.state.get('walk_command'))
        sync_state = self._full_state(synced)
        for key in ('cell', 'positions', 'occupancy', 'control', 'saved_cast',
                    'life', 'pools', 'round', 'current', 'ammo', 'rng',
                    'arm_rng'):
            self.assertEqual(stepped_state[key], sync_state[key], key)
        self.assertEqual(stepped_state['ap'], sync_state['ap'])
        a = stepped.state['skirmish']
        b = synced.state['skirmish']
        self.assertEqual(a['round'], b['round'])
        self.assertEqual(a['state']['positions'], b['state']['positions'])


if __name__ == '__main__':
    unittest.main()
