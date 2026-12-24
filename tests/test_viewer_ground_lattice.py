"""Viewer ground clicks on L1_3 keep the native (12,9) walker lattice.

Regression for the d0dcf551ee defect: on L1_3 the native walker starts at
(3354,643) (cell 279,71) but journey_ground_plan built its y endpoint
candidates from the legacy square Player.STEP=12 residue, so every click
whose cell row differed from the walker row was refused with
'ground plan endpoint does not match the goal'.

The check drives the real click handler bound to the journey map label
(`journey_marker_click`) and the real motion execution, for each of the
eight directions whose endpoint is passable and marker-free, plus one
multi-step diagonal. Positions are restored between sub-cases so each
direction starts from the same walker cell; the plan and its execution
are always the product's own.
"""
import json
import os
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_tk_journey_panel import (  # noqa: E402
    _acquisition, _make_gated_tk, _probe_gate)

DIRECTIONS = ((-1, -1), (-1, 0), (-1, 1), (0, -1),
              (0, 1), (1, -1), (1, 0), (1, 1))
STEP_DIRECTIONS = set(DIRECTIONS)


def _find_button(widget, text):
    for child in widget.winfo_children():
        try:
            if child.winfo_class() == 'Button' and text.lower() in str(
                    child.cget('text')).lower():
                return child
        except Exception:
            pass
        found = _find_button(child, text)
        if found is not None:
            return found
    return None


