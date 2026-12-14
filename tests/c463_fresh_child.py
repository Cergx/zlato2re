"""C463 fresh OS child: load earned schema28, open 4648, choose 4649 once."""
import hashlib
import json
import os
import sys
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
_k32 = ctypes.WinDLL('kernel32')
_idle = (int(_k32.GetTickCount()) - int(last_input_tick())) & 0xFFFFFFFF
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


def mainloop(root, *args, **kwargs):
    try:
        launcher = find(root, 'Button', 'Open earned L3_3 P333 journey')
        assert launcher is not None, 'schema28 launcher missing'
        launcher.invoke()
        root.update()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'
                 and 'calculated journey' in w.wm_title()][-1]
        panel.update()
        session = panel.test_hooks['session']
        before = hashlib.sha256(open(CHECKPOINT, 'rb').read()).hexdigest()
        RESULT['pid'] = os.getpid()
        RESULT['loaded'] = {
            'level': session.level, 'page': None if session.view is None
            else session.view['phrase_key'],
            'xy': [session.walker.x, session.walker.y],
            'identity': session.identity()}
        open_button = find(panel, 'Button', 'Open / nearest speaker')
        open_button.invoke()
        root.update()
        assert session.view is not None, 'page4648 did not open'
        RESULT['opened'] = {'page': session.view['phrase_key'],
                            'keys': list(session.view.get('selectable_keys') or ())}
        buttons = [w for w in widgets(panel)
                   if w.winfo_class() == 'Button'
                   and w.cget('text').startswith(('1.', '2.'))]
        buttons[0].invoke()
        panel.update()
        RESULT['closed'] = {
            'page': None if session.view is None else session.view['phrase_key'],
            'last_reply': session.last_reply,
            'committed': dict(session.committed or {}),
            'closed_view': session.closed_view}
        relation = 'set-tribes-relation' in json.dumps(
            session.closed_view, ensure_ascii=False)
        RESULT['relation_records'] = 1 if relation else 0
        RESULT['document_sha256'] = hashlib.sha256(
            open(CHECKPOINT, 'rb').read()).hexdigest()
        RESULT['document_unchanged'] = RESULT['document_sha256'] == before
        RESULT['status'] = panel.journey_status.cget('text')
        assert session.view is None
        assert relation
    except Exception as exc:
        RESULT['error'] = '%s: %s' % (type(exc).__name__, exc)
    finally:
        with open(OUT, 'w', encoding='utf-8') as stream:
            json.dump(RESULT, stream, ensure_ascii=False, indent=2)
        for window in list(root.winfo_children()):
            if window.winfo_class() == 'Toplevel':
                window.destroy()
        root.destroy()


real_mainloop = tkinter.Tk.mainloop
tkinter.Tk.mainloop = mainloop
try:
    input_play.main(['--play', 'l1_3', '--resume-checkpoint', CHECKPOINT])
finally:
    tkinter.Tk.mainloop = real_mainloop
