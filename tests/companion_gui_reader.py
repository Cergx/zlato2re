"""Distinct OS-process graphical reader for the companion schema13 test."""
import hashlib
import io
import json
import os
import sys
import ctypes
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
        panel.lift()
        panel.focus_force()
        root.update()
        panel.update()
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

        def stage():
            return {'page': None if session.view is None else
                            session.view['phrase_key'],
                    'roster': list(session.party.members),
                    'party_result': session.party_result,
                    'policy': session.policy_state.stored(),
                    'committed': dict(session.committed),
                    'walker': [session.walker.x, session.walker.y],
                    'offers': [] if session.view is None else
                              list(session.view['selectable_keys'])}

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
            check('before child actor selection')
            combo = find_actor()
            values = [str(v) for v in combo['values']]
            index = next(i for i, v in enumerate(values)
                         if 'L2_1.P143_Zemfira' in v)
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()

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
        check('before companion child capture')
        from PIL import ImageGrab
        x, y = panel.winfo_rootx(), panel.winfo_rooty()
        w, h = panel.winfo_width(), panel.winfo_height()
        ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(shot_path)
        require_no_new_input(baseline, what='companion child capture')

        select_actor()
        act('Go to selected actor')
        result['reunion_page'] = stage()
        pick(15088)
        result['after_reunion'] = stage()
        act('Open / nearest speaker')
        result['changed_page'] = stage()
        pick(4391)
        pick(4443)
        pick(568)
        result['changed_code1'] = stage()
        act('Restart')
        result['restart'] = stage()
        select_actor()
        act('Go to selected actor')
        result['fresh_page'] = stage()
        pick(892)
        result['fresh_consumed'] = stage()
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
