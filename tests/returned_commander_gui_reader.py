"""Distinct OS-process graphical reader for returned-commander schema16."""
import hashlib
import io
import json
import os
import sys
import ctypes
import time
import tkinter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from automation.control_state import require_control_ready, read_control_state
from automation.input_gate import require_foreground, require_no_new_input
from pak_reader import Pak
from scene_render import load_scene
from automation.host_paths import resolve_host_path
import input_play


def main():
    checkpoint_path, out_path, shot_path = sys.argv[1:4]
    baseline = int(sys.argv[4])
    require_control_ready(read_control_state(ROOT), environment='OMP')
    require_no_new_input(baseline, what='commander child start')
    with open(checkpoint_path, 'rb') as stream:
        document_bytes = stream.read()
    result = {'pid': os.getpid(),
              'doc_sha256': hashlib.sha256(document_bytes).hexdigest()}
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    levels = Pak(os.path.join(base, 'levels.pak'))
    scripts = Pak(os.path.join(base, 'scripts.pak'))
    persons = Pak(os.path.join(base, 'persons.pak'))
    sdb = Pak(os.path.join(base, 'sdb.pak'))
    scene = load_scene(levels, 'l1_3', levels, scripts, persons)
    pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')

    def find(widget, predicate):
        for child in widget.winfo_children():
            try:
                if predicate(child):
                    return child
            except Exception:
                pass
            found = find(child, predicate)
            if found is not None:
                return found
        return None

    def fake_mainloop(root, *args, **kwargs):
        root.update()
        require_no_new_input(baseline, what='commander child launch')
        find(root, lambda w: w.winfo_class() == 'Button'
             and w.cget('text').startswith(
                 'Open l10_1 commander payment journey')).invoke()
        root.update()
        panel = find(root, lambda w: w.winfo_class() == 'Toplevel')

        class RECT(ctypes.Structure):
            _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                        ('right', ctypes.c_long), ('bottom', ctypes.c_long)]

        work = RECT()
        if not ctypes.windll.user32.SystemParametersInfoW(
                0x0030, 0, ctypes.byref(work), 0):
            raise SystemExit('SPI_GETWORKAREA failed')
        check = lambda label: require_no_new_input(baseline, what=label)
        check('before child deiconify')
        panel.deiconify()
        check('before child topmost')
        panel.attributes('-topmost', True)
        check('before child geometry')
        pw = min(1000, work.right - work.left - 20)
        ph = min(960, work.bottom - work.top - 70)
        panel.geometry('%dx%d+%d+%d' % (pw, ph, work.left + 10,
                                        work.top + 10))
        check('before child lift')
        panel.lift()
        check('before child focus_force')
        panel.focus_force()
        root.update()
        panel.update_idletasks()
        panel.update()
        hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
        require_foreground(hwnd, os.getpid(), what='commander child window')
        require_no_new_input(baseline, what='commander child focus')
        session = panel.test_hooks['session']

        def guard(label):
            require_no_new_input(baseline, what=label)
            require_foreground(hwnd, os.getpid(), what=label)

        def rect(widget):
            return [widget.winfo_rootx(), widget.winfo_rooty(),
                    widget.winfo_width(), widget.winfo_height()]

        def snap():
            buf = io.StringIO()
            session.print_inspect(buf)
            return json.loads(buf.getvalue())

        def stage():
            panel.update_idletasks()
            panel.update()
            rows = session._inventory_rows() if session.hero_owner else []
            return {
                'page': None if session.view is None else
                        session.view['phrase_key'],
                'offers': [] if session.view is None else
                          list(session.view['selectable_keys']),
                'committed': dict(session.committed),
                'owner': sorted([row['reference'], row['amount']]
                                for row in rows),
                'entry': session.entry_point,
                'walker': [session.walker.x, session.walker.y],
                'scene_id': id(session.walk_scene),
                'player_id': id(session.walker),
                'client_bounds': rect(panel),
                'work_area': [work.left, work.top, work.right, work.bottom],
                'capture_bounds': result.get('capture_bounds'),
            }

        def act(text):
            guard('before child ' + text)
            button = find(panel, lambda w: w.winfo_class() == 'Button'
                          and w.cget('text') == text)
            if button is None:
                raise SystemExit('no button %r' % text)
            button.invoke()
            panel.update()
            guard('after child ' + text)

        def actor():
            return find(panel, lambda w: w.winfo_class() == 'TCombobox'
                        and any('Commander' in str(v) for v in w['values']))

        def select_actor():
            combo = actor()
            values = [str(v) for v in combo['values']]
            index = next(i for i, v in enumerate(values)
                         if 'L10.P540_Turbernian_Commander' in v)
            guard('before child actor current')
            combo.current(index)
            guard('before child actor event')
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()

        def choices():
            frame = [c for c in panel.winfo_children()
                     if c.winfo_class() == 'Frame'][-1]
            return [c for c in frame.winfo_children()
                    if c.winfo_class() == 'Button']

        def wait_page(timeout=60.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                panel.update()
                if session.view is not None:
                    return
                time.sleep(0.02)
            raise RuntimeError('page not reached; %r'
                               % (panel.journey_status.cget('text')))

        def pick(key):
            keys = list(session.view['selectable_keys'])
            index = keys.index(key)
            guard('before child reply %s' % key)
            choices()[index].invoke()
            panel.update()
            guard('after child reply %s' % key)

        def capture(path):
            guard('before child capture')
            time.sleep(0.3)
            guard('before child capture lift')
            panel.lift()
            guard('before child capture topmost')
            panel.attributes('-topmost', True)
            panel.update_idletasks()
            panel.update()
            guard('before child capture grab')
            frame = RECT()
            if not ctypes.windll.user32.GetWindowRect(
                    hwnd, ctypes.byref(frame)):
                raise SystemExit('GetWindowRect failed')
            left = panel.winfo_rootx()
            top = frame.top
            right = left + panel.winfo_width()
            bottom = panel.winfo_rooty() + panel.winfo_height()
            if not (left >= work.left and top >= work.top
                    and right <= work.right and bottom <= work.bottom):
                raise SystemExit('child window is outside the work area')
            result['capture_bounds'] = [left, top, right - left, bottom - top]
            full = __import__('PIL.ImageGrab', fromlist=['ImageGrab']).grab()
            full.crop((left, top, right, bottom)).save(path)

        result['passive'] = snap()
        result['passive_stage'] = stage()
        result['passive_page'] = result['passive'].get('page')
        act('Inventory')
        result['passive_inventory_status'] = (
            panel.journey_status.cget('text'))
        capture(shot_path)
        select_actor()
        act('Go to selected actor')
        wait_page()
        result['repeat_page'] = stage()
        capture(shot_path.replace('.png', '-repeat.png'))
        pick(7650)
        result['repeat_consumed'] = stage()
        act('Dismiss')
        act('Restart')
        result['restart'] = stage()
        capture(shot_path.replace('.png', '-restart.png'))
        select_actor()
        act('Go to selected actor')
        wait_page()
        result['fresh_page'] = stage()
        pick(7629)
        result['fresh_owner'] = stage()
        capture(shot_path.replace('.png', '-fresh.png'))
        require_no_new_input(baseline, what='commander child run')
        panel.destroy()
        root.destroy()

    tkinter.Tk.mainloop = fake_mainloop
    input_play.play(scene, scale=7, levels_pak=levels, scripts_pak=scripts,
                    persons_pak=persons, sdb_pak=sdb,
                    dialogue_pages=pages,
                    resume_checkpoint_path=checkpoint_path)
    with open(out_path, 'w', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False)


if __name__ == '__main__':
    main()
