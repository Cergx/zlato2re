"""C469: fresh Journey resumes schema31 and completes the durable P344 repeat."""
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

CHECKPOINT, OUT, BAD, OLD30 = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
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


def load_path(panel, path):
    entry = [w for w in widgets(panel) if w.winfo_class() == 'Entry'][0]
    entry.delete(0, 'end')
    entry.insert(0, path)
    buttons(panel, 'Load journey')[0].invoke()
    panel.update()


def wait(panel, predicate, timeout=180):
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
        RESULT['loaded'] = {
            'page': None if session.view is None else session.view['phrase_key'],
            'xy': [session.walker.x, session.walker.y],
            'entry': dict(session.entry_point),
            'committed': dict(session.committed),
            'context': dict(getattr(session, 'reentry_context', None) or {}),
            'armed': bool(getattr(session, 'reentry_context_armed', False))}

        held = {'level': session.level, 'xy': [session.walker.x,
                                               session.walker.y],
                'context': dict(getattr(session, 'reentry_context', None) or {}),
                'armed': bool(getattr(session, 'reentry_context_armed', False))}
        load_path(panel, BAD)
        RESULT['bad_status'] = panel.journey_status.cget('text')
        assert 'exact earned P344 context' in RESULT['bad_status']
        assert session.level == held['level']
        assert [session.walker.x, session.walker.y] == held['xy']
        assert dict(getattr(session, 'reentry_context', None) or {}) == held['context']
        assert bool(getattr(session, 'reentry_context_armed', False)) == held['armed']
        load_path(panel, OLD30)
        assert session.level == 'l3_3'
        assert getattr(session, 'reentry_context', None) is None
        assert not getattr(session, 'reentry_context_armed', False)
        load_path(panel, CHECKPOINT)
        assert dict(getattr(session, 'reentry_context', None) or {}) == held['context']
        assert bool(getattr(session, 'reentry_context_armed', False)) is True
        RESULT['held_controls'] = {'bad': RESULT['bad_status'],
                                   'scalar_only_cleared': True,
                                   'valid_restored': True}

        find(panel, 'Button', 'Open / nearest speaker').invoke()
        assert wait(panel, lambda: session.view is not None)
        assert session.view['phrase_key'] == 4648
        buttons(panel, '1.')[0].invoke()
        panel.update()
        assert session.view is None and session.last_reply == 4649
        RESULT['after_4649'] = {'committed': dict(session.committed),
                                'last_reply': session.last_reply,
                                'context': dict(getattr(session, 'reentry_context', None) or {}),
                                'armed': bool(getattr(session, 'reentry_context_armed', False))}

        pick(find_combo(panel, 'tg_exit_L3_1.scr'), 'tg_exit_L3_1.scr')
        buttons(panel, 'Take selected exit')[0].invoke()
        panel.update()
        assert 'use Approach' in panel.journey_status.cget('text')
        buttons(panel, 'Approach selected exit')[0].invoke()
        assert wait(panel, lambda: session.level == 'l3_1', 240)
        RESULT['l31'] = {'entry': dict(session.entry_point),
                         'xy': [session.walker.x, session.walker.y],
                         'committed': dict(session.committed)}

        pick(find_combo(panel, 'tg_exit_L3_2.scr'), 'tg_exit_L3_2.scr')
        buttons(panel, 'Approach selected exit')[0].invoke()
        assert wait(panel, lambda: session.level == 'l3_2', 240)
        RESULT['l32'] = {'entry': dict(session.entry_point),
                         'xy': [session.walker.x, session.walker.y],
                         'committed': dict(session.committed)}

        RESULT['stage'] = 'l32'
        actor = find_combo(panel, 'P344_Marvian_Podstrekatel')
        pick(actor, 'P344_Marvian_Podstrekatel')
        buttons(panel, 'Go to selected actor')[0].invoke()
        wait(panel, lambda: session.view is not None
             or (session.walker.x // 32 == 110
                 and session.walker.y // 32 == 85), 120)
        RESULT['stage'] = 'go'
        if session.view is None:
            buttons(panel, 'Open / nearest speaker')[0].invoke()
        RESULT['stage'] = 'open'
        assert wait(panel, lambda: session.view is not None, 120), panel.journey_status.cget('text')
        RESULT['repeat_offer'] = {'page': session.view['phrase_key'],
                                  'keys': list(session.view['selectable_keys']),
                                  'context': dict(getattr(session, 'reentry_context', None) or {}),
                                  'armed': bool(getattr(session, 'reentry_context_armed', False))}
        assert session.view['phrase_key'] == 4714
        assert list(session.view['selectable_keys']) == [4456]
        # Refusal check writes to a child-owned temp path: the shared
        # retained closed-save.journey must never be deleted here, or
        # a crash before the real save below strands every consumer.
        open_save_path = os.path.join(ROOT, 'runs', 'iteration2616-c470',
                                      'closed-save-refusal.journey')
        if os.path.exists(open_save_path):
            os.remove(open_save_path)
        entry_path = [w for w in widgets(panel)
                      if w.winfo_class() == 'Entry'][0]
        entry_path.delete(0, 'end')
        entry_path.insert(0, open_save_path)
        buttons(panel, 'Save journey')[0].invoke()
        panel.update()
        RESULT['open_save'] = {
            'status': panel.journey_status.cget('text'),
            'exists': os.path.exists(open_save_path)}
        assert 'cannot save while a page is open' in RESULT['open_save']['status']
        assert not RESULT['open_save']['exists']
        buttons(panel, '1.')[0].invoke()
        assert wait(panel, lambda: session.committed.get('podstrekatel_povtor') == 4.0, 120)
        panel.update()
        RESULT['closed'] = {'page': None if session.view is None else session.view['phrase_key'],
                            'last_reply': session.last_reply,
                            'committed': dict(session.committed),
                            'context': getattr(session, 'reentry_context', None),
                            'armed': bool(getattr(session, 'reentry_context_armed', False))}
        saved_path = os.path.join(ROOT, 'runs', 'iteration2616-c470',
                                  'closed-save.journey')
        save_path = os.path.join(ROOT, 'runs', 'iteration2616-c470',
                                 'closed-save.tmp.journey')
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        if os.path.exists(save_path):
            os.remove(save_path)
        entry_path = [w for w in widgets(panel)
                      if w.winfo_class() == 'Entry'][0]
        entry_path.delete(0, 'end')
        entry_path.insert(0, save_path)
        buttons(panel, 'Save journey')[0].invoke()
        panel.update()
        tmp_saved = os.path.exists(save_path)
        if tmp_saved:
            os.replace(save_path, saved_path)
        RESULT['closed_save'] = {
            'status': panel.journey_status.cget('text'),
            'exists': os.path.exists(saved_path),
            'tmp_saved': tmp_saved,
            'level': session.level,
            'xy': [session.walker.x, session.walker.y],
            'entry': dict(session.entry_point),
            'committed': dict(session.committed),
            'page': None if session.view is None else session.view['phrase_key'],
            'context': getattr(session, 'reentry_context', None),
            'armed': bool(getattr(session, 'reentry_context_armed', False)),
            'profile': session._checkpoint_profile()}
        RESULT['document_unchanged'] = (
            hashlib.sha256(open(CHECKPOINT, 'rb').read()).hexdigest() == before)
        RESULT['result'] = 'admitted'
    except Exception as exc:
        import traceback
        RESULT['error'] = '%s: %s' % (type(exc).__name__, exc)
        RESULT['traceback'] = traceback.format_exc()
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
