"""Distinct OS-process graphical reader for the paid l10 journey test."""
import hashlib
import io
import json
import os
import sys
import time
import ctypes
import tkinter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from automation.control_state import require_control_ready, read_control_state
from automation.input_gate import (last_input_tick, require_foreground,
                                   require_no_new_input)
from pak_reader import Pak
from scene_render import load_scene
from automation.host_paths import resolve_host_path
import input_play


def main():
    paid_path, out_path, shot_path = sys.argv[1:4]
    baseline = int(sys.argv[4])
    require_control_ready(read_control_state(ROOT), environment='OMP')
    require_no_new_input(baseline, what='paid child start')
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    levels = Pak(os.path.join(base, 'levels.pak'))
    scripts = Pak(os.path.join(base, 'scripts.pak'))
    persons = Pak(os.path.join(base, 'persons.pak'))
    sdb = Pak(os.path.join(base, 'sdb.pak'))
    scene = load_scene(levels, 'l1_3', levels, scripts, persons)
    pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
    result = {'pid': os.getpid(), 'doc_sha256': hashlib.sha256(
        open(paid_path, 'rb').read()).hexdigest()}

    def find_text(widget, text):
        for child in widget.winfo_children():
            try:
                if text.lower() in child.cget('text').lower():
                    return child
            except Exception:
                pass
            found = find_text(child, text)
            if found is not None:
                return found
        return None

    def fake_mainloop(root, *args, **kwargs):
        root.update()
        find_text(root, 'Open l10_1 commander payment journey').invoke()
        root.update()
        panel = [w for w in root.winfo_children()
                 if isinstance(w, tkinter.Toplevel)][0]
        panel.lift()
        panel.focus_force()
        root.update()
        panel.update()
        hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
        require_foreground(hwnd, os.getpid(), what='paid child window')
        session = panel.test_hooks['session']

        def snap():
            buf = io.StringIO()
            session.print_inspect(buf)
            return json.loads(buf.getvalue())

        def status():
            return panel.journey_status.cget('text')

        def choice_buttons():
            frames = [c for c in panel.winfo_children()
                      if c.winfo_class() == 'Frame']
            return [c for c in frames[-1].winfo_children()
                    if c.winfo_class() == 'Button']

        def actor_combo():
            def find(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(v) for v in child['values']]
                        if not any('executable' in v or 'unavailable:' in v
                                   for v in values):
                            return child
                    found = find(child)
                    if found is not None:
                        return found
                return None
            return find(panel)

        def choose_actor(person):
            combo = actor_combo()
            values = [str(v) for v in combo['values']]
            index = next(i for i, value in enumerate(values) if person in value)
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()
            find_text(panel, 'Go to selected actor').invoke()
            deadline = time.monotonic() + 60.0
            while time.monotonic() < deadline and session.view is None:
                panel.update()
                time.sleep(0.02)
            if session.view is None:
                raise RuntimeError('actor approach did not open a page')
            panel.update()

        result['passive'] = snap()
        result['passive_owner'] = [
            [row['reference'], row['amount']]
            for row in session._inventory_rows()]
        result['passive_ledger'] = {
            person: dict(rows) for person, rows in session.script_owners.items()}
        result['passive_page'] = result['passive'].get('page')
        result['passive_status'] = status()
        from PIL import ImageGrab
        x, y = panel.winfo_rootx(), panel.winfo_rooty()
        w, h = panel.winfo_width(), panel.winfo_height()
        ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(shot_path)
        choose_actor('L10.P543_Anarchists_Agent')
        result['p543_status'] = status()
        if 'page=7741' in status():
            buttons = choice_buttons()
            if len(buttons) >= 2:
                buttons[1].invoke()
                panel.update()
        result['nonpayment_status'] = status()
        result['nonpayment_owner'] = [
            [row['reference'], row['amount']]
            for row in session._inventory_rows()]
        result['nonpayment_ledger'] = {
            person: dict(rows) for person, rows in session.script_owners.items()}
        if 'page=' in status():
            find_text(panel, 'Dismiss').invoke()
            panel.update()
        find_text(panel, 'Restart').invoke()
        panel.update()
        result['restart'] = snap()
        choose_actor('L10.P540_Turbernian_Commander')
        result['restart_commander_status'] = status()
        result['final_owner'] = session.hero_owner.is_absent() if hasattr(
            session.hero_owner, 'is_absent') else session.hero_owner is None
        require_no_new_input(baseline, what='paid child run')
        panel.destroy()
        root.destroy()

    tkinter.Tk.mainloop = fake_mainloop
    input_play.play(scene, scale=7, levels_pak=levels, scripts_pak=scripts,
                    persons_pak=persons, sdb_pak=sdb,
                    dialogue_pages=pages, resume_checkpoint_path=paid_path)
    with open(out_path, 'w', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False)


if __name__ == '__main__':
    main()
