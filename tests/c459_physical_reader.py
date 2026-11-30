"""C459: real gated Win32 pointer/key input for the post-terminal Tk consumer."""
import ctypes
import ctypes.wintypes as W
import hashlib
import json
import os
import sys
import time
import tkinter

from PIL import ImageGrab

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.control_state import read_control_state, require_control_ready
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass
from automation.host_paths import resolve_host_path
from automation.input_gate import (last_input_tick, require_foreground,
                                   require_no_new_input)
import input_play

user32 = ctypes.WinDLL('user32', use_last_error=True)
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
kernel32.GetTickCount.restype = W.DWORD

STATE = {'baseline': 0, 'events': [], 'shots': [], 'actions': [],
         'effects': {'delivered': 0, 'refused': 0}}


def gate(hwnd, what):
    try:
        require_foreground(int(hwnd), os.getpid(), what=what, user32=user32)
        require_no_new_input(STATE['baseline'], what=what, user32=user32)
    except Exception:
        STATE['effects']['refused'] += 1
        raise
    return True


def require_operator_away(minimum_ms=120000, what='physical run preflight'):
    tick = last_input_tick(user32=user32)
    idle = (int(kernel32.GetTickCount()) - int(tick)) & 0xFFFFFFFF
    if idle < minimum_ms:
        raise RuntimeError('%s: operator activity latched (idle %.1fs)'
                           % (what, idle / 1000.0))
    return idle


def mark_input():
    STATE['baseline'] = last_input_tick(user32=user32)
    STATE['effects']['delivered'] += 1


def hwnd_of(widget):
    return user32.GetAncestor(int(widget.winfo_id()), 2)


def widgets_all(widget):
    result = [widget]
    for child in widget.winfo_children():
        result.extend(widgets_all(child))
    return result


def find_text(widget, text):
    for child in widget.winfo_children():
        try:
            if text in child.cget('text'):
                return child
        except (tkinter.TclError, TypeError):
            pass
        found = find_text(child, text)
        if found is not None:
            return found
    return None


def pointer_click(widget, what):
    widget.update_idletasks()
    widget.update()
    x = widget.winfo_rootx() + widget.winfo_width() // 2
    y = widget.winfo_rooty() + widget.winfo_height() // 2
    hit = widget.winfo_containing(x, y)
    if hit is None or not (str(hit) == str(widget)
                           or str(hit).startswith(str(widget) + '.')):
        raise RuntimeError('%s: widget-centred point resolves to %r' % (what, hit))
    hwnd = hwnd_of(widget)
    gate(hwnd, what)
    user32.SetCursorPos(x, y)
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    user32.mouse_event(0x0004, 0, 0, 0, 0)
    mark_input()
    STATE['actions'].append(['pointer', what, [x, y]])


def type_path(widget, text, what):
    widget.update()
    pointer_click(widget, what + ' focus')
    widget.update()
    if widget.focus_get() is not widget:
        raise RuntimeError('%s: Entry did not take pointer focus' % what)
    hwnd = hwnd_of(widget)
    gate(hwnd, what)
    user32.keybd_event(0x11, 0, 0, 0)
    user32.keybd_event(0x41, 0, 0, 0)
    user32.keybd_event(0x41, 0, 2, 0)
    user32.keybd_event(0x11, 0, 2, 0)
    user32.keybd_event(0x08, 0, 0, 0)
    user32.keybd_event(0x08, 0, 2, 0)
    mark_input()
    for char in text:
        gate(hwnd, what)
        vk = user32.VkKeyScanW(ord(char))
        code = vk & 0xFF
        shift = bool((vk >> 8) & 1)
        if shift:
            user32.keybd_event(0x10, 0, 0, 0)
        user32.keybd_event(code, 0, 0, 0)
        user32.keybd_event(code, 0, 2, 0)
        if shift:
            user32.keybd_event(0x10, 0, 2, 0)
        mark_input()
    widget.update()
    STATE['actions'].append(['type', what, text])