class ViewerGroundLatticeTest(unittest.TestCase):
    def test_native_ground_click_eight_directions(self):
        from unittest import mock
        import tkinter
        import input_play

        original = tkinter.Tk.mainloop
        artifact = {'directions': {}, 'multi_step': None}

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening L1_3 journey')
            button = _find_button(root, 'Open calculated journey')
            self.assertIsNotNone(button)
            button.invoke()
            root.update()
            tops = [widget for widget in root.winfo_children()
                    if widget.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]
            panel.focus_force()
            panel.update()
            hooks = panel.test_hooks
            session = hooks['session']
            label = panel.winfo_children()[0]
            start = (session.walker.x, session.walker.y)
            self.assertTrue(session.walker.native)
            self.assertEqual(start, (3354, 643))
            cell0 = (start[0] // 12, start[1] // 9)
            self.assertEqual(cell0, (279, 71))

            def offsets():
                return (max(0, (label.winfo_width()
                                - label.image.width()) // 2),
                        max(0, (label.winfo_height()
                                - label.image.height()) // 2))

            def image_point(cell):
                # Invert cell = (image_x*5//12, image_y*5//9) at cell centre.
                return ((cell[0] * 12 + 6) // 5, (cell[1] * 9 + 4) // 5)

            def markers():
                panel.update_idletasks()
                panel.update()
                return list(getattr(panel, 'journey_markers', ()) or ())

            def click(point):
                ox, oy = offsets()
                _probe_gate(self, 'before ground click %r' % (point,))
                label.event_generate('<Button-1>', x=ox + point[0],
                                     y=oy + point[1])
                panel.update()

            def settle(token, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (token.get('state') not in ('REACHED', 'STOPPED')
                       and time.monotonic() < deadline):
                    panel.update()
                    time.sleep(0.05)

            def expected_endpoint(cell):
                return (cell[0] * 12 + start[0] % 12,
                        cell[1] * 9 + start[1] % 9)

            def exercise(cell, name):
                session.walker.x, session.walker.y = start
                panel.update()
                endpoint = expected_endpoint(cell)
                if session.walker.blocked(*endpoint):
                    artifact['directions'][name] = 'blocked'
                    return False
                point = image_point(cell)
                hit, ambiguity = input_play.journey_map_marker_hit(
                    markers(), point[0], point[1])
                if hit is not None or ambiguity is not None:
                    artifact['directions'][name] = 'marker'
                    return False
                exact = session._walk_plan_goal_exact(
                    cell, 'probe', None, start[0], start[1])
                self.assertEqual(list(exact['endpoint']), list(endpoint))
                click(point)
                token = getattr(panel, 'journey_motion', None)
                self.assertIsNotNone(token, name)
                self.assertEqual(list(token['endpoint']), list(endpoint),
                                 name)
                self.assertEqual(list(token['cell']), list(cell), name)
                settle(token)
                self.assertEqual(token['state'], 'REACHED',
                                 (name, token.get('reason')))
                self.assertEqual((session.walker.x, session.walker.y),
                                 endpoint, name)
                for dx, dy in token['steps']:
                    self.assertIn((dx, dy), STEP_DIRECTIONS)
                artifact['directions'][name] = {
                    'cell': list(cell), 'endpoint': list(endpoint),
                    'steps': [list(step) for step in token['steps']],
                    'state': token['state']}
                return True

            exercised = 0
            for dx, dy in DIRECTIONS:
                exercised += exercise((cell0[0] + dx, cell0[1] + dy),
                                      '%+d%+d' % (dx, dy))
            self.assertGreaterEqual(exercised, 6, artifact['directions'])

            # One multi-step route keeps the native lattice at every step.
            from placed_session import PlacedSessionRefused
            session.walker.x, session.walker.y = start
            panel.update()
            chosen = None
            for offset in ((3, 3), (4, 4), (5, 0), (0, 5), (6, 2), (2, 6),
                           (-5, 5), (5, -5)):
                target = (cell0[0] + offset[0], cell0[1] + offset[1])
                try:
                    exact = session._walk_plan_goal_exact(
                        target, 'probe', None, start[0], start[1])
                except PlacedSessionRefused:
                    continue
                if exact['steps'] > 1:
                    chosen = (target, exact)
                    break
            self.assertIsNotNone(chosen, 'no multi-step target reachable')
            target, exact = chosen
            click(image_point(target))
            token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(token)
            settle(token)
            self.assertEqual(token['state'], 'REACHED',
                             token.get('reason'))
            self.assertEqual(
                (session.walker.x, session.walker.y),
                tuple(exact['endpoint']))
            for dx, dy in token['steps']:
                self.assertIn((dx, dy), STEP_DIRECTIONS)
            artifact['multi_step'] = {
                'cell': list(target),
                'steps': [list(step) for step in token['steps']],
                'endpoint': list(token['endpoint'])}

            # RE-C667 (2998): a fast second click on the same open
            # ground spot runs the SAME route at half interval to the
            # SAME endpoint, measurably faster than the single-click
            # walk; a slow second click (>500 ms) stays a walk. All
            # clicks are generated widget events on the real label.
            run_target = None
            for offset in ((6, 2), (5, 0), (0, 5), (4, 4), (2, 6),
                           (-5, 5), (5, -5), (3, 3)):
                cand = (cell0[0] + offset[0], cell0[1] + offset[1])
                try:
                    probe = session._walk_plan_goal_exact(
                        cand, 'probe', None, start[0], start[1])
                except PlacedSessionRefused:
                    continue
                if probe['steps'] >= 4:
                    run_target = (cand, probe)
                    break
            self.assertIsNotNone(run_target, 'no >=4-step run target')
            rtarget, rexact = run_target
            rpoint = image_point(rtarget)
            session.walker.x, session.walker.y = start
            panel.update()
            t0 = time.monotonic()
            click(rpoint)
            walk_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(walk_token)
            self.assertEqual(walk_token.get('interval_ms', 1200), 1200)
            settle(walk_token)
            walk_elapsed = time.monotonic() - t0
            self.assertEqual(walk_token['state'], 'REACHED')
            self.assertEqual((session.walker.x, session.walker.y),
                             tuple(rexact['endpoint']))
            session.walker.x, session.walker.y = start
            panel.update()
            t0 = time.monotonic()
            click(rpoint)
            click(rpoint)
            run_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(run_token)
            self.assertEqual(run_token.get('interval_ms', 1200), 600)
            settle(run_token)
            run_elapsed = time.monotonic() - t0
            self.assertEqual(run_token['state'], 'REACHED')
            self.assertEqual((session.walker.x, session.walker.y),
                             tuple(rexact['endpoint']))
            self.assertLess(run_elapsed, 0.8 * walk_elapsed,
                            (walk_elapsed, run_elapsed))
            artifact['double_click_run'] = {
                'cell': list(rtarget), 'steps': len(run_token['steps']),
                'walk_s': round(walk_elapsed, 2),
                'run_s': round(run_elapsed, 2),
                'endpoint': list(run_token['endpoint'])}
            session.walker.x, session.walker.y = start
            panel.update()
            slow_t0 = time.monotonic()
            click(rpoint)
            time.sleep(0.7)
            panel.update()
            click(rpoint)
            slow_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(slow_token)
            self.assertEqual(slow_token.get('interval_ms', 1200), 1200)
            settle(slow_token)
            # Pace ablation (RE-C667 r2): the same input pair WITHOUT
            # the fast pairing loses the speedup entirely.
            slow_elapsed = time.monotonic() - slow_t0
            self.assertGreater(slow_elapsed, 1.4 * run_elapsed,
                               (slow_elapsed, run_elapsed))
            self.assertEqual(slow_token['state'], 'REACHED')
            self.assertEqual((session.walker.x, session.walker.y),
                             tuple(rexact['endpoint']))
            artifact['slow_pair_walks'] = {
                'cell': list(rtarget), 'interval_ms': 1200}

            # RE-C667 (2999) discriminating controls on the run gesture.
            # Stop mid-run: token STOPPED, no pending timer, no drift.
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            click(rpoint)
            run_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(run_token)
            self.assertEqual(run_token.get('interval_ms', 1200), 600)
            deadline = time.monotonic() + 10
            while (run_token.get('index', 0) < 1
                   and time.monotonic() < deadline):
                panel.update()
                time.sleep(0.05)
            self.assertGreaterEqual(run_token.get('index', 0), 1)
            stop_button = _find_button(panel, 'Stop')
            self.assertIsNotNone(stop_button)
            stop_button.invoke()
            panel.update()
            self.assertEqual(run_token['state'], 'STOPPED')
            self.assertIsNone(run_token.get('after_id'))
            stopped_xy = (session.walker.x, session.walker.y)
            time.sleep(1.4)
            panel.update()
            self.assertEqual((session.walker.x, session.walker.y),
                             stopped_xy)
            artifact['stop_mid_run'] = {
                'index': run_token.get('index'), 'xy': list(stopped_xy)}

            # RE-C667 r6 (3004): retarget keeps gesture ownership.
            # A->B->B: the first B retargets (walks at 1200, old
            # token retired exactly once, timer cancelled), the
            # second B pairs and runs (600); a third B re-runs.
            session.walker.x, session.walker.y = start
            panel.update()
            a_cell = (cell0[0] + 1, cell0[1] + 1)
            a_point = image_point(a_cell)
            hit, ambiguity = input_play.journey_map_marker_hit(
                markers(), a_point[0], a_point[1])
            self.assertIsNone(hit)
            self.assertIsNone(ambiguity)
            hit, ambiguity = input_play.journey_map_marker_hit(
                markers(), rpoint[0], rpoint[1])
            self.assertIsNone(hit)
            self.assertIsNone(ambiguity)
            click(a_point)
            a_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(a_token)
            self.assertEqual(a_token.get('state'), 'MOVING')
            self.assertEqual(a_token.get('interval_ms', 1200), 1200)
            click(rpoint)
            b_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(b_token)
            self.assertIsNot(b_token, a_token)
            self.assertEqual(b_token.get('interval_ms', 1200), 1200)
            self.assertEqual(a_token['state'], 'STOPPED')
            self.assertIsNone(a_token.get('after_id'))
            self.assertEqual(
                len([e for e in a_token['events']
                     if e.get('event') == 'stop']), 1)
            click(rpoint)
            bb_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(bb_token)
            self.assertIsNot(bb_token, b_token)
            self.assertEqual(bb_token.get('interval_ms', 1200), 600)
            self.assertEqual(b_token['state'], 'STOPPED')
            self.assertIsNone(b_token.get('after_id'))
            self.assertEqual(
                len([e for e in b_token['events']
                     if e.get('event') == 'stop']), 1)
            click(rpoint)
            bbb_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(bbb_token)
            self.assertEqual(bbb_token.get('interval_ms', 1200), 600)
            self.assertEqual(bb_token['state'], 'STOPPED')
            self.assertIsNone(bb_token.get('after_id'))
            self.assertEqual(
                len([e for e in bb_token['events']
                     if e.get('event') == 'stop']), 1)
            settle(bbb_token)
            self.assertEqual(bbb_token['state'], 'REACHED')
            self.assertEqual((session.walker.x, session.walker.y),
                             tuple(rexact['endpoint']))
            artifact['retarget_pair'] = {
                'cell': list(rtarget),
                'intervals': [a_token.get('interval_ms', 1200),
                              b_token.get('interval_ms', 1200),
                              bb_token.get('interval_ms', 1200),
                              bbb_token.get('interval_ms', 1200)]}
            # Interrupt then re-order: after Stop, a press on the
            # same goal walks again (no stale pairing survives).
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            click(rpoint)
            run_token = getattr(panel, 'journey_motion', None)
            self.assertEqual(run_token.get('interval_ms', 1200), 600)
            stop_button = _find_button(panel, 'Stop')
            self.assertIsNotNone(stop_button)
            stop_button.invoke()
            panel.update()
            self.assertEqual(run_token['state'], 'STOPPED')
            click(rpoint)
            again_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(again_token)
            self.assertEqual(again_token.get('interval_ms', 1200), 1200)
            settle(again_token)
            self.assertEqual(again_token['state'], 'REACHED')
            artifact['interrupt_reorder_walks'] = {'interval_ms': 1200}

            # Retarget during run: old token retired (stale tick inert
            # by cancellation), new route reaches its own endpoint.
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            click(rpoint)
            old_run = getattr(panel, 'journey_motion', None)
            self.assertEqual(old_run.get('interval_ms', 1200), 600)
            other = (cell0[0] + 1, cell0[1] + 1)
            opoint = image_point(other)
            hit, ambiguity = input_play.journey_map_marker_hit(
                markers(), opoint[0], opoint[1])
            self.assertIsNone(hit)
            self.assertIsNone(ambiguity)
            click(opoint)
            new_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(new_token)
            self.assertIsNot(new_token, old_run)
            self.assertEqual(old_run['state'], 'STOPPED')
            self.assertEqual(old_run.get('reason'), 'retargeted')
            self.assertIsNone(old_run.get('after_id'))
            settle(new_token)
            self.assertEqual(new_token['state'], 'REACHED')
            self.assertEqual((session.walker.x, session.walker.y),
                             tuple(expected_endpoint(other)))
            artifact['retarget_during_run'] = {
                'old_reason': old_run.get('reason')}

            # Scheduling failure on a fast second click: refusal keeps
            # the previous live route and its pending timer intact.
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            live_walk = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(live_walk)
            self.assertEqual(live_walk['state'], 'MOVING')
            real_after = panel.after

            def refusing_after(*args, **kwargs):
                raise OSError('injected scheduling failure')

            panel.after = refusing_after
            try:
                click(rpoint)
            finally:
                panel.after = real_after
            panel.update()
            self.assertIs(getattr(panel, 'journey_motion', None), live_walk)
            self.assertEqual(live_walk['state'], 'MOVING')
            settle(live_walk)
            self.assertEqual(live_walk['state'], 'REACHED')
            self.assertEqual((session.walker.x, session.walker.y),
                             tuple(rexact['endpoint']))
            artifact['scheduling_refusal_preserves_route'] = {
                'interval_ms': live_walk.get('interval_ms', 1200)}

            # RE-C667 r2: Stop clears double-click eligibility - an
            # immediate same-goal click after Stop is a WALK.
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            panel.update()
            _find_button(panel, 'Stop').invoke()
            panel.update()
            click(rpoint)
            after_stop = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(after_stop)
            self.assertEqual(after_stop.get('interval_ms', 1200), 1200)
            settle(after_stop)
            self.assertEqual(after_stop['state'], 'REACHED')
            artifact['stop_clears_pairing'] = {'interval_ms': 1200}

            # RE-C667 r2: visible-route proof - a real screenshot of
            # the panel mid-run differs from the arrival frame.
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            click(rpoint)
            vis_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(vis_token)
            deadline = time.monotonic() + 10
            while (vis_token.get('index', 0) < 1
                   and time.monotonic() < deadline):
                panel.update()
                time.sleep(0.05)
            self.assertGreaterEqual(vis_token.get('index', 0), 1)
            from PIL import ImageGrab
            shot_dir = os.path.join(_acquisition(), 'viewer-ground-lattice')
            os.makedirs(shot_dir, exist_ok=True)
            bbox = (panel.winfo_rootx(), panel.winfo_rooty(),
                    panel.winfo_rootx() + panel.winfo_width(),
                    panel.winfo_rooty() + panel.winfo_height())
            mid_path = os.path.join(shot_dir, 'double-click-run-mid.png')
            ImageGrab.grab(bbox=bbox).save(mid_path)
            settle(vis_token)
            self.assertEqual(vis_token['state'], 'REACHED')
            end_path = os.path.join(shot_dir, 'double-click-run-end.png')
            ImageGrab.grab(bbox=bbox).save(end_path)
            with open(mid_path, 'rb') as fh:
                mid_bytes = fh.read()
            with open(end_path, 'rb') as fh:
                end_bytes = fh.read()
            self.assertGreater(len(mid_bytes), 0)
            self.assertNotEqual(mid_bytes, end_bytes)
            artifact['visible_run_route'] = {
                'mid_png_bytes': len(mid_bytes),
                'end_png_bytes': len(end_bytes)}

            # RE-C667 r3 (3001): the hint is actually on the panel
            # (r2 packed it into the grid-managed window and the
            # exception was swallowed - screenshots showed the old
            # instruction).
            def _find_label_text(widget, needle):
                try:
                    if needle in str(widget.cget('text')):
                        return widget
                except Exception:
                    pass
                for child in widget.winfo_children():
                    found = _find_label_text(child, needle)
                    if found is not None:
                        return found
                return None

            hint = _find_label_text(panel, 'double-click it to run')
            self.assertIsNotNone(hint)
            artifact['hint_visible'] = str(hint.cget('text'))

            # RE-C667 r3: an intervening marker-select action clears
            # pairing - click, right-click select, immediate same
            # ground click must WALK, not run.
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            panel.update()
            ox, oy = offsets()
            label.event_generate('<Button-3>', x=ox + rpoint[0],
                                 y=oy + rpoint[1])
            panel.update()
            click(rpoint)
            intervened = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(intervened)
            self.assertEqual(intervened.get('interval_ms', 1200), 1200)
            settle(intervened)
            self.assertEqual(intervened['state'], 'REACHED')
            artifact['intervening_action_clears_pairing'] = {
                'interval_ms': 1200}

            # RE-C667 r4 (3002): intervening M-key action breaks
            # pairing (ownership: previous press must be the live
            # MOVING token with no action between).
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            panel.update()
            panel.event_generate('<KeyPress-m>')
            panel.update()
            click(rpoint)
            m_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(m_token)
            self.assertEqual(m_token.get('interval_ms', 1200), 1200)
            settle(m_token)
            self.assertEqual(m_token['state'], 'REACHED')
            panel.event_generate('<KeyPress-m>')
            panel.update()
            artifact['m_key_clears_pairing'] = {'interval_ms': 1200}

            # RE-C667 r5 (3003): Local map BUTTON between presses
            # breaks pairing exactly like the M key (input boundary,
            # not per-callback luck).
            session.walker.x, session.walker.y = start
            panel.update()
            click(rpoint)
            panel.update()
            map_button = _find_button(panel, 'Local map')
            self.assertIsNotNone(map_button)
            map_button.invoke()
            panel.update()
            click(rpoint)
            mapbtn_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(mapbtn_token)
            self.assertEqual(mapbtn_token.get('interval_ms', 1200), 1200)
            settle(mapbtn_token)
            self.assertEqual(mapbtn_token['state'], 'REACHED')
            artifact['local_map_button_clears_pairing'] = {
                'interval_ms': 1200}

            # RE-C667 r5: same-input pace ablation at the scheduler
            # observer - identical fast presses; the observer records
            # registrations and, in the ablated arm only, rewrites
            # the 600 ms registration to 1200. Pace substitution at
            # fixed input must lose the speedup; restoring normal
            # scheduling recovers it (recovery arm).
            session.walker.x, session.walker.y = start
            panel.update()
            _real_after = panel.after
            _delays = []

            def _observing_after(delay, *a, **k):
                _delays.append(delay)
                return _real_after(delay, *a, **k)

            panel.after = _observing_after
            try:
                click(rpoint)
                click(rpoint)
            finally:
                panel.after = _real_after
            self.assertIn(600, _delays)
            run_obs_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(run_obs_token)
            settle(run_obs_token)
            self.assertEqual(run_obs_token['state'], 'REACHED')

            session.walker.x, session.walker.y = start
            panel.update()
            _delays.clear()

            def _ablating_after(delay, *a, **k):
                _delays.append(delay)
                if delay == 600:
                    delay = 1200
                return _real_after(delay, *a, **k)

            panel.after = _ablating_after
            abl_t0 = time.monotonic()
            try:
                click(rpoint)
                click(rpoint)
                abl_token = getattr(panel, 'journey_motion', None)
                self.assertIsNotNone(abl_token)
                settle(abl_token)
            finally:
                panel.after = _real_after
            abl_elapsed = time.monotonic() - abl_t0
            self.assertIn(600, _delays)
            self.assertEqual(abl_token['state'], 'REACHED')
            self.assertEqual((session.walker.x, session.walker.y),
                             tuple(rexact['endpoint']))
            self.assertGreater(abl_elapsed, 0.8 * walk_elapsed,
                               (abl_elapsed, walk_elapsed))

            session.walker.x, session.walker.y = start
            panel.update()
            _delays.clear()
            panel.after = _observing_after
            rec_t0 = time.monotonic()
            try:
                click(rpoint)
                click(rpoint)
                rec_token = getattr(panel, 'journey_motion', None)
                self.assertIsNotNone(rec_token)
                settle(rec_token)
            finally:
                panel.after = _real_after
            rec_elapsed = time.monotonic() - rec_t0
            self.assertIn(600, _delays)
            self.assertEqual(rec_token['state'], 'REACHED')
            self.assertLess(rec_elapsed, 0.8 * walk_elapsed,
                            (rec_elapsed, walk_elapsed))
            artifact['pace_ablation_same_input'] = {
                'ablated_s': round(abl_elapsed, 2),
                'recovered_s': round(rec_elapsed, 2),
                'walk_s': round(walk_elapsed, 2),
                'run_s': round(run_elapsed, 2)}

            # Door click parity with the terminal `door` command: the same
            # proximity-first interaction-cell ranking and one toggle.
            layer = session.walk_scene.door_layer
            self.assertFalse(layer.is_open('door_sklad'))
            ranked = session.door_interaction_cells('door_sklad')
            session.walker.x = ranked[0][0] * 12 + 6
            session.walker.y = ranked[0][1] * 9 + 4
            panel.update()
            cg = sorted(layer.doors['door_sklad']['cg'])
            door_cell = None
            for candidate in cg:
                point = image_point(candidate)
                hit, ambiguity = input_play.journey_map_marker_hit(
                    markers(), point[0], point[1])
                if hit is None and ambiguity is None:
                    door_cell = (candidate, point)
                    break
            self.assertIsNotNone(door_cell)
            click(door_cell[1])
            token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(token)
            self.assertEqual(token.get('door_interact'), 'door_sklad')
            self.assertEqual(token['steps'], [])
            self.assertEqual(token['state'], 'REACHED')
            toggles = [event for event in token['events']
                       if event.get('event') == 'door_toggle']
            self.assertEqual(len(toggles), 1)
            self.assertEqual(toggles[0]['state'], 1)
            self.assertTrue(layer.is_open('door_sklad'))
            artifact['door_zero_step'] = {
                'cell': list(door_cell[0]), 'state': toggles[0]['state']}
            # Away from the ring, the route executes first and toggles once
            # on arrival (never before the walker reaches the anchor).
            # Stand cells that are themselves interaction anchors plan
            # zero steps depending on ranking at click time; try
            # stands with a real click each (door reset to open before
            # every attempt) until a walking door route is produced.
            token = None
            for _dx, _dy in ((2, 2), (3, 0), (0, 3), (-2, 2), (2, -2),
                             (-3, 0), (0, -3), (4, 4), (-4, 0), (5, 5)):
                # Let any previous door-press guard window expire.
                time.sleep(0.6)
                panel.update()
                layer.set_state('door_sklad', 1)
                session.walker.x = (door_cell[0][0] + _dx) * 12 + 6
                session.walker.y = (door_cell[0][1] + _dy) * 9 + 4
                panel.update()
                click(door_cell[1])
                _try = getattr(panel, 'journey_motion', None)
                if (_try is not None
                        and _try.get('door_interact') == 'door_sklad'
                        and len(_try['steps']) > 0):
                    token = _try
                    break
                if _try is not None:
                    settle(_try)
            self.assertIsNotNone(token)
            self.assertEqual(token.get('door_interact'), 'door_sklad')
            self.assertGreater(len(token['steps']), 0)
            settle(token)
            self.assertEqual(token['state'], 'REACHED', token.get('reason'))
            toggles = [event for event in token['events']
                       if event.get('event') == 'door_toggle']
            self.assertEqual(len(toggles), 1)
            self.assertEqual(toggles[0]['state'], 0)
            self.assertFalse(layer.is_open('door_sklad'))
            artifact['door_executed'] = {
                'steps': len(token['steps']),
                'endpoint': list(token['endpoint']),
                'state': toggles[0]['state']}
            # RE-C667 (2999): a fast second click on the door goal
            # must not toggle twice (one toggle, door ends open).
            # MOVING door approach (2999 scenario under the r4
            # ownership rule): the live token owns the toggle, a
            # fast second press on the same door goal is ignored.
            ranked = session.door_interaction_cells('door_sklad')
            session.walker.x = (ranked[0][0] + 2) * 12 + 6
            session.walker.y = (ranked[0][1] + 2) * 9 + 4
            panel.update()
            click(door_cell[1])
            click(door_cell[1])
            token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(token)
            settle(token)
            self.assertEqual(token['state'], 'REACHED')
            toggles = [event for event in token['events']
                       if event.get('event') == 'door_toggle']
            self.assertEqual(len(toggles), 1)
            self.assertEqual(toggles[0]['state'], 1)
            self.assertTrue(layer.is_open('door_sklad'))
            artifact['door_double_click_single_toggle'] = {
                'toggles': len(toggles), 'state': toggles[0]['state']}
            # RE-C667 r4 (3002): a door is not its approach point.
            # The zero-step door toggle REACHED the first motion, so
            # no pairing is armed: an immediate second click on the
            # same door goal is a NEW intentional order and toggles
            # again (not discarded as a pair).
            ranked = session.door_interaction_cells('door_sklad')
            session.walker.x = ranked[0][0] * 12 + 6
            session.walker.y = ranked[0][1] * 9 + 4
            panel.update()
            _door_before = layer.is_open('door_sklad')
            click(door_cell[1])
            first_door = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(first_door)
            self.assertEqual(first_door['state'], 'REACHED')
            self.assertEqual(layer.is_open('door_sklad'), not _door_before)
            # RE-C667 r5: an uninterrupted fast repeat on the same
            # door (any approach cell) toggles ONCE - the immediate
            # second press is ignored by door identity+generation.
            click(door_cell[1])
            second_door = getattr(panel, 'journey_motion', None)
            self.assertIs(second_door, first_door)
            self.assertEqual(layer.is_open('door_sklad'), not _door_before)
            time.sleep(0.6)
            panel.update()
            click(door_cell[1])
            third_door = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(third_door)
            settle(third_door)
            self.assertEqual(third_door['state'], 'REACHED')
            toggles2 = [event for event in third_door['events']
                        if event.get('event') == 'door_toggle']
            self.assertEqual(len(toggles2), 1)
            self.assertEqual(layer.is_open('door_sklad'), _door_before)
            artifact['door_after_reached_not_paired'] = {
                'second_toggles': len(toggles2)}
            # RE-C667 r6 (3004): move -> door -> door. A ground
            # route is retargeted onto the door (walks, no toggle
            # yet); a fast repeat press is ignored by door identity
            # while the live door token owns the single toggle.
            layer.set_state('door_sklad', 0)
            self.assertFalse(layer.is_open('door_sklad'))
            session.walker.x = 240 * 12 + 6
            session.walker.y = 110 * 9 + 4
            panel.update()

            def _free_point(cell):
                _pt = image_point(cell)
                _hit, _amb = input_play.journey_map_marker_hit(
                    markers(), _pt[0], _pt[1])
                if _hit is None and _amb is None:
                    return _pt
                return None

            _ground_point = _free_point((245, 112))
            self.assertIsNotNone(_ground_point)
            click(_ground_point)
            ground_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(ground_token)
            self.assertEqual(ground_token.get('state'), 'MOVING')
            self.assertIsNone(ground_token.get('door_interact'))
            # Markers recomputed for the new walker position: pick a
            # fresh marker-free door CG point for this leg.
            _door_point = None
            for _cand in cg:
                _door_point = _free_point(_cand)
                if _door_point is not None:
                    break
            self.assertIsNotNone(_door_point)
            # Let any previous door-press guard window expire (the
            # ground route is still MOVING: its first tick is due
            # at 1200 ms).
            time.sleep(0.6)
            panel.update()
            click(_door_point)
            door_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(door_token)
            self.assertEqual(door_token.get('door_interact'), 'door_sklad')
            self.assertGreater(len(door_token['steps']), 0)
            self.assertEqual(door_token.get('interval_ms', 1200), 1200)
            self.assertEqual(ground_token['state'], 'STOPPED')
            self.assertIsNone(ground_token.get('after_id'))
            self.assertEqual(
                len([e for e in ground_token['events']
                     if e.get('event') == 'stop']), 1)
            self.assertFalse(layer.is_open('door_sklad'))
            click(_door_point)
            repeat_token = getattr(panel, 'journey_motion', None)
            self.assertIs(repeat_token, door_token)
            settle(door_token)
            self.assertEqual(door_token['state'], 'REACHED')
            toggles3 = [event for event in door_token['events']
                        if event.get('event') == 'door_toggle']
            self.assertEqual(len(toggles3), 1)
            self.assertEqual(toggles3[0]['state'], 1)
            self.assertTrue(layer.is_open('door_sklad'))
            artifact['move_door_door'] = {
                'toggles': len(toggles3), 'state': toggles3[0]['state']}
            # RE-C667 r6 (3004): door -> ground -> same door within
            # the 500 ms guard window. The intervening ground order
            # consumes the door-press guard: the second door press
            # is a new intentional order and must be accepted.
            layer.set_state('door_sklad', 0)
            self.assertFalse(layer.is_open('door_sklad'))
            session.walker.x = 240 * 12 + 6
            session.walker.y = 110 * 9 + 4
            panel.update()
            _door_point = None
            for _cand in cg:
                _door_point = _free_point(_cand)
                if _door_point is not None:
                    break
            self.assertIsNotNone(_door_point)
            click(_door_point)
            door1 = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(door1)
            self.assertEqual(door1.get('door_interact'), 'door_sklad')
            self.assertGreater(len(door1['steps']), 0)
            self.assertEqual(door1.get('state'), 'MOVING')
            _ground_point = _free_point((245, 112))
            self.assertIsNotNone(_ground_point)
            click(_ground_point)
            ground2 = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(ground2)
            self.assertIsNot(ground2, door1)
            self.assertIsNone(ground2.get('door_interact'))
            self.assertEqual(door1['state'], 'STOPPED')
            self.assertIsNone(door1.get('after_id'))
            self.assertEqual(
                len([e for e in door1['events']
                     if e.get('event') == 'stop']), 1)
            _door_point2 = None
            for _cand in cg:
                _door_point2 = _free_point(_cand)
                if _door_point2 is not None:
                    break
            self.assertIsNotNone(_door_point2)
            click(_door_point2)
            door2 = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(door2)
            self.assertIsNot(door2, ground2)
            self.assertEqual(door2.get('door_interact'), 'door_sklad')
            self.assertGreater(len(door2['steps']), 0)
            settle(door2)
            self.assertEqual(door2['state'], 'REACHED')
            toggles4 = [event for event in door2['events']
                        if event.get('event') == 'door_toggle']
            self.assertEqual(len(toggles4), 1)
            self.assertEqual(toggles4[0]['state'], 1)
            self.assertTrue(layer.is_open('door_sklad'))
            artifact['door_ground_door'] = {
                'toggles': len(toggles4), 'state': toggles4[0]['state']}

            out_dir = os.path.join(_acquisition(), 'viewer-ground-lattice')
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, 'eight-directions.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        prior_ui = os.environ.get('ZLATO2RE_TK_UI')
        os.environ['ZLATO2RE_TK_UI'] = '1'
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    input_play.main(['--play', 'l1_3'])
        finally:
            tkinter.Tk.mainloop = original
            if prior_ui is None:
                os.environ.pop('ZLATO2RE_TK_UI', None)
            else:
                os.environ['ZLATO2RE_TK_UI'] = prior_ui


if __name__ == '__main__':
    unittest.main()
