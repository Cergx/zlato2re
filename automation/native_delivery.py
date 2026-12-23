"""RE-C664 corrective (2981+): one reusable native character-delivery mechanism.

Extracted from the drive6-drive14 lineage (runs/re-2973..2980), which
re-copied the same gate/snapshot/screen-point/pan/settled-click/sampler
scaffolding per cycle. This module is the single implementation future
native cycles should use; per-cycle drivers keep only their leg plan.

Semantics (confirmed rules, RE-C664 2982 measurements):
- Camera first: pan (minimap) until the final target world point is
  inside the client rect, THEN issue one long order (single click).
  Intermediate waypoints only where a leg is proven to stall.
- Progress is observable state (snapshot hero pos/grid polls), never
  blind waits: `goto` polls, detects stalls (no movement >= stall_s),
  re-issues the SAME order at most `reissue` times, then returns False
  with the attained position. Combat-entry stalls surface the same way
  (hero frozen): wait-for-turn + re-click is the reissue path.
- Input protection is unchanged: every click goes through
  NativePointer with the OMP control-state check (foreground/window
  ownership gate in tools._native_menu_input); the target window is
  selected by (pid, hwnd) from the launcher READY record.
- Sampler lifecycle is owned here: start_sampler spawns the retained
  pos_sampler and stop_sampler terminates it in-driver, so sampling
  stays continuous through every leg (C2973-C2980 lesson).

Driver contract: subclass-free usage -
    d = NativeDelivery(pid, hwnd, outdir)
    d.start_sampler(1800)
    snap, key, hero = d.snap()
    ok = d.goto((x, y), 'tag', timeout=120)
    res = d.watch_arrival([309, 51], 'tag', 60)
    d.stop_sampler()
All actions emit JSONL to <outdir>/delivery.jsonl plus stdout echoes.
"""
import json
import struct
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

from tools import _native_menu_input as n  # noqa: E402
from automation import game_command as g, lifecycle as l  # noqa: E402
from automation.control_state import read_control_state, require_control_ready  # noqa: E402
from automation.host_paths import resolve_host_path  # noqa: E402
from automation.native_combat_log import game_reader  # noqa: E402

import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location(
    'memread', ROOT / 'runs' / 'iteration2677-c582' / 'memread.py')
memread = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(memread)

SAMPLER = ROOT / 'runs' / 're-2968' / 'pos_sampler.py'
CLIENT_W, CLIENT_H = 1012, 708  # inside() bounds retained from drive lineage