def sha(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def snapshot(session, panel, out_dir, label, document, bad):
    import io
    buf = io.StringIO()
    session.print_inspect(buf)
    shot = os.path.join(out_dir, label + '.png')
    gate(hwnd_of(panel), 'screenshot ' + label)
    ImageGrab.grab(bbox=(panel.winfo_rootx(), panel.winfo_rooty(),
                         panel.winfo_rootx() + panel.winfo_width(),
                         panel.winfo_rooty() + panel.winfo_height())).save(shot)
    entry = [w.get() for w in panel.winfo_children()
             if w.winfo_class() == 'Entry']
    STATE['events'].append({
        'label': label, 'session': json.loads(buf.getvalue()),
        'status': panel.journey_status.cget('text'), 'entries': entry,
        'png_sha256': sha(shot), 'document_sha256': sha(document),
        'bad_sha256': sha(bad)})
    STATE['shots'].append(label)


def main():
    document, bad, out_dir, output = sys.argv[1:5]
    os.makedirs(out_dir, exist_ok=True)
    expected_session = os.environ.get('ZLATO2RE_EXPECT_SESSION')
    if not expected_session:
        raise RuntimeError('ZLATO2RE_EXPECT_SESSION is required')
    require_control_ready(read_control_state(ROOT), environment='OMP',
                          session=expected_session)
    STATE['baseline'] = last_input_tick(user32=user32)
    require_operator_away(what='physical run preflight')

    def fake_mainloop(root, *args, **kwargs):
        def drive():
            try:
                before = dict(STATE['effects'])
                try:
                    gate(0, 'negative effect probe')
                except Exception:
                    pass
                if STATE['effects']['delivered'] != before['delivered']:
                    raise RuntimeError('refused effect delivered input')
                STATE['events'].append({
                    'label': 'effect-negative',
                    'delivered': STATE['effects']['delivered'],
                    'refused': STATE['effects']['refused']})
                launcher = find_text(root, 'Open earned post-8390 reward journey')
                if launcher is None:
                    raise RuntimeError('earned post-8390 launcher not found')
                gate(hwnd_of(root), 'root foreground before launcher')
                pointer_click(launcher, 'launcher')
                root.update()
                tops = [w for w in root.winfo_children()
                        if w.winfo_class() == 'Toplevel']
                if len(tops) != 1:
                    raise RuntimeError('expected one Journey Toplevel')
                panel = tops[0]
                gate(hwnd_of(root), 'root foreground before panel handoff')
                panel.lift()
                panel.focus_force()
                root.update()
                gate(hwnd_of(panel), 'panel foreground')
                session = panel.test_hooks['session']
                snapshot(session, panel, out_dir, 'restored', document, bad)

                pointer_click(find_text(panel, 'Inventory'), 'inventory')
                root.update()
                child = [w for w in widgets_all(root)
                         if w.winfo_class() == 'Toplevel' and w is not panel][0]
                gate(hwnd_of(panel), 'panel foreground before inventory handoff')
                child.lift()
                child.focus_force()
                root.update()
                gate(hwnd_of(child), 'inventory child foreground')
                listing = [w for w in widgets_all(child)
                           if w.winfo_class() == 'Listbox'][0]
                rows = list(listing.get(0, 'end'))
                if rows != ['1. Деньги  x995',
                            '2. Качественный стальной меч  x2']:
                    raise RuntimeError('unexpected inventory rows: %r' % rows)
                STATE['events'].append({'label': 'inventory', 'rows': rows})
                panel.lift()
                panel.focus_force()
                root.update()
                gate(hwnd_of(panel), 'panel foreground with held inventory')
                if not child.winfo_exists():
                    raise RuntimeError('held inventory child disappeared')

                entry = [w for w in widgets_all(panel)
                         if w.winfo_class() == 'Entry'
                         and '.journey' in w.get()][0]
                type_path(entry, bad, 'bad path')
                STATE['events'].append({'label': 'typed-bad',
                                        'entry': entry.get()})

                pointer_click(find_text(panel, 'Load journey'), 'bad load')
                root.update()
                if 'terminal boundary does not match' not in \
                        panel.journey_status.cget('text'):
                    raise RuntimeError('bad terminal Load was not refused')
                snapshot(session, panel, out_dir, 'refused', document, bad)

                type_path(entry, document, 'valid path')
                STATE['events'].append({'label': 'typed-valid',
                                        'entry': entry.get()})
                pointer_click(find_text(panel, 'Load journey'), 'valid load')
                root.update()
                if 'Journey loaded from' not in panel.journey_status.cget('text'):
                    raise RuntimeError('valid terminal Load did not restore')
                snapshot(session, panel, out_dir, 'retried', document, bad)
                STATE['events'].append({
                    'label': 'choices',
                    'texts': [w.cget('text') for w in
                              widgets_all(panel)
                              if w.winfo_class() == 'Button']})

                type_path(entry, output, 'save path')
                STATE['events'].append({'label': 'typed-save',
                                        'entry': entry.get()})
                pointer_click(find_text(panel, 'Save journey'), 'visible save')
                root.update()
                if 'Journey saved' not in panel.journey_status.cget('text'):
                    raise RuntimeError('visible Save As refused')
                snapshot(session, panel, out_dir, 'saved', document, bad)
                if STATE['effects']['delivered'] <= 0:
                    raise RuntimeError('admitted without delivered effects')
                if not child.winfo_exists():
                    raise RuntimeError('held inventory was lost after save')
                STATE['result'] = 'admitted'
            except Exception as exc:
                STATE['result'] = 'refused: %s' % exc
            finally:
                for window in list(root.winfo_children()):
                    if window.winfo_class() == 'Toplevel':
                        window.destroy()
                root.destroy()
        drive()

    original = tkinter.Tk.mainloop
    real_play = input_play.play

    def traced_play(*args, **kwargs):
        return real_play(*args, **kwargs)

    original_misc = tkinter.Misc.mainloop
    try:
        input_play.play = traced_play
        tkinter.Misc.mainloop = fake_mainloop
        input_play.main(['--play', 'l1_3', '--resume-checkpoint', document])
    finally:
        tkinter.Tk.mainloop = original
        tkinter.Misc.mainloop = original_misc
    result = {'pid': os.getpid(), 'parent_pid': os.getppid(),
              'argv': sys.argv, 'cwd': os.getcwd(),
              'result': STATE.get('result', 'unfinished'),
              'events': STATE['events'], 'actions': STATE['actions'],
              'shots': STATE['shots'], 'effects': STATE['effects']}
    with open(os.path.join(out_dir, 'physical.json'), 'w',
              encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print(json.dumps({'result': result['result']}))


if __name__ == '__main__':
    main()
