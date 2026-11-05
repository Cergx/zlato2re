"""The retained input consumer: Tk window + the project's two safety boundaries.

This is the tool a real-input experiment uses, promoted out of a run directory so
the next experiment reuses it instead of copying it (the C150 reviews repeatedly
found run-local copies drifting).

Every press goes through `automation.input_gate.require_foreground`, and the run
refuses to start unless `automation.control_state.require_control_ready` admits
the operator's STOP/owner records. Both refusals are proven by the ABSENCE of
input: the counters in the written JSON record requests and deliveries separately.

    python tools/viewer_input_consumer.py refuse   # not foreground -> 0 delivered
    python tools/viewer_input_consumer.py admit    # admitted -> keys delivered

`--out DIR` writes `gate-<mode>.json`; the default is the current directory.
`viewer` additionally drives the REAL replay viewer and captures two frames of the
same run; `--intervene` proves the terminal latch. See docs/INPUT_SAFETY.md.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import sys
import tkinter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.control_state import (CONTROL_DIR, ControlRefused,  # noqa: E402
                                      control_dir, read_control_state,
                                      require_control_ready)
from automation.input_gate import (ForegroundRefused, last_input_tick,  # noqa: E402
                                   require_foreground, require_no_new_input)

VK = {'Left': 0x25, 'Up': 0x26, 'Right': 0x27, 'Down': 0x28, 'q': 0x51}



def _read_mode():
    """The workflow's own mode facts, read rather than assumed."""
    try:
        status = json.loads(
            (ROOT / 'reviews' / 'workflow-status.json').read_text(encoding='utf-8'))
    except Exception as exc:                       # noqa: BLE001
        return {'error': str(exc)}
    return {'active_cycle': status.get('active_cycle'),
            'decision': status.get('decision'),
            'revision': status.get('revision')}


