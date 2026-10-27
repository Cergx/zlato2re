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

    # Capture the live mover instance at construction.
    import l13_movement as l13_mod
    original_init = l13_mod.L13Movement.__init__

    def tracked_init(self, *a, **k):
        original_init(self, *a, **k)
        app_state['mover'] = self

    l13_mod.L13Movement.__init__ = tracked_init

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
        run['quit_clicked'] = True
        save()
        try:
            root.destroy()
        except Exception as exc:
            abort(exc)

    def start_acceptance(root):
        try:
            mover = app_state.get('mover')
            if mover is None:
                raise AssertionError('live L13 mover was not constructed')
            label = find_image_label(root)
            # 1. Proven-domain command + arrival.
            assert mover.command((280, 71), 0), mover.route_error
            run['commands'].append({'target': [280, 71], 'accepted': True})
            save()
            deadline = time.monotonic() + 25
            while not mover.settled and time.monotonic() < deadline:
                root.update()
                time.sleep(0.05)
            assert mover.settled, 'mover did not settle'
            assert mover.current_cell == (280, 71), mover.current_cell
            run['commands'][0]['settled'] = list(mover.current_cell)
            run['commands'][0]['world'] = list(mover.controlled.world_position)
            save()
            shot('arrived-280-71')
            # 2. Refusal outside the proven domain fails closed.
            before = (mover.current_cell, mover.settled)
            assert not mover.command((0, 0)), 'outside domain accepted'
            assert 'domain' in (mover.route_error or '')
            assert (mover.current_cell, mover.settled) == before
            run['refusals'].append({'target': [0, 0], 'error': mover.route_error})
            save()
            shot('refusal-held')
            # 3. Ablation: disconnect advance, observe loss, restore, retry.
            real_advance = mover.advance
            mover.advance = lambda now_ms: False
            assert mover.command((279, 71), 0), mover.route_error
            mover.advance(int(time.monotonic() * 1000))
            assert mover.current_cell == (280, 71), 'ablated advance moved'
            run['ablation']['loss_observed'] = True
            save()
            shot('ablation-no-motion')
            mover.advance = real_advance
            deadline = time.monotonic() + 25
            while not mover.settled and time.monotonic() < deadline:
                root.update()
                time.sleep(0.05)
            assert mover.settled and mover.current_cell == (279, 71)
            run['ablation']['restored_retry_settled'] = [279, 71]
            save()
            shot('restored-279-71')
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
