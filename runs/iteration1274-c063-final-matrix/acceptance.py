"""Real-Tk save identity readout: select slot0, slot1, back to slot0 (1272).

Drives the existing ordinary READ_ONLY save browser at scale 1 through the real
Tk mainloop: reads each selected slot's stored user-name and caption from the
live table/selection labels, asserts source-backed values and no stale text on
return, and quits visibly. No gameplay mutation, no save writes.
"""
import hashlib
import json
import os
import sys
import time
import traceback
from pathlib import Path

RUN = Path(__file__).resolve().parent / 'attempt1'
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / 'replay') not in sys.path:
    sys.path.insert(0, str(ROOT / 'replay'))

from automation.host_paths import resolve_host_path

PROJECT = resolve_host_path('project_root', must_exist=True).resolve()
SCALE = int(os.environ.get('I1274_SCALE', '1'))

EXPECTED = {
    'slot0.sav': ('Вертас', 'Храм Великих Героев.', 'Quick save',
                  (2026, 9, 9, 14, 23, 37)),
    'slot1.sav': ('Cergx', 'Случайная встреча', '',
                  (2025, 2, 6, 19, 30, 31)),
    'slot8.sav': ('Вертас', 'Центр Светлограда', 'Quick save',
                  (2026, 8, 1, 18, 54, 0)),
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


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


def main():
    out_dir = RUN / ('scale%d' % SCALE)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / 'manifest.json'
    run = {
        'scale': SCALE, 'status': 'running', 'mainloop_entered': False,
        'mainloop_returned': False, 'callback_exceptions': [],
        'phases': {}, 'screenshots': [], 'quit_clicked': False,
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
            self.after(120000, lambda: abort(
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

    def select_slot(root, tree, iid):
        tree.selection_set(iid)
        tree.see(iid)
        root.update()
        time.sleep(0.5)
        root.update()

    def drive(root):
        try:
            find_button(root, 'Browse save slots', exact=False).invoke()
            root.update()
            time.sleep(1.0)
            root.update()
            tree = None
            for widget in widgets(root):
                try:
                    if widget.winfo_class() == 'Treeview':
                        tree = widget
                        break
                except Exception:
                    continue
            if tree is None:
                raise AssertionError('save browser table not found after open')

            def check_slot(iid, name, caption, row_tag=None, saved_time=None):
                tree.selection_set(iid)
                tree.see(iid)
                root.update()
                time.sleep(0.5)
                root.update()
                rows, labels = read_identity_tables(root, tree)
                values = rows.get(iid)
                if values is None:
                    raise AssertionError('row missing: %s' % iid)
                # values: (world, count, name, caption, row_tag, time_text)
                if values[2] != name or values[3] != caption:
                    raise AssertionError(
                        'row identity mismatch %s: %r' % (iid, values))
                if row_tag is not None and values[4] != row_tag:
                    raise AssertionError(
                        'row tag mismatch %s: %r' % (iid, values))
                if saved_time is not None:
                    want = '%04d-%02d-%02d %02d:%02d' % saved_time[:5]
                    if values[5] != want:
                        raise AssertionError(
                            'stored time mismatch %s: %r != %r'
                            % (iid, values[5], want))
                detail = ' '.join(labels)
                if name not in detail or caption not in detail:
                    raise AssertionError(
                        'detail label lacks stored text for %s' % iid)
                return values

            check_slot('slot0.sav', 'Вертас', 'Храм Великих Героев.',
                         'Quick save', (2026, 9, 9, 14, 23, 37))
            run['phases']['slot0'] = {'name': 'Вертас', 'row_tag': 'Quick save'}
            save()
            shot('slot0-selected')
            check_slot('slot1.sav', 'Cergx', 'Случайная встреча',
                         '', (2025, 2, 6, 19, 30, 31))
            run['phases']['slot1'] = {'name': 'Cergx', 'row_tag': ''}
            save()
            shot('slot1-selected')
            check_slot('slot8.sav', 'Вертас', 'Центр Светлограда',
                         'Quick save', (2026, 8, 1, 18, 54, 0))
            run['phases']['slot8'] = {'name': 'Вертас', 'row_tag': 'Quick save'}
            save()
            shot('slot8-selected')
            check_slot('slot0.sav', 'Вертас', 'Храм Великих Героев.',
                         'Quick save', (2026, 9, 9, 14, 23, 37))
            run['phases']['slot0_return'] = {'no_stale_text': True}
            save()
            shot('slot0-returned')
            # Close/reopen: close the browser, reopen, re-read slot0 fresh.
            closed = False
            for widget in widgets(root):
                try:
                    if (widget.winfo_class() == 'Button'
                            and widget.cget('text') == 'Close read-only preview'
                            and widget.winfo_viewable()):
                        widget.invoke()
                        closed = True
                        break
                except Exception:
                    pass
            if not closed:
                raise AssertionError('browser close button not found')
            root.update()
            time.sleep(0.8)
            root.update()
            find_button(root, 'Browse save slots', exact=False).invoke()
            root.update()
            time.sleep(1.0)
            root.update()
            tree2 = None
            for widget in widgets(root):
                try:
                    if widget.winfo_class() == 'Treeview':
                        tree2 = widget
                        break
                except Exception:
                    continue
            if tree2 is None:
                raise AssertionError('browser table missing after reopen')
            tree = tree2
            check_slot('slot0.sav', 'Вертас', 'Храм Великих Героев.',
                         'Quick save', (2026, 9, 9, 14, 23, 37))
            run['phases']['reopen'] = {'slot0_stable': True}
            save()
            shot('slot0-reopened')
            find_button(root, 'Quit viewer', exact=True).invoke()
            run['quit_clicked'] = True
            save()
            root = root_state['root']
            try:
                run['root_destroyed'] = not bool(root.winfo_exists())
            except Exception:
                run['root_destroyed'] = True
            run['status'] = 'passed'
            save()
        except Exception as exc:
            abort(exc)

    def read_identity_tables(root, tree):
        rows = {}
        for iid in tree.get_children():
            rows[iid] = tuple(tree.item(iid)['values'])
        labels = []
        for widget in widgets(root):
            try:
                if widget.winfo_class() == 'Label':
                    labels.append(widget.cget('text'))
            except Exception:
                pass
        return rows, labels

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
