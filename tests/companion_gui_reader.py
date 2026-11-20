"""Distinct OS-process graphical reader for the companion schema13 test."""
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
from automation.input_gate import (require_foreground, require_no_new_input)
from pak_reader import Pak
from scene_render import load_scene
from automation.host_paths import resolve_host_path
import input_play


def main():
    companion_path, out_path, shot_path = sys.argv[1:4]
    baseline = int(sys.argv[4])
    require_control_ready(read_control_state(ROOT), environment='OMP')
    require_no_new_input(baseline, what='companion child start')
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    levels = Pak(os.path.join(base, 'levels.pak'))
    scripts = Pak(os.path.join(base, 'scripts.pak'))
    persons = Pak(os.path.join(base, 'persons.pak'))
    sdb = Pak(os.path.join(base, 'sdb.pak'))
    scene = load_scene(levels, 'l1_3', levels, scripts, persons)
    pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
    with open(companion_path, 'rb') as stream:
        document_bytes = stream.read()
    result = {'pid': os.getpid(),
              'doc_sha256': hashlib.sha256(document_bytes).hexdigest()}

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
        require_no_new_input(baseline, what='companion child launch')
        find(root, lambda w: w.winfo_class() == 'Button'
             and w.cget('text').startswith(
                 'Open l2_2_1 Zemfira companion journey')
             ).invoke()
        root.update()
        panel = find(root, lambda w: w.winfo_class() == 'Toplevel')

        class RECT(ctypes.Structure):
            _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                        ('right', ctypes.c_long), ('bottom', ctypes.c_long)]

        work = RECT()
        if not ctypes.windll.user32.SystemParametersInfoW(
                0x0030, 0, ctypes.byref(work), 0):
            raise SystemExit('SPI_GETWORKAREA failed')
        pw = min(1000, work.right - work.left - 20)
        ph = min(960, work.bottom - work.top - 70)
        panel.geometry('%dx%d+%d+%d' % (pw, ph, work.left + 10,
                                        work.top + 10))
        check_boot = lambda label: require_no_new_input(
            baseline, what=label)
        check_boot('before child deiconify')
        panel.deiconify()
        check_boot('before child topmost')
        panel.attributes('-topmost', True)
        check_boot('before child lift')
        panel.lift()
        check_boot('before child focus_force')
        panel.focus_force()
        root.update()
        panel.update_idletasks()
        panel.update()
        require_no_new_input(baseline, what='after child focus')
        result['panel_state'] = {
            'title': panel.title(),
            'mapped': panel.winfo_ismapped(),
            'viewable': panel.winfo_viewable(),
            'bounds': [panel.winfo_rootx(), panel.winfo_rooty(),
                       panel.winfo_width(), panel.winfo_height()],
            'work_area': [work.left, work.top, work.right, work.bottom],
        }
        hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
        require_foreground(hwnd, os.getpid(), what='companion child window')
        require_no_new_input(baseline, what='companion child focus')
        session = panel.test_hooks['session']

        def check(label):
            require_no_new_input(baseline, what=label)
            require_foreground(hwnd, os.getpid(), what=label)

        def snap():
            buf = io.StringIO()
            session.print_inspect(buf)
            return json.loads(buf.getvalue())

        def rect(widget):
            return [widget.winfo_rootx(), widget.winfo_rooty(),
                    widget.winfo_width(), widget.winfo_height()]

        def stage():
            panel.update_idletasks()
            panel.update()
            return {'page': None if session.view is None else
                            session.view['phrase_key'],
                    'roster': list(session.party.members),
                    'party_result': session.party_result,
                    'policy': session.policy_state.stored(),
                    'committed': dict(session.committed),
                    'walker': [session.walker.x, session.walker.y],
                    'offers': [] if session.view is None else
                              list(session.view['selectable_keys']),
                    'client_bounds': rect(panel),
                    'work_area': [work.left, work.top, work.right,
                                  work.bottom],
                    'controls': {
                        name: rect(find(panel, lambda w, name=name:
                                        w.winfo_class() == 'Button'
                                        and w.cget('text') == name))
                        for name in ('Party', 'Journal', 'Take selected exit',
                                     'Restart')},
                    'replies': [[button.cget('text'), rect(button)]
                                for button in choices()]}

        def act(text):
            check('before child ' + text)
            button = find(panel, lambda w: w.winfo_class() == 'Button'
                          and w.cget('text') == text)
            if button is None:
                raise SystemExit('no button %r' % text)
            button.invoke()
            panel.update()
            check('after child ' + text)

        def find_actor():
            return find(panel, lambda w: w.winfo_class() == 'TCombobox'
                        and any('Zemfira' in str(v)
                                for v in w['values']))

        def select_actor():
            combo = find_actor()
            values = [str(v) for v in combo['values']]
            index = next(i for i, v in enumerate(values)
                         if 'L2_1.P143_Zemfira' in v)
            check('before child actor current')
            combo.current(index)
            check('before child actor event')
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()
            check('after child actor selection')

        def choices():
            frame = [c for c in panel.winfo_children()
                     if c.winfo_class() == 'Frame'][-1]
            return [c for c in frame.winfo_children()
                    if c.winfo_class() == 'Button']

        def pick(key):
            keys = list(session.view['selectable_keys'])
            index = keys.index(key)
            check('before child reply %s' % key)
            choices()[index].invoke()
            panel.update()
            check('after child reply %s' % key)

        result['passive'] = snap()
        result['passive_stage'] = stage()
        result['passive_page'] = result['passive'].get('page')
        act('Party')

        def party_text():
            window = find(panel, lambda w: w.winfo_class() == 'Toplevel'
                          and 'journey party' in w.title().lower())
            if window is None:
                raise SystemExit('no journey party window')

            def text_widget(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'Text':
                        return child.get('1.0', 'end-1c')
                    found = text_widget(child)
                    if found is not None:
                        return found
                return None
            text = text_widget(window)
            if text is None:
                raise SystemExit('journey party text widget missing')
            return text

        result['passive_party_status'] = party_text()

        def wait_page(expected, timeout=90.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                panel.update()
                if (session.view is not None
                        and session.view['phrase_key'] == expected):
                    return
                time.sleep(0.02)
            raise SystemExit('page %r not reached' % (expected,))

        from PIL import ImageGrab

        def capture(path):
            check('before companion child capture')
            time.sleep(0.3)
            check('before child capture lift')
            panel.lift()
            check('before child capture topmost')
            panel.attributes('-topmost', True)
            check('before child capture update')
            panel.update_idletasks()
            panel.update()
            check('before child capture grab')
            frame = RECT()
            if not ctypes.windll.user32.GetWindowRect(hwnd,
                                                       ctypes.byref(frame)):
                raise SystemExit('GetWindowRect failed')
            if not (frame.left >= work.left and frame.top >= work.top
                    and frame.right <= work.right
                    and frame.bottom <= work.bottom):
                raise SystemExit('child window is outside the usable work area')
            left = panel.winfo_rootx()
            top = frame.top
            right = left + panel.winfo_width()
            bottom = panel.winfo_rooty() + panel.winfo_height()
            if not (left >= work.left and top >= work.top
                    and right <= work.right and bottom <= work.bottom):
                raise SystemExit('child client content is outside the work area')
            result['capture_bounds'] = [left, top, right - left,
                                        bottom - top]
            result.setdefault('captures', {})[os.path.basename(path)] = [
                left, top, right - left, bottom - top]
            full = ImageGrab.grab()
            full.crop((left, top, right, bottom)).save(path)

        capture(shot_path)
        canvas = panel.journey_status_canvas
        canvas.yview_moveto(1.0)
        panel.update()
        capture(shot_path.replace('.png', '-retained.png'))
        require_no_new_input(baseline, what='companion child capture')

        select_actor()
        act('Go to selected actor')
        wait_page(15090)
        result['reunion_page'] = stage()
        capture(shot_path.replace('.png', '-reunion.png'))
        pick(15088)
        result['after_reunion'] = stage()
        act('Open / nearest speaker')
        result['changed_page'] = stage()
        pick(4391)
        pick(4443)
        pick(568)
        result['changed_code1'] = stage()
        capture(shot_path.replace('.png', '-changed.png'))
        act('Restart')
        result['restart'] = stage()
        capture(shot_path.replace('.png', '-restart.png'))
        select_actor()
        act('Go to selected actor')
        wait_page(886)
        result['fresh_page'] = stage()
        pick(892)
        result['fresh_consumed'] = stage()
        capture(shot_path.replace('.png', '-fresh.png'))
        require_no_new_input(baseline, what='companion child run')
        panel.destroy()
        root.destroy()

    tkinter.Tk.mainloop = fake_mainloop
    input_play.play(scene, scale=7, levels_pak=levels, scripts_pak=scripts,
                    persons_pak=persons, sdb_pak=sdb,
                    dialogue_pages=pages,
                    resume_checkpoint_path=companion_path)
    with open(out_path, 'w', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False)


if __name__ == '__main__':
    main()