class NativeDelivery:
    def __init__(self, pid, hwnd, outdir, session_id):
        self.pid = pid
        self.hwnd = hwnd
        self.outdir = Path(outdir)
        self.session_id = session_id
        self._check()
        self.window = g.select_window(
            g.game_windows(l.enumerate_windows(),
                           resolve_host_path('runtime_game_executable')),
            pid, hwnd)
        self.pointer = n.NativePointer(hwnd, pid, self._check)
        self.log = (self.outdir / 'delivery.jsonl').open('a', encoding='utf-8')
        self.orders = 0
        self.pans = 0
        self.sampler = None
        self.t_start = time.monotonic()

    def _check(self):
        require_control_ready(read_control_state(), environment='OMP',
                              session=self.session_id)

    def emit(self, **kw):
        given_elapsed = kw.pop('elapsed', None)
        rec = dict(time=time.time(),
                   elapsed=(given_elapsed if given_elapsed is not None
                            else round(time.monotonic() - self.t_start, 2)),
                   **kw)
        self.log.write(json.dumps(rec) + '\n')
        self.log.flush()
        print(str({k: rec[k] for k in rec if k != 'time'})[:420], flush=True)

    # --- observation -------------------------------------------------
    def snap(self):
        snap = memread.read_snapshot(self.pid)
        with game_reader(self.pid) as (opened, cb, rd):
            proxy = struct.unpack('<I', rd(cb + 0x110efc, 4))[0]
            key = struct.unpack('<I', rd(proxy + 20, 4))[0]
        hero = [e for e in snap['entities'] if e['id'] == key]
        return snap, key, (hero[0] if hero else None)

    @staticmethod
    def screen_of(world, snap):
        return (world[0] - snap['camera'][0] + snap['viewport'][0],
                world[1] - snap['camera'][1] + snap['viewport'][1])

    @staticmethod
    def inside(pt):
        return 12 <= pt[0] <= CLIENT_W and 12 <= pt[1] <= CLIENT_H

    @staticmethod
    def dist(hero, target):
        if not hero:
            return 9999
        return max(abs(hero['pos'][0] - target[0]), abs(hero['pos'][1] - target[1]))

    def frame(self, name):
        try:
            n._grab(self.hwnd).save(self.outdir / name)
        except Exception as e:  # noqa: BLE001
            self.emit(frame_error=name, error=str(e)[:200])

    # --- sampler -----------------------------------------------------
    def start_sampler(self, seconds=1800, interval='0.25'):
        out = self.outdir / 'pos.jsonl'
        log = open(self.outdir / 'sampler.log', 'w', encoding='utf-8')
        self.sampler = subprocess.Popen(
            [sys.executable, '-u', str(SAMPLER), str(self.pid),
             str(seconds), str(out), interval],
            stdout=log, stderr=subprocess.STDOUT)
        self.emit(event='sampler_started', sampler_pid=self.sampler.pid)

    def stop_sampler(self):
        if self.sampler is not None:
            self.sampler.terminate()
            self.sampler = None
            self.emit(event='sampler_terminated_in_driver')

    def close(self):
        self.stop_sampler()
        self.log.close()

    # --- input -------------------------------------------------------
    def click_screen(self, point, tag):
        """Settled click semantics retained from the drive lineage."""
        pt = (int(point[0]), int(point[1]))
        self.pointer.place(pt, margin=10)
        time.sleep(0.45)
        self._check()
        at = self.pointer.at(pt)
        res = self.pointer.click_settled(pt)
        self.orders += 1
        self.emit(event='click', tag=tag, pt=pt, at=at,
                  key=res.get('key') if isinstance(res, dict) else str(res))
        return res

    def double_click_screen(self, point, tag, interval_ms=150, hold_ms=40):
        """Two FAST clicks (run-order probe, PK4 corrective).

        RE-C665 r2 (2984): the 2982 probe used the settled default
        hold (0.35s) + 0.3s pause => DOWN->DOWN >=650ms, beyond the
        OS DoubleClickSpeed (500ms) - invalid. Here holds are short
        (30-60ms) and the second DOWN is scheduled against the first
        DOWN's actual timestamp; actual DOWN/UP times from the
        pointer records are emitted, never only requested delays.
        The settled single-click semantics stay untouched.
        """
        pt = (int(point[0]), int(point[1]))
        self.pointer.place(pt, margin=10)
        time.sleep(0.45)
        self._check()
        at = self.pointer.at(pt)
        hold = hold_ms / 1000.0
        r1 = self.pointer.click_settled(pt, hold=hold)
        down1 = r1.get('down_at') if isinstance(r1, dict) else None
        wait = interval_ms / 1000.0 - (time.monotonic() - down1) if down1 else 0.0
        if wait > 0:
            time.sleep(wait)
        r2 = self.pointer.click_settled(pt, hold=hold)
        self.orders += 1
        rec = {'event': 'double_click', 'tag': tag, 'pt': pt, 'at': at,
               'requested_interval_ms': interval_ms, 'requested_hold_ms': hold_ms}
        for name, r in (('1', r1), ('2', r2)):
            if isinstance(r, dict):
                rec['down' + name] = r.get('down_at')
                rec['up' + name] = r.get('up_at')
                rec['key' + name] = r.get('key')
        if rec.get('down1') is not None and rec.get('down2') is not None:
            rec['down_down_ms'] = round((rec['down2'] - rec['down1']) * 1000, 1)
        if rec.get('up1') is not None and rec.get('down2') is not None:
            rec['up_down_ms'] = round((rec['down2'] - rec['up1']) * 1000, 1)
        self.emit(**rec)
        return r2

    def pan_toward(self, world, scene_size):
        sw, sh = scene_size
        mx = int(800 + world[0] / sw * 215)
        my = int(5 + world[1] / sh * 170)
        self.pans += 1
        self.click_screen((mx, my), 'pan')
        time.sleep(1.5)
        return self.snap()

    def click_world(self, world, tag, scene_size, double=False,
                    double_interval_ms=150, double_hold_ms=40):
        """Pan until inside (<=2 pans), void-check, then one order."""
        snap, key, hero = self.snap()
        pt = self.screen_of(world, snap)
        pans_used = 0
        while not self.inside(pt) and pans_used < 2:
            snap, key, hero = self.pan_toward(world, scene_size)
            pans_used += 1
            pt = self.screen_of(world, snap)
            self.emit(event='pan_for', tag=tag, pt=pt, camera=snap['camera'],
                      hero_pos=hero['pos'] if hero else None)
        if not self.inside(pt):
            self.emit(event='click_skipped_outside', tag=tag, pt=pt)
            self._last_skip_reason = 'outside'
            return None, snap, hero
        im = n._grab(self.hwnd)
        if im.getpixel((int(pt[0]), int(pt[1]))) == (0, 0, 0):
            self.emit(event='click_skipped_void', tag=tag, pt=pt)
            self._last_skip_reason = 'void'
            return None, snap, hero
        self._last_skip_reason = None
        if double:
            self.double_click_screen(pt, tag, interval_ms=double_interval_ms,
                                     hold_ms=double_hold_ms)
        else:
            self.click_screen(pt, tag)
        return pt, snap, hero

    def order_or_watch(self, world, tag, scene_size, watch_grid=None,
                       watch_s=40, **kw):
        """One delivered order; never wait on an unsent one (RE-C666 r2).

        Consumes click_world's return: a skipped click (derived pixel
        outside the client rect or black/void) sent NOTHING, so an
        arrival wait would only burn time and then misreport as
        no-transition. Returns ('unsent', reason) without waiting,
        ('delivered', watch_result) after a real wait, or
        ('delivered', None) when no watch was requested. Input
        protections inside click_world/click_screen are unchanged.
        """
        pt, _snap, _hero = self.click_world(world, tag, scene_size, **kw)
        if pt is None:
            reason = getattr(self, '_last_skip_reason', 'unknown')
            self.emit(event='order_unsent', tag=tag, reason=reason)
            return ('unsent', reason)
        if watch_grid is None:
            return ('delivered', None)
        return ('delivered', self.watch_arrival(watch_grid, tag + '_watch',
                                                 watch_s))

    # --- movement ----------------------------------------------------
    def goto(self, world, tag, scene_size, timeout=120, tol=24,
             stall_s=7.0, reissue=1, double=False,
             double_interval_ms=150, double_hold_ms=40, run_interval_ms=None):
        """One long order to the final target; progress by polls.

        Returns (ok, final_hero). A stall (no hero movement for
        stall_s while not arrived) re-issues the same order at most
        `reissue` times - this is also the combat wait-then-reclick
        path. No intermediate waypoints are issued.
        """
        t0 = time.monotonic()
        issues = 0
        if run_interval_ms is not None:
            # RE-C665 r2 (2984): fast double-click run confirmed
            # natively (205-210 px/s vs 104-105 single). PREP ROUTES
            # ONLY (long repositioning); priced evidence legs stay
            # single-click so timing attribution stays clean.
            double = True
            double_interval_ms = run_interval_ms
        # RE-C666 r2 (2997): issue through order_or_watch so an
        # unsent (outside/void) order never enters the poll loop;
        # goto already returned immediately on a skip, now the
        # distinction is emitted as order_unsent by the shared path.
        status, _r = self.order_or_watch(
            world, tag, scene_size, double=double,
            double_interval_ms=double_interval_ms, double_hold_ms=double_hold_ms)
        if status == 'unsent':
            _s, _k, hero = self.snap()
            return False, hero
        _s, _k, hero = self.snap()
        issues += 1
        last_pos = tuple(hero['pos']) if hero else None
        last_move = time.monotonic()
        while time.monotonic() - t0 < timeout:
            time.sleep(1.0)
            snap, key, hero = self.snap()
            if hero is None:
                self.emit(event='goto_poll', tag=tag, hero_missing=True)
                return False, hero
            d = self.dist(hero, world)
            self.emit(event='goto_poll', tag=tag, hero_pos=hero['pos'],
                      hero_grid=hero['grid'], d=d, issues=issues)
            if d <= tol:
                return True, hero
            pos = tuple(hero['pos'])
            if pos != last_pos:
                last_pos = pos
                last_move = time.monotonic()
            elif time.monotonic() - last_move >= stall_s:
                if issues <= reissue:
                    self.emit(event='goto_stall_reissue', tag=tag,
                              hero_pos=hero['pos'], hero_grid=hero['grid'],
                              issues=issues)
                    status2, _r2 = self.order_or_watch(
                        world, tag + '_reissue', scene_size, double=double,
                        double_interval_ms=double_interval_ms,
                        double_hold_ms=double_hold_ms)
                    if status2 == 'unsent':
                        _s, _k, hero = self.snap()
                        return False, hero
                    issues += 1
                    last_move = time.monotonic()
                else:
                    self.emit(event='goto_stalled', tag=tag,
                              hero_pos=hero['pos'], hero_grid=hero['grid'],
                              d=d, issues=issues)
                    return False, hero
        snap, key, hero = self.snap()
        self.emit(event='goto_timeout', tag=tag,
                  hero_pos=hero['pos'] if hero else None,
                  hero_grid=hero['grid'] if hero else None, issues=issues)
        return False, hero

    def watch_arrival(self, grid, tag, seconds):
        """Poll for arrival at `grid` within the EXISTING budget.

        RE-C665 r2 (2984): a hero-absent poll (midload during a
        transition) no longer ends the watch - settling continues
        inside the same budget. 'arrived' only on an actual grid
        match; hero reappearing at a different grid after an absence
        => 'no_transition'; absence unresolved at budget end =>
        'midload'; hero present elsewhere throughout => 'no_transition'.
        """
        t0 = time.monotonic()
        saw_absent = False
        while time.monotonic() - t0 < seconds:
            time.sleep(2)
            snap, key, hero = self.snap()
            self.emit(event=tag + '_watch', key=key,
                      hero_pos=hero['pos'] if hero else None,
                      hero_grid=hero['grid'] if hero else None)
            if hero is None:
                saw_absent = True
                continue
            if hero['grid'] == list(grid):
                return 'arrived'
            if saw_absent:
                return 'no_transition'
        return 'midload' if saw_absent else 'no_transition'

    def assert_at(self, target, tag, tol=24):
        snap, key, hero = self.snap()
        d = self.dist(hero, target)
        ok = bool(hero) and d <= tol
        self.emit(event='assert', tag=tag, target=list(target),
                  hero_pos=hero['pos'] if hero else None,
                  hero_grid=hero['grid'] if hero else None, d=d, ok=ok)
        return snap, key, hero, ok
