"""C470: fresh schema32 resume, held Load refusal, reverse Approach and step."""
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

CHECKPOINT, OUT, BAD = sys.argv[1], sys.argv[2], sys.argv[3]
RESULT = {'pid': os.getpid()}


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


def buttons(panel, text):
    return [w for w in widgets(panel) if w.winfo_class() == 'Button'
            and text in w.cget('text')]


def wait(panel, predicate, timeout=180):
    deadline = time.time() + timeout
    while time.time() < deadline:
        panel.update()
        if predicate():
            return True
        time.sleep(0.2)
    return False


def load_path(panel, path):
    entry = [w for w in widgets(panel) if w.winfo_class() == 'Entry'][0]
    entry.delete(0, 'end')
    entry.insert(0, path)
    buttons(panel, 'Load journey')[0].invoke()
    panel.update()


def mainloop(root, *args, **kwargs):
    try:
        launcher = find(root, 'Button', 'Open completed P344 L3_2 journey')
        assert launcher is not None
        launcher.invoke()
        root.update()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'
                 and 'calculated journey' in w.wm_title()][-1]
        panel.update()
        session = panel.test_hooks['session']
        before = hashlib.sha256(open(CHECKPOINT, 'rb').read()).hexdigest()
        RESULT['loaded'] = {
            'level': session.level,
            'target': list(session.target),
            'xy': [session.walker.x, session.walker.y],
            'entry': dict(session.entry_point),
            'committed': dict(session.committed),
            'owner': None if session.hero_owner is None else 'present',
            'scripts': dict(session.script_owners),
            'requests': list(session.quest_requests),
            'context': getattr(session, 'reentry_context', None),
            'armed': bool(getattr(session, 'reentry_context_armed', False)),
            'page': None if session.view is None else session.view['phrase_key']}
        held = {'level': session.level, 'target': list(session.target),
                'xy': [session.walker.x, session.walker.y],
                'committed': dict(session.committed),
                'entry': dict(session.entry_point)}
        load_path(panel, BAD)
        RESULT['bad_status'] = panel.journey_status.cget('text')
        assert 'schema32' in RESULT['bad_status']
        assert session.level == held['level']
        assert list(session.target) == held['target']
        assert [session.walker.x, session.walker.y] == held['xy']
        assert dict(session.committed) == held['committed']
        assert dict(session.entry_point) == held['entry']
        load_path(panel, CHECKPOINT)
        assert session.level == 'l3_2'
        assert [session.walker.x, session.walker.y] == held['xy']

        pick(find_combo(panel, 'tg_exit_L3_1.scr'), 'tg_exit_L3_1.scr')
        buttons(panel, 'Take selected exit')[0].invoke()
        panel.update()
        assert 'use Approach' in panel.journey_status.cget('text')
        buttons(panel, 'Approach selected exit')[0].invoke()
        assert wait(panel, lambda: session.level == 'l3_1', 240), (
            panel.journey_status.cget('text'))
        RESULT['arrived'] = {
            'level': session.level,
            'entry': dict(session.entry_point),
            'xy': [session.walker.x, session.walker.y],
            'committed': dict(session.committed),
            'page': None if session.view is None else session.view['phrase_key']}
        before_xy = [session.walker.x, session.walker.y]
        buttons(panel, 'Step left')[0].invoke()
        panel.update()
        assert [session.walker.x, session.walker.y] != before_xy
        RESULT['step'] = {'xy': [session.walker.x, session.walker.y],
                          'committed': dict(session.committed)}
        RESULT['no_dialogue'] = session.view is None
        RESULT['document_unchanged'] = (
            hashlib.sha256(open(CHECKPOINT, 'rb').read()).hexdigest() == before)
        RESULT['held_controls'] = {'bad': RESULT['bad_status'],
                                   'valid_restored': True}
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
