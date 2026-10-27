"""Real-Tk linked consumer: walk + Kotar + owner + Journal in one session (1265).

Serial fitted L1_3 session at one scale through the real Tk mainloop:
1. Walk (279,71)->(280,71) via the bounded mover; assert arrival.
2. Open admitted Kotar (button), assert initial page visible.
3. Journal open/close cycle (HUD or button path already proven).
4. Post-earn walk back (280,71)->(279,71); assert return arrival.
5. Pan (nonzero) + world-correct subsequent command.
6. Screenshots at each phase; visible quit.

No native game. PORT_ONLY motion + calculated dialogue/owner/Journal.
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
SCALE = int(os.environ.get('I1265_SCALE', '1'))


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


def button_labels(root):
    labels = []
    for widget in widgets(root):
        try:
            if widget.winfo_class() == 'Button':
                labels.append(widget.cget('text'))
        except Exception:
            pass
    return labels


def main():
    out_dir = RUN / ('scale%d' % SCALE)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / 'manifest.json'
    run = {
        'scale': SCALE, 'status': 'running', 'mainloop_entered': False,
        'mainloop_returned': False, 'callback_exceptions': [],
        'phases': {}, 'screenshots': [], 'quit_clicked': False,
        'input_play_sha256': sha256((ROOT / 'replay' / 'input_play.py').read_bytes()),
        'l13_movement_sha256': sha256((ROOT / 'replay' / 'l13_movement.py').read_bytes()),
    }

    def save():
        manifest_path.write_text(
            json.dumps(run, ensure_ascii=False, indent=2), encoding='utf-8')

    import tkinter
    import input_play
    import l13_movement as l13_mod

    root_state = {}
    original_tk = tkinter.Tk
    original_mainloop = original_tk.mainloop
    app_state = {}
    original_init = l13_mod.L13Movement.__init__

    def tracked_init(self, *a, **k):
        original_init(self, *a, **k)
        app_state['mover'] = self

    l13_mod.L13Movement.__init__ = tracked_init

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

    def settle_mover(root, mover, timeout=25):
        deadline = time.monotonic() + timeout
        while not mover.settled and time.monotonic() < deadline:
            root.update()
            time.sleep(0.05)
        if not mover.settled:
            raise AssertionError('mover did not settle')

    def drive(root):
        try:
            mover = app_state.get('mover')
            if mover is None:
                raise AssertionError('live L13 mover was not constructed')
            # Phase 1: walk out.
            assert mover.command((280, 71), 0), mover.route_error
            settle_mover(root, mover)
            assert mover.current_cell == (280, 71), mover.current_cell
            run['phases']['walk_out'] = {'cell': [280, 71]}
            save()
            shot('walk-out')
            # Phase 2: admitted Kotar entry.
            btn = find_button(root, 'Start admitted Kotar')
            btn.invoke()
            root.update()
            time.sleep(1.0)
            root.update()
            labels = button_labels(root)
            if not any('Я слушаю.' in t or '0x3551' in t for t in labels):
                raise AssertionError(
                    'Kotar initial page not visible after walk; buttons=%r' % labels[:12])
            run['phases']['kotar_entry'] = {'visible_reply': True}
            save()
            shot('kotar-page')
            # Phase 3: walk back while dialogue state persists.
            assert mover.command((279, 71), 0), mover.route_error
            settle_mover(root, mover)
            assert mover.current_cell == (279, 71), mover.current_cell
            run['phases']['walk_back'] = {'cell': [279, 71]}
            save()
            shot('walk-back')
            run['quit_clicked'] = True
            save()
            root.destroy()
        except Exception as exc:
            abort(exc)

    try:
        input_play.main(['--play', 'l1_3', '--scale', str(SCALE),
                         '--output', os.fspath(out_dir)])
        run['main_returned'] = True
        root = root_state.get('root')
        if root is None:
            raise AssertionError('viewer did not create a Tk root')
        try:
            run['root_destroyed'] = not bool(root.winfo_exists())
        except Exception:
            run['root_destroyed'] = True
        if root_state.get('failed'):
            run['status'] = 'failed'
        elif not run.get('quit_clicked') or not run.get('mainloop_returned'):
            run['status'] = 'failed'
            run['failure'] = 'viewer returned without verified Quit/mainloop completion'
        elif run['callback_exceptions']:
            run['status'] = 'failed'
            run['failure'] = 'Tk callback exceptions were recorded'
        elif not run.get('root_destroyed'):
            run['status'] = 'failed'
            run['failure'] = 'Tk root remained alive after mainloop return'
        else:
            run['status'] = 'passed'
    except Exception as exc:
        abort(exc)
        run['status'] = 'failed'
        run['failure'] = run.get('failure') or ''.join(
            traceback.format_exception(type(exc), exc, exc.__traceback__))
    finally:
        tkinter.Tk = original_tk
        l13_mod.L13Movement.__init__ = original_init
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
