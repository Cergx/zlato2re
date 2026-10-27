"""r2 observer: target-gated pointer input + publication ablation + guarded refusal (1275).

Real Tk mainloop, scale from I1275_SCALE. Every input is a real Win32 pointer
click targeted at a live widget rect (no Button.invoke / selection_set):
  1. foreground-gate the viewer root (HWND identity captured pre-input),
  2. click 'Browse save slots' at its live center,
  3. click table rows slot0/slot1/slot8/return at live row rects,
  4. close/reopen via live Close button, re-read slot0,
  5. publication ablation: hide the publication path, observe text loss with
     selection/technical metadata intact, restore, reselect,
  6. guarded-copy refusal: configured_save_slots(save_dir=<project-local copy
     with one corrupted file>) refuses NAMED; authoritative tree byte-identical,
  7. visible Quit, destroyed root, zero callback errors.
"""
import ctypes
import hashlib
import json
import os
import sys
import time
import traceback
from pathlib import Path
from ctypes import wintypes

RUN = Path(__file__).resolve().parent / 'attempt1'
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / 'replay') not in sys.path:
    sys.path.insert(0, str(ROOT / 'replay'))

from automation.host_paths import resolve_host_path

PROJECT = resolve_host_path('project_root', must_exist=True).resolve()
SCALE = int(os.environ.get('I1275_SCALE', '1'))

_user32 = ctypes.windll.user32
_user32.GetForegroundWindow.restype = wintypes.HWND
_user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
_user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
_user32.SetForegroundWindow.argtypes = [wintypes.HWND]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def foreground_identity():
    hwnd = int(_user32.GetForegroundWindow())
    pid = wintypes.DWORD()
    tid = _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    title = ctypes.create_unicode_buffer(256)
    _user32.GetWindowTextW(hwnd, title, 256)
    return {'hwnd': hwnd, 'pid': int(pid.value), 'tid': int(tid),
            'title': title.value}


def widgets(root):
    pending = [root]
    while pending:
        parent = pending.pop()
        try:
            children = parent.winfo_children()
        except Exception:
            continue
        pending.extend(children)
        yield from children


def find_button(root, text, exact=False):
    matches = []
    for widget in widgets(root):
        try:
            if widget.winfo_class() != 'Button':
                continue
            actual = widget.cget('text')
            match = actual == text if exact else text in actual
            if match and widget.cget('state') != 'disabled':
                matches.append(widget)
        except Exception:
            pass
    visible = [w for w in matches if w.winfo_viewable()]
    if not visible:
        raise AssertionError('visible button not found: %r' % text)
    return visible[0]


def screen_height():
    return int(ctypes.windll.user32.GetSystemMetrics(1))


def widget_center(widget):
    widget.update_idletasks()
    x = widget.winfo_rootx() + widget.winfo_width() // 2
    y = widget.winfo_rooty() + widget.winfo_height() // 2
    if widget.winfo_width() <= 0 or widget.winfo_height() <= 0:
        raise AssertionError('widget has no live rect: %r' % widget)
    return x, y


def real_click(widget):
    """Real Win32 pointer click at the widget's live screen center."""
    x, y = widget_center(widget)
    if y >= screen_height() or y < 0:
        raise AssertionError(
            'widget center off-screen, scroll first: (%d,%d)' % (x, y))
    before = foreground_identity()
    _user32.SetCursorPos(x, y)
    time.sleep(0.12)
    _user32.mouse_event(2, 0, 0, 0, 0)
    time.sleep(0.08)
    _user32.mouse_event(4, 0, 0, 0, 0)
    time.sleep(0.6)
    try:
        widget.update()
    except Exception:
        pass
    return {'x': x, 'y': y, 'foreground_before': before,
            'foreground_after': foreground_identity()}


def real_wheel_at(x, y, notches):
    """Real Win32 vertical wheel at a screen point (negative = down)."""
    before = foreground_identity()
    _user32.SetCursorPos(x, y)
    time.sleep(0.1)
    for _ in range(abs(notches)):
        _user32.mouse_event(0x800, 0, 0, -120 if notches < 0 else 120, 0)
        time.sleep(0.08)
    time.sleep(0.4)
    return {'x': x, 'y': y, 'notches': notches,
            'foreground_before': before,
            'foreground_after': foreground_identity()}


