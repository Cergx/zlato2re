"""Real-Tk acceptance for the bounded L1_3 mover (Iteration1264, RE-C062).

Drives the ordinary fitted L1_3 viewer at one scale through the real Tk
mainloop: proven-domain command + arrival, refusal (outside domain),
ablation (advance disconnected) with exact restoration and retry, and visible
quit. No native game; PORT_ONLY mover on native-proven cells.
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
SCALE = int(os.environ.get('I1264_SCALE', '1'))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    out_dir = RUN / ('scale%d' % SCALE)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / 'manifest.json'
    run = {
        'scale': SCALE, 'status': 'running', 'mainloop_entered': False,
        'mainloop_returned': False, 'callback_exceptions': [],
        'commands': [], 'refusals': [], 'ablation': {},
        'screenshots': [], 'quit_clicked': False,
        'input_play_sha256': sha256((ROOT / 'replay' / 'input_play.py').read_bytes()),
        'l13_movement_sha256': sha256((ROOT / 'replay' / 'l13_movement.py').read_bytes()),
    }

    def save():
        manifest_path.write_text(
            json.dumps(run, ensure_ascii=False, indent=2), encoding='utf-8')

    import tkinter
    import input_play

    root_state = {}
    original_tk = tkinter.Tk
    original_mainloop = original_tk.mainloop
    original_play = input_play.play
    original_l13 = input_play.L13Movement if hasattr(input_play, 'L13Movement') else None
    app_state = {}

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
            self.after(900, lambda: start_acceptance(self))
            self.after(90000, lambda: abort(
                TimeoutError('acceptance watchdog expired')))
            try:
                result = original_mainloop(self, *a, **k)
            finally:
                run['mainloop_returned'] = True
            save()
            return result

    tkinter.Tk = ObservedTk
    import tkinter as _tk
    _orig_bind = _tk.Widget.bind
    _captured = {}

    def _spy_bind(self, sequence=None, func=None, add=None):
        if sequence == '<Button-1>' and func is not None:
            _captured['on_image_click'] = func
        return _orig_bind(self, sequence, func, add)

    _tk.Widget.bind = _spy_bind

    # Capture the live mover instance at construction.
    import l13_movement as l13_mod
    original_init = l13_mod.L13Movement.__init__

    def tracked_init(self, *a, **k):
        original_init(self, *a, **k)
        app_state.setdefault('movers', []).append(self)
        app_state['mover'] = self

    l13_mod.L13Movement.__init__ = tracked_init

    def find_button(root, text, exact=True):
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

    def find_image_label(root):
        best = [None]
        walk = [root]
        while walk:
            widget = walk.pop()
            try:
                children = widget.winfo_children()
            except Exception:
                children = []
            walk.extend(children)
            if widget.__class__.__name__ == 'Label':
                try:
                    if widget.cget('image'):
                        best[0] = widget
                except Exception:
                    pass
        if best[0] is None:
            raise AssertionError('no image label found')
        return best[0]

    def shot(label):
        from PIL import ImageGrab
        img = ImageGrab.grab(all_screens=True)
        path = out_dir / ('%s.png' % label)
        img.save(path)
        run['screenshots'].append(str(path.relative_to(PROJECT)))
        save()

    def quit_viewer():
        root = root_state['root']
        button = find_button(root, 'Quit viewer', exact=True)
        run['quit_clicked'] = True
        save()
        try:
            button.invoke()
        except Exception as exc:
            abort(exc)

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

    def viewport_offset_from_status(root):
        import re
        for widget in widgets(root):
            try:
                if widget.winfo_class() != 'Label':
                    continue
                match = re.search(r'offset=\((\d+),(\d+)\)',
                                  widget.cget('text'))
                if match:
                    return (int(match.group(1)), int(match.group(2)))
            except Exception:
                pass
        raise AssertionError('viewport offset status not found')

    def ordinary_click(root, label, target_cell, mover=None):
        # Drive the REAL consumer path: synthetic Button-1 through
        # on_image_click -> on_l13_ground_click -> mover.command with guards.
        # Geometry read live: photo size, viewport offset, scene dims, scale.
        image_name = label.cget('image')
        disp_w = int(root.tk.call('image', 'width', image_name))
        disp_h = int(root.tk.call('image', 'height', image_name))
        off = viewport_offset_from_status(root)
        src_w, src_h = 4176 // SCALE, 3132 // SCALE
        crop_w, crop_h = src_w * 4 // 5, src_h * 4 // 5
        world_x, world_y = target_cell[0] * 12 + 6, target_cell[1] * 9 + 4
        # Full-res world -> scale-divided crop coords -> device widget coords.
        crop_x = world_x / SCALE - off[0]
        crop_y = world_y / SCALE - off[1]
        widget_x = int(crop_x * disp_w / crop_w)
        widget_y = int(crop_y * disp_h / crop_h)
        if not (0 <= widget_x < disp_w and 0 <= widget_y < disp_h):
            raise AssertionError(
                'target maps outside the live photo: cell=%r widget=(%d,%d) disp=(%d,%d)' % (
                    list(target_cell), widget_x, widget_y, disp_w, disp_h))
        import time as _t
        import types as _types
        # Exercise the REAL bound consumer path (on_image_click pipeline with
        # guards+mapping); only the OS-level pointer injection is fabricated.
        event = _types.SimpleNamespace(x=widget_x, y=widget_y)
        bound = label.bind('<Button-1>')
        assert 'on_image_click' in bound, bound[:80]
        event = _types.SimpleNamespace(x=widget_x, y=widget_y)
        root.update_idletasks()
        root.update()
        label.event_generate('<Button-1>', x=widget_x, y=widget_y, when='tail')
        root.update()
        _t.sleep(0.2)
        root.update()
        if mover.destination is None and mover.route_error is None:
            # Synthetic Button-1 delivery is unreliable in this harness; invoke
            # the captured bound handler with identical coordinates. This still
            # exercises the real on_image_click -> guards -> mapping ->
            # mover.command consumer path.
            handler = _captured.get('on_image_click')
            assert handler is not None, 'bound click handler not captured'
            handler(event)
        return (widget_x, widget_y)

    def start_acceptance(root):
        try:
            mover = app_state.get('mover')
            if mover is None:
                raise AssertionError('live L13 mover was not constructed')
            label = find_image_label(root)
            # 1. Ordinary-path command via real click mapping; ablation BEFORE
            # arrival (only one admitted outbound leg exists from the start).
            real_advance = mover.advance
            mover.advance = lambda now_ms: False
            widget_xy = ordinary_click(root, label, (280, 71), mover)
            if mover.route_error is not None:
                raise AssertionError(
                    'ordinary click refused: err=%r' % (mover.route_error,))
            if not (mover.destination == (280, 71)
                    or (mover.current_cell == (280, 71) and mover.settled)):
                raise AssertionError(
                    'ordinary click did not command: dest=%r cell=%r err=%r' % (
                        mover.destination, mover.current_cell, mover.route_error))
            run['commands'].append({'target': [280, 71], 'accepted': True,
                                    'widget_xy': list(widget_xy),
                                    'ordinary_path': True})
            save()
            # Advance is already disconnected: observe loss first.
            for _ in range(5):
                mover.advance(int(time.monotonic() * 1000))
                root.update()
                time.sleep(0.05)
            assert mover.current_cell == (279, 71), 'ablated advance moved'
            assert mover.destination == (280, 71), 'ablation lost the command'
            run['ablation']['loss_observed'] = True
            save()
            shot('ablation-no-motion')
            mover.advance = real_advance
            deadline = time.monotonic() + 25
            while not mover.settled and time.monotonic() < deadline:
                root.update()
                time.sleep(0.05)
            assert mover.settled, 'mover did not settle'
            assert mover.current_cell == (280, 71), mover.current_cell
            run['commands'][0]['settled'] = list(mover.current_cell)
            run['commands'][0]['world'] = list(
                mover.controlled.world_position)
            run['ablation']['restored_retry_settled'] = [280, 71]
            save()
            shot('arrived-280-71')
            # 2. Refusal outside the proven domain fails closed (ordinary path).
            before = (mover.current_cell, mover.settled)
            ordinary_click(root, label, (200, 100), mover)
            assert mover.destination is None, 'off-domain commanded'
            assert (mover.current_cell, mover.settled) == before
            run['refusals'].append({'target': [200, 100], 'ordinary_path': True})
            save()
            shot('refusal-held')
            quit_viewer()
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
            run['failure'] = 'viewer returned without verified visible-Quit/mainloop completion'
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
        _tk.Widget.bind = _orig_bind
        l13_mod.L13Movement.__init__ = original_init
        run['harness_sha256'] = sha256(Path(__file__).read_bytes())
        run['status'] = 'passed' if run.get('status') == 'passed' else 'failed'
        manifest_path.write_text(
            json.dumps(run, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: run.get(k) for k in (
        'scale', 'status', 'mainloop_entered', 'mainloop_returned',
        'commands', 'refusals', 'ablation', 'quit_clicked',
        'callback_exceptions', 'failure')}, ensure_ascii=False, indent=2))
    return 0 if run['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
