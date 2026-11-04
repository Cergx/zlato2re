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

from automation.control_state import (ControlRefused, read_control_state,  # noqa: E402
                                      require_control_ready)
from automation.input_gate import ForegroundRefused, require_foreground  # noqa: E402

VK = {'Left': 0x25, 'Up': 0x26, 'Right': 0x27, 'Down': 0x28, 'q': 0x51}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('mode', choices=('refuse', 'admit'))
    parser.add_argument('--out', default='.', help='directory for gate-<mode>.json')
    args = parser.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    record = {'mode': args.mode, 'keys_requested': 0, 'keys_delivered': 0,
              'refusals': [], 'control': None, 'control_refusal': None,
              'alive_before': None, 'alive_after': None}

    control = read_control_state(ROOT)
    record['control'] = control
    try:
        require_control_ready(control)
    except ControlRefused as exc:
        # No window is created and no key is sent: the refusal is the result.
        record['control_refusal'] = str(exc)
        (out / ('gate-%s.json' % args.mode)).write_text(
            json.dumps(record, indent=1, ensure_ascii=False), encoding='utf-8')
        print(json.dumps(record, ensure_ascii=False)[:400])
        return 0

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