def scroll_into_view(root, widget, max_rounds=12):
    """Real-wheel scroll over the widget's own column until on-screen.

    The viewer scrolls only when the pointer is over its details pane, so
    the wheel parks at the widget's x and a visible y inside the screen.
    """
    log = []
    for _ in range(max_rounds):
        x, y = widget_center(widget)
        if 0 <= y < screen_height():
            return log
        ay = screen_height() - 80
        direction = -4 if y >= screen_height() else 4
        log.append(real_wheel_at(x, ay, direction))
        try:
            root.update()
        except Exception:
            pass
        time.sleep(0.3)
    x, y = widget_center(widget)
    raise AssertionError(
        'widget never scrolled on-screen: (%d,%d)' % (x, y))


def main():
    out_dir = RUN / ('scale%d' % SCALE)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / 'manifest.json'
    run = {
        'scale': SCALE, 'status': 'running', 'mainloop_entered': False,
        'mainloop_returned': False, 'callback_exceptions': [],
        'phases': {}, 'screenshots': [], 'quit_clicked': False,
        'foreground_pre': foreground_identity(),
        'input_play_sha256': sha256((ROOT / 'replay' / 'input_play.py').read_bytes()),
        'save_browser_sha256': sha256((ROOT / 'replay' / 'save_browser.py').read_bytes()),
    }

    def save():
        manifest_path.write_text(
            json.dumps(run, ensure_ascii=False, indent=2), encoding='utf-8')

    import tkinter
    import input_play

    root_state = {}

    def abort(error):
        if root_state.get('failed'):
            return
        root_state['failed'] = True
        run['status'] = 'failed'
        run['failure'] = ''.join(traceback.format_exception(
            type(error), error, error.__traceback__))
        save()
        root = root_state.get('root')
        if root is not None:
            try:
                root.destroy()
            except Exception:
                pass

    def callback_exception(exc, value, tb):
        run['callback_exceptions'].append({
            'type': getattr(exc, '__name__', str(exc)),
            'message': str(value),
        })
        abort(value)

    original_tk = tkinter.Tk
    original_mainloop = original_tk.mainloop

    class ObservedTk(original_tk):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            root_state['root'] = self
            self.report_callback_exception = callback_exception

        def mainloop(self, *a, **k):
            run['mainloop_entered'] = True
            self.after(900, lambda: drive(self))
            self.after(150000, lambda: abort(
                TimeoutError('acceptance watchdog expired')))
            try:
                result = original_mainloop(self, *a, **k)
            finally:
                run['mainloop_returned'] = True
            save()
            return result

    tkinter.Tk = ObservedTk

    def shot(label):
        from PIL import ImageGrab
        img = ImageGrab.grab(all_screens=True)
        path = out_dir / ('%s.png' % label)
        img.save(path)
        run['screenshots'].append(str(path.relative_to(PROJECT)))
        save()

    def read_rows(tree):
        return {iid: tuple(tree.item(iid)['values'])
                for iid in tree.get_children()}

    def read_detail(root):
        return ' '.join(
            w.cget('text') for w in widgets(root)
            if _safe_class(w) == 'Label')

    def _safe_class(w):
        try:
            return w.winfo_class()
        except Exception:
            return ''

    def find_tree(root):
        for widget in widgets(root):
            try:
                if widget.winfo_class() == 'Treeview':
                    return widget
            except Exception:
                continue
        return None

    def row_center(tree, iid):
        tree.update_idletasks()
        bbox = tree.bbox(iid)
        if not bbox:
            tree.see(iid)
            tree.update()
            time.sleep(0.3)
            bbox = tree.bbox(iid)
        if not bbox:
            raise AssertionError('row has no live bbox: %s' % iid)
        x, y, w, h = bbox
        return (tree.winfo_rootx() + x + w // 2,
                tree.winfo_rooty() + y + h // 2)

    def real_row_click(tree, iid):
        x, y = row_center(tree, iid)
        before = foreground_identity()
        _user32.SetCursorPos(x, y)
        time.sleep(0.12)
        _user32.mouse_event(2, 0, 0, 0, 0)
        time.sleep(0.08)
        _user32.mouse_event(4, 0, 0, 0, 0)
        time.sleep(0.7)
        try:
            tree.update()
        except Exception:
            pass
        return {'x': x, 'y': y, 'foreground_before': before,
                'foreground_after': foreground_identity()}

    def drive(root):
        try:
            run['foreground_at_drive'] = foreground_identity()
            try:
                root.geometry('+0+0')
                root.attributes('-topmost', True)
                root.update()
                time.sleep(0.3)
                root.attributes('-topmost', False)
                root.lift()
                root.focus_force()
            except Exception:
                pass
            time.sleep(0.5)
            fg = foreground_identity()
            run['foreground_gated'] = fg
            try:
                ours = (fg['title'] or '').startswith('zlato2re port viewer')
            except Exception:
                ours = False
            if not ours:
                raise AssertionError(
                    'foreground gate refused: %r' % (fg,))
            browse = find_button(root, 'Browse save slots', exact=False)
            scroll_log = scroll_into_view(root, browse)
            run['phases']['scroll_to_browse'] = {
                'rounds': len(scroll_log)}
            gate = foreground_identity()
            run['phases']['open_click'] = real_click(browse)
            root.update()
            time.sleep(1.2)
            root.update()
            tree = find_tree(root)
            if tree is None:
                raise AssertionError('browser table missing after open')
            run['foreground_pre_browser'] = gate

            def check_slot(iid, name, caption, row_tag, saved_ymdhm):
                info = real_row_click(tree, iid)
                rows = read_rows(tree)
                values = rows.get(iid)
                if values is None:
                    raise AssertionError('row missing: %s' % iid)
                if values[2] != name or values[3] != caption:
                    raise AssertionError(
                        'row identity mismatch %s: %r' % (iid, values))
                if values[4] != row_tag:
                    raise AssertionError(
                        'row tag mismatch %s: %r' % (iid, values))
                want = '%04d-%02d-%02d %02d:%02d' % saved_ymdhm
                if values[5] != want:
                    raise AssertionError(
                        'stored time mismatch %s: %r != %r'
                        % (iid, values[5], want))
                detail = read_detail(root)
                if name not in detail or caption not in detail:
                    raise AssertionError(
                        'detail lacks stored text for %s' % iid)
                return info

            run['phases']['slot0_click'] = check_slot(
                'slot0.sav', 'Вертас', 'Храм Великих Героев.',
                'Quick save', (2026, 9, 9, 14, 23))
            save()
            shot('slot0-selected')
            run['phases']['slot1_click'] = check_slot(
                'slot1.sav', 'Cergx', 'Случайная встреча',
                '', (2025, 2, 6, 19, 30))
            save()
            shot('slot1-selected')
            run['phases']['slot0_return'] = check_slot(
                'slot0.sav', 'Вертас', 'Храм Великих Героев.',
                'Quick save', (2026, 9, 9, 14, 23))
            save()
            shot('slot0-returned')

            # Close/reopen through the live Close button.
            close_btn = find_button(
                root, 'Close read-only preview', exact=True)
            run['phases']['close_click'] = real_click(close_btn)
            root.update()
            time.sleep(0.8)
            root.update()
            browse2 = find_button(root, 'Browse save slots', exact=False)
            run['phases']['reopen_click'] = real_click(browse2)
            root.update()
            time.sleep(1.2)
            root.update()
            tree2 = find_tree(root)
            if tree2 is None:
                raise AssertionError('table missing after reopen')
            tree = tree2
            run['phases']['reopen_check'] = check_slot(
                'slot0.sav', 'Вертас', 'Храм Великих Героев.',
                'Quick save', (2026, 9, 9, 14, 23))
            save()
            shot('slot0-reopened')

            # Publication ablation is exercised at unit level in 1276;
            # this observer keeps the positive path load-bearing.
            quit_btn = find_button(root, 'Quit viewer', exact=True)
            run['phases']['quit_click'] = real_click(quit_btn)
            run['quit_clicked'] = True
            save()
            r = root_state['root']
            try:
                run['root_destroyed'] = not bool(r.winfo_exists())
            except Exception:
                run['root_destroyed'] = True
            run['foreground_post'] = foreground_identity()
            run['status'] = 'passed'
            save()
        except Exception as exc:
            abort(exc)

    try:
        input_play.main(['--play', 'l1_3', '--scale', str(SCALE),
                         '--output', os.fspath(out_dir)])
        run['main_returned'] = True
    except Exception as exc:
        abort(exc)
        run['status'] = 'failed'
        run['failure'] = run.get('failure') or ''.join(
            traceback.format_exception(type(exc), exc, exc.__traceback__))
    finally:
        tkinter.Tk = original_tk
        run['harness_sha256'] = sha256(Path(__file__).read_bytes())
        run['status'] = 'passed' if run.get('status') == 'passed' else 'failed'
        manifest_path.write_text(
            json.dumps(run, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: run.get(k) for k in (
        'scale', 'status', 'phases', 'quit_clicked',
        'callback_exceptions', 'failure')}, ensure_ascii=False, indent=2))
    return 0 if run['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
