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
         'effects': {'delivered': 0, 'refused': 0}, 'latched': False,
         'session': None}


def control_gate(what):
    require_control_ready(read_control_state(ROOT), environment='OMP',
                          session=STATE['session'])
    return True


def gate(hwnd, what):
    if STATE['latched']:
        raise RuntimeError('%s: terminal latch is set' % what)
    try:
        control_gate(what)
        require_foreground(int(hwnd), os.getpid(), what=what, user32=user32)
        require_no_new_input(STATE['baseline'], what=what, user32=user32)
    except Exception:
        STATE['effects']['refused'] += 1
        STATE['latched'] = True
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
    if STATE['latched']:
        raise RuntimeError('terminal latch is set: refusing delivery')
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


def find_exact(widget, text):
    for child in widget.winfo_children():
        try:
            if child.cget('text') == text:
                return child
        except (tkinter.TclError, TypeError):
            pass
        found = find_exact(child, text)
        if found is not None:
            return found
    return None


def press_key(hwnd, code, what):
    gate(hwnd, what)
    user32.keybd_event(code, 0, 0, 0)
    user32.keybd_event(code, 0, 2, 0)
    mark_input()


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
    STATE['session'] = expected_session
    control_gate('physical run preflight')
    STATE['baseline'] = last_input_tick(user32=user32)
    require_operator_away(what='physical run preflight')
    if os.environ.get('ZLATO2RE_C459_MODE') == 'probe':
        try:
            gate(0, 'negative effect probe')
        except Exception as exc:
            probe = {'result': 'refused-as-expected', 'error': str(exc),
                     'effects': STATE['effects'], 'latched': STATE['latched']}
        else:
            probe = {'result': 'unexpected-admission',
                     'effects': STATE['effects'], 'latched': STATE['latched']}
        with open(os.path.join(out_dir, 'probe.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(probe, stream, ensure_ascii=False, indent=2)
        print(json.dumps(probe))
        return

    def fake_mainloop(root, *args, **kwargs):
        def drive():
            try:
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
                control_gate('before panel return from held inventory')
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
                try:
                    combo = [w for w in widgets_all(panel)
                             if w.winfo_class() == 'TCombobox'
                             and any('P540_Turbernian_Commander' in str(value)
                                     for value in w.cget('values'))][0]
                    labels = list(combo.cget('values'))
                    target = [i for i, label in enumerate(labels)
                              if 'P540_Turbernian_Commander' in label]
                    if len(target) != 1:
                        raise RuntimeError('actor row is not unique: %r'
                                           % labels)
                    pointer_click(combo, 'actor combo')
                    root.update()
                    for _ in range(target[0] + 1):
                        press_key(hwnd_of(panel), 0x28, 'actor down')
                    press_key(hwnd_of(panel), 0x0D, 'actor enter')
                    root.update()
                    if 'P540_Turbernian_Commander' not in combo.get():
                        raise RuntimeError('Commander was not selected: %r'
                                           % combo.get())
                    STATE['events'].append({'label': 'actor-selected',
                                            'value': combo.get()})
                    pointer_click(find_text(panel, 'Go to selected actor'),
                                  'go to commander')
                    deadline = time.time() + 60
                    while time.time() < deadline:
                        root.update()
                        if session.view is not None:
                            break
                        if 'refused' in panel.journey_status.cget('text'):
                            break
                        time.sleep(0.2)
                    if (session.view is None
                            or session.view.get('phrase_key') != 7644):
                        raise RuntimeError('Commander7644 did not open: %r'
                                           % panel.journey_status.cget('text'))
                    STATE['events'].append({
                        'label': 'commander-7644',
                        'page': session.view.get('phrase_key'),
                        'status': panel.journey_status.cget('text')})
                    pointer_click(find_exact(panel, 'Dismiss'), 'dismiss')
                    root.update()
                    STATE['events'].append({
                        'label': 'dismissed',
                        'status': panel.journey_status.cget('text'),
                        'page': None if session.view is None
                        else session.view.get('phrase_key')})
                except Exception as exc:
                    STATE['events'].append({'label': 'commander-refused',
                                            'error': str(exc)})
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
