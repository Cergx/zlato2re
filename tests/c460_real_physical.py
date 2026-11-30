"""C460: real-mainloop physical Journey speaker row -> Commander7644 -> Dismiss."""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import tkinter

from tests import c459_physical_reader as drv
import input_play
import placed_session

CHOOSE = {'calls': 0}
_REAL_CHOOSE = placed_session.PlacedSession.choose


def _counted_choose(self, *args, **kwargs):
    CHOOSE['calls'] += 1
    return _REAL_CHOOSE(self, *args, **kwargs)


placed_session.PlacedSession.choose = _counted_choose

DOC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
STATE = drv.STATE
STATE.update({'session': os.environ['ZLATO2RE_EXPECT_SESSION'],
              'baseline': drv.last_input_tick(user32=drv.user32),
              'latched': False,
              'effects': {'delivered': 0, 'refused': 0},
              'events': [], 'actions': [], 'shots': []})
drv.control_gate('c460 preflight')
drv.require_operator_away(what='c460 preflight')

REAL_TK = tkinter.Tk
BUILT = {}


class DriveTk(REAL_TK):
    def mainloop(self, *args, **kwargs):
        self.after(500, lambda: launch(self))
        return REAL_TK.mainloop(self, *args, **kwargs)


def later(widget, ms, fn):
    widget.after(ms, fn)


def fail(root, exc):
    STATE['result'] = 'refused: %s' % exc
    try:
        STATE['events'].append({'label': 'failure', 'error': str(exc)})
    finally:
        root.destroy()


def launch(root):
    try:
        button = drv.find_text(
            root, 'Open earned post-8390 reward journey')
        if button is None:
            raise RuntimeError('launcher not found')
        drv.gate(drv.hwnd_of(root), 'root foreground before launcher')
        drv.pointer_click(button, 'launcher')
        later(root, 700, lambda: panel_step(root))
    except Exception as exc:
        fail(root, exc)


def panel_step(root):
    try:
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        if len(tops) != 1:
            raise RuntimeError('expected one Journey Toplevel')
        panel = tops[0]
        BUILT['panel'] = panel
        drv.gate(drv.hwnd_of(root), 'root foreground before panel handoff')
        panel.lift()
        panel.focus_force()
        panel.update()
        drv.gate(drv.hwnd_of(panel), 'panel foreground')
        BUILT['session'] = panel.test_hooks['session']
        drv.snapshot(BUILT['session'], panel, OUT, 'restored', DOC, DOC)
        combo = [w for w in drv.widgets_all(panel)
                 if w.winfo_class() == 'TCombobox'
                 and any('P540_Turbernian_Commander' in str(value)
                         for value in w.cget('values'))][0]
        BUILT['combo'] = combo
        labels = list(combo.cget('values'))
        targets = [i for i, label in enumerate(labels)
                   if 'P540_Turbernian_Commander' in label]
        if len(targets) != 1:
            raise RuntimeError('Commander row not unique: %r' % labels)
        BUILT['target'] = targets[0]
        drv.pointer_click(combo, 'actor combo')
        later(root, 300, lambda: select_step(root))
    except Exception as exc:
        fail(root, exc)


def select_step(root):
    try:
        panel = BUILT['panel']
        combo = BUILT['combo']
        for _ in range(BUILT['target'] + 1):
            drv.press_key(drv.hwnd_of(panel), 0x28, 'actor down')
        drv.press_key(drv.hwnd_of(panel), 0x0D, 'actor enter')
        panel.update()
        if 'P540_Turbernian_Commander' not in combo.get():
            raise RuntimeError('Commander not selected: %r' % combo.get())
        STATE['events'].append({'label': 'actor-selected',
                                'value': combo.get(),
                                'mapped': bool(combo.winfo_ismapped()),
                                'geometry': [combo.winfo_rootx(),
                                             combo.winfo_rooty(),
                                             combo.winfo_width(),
                                             combo.winfo_height()]})
        drv.pointer_click(drv.find_text(panel, 'Go to selected actor'),
                          'go to commander')
        later(root, 400, lambda: arrival_step(root, 0))
    except Exception as exc:
        fail(root, exc)


def arrival_step(root, count):
    try:
        panel = BUILT['panel']
        session = BUILT['session']
        if session.view is not None:
            if session.view.get('phrase_key') != 7644:
                raise RuntimeError('unexpected page %r'
                                   % session.view.get('phrase_key'))
            keys = list(session.view.get('reply_keys') or ())
            STATE['events'].append({
                'label': 'commander-7644', 'page': 7644,
                'reply_keys': keys,
                'status': panel.journey_status.cget('text'),
                'xy': [session.walker.x, session.walker.y]})
            if keys != [7645, 7646]:
                raise RuntimeError('unexpected replies %r' % keys)
            drv.snapshot(session, panel, OUT, 'commander', DOC, DOC)
            drv.pointer_click(drv.find_exact(panel, 'Dismiss'), 'dismiss')
            later(root, 500, lambda: dismiss_step(root))
            return
        if count > 200:
            raise RuntimeError('arrival timeout: %r'
                               % panel.journey_status.cget('text'))
        later(root, 200, lambda: arrival_step(root, count + 1))
    except Exception as exc:
        fail(root, exc)


def dismiss_step(root):
    try:
        panel = BUILT['panel']
        session = BUILT['session']
        if session.view is not None:
            raise RuntimeError('Dismiss left page %r'
                               % session.view.get('phrase_key'))
        STATE['events'].append({
            'label': 'dismissed',
            'status': panel.journey_status.cget('text'),
            'page': None, 'handler_calls': 0,
            'choose_calls': CHOOSE['calls']})
        if CHOOSE['calls'] != 0:
            raise RuntimeError('reply selection occurred: %d'
                               % CHOOSE['calls'])
        drv.snapshot(session, panel, OUT, 'dismissed', DOC, DOC)
        STATE['result'] = 'admitted'
        finish(root)
    except Exception as exc:
        fail(root, exc)


def finish(root):
    result = {'pid': os.getpid(), 'parent_pid': os.getppid(),
              'argv': sys.argv, 'cwd': os.getcwd(),
              'result': STATE.get('result', 'unfinished'),
              'events': STATE['events'], 'actions': STATE['actions'],
              'shots': STATE['shots'], 'effects': STATE['effects'],
              'choose_calls': CHOOSE['calls'],
              'input_sha256': drv.sha(DOC)}
    with open(os.path.join(OUT, 'physical.json'), 'w',
              encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print(json.dumps({'result': result['result']}))
    root.destroy()


tkinter.Tk = DriveTk
try:
    input_play.main(['--play', 'l1_3', '--resume-checkpoint', DOC])
finally:
    tkinter.Tk = REAL_TK