def _run_viewer(out, record, intervene=False, require=None):
    """Drive the REAL replay viewer through both boundaries.

    Differences from the blank-window modes, and the reason this mode exists:
    the target is `input_play`'s own Tk window, the control records are re-read
    before EVERY press (a STOP raised mid-run stops the run), and a refusal
    latches terminally — nothing is delivered after it.
    """
    replay = ROOT / 'replay'
    if str(replay) not in sys.path:
        sys.path.insert(0, str(replay))
    import input_play

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    user32.GetForegroundWindow.restype = ctypes.c_void_p
    vk = {'Left': 0x25, 'Up': 0x26, 'Right': 0x27, 'Down': 0x28,
          'p': 0x50, '1': 0x31, '2': 0x32, 'q': 0x51, 'Escape': 0x1B}

    old_mainloop = tkinter.Tk.mainloop
    record.update({'keys_requested': 0, 'keys_delivered': 0, 'refusals': [],
                   'control_rereads': 0, 'latched': False, 'positions': []})

    def run_mainloop(root, *a, **kw):
        root.geometry('+12+12')
        root.update()
        hwnd = (int(root.wm_frame(), 16) if isinstance(root.wm_frame(), str)
                else int(root.wm_frame()))
        pid = os.getpid()
        record['hwnd'] = hwnd
        record['pid'] = pid
        # The attended-session baseline: any later desktop input stops the run.
        # Fail closed: an unreadable last-input timestamp means the
        # intervention check cannot run, so the run must not start.
        baseline_input = [last_input_tick(user32=user32)]
        record['input_baseline'] = baseline_input[0]
        record['mode'] = _read_mode()
        record['owner_tid'] = int(user32.GetWindowThreadProcessId(
            ctypes.c_void_p(hwnd), ctypes.byref(ctypes.c_ulong())))
        latched = [False]

        def position():
            for obj in __import__('gc').get_objects():
                try:
                    if (type(obj).__name__ == 'Player' and hasattr(obj, 'step')
                            and hasattr(obj, 'x') and hasattr(obj, 'y')):
                        return [obj.x, obj.y]
                except Exception:
                    continue
            return None

        def press(keysym, label):
            if latched[0]:
                record['refusals'].append('suppressed after latch: %s' % label)
                return False
            # Per-action control reread: a STOP written mid-run wins immediately.
            state = read_control_state(ROOT)
            record['control_rereads'] += 1
            try:
                require_control_ready(state, **(require or {}))
            except ControlRefused as exc:
                record['refusals'].append('%s: %s' % (label, exc))
                latched[0] = True
                record['latched'] = True
                return False
            record['keys_requested'] += 1
            try:
                if baseline_input is not None:
                    require_no_new_input(baseline_input[0], what=label,
                                         user32=user32)
                require_foreground(hwnd, pid, what=label, user32=user32,
                                   owner_tid=record['owner_tid'],
                                   title_prefix='zlato2re port viewer')
            except ForegroundRefused as exc:
                record['refusals'].append('%s: %s' % (label, exc))
                latched[0] = True
                record['latched'] = True
                return False
            user32.keybd_event(vk[keysym], 0, 0, 0)
            user32.keybd_event(vk[keysym], 0, 2, 0)
            root.update()
            record['keys_delivered'] += 1
            if baseline_input is not None:
                try:
                    baseline_input[0] = last_input_tick(user32=user32)
                except Exception:
                    pass
            return True

        def shot(tag):
            """Grab the real window: the exit/movement proof is visual too."""
            try:
                from PIL import ImageGrab

                x = root.winfo_rootx()
                y = root.winfo_rooty()
                w = root.winfo_width()
                h = root.winfo_height()
                name = 'viewer-%s.png' % tag
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(out / name)
                record.setdefault('screenshots', []).append(
                    {'tag': tag, 'file': name, 'size': [w, h]})
                return True
            except Exception as exc:                # noqa: BLE001
                record.setdefault('screenshot_errors', []).append(
                    '%s: %s' % (tag, exc))
                return False

        def steps():
            record['positions'].append({'tag': 'initial', 'xy': position()})
            shot('before')
            press('Right', 'key Right')
            press('Right', 'key Right')
            if intervene:
                # Mid-run intervention: another window takes the foreground. The
                # next press must refuse, latch, and suppress everything after it.
                other = tkinter.Toplevel(root)
                other.title('viewer-input-consumer-intervention')
                other.geometry('+420+420')
                tkinter.Label(other, text='intervention').pack()
                other.update()
                other_hwnd = (int(other.wm_frame(), 16)
                              if isinstance(other.wm_frame(), str)
                              else int(other.wm_frame()))
                user32.SetForegroundWindow(ctypes.c_void_p(other_hwnd))
                other.update()
                record['intervened'] = True
                record['foreground_after_intervention'] = int(
                    user32.GetForegroundWindow() or 0)
            press('Up', 'key Up')
            if intervene and record.get('restore_foreground'):
                # Eligibility RETURNS: our window is foreground again with the
                # right owner. The latch must still suppress everything.
                user32.SetForegroundWindow(ctypes.c_void_p(hwnd))
                root.update()
                record['eligible_again'] = bool(
                    int(user32.GetForegroundWindow() or 0) == hwnd)
                press('Down', 'key Down (after eligibility returned)')
            record['positions'].append({'tag': 'after_short_walk', 'xy': position()})
            shot('after_walk')
            press('q', 'key q')
            try:
                alive = bool(root.winfo_exists())
            except Exception:
                alive = False
            record['alive_before'] = True
            record['alive_after'] = alive
            (out / 'gate-viewer.json').write_text(
                json.dumps(record, indent=1, ensure_ascii=False), encoding='utf-8')
            try:
                root.destroy()
            except Exception:
                pass

        root.after(800, steps)
        return old_mainloop(root, *a, **kw)

    tkinter.Tk.mainloop = run_mainloop
    try:
        input_play.main(['--play', 'l93_4', '--scale', '2'])
        record['viewer_returned'] = True
    except SystemExit:
        record['viewer_returned'] = True
    finally:
        tkinter.Tk.mainloop = old_mainloop
        (out / 'gate-viewer.json').write_text(
            json.dumps(record, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps({k: record.get(k) for k in ('mode', 'keys_requested',
                                                 'keys_delivered', 'refusals',
                                                 'latched', 'control_rereads')},
                     ensure_ascii=False)[:500])
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('mode', choices=('refuse', 'admit', 'viewer'))
    parser.add_argument('--out', default='.', help='directory for gate-<mode>.json')
    parser.add_argument('--control-root', default=None,
                        help='read the control records from this project-local '
                             'project root (its runs\opencode-control) instead of '
                             'the live one: offline fixtures')
    parser.add_argument('--require-environment', default=None,
                        help='refuse unless the owner record names this environment')
    parser.add_argument('--require-session', default=None,
                        help='refuse unless the owner record names this session')
    parser.add_argument('--restore-foreground', action='store_true',
                        help='with --intervene: restore our window, then press again')
    parser.add_argument('--intervene', action='store_true',
                        help='viewer mode: steal the foreground after two presses, '
                             'then assert the terminal latch')
    args = parser.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    record = {'mode': args.mode, 'keys_requested': 0, 'keys_delivered': 0,
              'refusals': [], 'control': None, 'control_refusal': None,
              'alive_before': None, 'alive_after': None}

    control_root = ROOT
    if args.control_root is not None:
        candidate = Path(args.control_root).resolve()
        live = control_dir(ROOT).resolve()
        if control_dir(candidate) == live:
            print('refusing --control-root: the live control directory cannot be '
                  'substituted', file=sys.stderr)
            return 2
        try:
            candidate.relative_to(ROOT.resolve())
        except ValueError:
            print('refusing --control-root: must stay inside the project root',
                  file=sys.stderr)
            return 2
        control_root = candidate

    control = read_control_state(control_root)
    record['control_root'] = str(control_root)
    record['control'] = control
    require = {'environment': args.require_environment,
               'session': args.require_session}
    record['required'] = require
    try:
        require_control_ready(control, **require)
    except ControlRefused as exc:
        # No window is created and no key is sent: the refusal is the result.
        record['control_refusal'] = str(exc)
        (out / ('gate-%s.json' % args.mode)).write_text(
            json.dumps(record, indent=1, ensure_ascii=False), encoding='utf-8')
        print(json.dumps(record, ensure_ascii=False)[:400])
        return 0

    if args.mode == 'viewer':
        missing = [name for name, value in require.items() if value is None]
        if missing:
            record['control_refusal'] = (
                'viewer mode requires an explicit owner pin: %s'
                % ', '.join('--require-' + name for name in missing))
            (out / 'gate-viewer.json').write_text(
                json.dumps(record, indent=1, ensure_ascii=False),
                encoding='utf-8')
            print(json.dumps(record, ensure_ascii=False)[:300])
            return 2
        record['restore_foreground'] = bool(args.restore_foreground)
        return _run_viewer(out, record, intervene=args.intervene,
                           require=require)

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    user32.GetForegroundWindow.restype = ctypes.c_void_p

    root = tkinter.Tk()
    root.title('viewer-input-consumer-%s' % args.mode)
    root.geometry('+40+40')
    tkinter.Label(root, text='input consumer', width=40).pack()
    root.update()
    hwnd = int(root.wm_frame(), 16) if isinstance(root.wm_frame(), str) else int(root.wm_frame())
    pid = os.getpid()
    record['hwnd'] = hwnd
    record['pid'] = pid

    def deliver(keysym):
        record['keys_requested'] += 1
        try:
            require_foreground(hwnd, pid, what='key %s' % keysym, user32=user32)
        except ForegroundRefused as exc:
            record['refusals'].append(str(exc))
            return False
        user32.keybd_event(VK[keysym], 0, 0, 0)
        user32.keybd_event(VK[keysym], 0, 2, 0)
        record['keys_delivered'] += 1
        return True

    if args.mode == 'refuse':
        other = tkinter.Toplevel(root)
        other.title('viewer-input-consumer-other')
        other.geometry('+400+400')
        tkinter.Label(other, text='other').pack()
        other.update()
        other_hwnd = (int(other.wm_frame(), 16)
                      if isinstance(other.wm_frame(), str) else int(other.wm_frame()))
        user32.SetForegroundWindow(ctypes.c_void_p(other_hwnd))
        other.update()
        record['foreground_hwnd'] = int(user32.GetForegroundWindow() or 0)
        for key in ('Right', 'Right', 'q'):
            deliver(key)
        record['refused_while_other_foreground'] = len(record['refusals'])
        user32.SetForegroundWindow(ctypes.c_void_p(hwnd))
        root.update()
        try:
            require_foreground(hwnd, pid + 1, what='wrong owner', user32=user32)
            record['owner_branch'] = 'ADMITTED (unexpected)'
        except ForegroundRefused as exc:
            record['owner_branch'] = 'refused: %s' % exc
        try:
            require_foreground(hwnd, pid, what='own window', user32=user32)
            record['owner_branch_own'] = 'admitted'
        except ForegroundRefused as exc:
            record['owner_branch_own'] = 'refused: %s' % exc
        record['alive_before'] = bool(root.winfo_exists())
        other.destroy()
        root.destroy()
        record['alive_after'] = False
    else:
        root.lift()
        root.attributes('-topmost', True)
        root.update()
        root.attributes('-topmost', False)
        user32.SetForegroundWindow(ctypes.c_void_p(hwnd))
        root.update()
        for key in ('Right', 'Right', 'Up', 'q'):
            deliver(key)
            root.update()
        record['alive_before'] = bool(root.winfo_exists())
        root.destroy()
        record['alive_after'] = False

    (out / ('gate-%s.json' % args.mode)).write_text(
        json.dumps(record, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps({k: record[k] for k in ('mode', 'keys_requested',
                                             'keys_delivered', 'refusals')},
                     ensure_ascii=False)[:400])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
