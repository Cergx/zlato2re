"""Live MOD32 round driver (task mode, operator grant).

Combat-continuation: admission (any hero flags + all alive), one
ObserveMask attach (mask 0x100, 10 calls), then up to 4 ROUNDS:
trigger Space at 66 (expect 2114) + action Space at 2114, 30 s watch
each, graceful detach. Goal: MOD32_RET per round + casts/hits to
resolve the -21 -> -42 growth trigger. Saves hashed, game stays open.
"""
from __future__ import annotations

import hashlib
import json
import subprocess as sp
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[1]
VERIFY = ROOT / 'runs/verify-0x100-live'
MASKWATCH = ROOT / 'runs/mask-watch-test'
TASK = ROOT / 'runs/task-ilon-retaliation'
sys.path.insert(0, str(RUN))
sys.path.insert(0, str(VERIFY))
sys.path.insert(0, str(TASK))
sys.path.insert(0, str(ROOT))

import drive  # noqa: E402
import memread  # noqa: E402
from automation import native_combat_log  # noqa: E402
from automation.host_paths import resolve_host_path  # noqa: E402
from session_gates import IDLE_SECONDS, focus_state  # noqa: E402

SLOT1_PIN = '52ab4d398e9826a368e36b9e652d3e32429f55598ff2a4a31e0d6bdcd2f5ca6b'
MASK_100, MAX_CALLS, WINDOW_S = 0x100, 10, 300


