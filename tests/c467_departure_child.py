"""C467: resumed composed P333 Journey departs L3_3 after 4649."""
import hashlib
import json
import os
import sys
import time
import tkinter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import input_play
from automation.control_state import read_control_state, require_control_ready
from automation.input_gate import last_input_tick

require_control_ready(read_control_state(ROOT), environment='OMP',
                      session=os.environ.get('ZLATO2RE_EXPECT_SESSION'))
import ctypes
_idle = (int(ctypes.WinDLL('kernel32').GetTickCount())
         - int(last_input_tick())) & 0xFFFFFFFF
if _idle < 120000 and os.environ.get('ZLATO2RE_TK_IDLE_BYPASS') != '1':
    raise SystemExit('operator activity latched (idle %.1fs)' % (_idle / 1000.0))

CHECKPOINT, OUT = sys.argv[1], sys.argv[2]
RESULT = {}


def widgets(widget):
    found = [widget]
    for child in widget.winfo_children():
        found.extend(widgets(child))
    return found


def find(widget, cls, needle):
    for child in widgets(widget):
        if child.winfo_class() == cls:
            try:
                if needle in child.cget('text'):
                    return child
            except Exception:
                pass
    return None


def find_combo(widget, needle):
    for child in widgets(widget):
        if child.winfo_class() == 'TCombobox':
            try:
                if any(needle in str(v) for v in child.cget('values')):
                    return child
            except Exception:
                pass
    return None


def pick(combo, needle):
    values = [str(v) for v in combo.cget('values')]
    combo.current([i for i, v in enumerate(values) if needle in v][0])
    combo.event_generate('<<ComboboxSelected>>')


def wait(panel, predicate, timeout=120):
    deadline = time.time() + timeout
    while time.time() < deadline:
        panel.update()
        if predicate():
            return True
        time.sleep(0.2)
    return False


def mainloop(root, *args, **kwargs):
    try:
        launcher = find(root, 'Button', 'Open earned L3_3 P333 journey')
        assert launcher is not None
        launcher.invoke()
        root.update()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'
                 and 'calculated journey' in w.wm_title()][-1]
        panel.update()
        session = panel.test_hooks['session']
        before = hashlib.sha256(open(CHECKPOINT, 'rb').read()).hexdigest()
        RESULT['loaded'] = {'page': None, 'xy': [session.walker.x,
                                                 session.walker.y],
                            'committed': dict(session.committed)}
        find(panel, 'Button', 'Open / nearest speaker').invoke()
        assert wait(panel, lambda: session.view is not None)
        assert session.view['phrase_key'] == 4648
        buttons = [w for w in widgets(panel) if w.winfo_class() == 'Button'
                   and w.cget('text').startswith(('1.', '2.'))]
        buttons[0].invoke()
        panel.update()
        assert session.view is None
        RESULT['after_4649'] = {'committed': dict(session.committed),
                                'last_reply': session.last_reply}

        exits = find_combo(panel, 'tg_exit_L3_1.scr')
        pick(exits, 'tg_exit_L3_1.scr')
        RESULT['stage'] = 'combo'
        take = [w for w in widgets(panel) if w.winfo_class() == 'Button'
                and w.cget('text') == 'Take selected exit'][0]
        take.invoke()
        panel.update()
        assert session.level == 'l3_3'
        assert 'use Approach' in panel.journey_status.cget('text')
        RESULT['take_refused'] = panel.journey_status.cget('text')

        RESULT['stage'] = 'take'
        approach = [w for w in widgets(panel) if w.winfo_class() == 'Button'
                    and 'Approach selected exit' in w.cget('text')][0]
        real_point = session.exit_point

        def fault(*args, **kwargs):
            raise RuntimeError('C467 arrival mask read refused')

        session.exit_point = fault
        approach.invoke()
        assert wait(panel, lambda: 'arrival mask read refused'
                    in panel.journey_status.cget('text'), 240)
        RESULT['fault'] = {'level': session.level,
                           'xy': [session.walker.x, session.walker.y],
                           'committed': dict(session.committed)}
        session.exit_point = real_point
        approach.invoke()
        assert wait(panel, lambda: session.level == 'l3_1', 240)
        RESULT['arrived'] = {
            'level': session.level,
            'entry': dict(session.entry_point),
            'xy': [session.walker.x, session.walker.y],
            'committed': dict(session.committed),
            'page': None if session.view is None else session.view['phrase_key']}
        RESULT['stage'] = 'arrived'
        step = [w for w in widgets(panel) if w.winfo_class() == 'Button'
                and w.cget('text') == 'Step left'][0]
        prev = [session.walker.x, session.walker.y]
        step.invoke()
        panel.update()
        assert [session.walker.x, session.walker.y] != prev
        RESULT['step'] = {'xy': [session.walker.x, session.walker.y],
                          'committed': dict(session.committed)}
        RESULT['document_unchanged'] = (
            hashlib.sha256(open(CHECKPOINT, 'rb').read()).hexdigest() == before)
        RESULT['result'] = 'admitted'
    except Exception as exc:
        RESULT['error'] = '%s: %s' % (type(exc).__name__, exc)
    finally:
        with open(OUT, 'w', encoding='utf-8') as stream:
            json.dump(RESULT, stream, ensure_ascii=False, indent=2)
        for window in list(root.winfo_children()):
            if window.winfo_class() == 'Toplevel':
                window.destroy()
        root.destroy()


real = tkinter.Tk.mainloop
tkinter.Tk.mainloop = mainloop
try:
    input_play.main(['--play', 'l1_3', '--resume-checkpoint', CHECKPOINT])
finally:
    tkinter.Tk.mainloop = real