def need(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    out = RUN / 'live-formula23'
    if (out / 'TOUCHED').is_file():
        print('LIVEFORMULA_SINGLE_RUN: live-formula23 touched; refusing rerun')
        return 2
    out.mkdir(exist_ok=True)
    report = {'started_utc': drive.utc(), 'stage': 'control check',
              'keys': {}, 'sent_inputs': {}, 'focus_recoveries': [],
              'awaiting_operator_command': False}
    emit = lambda: (out / 'result.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    emit()
    monitor = drive.VolumeTolerantMonitor(idle_seconds=IDLE_SECONDS)
    registry, obs, pid = None, {}, None

    def check():
        drive.require_control_ready(drive.read_control_state(ROOT),
                                    environment='OMP', session=drive.OWNER)
        return monitor.require_away()
    try:
        # Phantom-tick soak (2026-12-05): the OS last-input seed stays
        # fresh while LL hooks observe zero physical events, so every
        # fresh monitor refuses at t=0. Soak until the hooks themselves
        # witness a full quiet window; any real event restarts the
        # monitor (active latches), bounded, fail-closed.
        monitor.start()
        soak_deadline = time.monotonic() + 240
        restarts = 0
        while True:
            if monitor.active.is_set():
                need(restarts < 3, 'operator active during away soak; refusing')
                restarts += 1
                try:
                    monitor.stop()
                except Exception:
                    pass
                monitor = drive.VolumeTolerantMonitor(idle_seconds=IDLE_SECONDS)
                monitor.start()
                continue
            if monitor.idle_seconds() >= IDLE_SECONDS:
                break
            need(time.monotonic() < soak_deadline, 'away soak timed out; refusing')
            time.sleep(1.0)
        report['away_soak_restarts'] = restarts
        check()
        report['physical_idle_s_at_launch'] = monitor.idle_seconds()
        registry = drive._reg_snapshot()
        game = resolve_host_path('runtime_game_executable', must_exist=True)
        dx = resolve_host_path('runtime_dxwnd_executable', must_exist=True)
        report['stage'] = 'synthetic qualify of this build'
        emit()
        gate = sp.run([sys.executable, str(MASKWATCH / 'test_maskwatch.py'), 'qualify'],
                      cwd=ROOT, capture_output=True, text=True, errors='replace',
                      timeout=300)
        need(gate.returncode == 0,
             f'synth qualify failed, no attach: {gate.stdout[-400:]} {gate.stderr[-400:]}')
        report['synth_qualify'] = gate.stdout.strip().splitlines()[-1]
        report['observer_sha256'] = sha256(MASKWATCH / 'ObserveMask.exe')
        emit()
        saves = game.parent / 'Saves' / 'slot1.sav'
        slot_before = drive.digest(saves)
        need(slot_before == SLOT1_PIN, f'slot1 changed before session: {slot_before}')
        report['saves_before'] = slot_before
        report['stage'] = 'process and window provenance'
        emit()
        rows = drive.process_rows()
        games = [r for r in rows if r['name'].casefold() == 'goldenland.exe']
        launchers = [r for r in rows if r['name'].casefold() == 'dxwnd.exe']
        for r in games + launchers:
            want = game if r in games else dx
            need(r.get('executable_path') and Path(r['executable_path']).resolve() == want,
                 f'foreign runtime process: {r}')
        need(len(games) == 1 and len(launchers) == 1,
             f'runtime census is not exactly one game + dxwnd: {games} {launchers}')
        need(games[0]['parent_pid'] == launchers[0]['pid'], 'game is not a dxwnd child')
        wins = [w for w in drive.enumerate_windows()
                if w['pid'] == games[0]['pid'] and w['class'] == 'GX-Class']
        need(len(wins) == 1, f'GX-Class windows: {wins}')
        w = wins[0]
        need(w['visible'] and not w['minimized']
             and Path(w['process_path']).resolve() == game, f'window unavailable: {w}')
        pid = games[0]['pid']
        hwnd = w['hwnd']
        report['provenance'] = {'game_pid': pid, 'dxwnd_pid': launchers[0]['pid'],
                                'hwnd': hwnd}
        emit()
        report['stage'] = 'foreground window'
        observed = focus_state(drive.enumerate_windows(), hwnd, pid, game)
        if not observed['admitted']:
            if not observed['focused']:
                drive.focus(hwnd)
            deadline = time.monotonic() + drive.TIMING['focus_wait_s']
            while True:
                check()
                observed = focus_state(drive.enumerate_windows(), hwnd, pid, game)
                if observed['admitted'] or time.monotonic() >= deadline:
                    break
                drive.wait_checked(check, drive.TIMING['focus_poll_s'])
        report['focus'] = observed
        emit()
        need(observed['focused'], 'focus did not return in 10 s; game left open, no input')
        need(observed['admitted'], f'focus/geometry unconfirmed: {observed}')
        pointer = drive.NativePointer(hwnd, owner_pid=pid, check=check)
        pointer.check()
        need(pointer.geometry()[2:] == (1024, 768), 'client geometry is not 1024x768')

        def gate(purpose, reverify=None):
            return drive.check_with_recovery(pointer.check, report, emit, purpose,
                                             reverify=reverify)

        def delay(seconds):
            end = time.monotonic() + seconds
            while True:
                try:
                    pointer.check()
                except (OSError, RuntimeError, ValueError):
                    gate('settle-wait')
                    end = time.monotonic() + seconds
                    continue
                if time.monotonic() >= end:
                    return
                time.sleep(min(0.02, end - time.monotonic()))

        def capture(name=None):
            tries = []
            while True:
                try:
                    pointer.check()
                    geometry = pointer.geometry()
                    ox, oy, wdt, hgt = geometry
                    need((wdt, hgt) == (1024, 768), f'unexpected client: {geometry}')
                    image = drive.ImageGrab.grab([ox, oy, ox + wdt, oy + hgt]).convert('RGB')
                    pointer.check()
                    need(pointer.geometry() == geometry, 'client moved during capture')
                    break
                except (OSError, RuntimeError, ValueError) as first:
                    if tries:
                        raise
                    tries.append(str(first))
                    gate(f'capture-{name}' if name else 'capture')
            if name:
                image.save(out / (name + '.png'))
            return image

        def pulse(vk, scan, record):
            gate(f'pulse-{vk:#x}')
            drive.scan_pulse(pointer, vk, scan, record)
            emit()

        loc, sha = drive.REFS['space']
        need(drive.digest(ROOT / loc) == sha, f'space reference changed: {loc}')
        from PIL import Image
        refs = {'space': Image.open(ROOT / loc).convert('RGB')}
        report['stage'] = 'live combat admission'
        emit()
        admit = drive.admit_live_combat(
            capture=capture, sample_hero=lambda: drive.sample_hero(pid),
            mem_snapshot=lambda: memread.read_snapshot(pid),
            modules=lambda: drive._modules(drive._api(), pid),
            emit=emit, game=game, refs=refs, report=report)
        need(admit['hero']['flags'] in (66, 2114), 'combat not admitted; zero keys')
        ilon, server = memread.target_record(memread.read_snapshot(pid), 3)
        need(server['life'] > 0, 'Ilon not alive; zero keys')
        report['ilon'] = {'life': server['life'],
                          'grid': list(ilon.get('grid', ())),
                          'pos': list(ilon.get('pos', ()))}
        report['admit_lives'] = drive.life_map(admit)
        emit()
        report['stage'] = 'pre-attach DR gate'
        emit()
        report['pre_attach_dr'] = drive.require_clean_debug_regs(pid)
        emit()
        report['stage'] = 'observer attach'
        emit()
        (out / 'TOUCHED').write_text(drive.utc() + '\n', encoding='utf-8')
        obs_dir = drive.assert_writable_target(out / 'turn-observer')
        obs_dir.mkdir(exist_ok=False)
        argv = [str(MASKWATCH / 'ObserveMask.exe'), 'game', str(obs_dir), str(pid),
               str(VERIFY / 'points-100.txt'), '180', '0', '3', '1',
               str(MASK_100), str(MAX_CALLS)]
        proc = sp.Popen(argv)
        ready_path = obs_dir / 'ready.json'
        deadline = time.monotonic() + 90
        while not ready_path.is_file():
            need(proc.poll() is None, f'observer exited before READY: {proc.poll()}')
            need(time.monotonic() < deadline, 'observer READY unconfirmed within 90s')
            delay(0.25)
        ready = json.loads(ready_path.read_text(encoding='utf-8'))
        need(ready.get('pid') == pid, f'observer bound the wrong pid: {ready}')
        pointer.check()
        obs['turn-observer'] = proc
        report['turn_observer'] = {'observer_pid': proc.pid, 'ready': ready,
                                   'mask': MASK_100, 'max_calls': MAX_CALLS,
                                   'mode': 'game'}
        emit()
        recheck = drive.sample_hero(pid)
        need(recheck.get('hero') is not None, 'hero lost during attach; zero keys')
        need(recheck['hero']['flags'] in (66, 2114), 'combat lost during attach; zero keys')
        log0 = native_combat_log.read_log(pid=pid, limit=40)
        need(log0.get('status') == 'ok', f'combat log unreadable: {log0}')
        report['log_baseline'] = (log0['messages'][-1]['slot'], log0['messages'][-1]['text']) \
            if log0.get('messages') else None
        emit()
        report['stage'] = 'round driver, up to 4 rounds'
        emit()
        t0 = time.monotonic()
        off_h, off_o, end = 0, 0, t0 + WINDOW_S
        calls, nones, last = [], 0, admit
        rounds, round0 = [], None

        def refresh_calls():
            nonlocal off_h, off_o, calls
            hp, op = obs_dir / 'hits.jsonl', obs_dir / 'output.jsonl'
            hl = hp.read_text(encoding='utf-8').splitlines() if hp.is_file() else []
            ol = op.read_text(encoding='utf-8').splitlines() if op.is_file() else []
            fresh = [json.loads(x) for x in hl[off_h:] if x.strip()]
            off_h, off_o = len(hl), len(ol)
            if fresh:
                all_h = [json.loads(x) for x in hl if x.strip()]
                all_o = [json.loads(x) for x in ol if x.strip()]
                events = {o.get('call_idx'): o.get('event')
                          for o in all_o if o.get('tag') == 'RET_CALC'}
                calls = [{'input': h['input'], 'mask_src': h.get('mask_src'),
                          'life_pre': h.get('life_pre'), 'pool_pre': h.get('pool_pre'),
                          'chain': h.get('chain'),
                          'event': events.get(h.get('call_idx'))}
                         for h in all_h if h.get('tag') == 'CALL_CALC']
                report['calls'] = calls
                tags = {}
                for h in all_h:
                    tags[h.get('tag')] = tags.get(h.get('tag'), 0) + 1
                report['chain_tags'] = tags

        def hero_flags():
            st = drive.sample_hero(pid)
            return None if st.get('hero') is None else st['hero']['flags']

        def wait_flags(want, timeout_s):
            dl = time.monotonic() + timeout_s
            while time.monotonic() < dl:
                if proc.poll() is not None:
                    return None
                f = hero_flags()
                refresh_calls()
                if f in want:
                    return f
                delay(0.5)
            return hero_flags()

        for rnd in range(1, 5):
            if proc.poll() is not None or time.monotonic() >= end:
                break
            f = hero_flags()
            if f is None:
                report['watch_end'] = 'hero sample lost'
                break
            rec = {'round': rnd, 'flags_before': f, 'keys': []}
            if f == 66:
                pulse(0x20, 0x39, report['keys'].setdefault(f'Space-r{rnd}-trigger', {}))
                rec['keys'].append('trigger')
                f = wait_flags((2114,), 20)
                if f != 2114:
                    rec['note'] = f'trigger Space left flags={f}; stop'
                    rounds.append(rec)
                    report['rounds'] = rounds
                    break
            if f == 2114:
                pulse(0x20, 0x39, report['keys'].setdefault(f'Space-r{rnd}-action', {}))
                rec['keys'].append('action')
            else:
                rec['note'] = f'unexpected flags={f}; stop'
                rounds.append(rec)
                report['rounds'] = rounds
                break
            f2 = wait_flags((66, 2114), 40)
            rec['flags_after'] = f2
            rec['lives'] = drive.life_map(drive.sample_hero(pid))
            rec['ncalls'] = len(report.get('calls', []))
            rounds.append(rec)
            report['rounds'] = rounds
            emit()
            if f2 is None:
                report['watch_end'] = 'observer exited mid-round'
                break
        else:
            report['watch_end'] = 'rounds complete'
        if 'watch_end' not in report:
            report['watch_end'] = 'window expired' if time.monotonic() >= end else 'observer exited'
        last = drive.sample_hero(pid)
        if last.get('hero') is None:
            last = admit
        def x87(hexstr):
            raw = bytes.fromhex(hexstr)
            mant = int.from_bytes(raw[:8], 'little')
            exp = int.from_bytes(raw[8:10], 'little') & 0x7FFF
            return mant * (2.0 ** (exp - 0x3FFF - 63))
        try:
            all_h = [json.loads(x) for x in
                     (obs_dir / 'hits.jsonl').read_text(encoding='utf-8').splitlines()
                     if x.strip()]
            report['mod32'] = [
                {'call_idx': h.get('call_idx'), 'ms': h.get('ms'),
                 'st0_mod': h.get('st0_mod'), 'value': x87(h['st0_mod'])}
                for h in all_h if h.get('tag') == 'MOD32_RET' and h.get('st0_mod')]
        except Exception as ex:
            report['mod32_error'] = f'{type(ex).__name__}: {ex}'
        report['post'] = {'flags': last['hero']['flags'],
                          'lives': drive.life_map(last)}
        log1 = native_combat_log.read_log(pid=pid, limit=40)
        base = report['log_baseline']
        msgs = log1.get('messages', [])
        if base is None:
            report['log_new'] = msgs
        else:
            pos = [i for i, m in enumerate(msgs) if (m['slot'], m['text']) == tuple(base)]
            report['log_new'] = msgs[pos[-1] + 1:] if pos else msgs
            report['log_overlap'] = bool(pos)
        slot_after = drive.digest(saves)
        need(slot_after == SLOT1_PIN, f'slot1 changed during session: {slot_after}')
        report['saves_after'] = slot_after
        report['stage'] = 'completed'
        emit()
    except Exception as e:
        report['stage'] = report.get('stage', 'unknown') + ' FAILED'
        report['failure'] = f'{type(e).__name__}: {e}'
        emit()
        raise
    finally:
        try:
            if obs.get('turn-observer') is not None and pid is not None:
                proc = obs['turn-observer']
                if proc.poll() is None:
                    rec = drive.detach_observer_proc(proc, out / 'turn-observer',
                                                     'turn-observer', pid)
                    rec['observer_pid'] = proc.pid
                else:
                    rec = {'exit_code': proc.poll(), 'skipped': 'already exited',
                           'observer_pid': proc.pid,
                           'readback': drive.readback_debug_regs(pid)}
                report.setdefault('observer_detaches', []).append(rec)
                emit()
        finally:
            try:
                monitor.stop()
            except Exception:
                pass
            if registry is not None:
                drive._restore_registry(registry)
            emit()
    print(f"LIVEFORMULA_SESSION_DONE: calls={len(report.get('calls', []))} "
          f"end={report.get('watch_end')} post={report.get('post')}")


if __name__ == '__main__':
    raise SystemExit(main())
