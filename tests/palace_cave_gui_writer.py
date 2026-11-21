"""Distinct guarded Tk process: paid1 -> held paid2 Load -> earned cave Save."""
import ctypes
import hashlib
import io
import json
import os
import sys
import time
import tkinter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from automation.control_state import require_control_ready, read_control_state
from automation.input_gate import (last_input_tick, require_foreground,
                                   require_no_new_input)
from automation.host_paths import resolve_host_path
from pak_reader import Pak
from scene_render import load_scene
import input_play
import placed_checkpoint


def main():
    paid1_path, paid2_path, out_path, shot_path = sys.argv[1:5]
    baseline = int(sys.argv[5])
    require_control_ready(read_control_state(ROOT), environment='OMP')
    require_no_new_input(baseline, what='palace child start')
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    levels = Pak(os.path.join(base, 'levels.pak'))
    scripts = Pak(os.path.join(base, 'scripts.pak'))
    persons = Pak(os.path.join(base, 'persons.pak'))
    sdb = Pak(os.path.join(base, 'sdb.pak'))
    scene = load_scene(levels, 'l1_3', levels, scripts, persons)
    pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
    result = {'pid': os.getpid()}
    panel_box = {}

    def check(label):
        require_control_ready(read_control_state(ROOT), environment='OMP')
        require_no_new_input(baseline, what=label)
        panel = panel_box.get('panel')
        if panel is not None:
            hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
            require_foreground(hwnd, os.getpid(), what=label)

    def find_text(widget, text):
        for child in widget.winfo_children():
            try:
                if text in child.cget('text'):
                    return child
            except Exception:
                pass
            found = find_text(child, text)
            if found is not None:
                return found
        return None

    def find_button(widget, text):
        for child in widget.winfo_children():
            if (child.winfo_class() == 'Button'
                    and child.cget('text') == text):
                return child
            found = find_button(child, text)
            if found is not None:
                return found
        return None

    def find_combo(widget, exits):
        for child in widget.winfo_children():
            if child.winfo_class() == 'TCombobox':
                values = [str(value) for value in child['values']]
                has_exit = any('tg_' in value for value in values)
                if values and has_exit == exits:
                    return child
            found = find_combo(child, exits)
            if found is not None:
                return found
        return None

    def entries(widget):
        found = []
        for child in widget.winfo_children():
            if child.winfo_class() == 'Entry':
                found.append(child)
            found.extend(entries(child))
        return found

    def fake_mainloop(root, *args, **kwargs):
        root.update()
        check('before launcher')
        launcher = find_text(root, 'l10_1 commander payment journey')
        if launcher is None:
            raise RuntimeError('l10_1 commander launcher is absent')
        launcher.invoke()
        root.update()
        check('after launcher')
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        if len(tops) != 1:
            raise RuntimeError('expected one journey Toplevel')
        panel = tops[0]
        panel_box['panel'] = panel
        panel.test_hooks['audio_backend'] = None
        panel.lift()
        panel.focus_force()
        panel.update()
        check('after panel focus')
        session = panel.test_hooks['session']
        path_entry = entries(panel)[0]

        def status():
            return panel.journey_status.cget('text')

        def snapshot():
            buf = io.StringIO()
            session.print_inspect(buf)
            return json.loads(buf.getvalue())

        def press(text):
            check('before %s' % text)
            button = find_button(panel, text)
            if button is None:
                raise RuntimeError('button %r is absent' % text)
            button.invoke()
            panel.update()

        def select_exit(needle):
            check('before exit %s' % needle)
            combo = find_combo(panel, True)
            values = [str(value) for value in combo['values']]
            index = next(i for i, value in enumerate(values)
                         if needle in value)
            combo.current(index)
            check('before exit event %s' % needle)
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()

        def select_actor(name):
            check('before actor %s' % name)
            combo = find_combo(panel, False)
            values = [str(value) for value in combo['values']]
            index = next(i for i, value in enumerate(values)
                         if name in value)
            combo.current(index)
            check('before actor event %s' % name)
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()

        def wait_level(level, entry, label):
            deadline = time.monotonic() + 180.0
            while time.monotonic() < deadline:
                check('wait %s' % label)
                panel.update()
                if (session.level == level and session.entry_point
                        and session.entry_point.get('name') == entry):
                    return
                time.sleep(0.02)
            raise RuntimeError('%s: %s/%s not reached; %r'
                               % (label, level, entry, status()))

        def wait_page(page, label):
            deadline = time.monotonic() + 180.0
            while time.monotonic() < deadline:
                check('wait %s' % label)
                panel.update()
                if session.view is not None:
                    if session.view['phrase_key'] != page:
                        raise RuntimeError('%s: page %s, not %s'
                                           % (label, session.view['phrase_key'],
                                              page))
                    return
                time.sleep(0.02)
            raise RuntimeError('%s: page %s not reached; %r'
                               % (label, page, status()))

        def choose(key):
            check('before reply %s' % key)
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            buttons = [child for child in frames[-1].winfo_children()
                       if child.winfo_class() == 'Button']
            index = list(session.view['selectable_keys']).index(key)
            buttons[index].invoke()
            panel.update()

        def shot(name):
            check('before capture %s' % name)
            hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
            from PIL import ImageGrab
            ImageGrab.grab(window=hwnd).save(
                os.path.join(os.path.dirname(shot_path), name + '.png'))

        check('before paid1 state')
        if (session.level != 'l10_1'
                or not session.entry_point
                or session.entry_point.get('name') != 'L10_1_e_L10_5'
                or [session.walker.x, session.walker.y] != [2454, 1186]
                or session.committed.get('L12_Colonel_povtor') != 1.0
                or session.quest_requests):
            raise RuntimeError('paid1 receiver is not the expected Colonel1 state')
        result['paid1'] = snapshot()

        step_start = [session.walker.x, session.walker.y]
        for label in ('Step down', 'Step up', 'Step left', 'Step right'):
            press(label)
            if [session.walker.x, session.walker.y] != step_start:
                break
        if [session.walker.x, session.walker.y] == step_start:
            raise RuntimeError('paid1 Step did not move')
        result['step'] = [session.walker.x, session.walker.y]

        path_entry.delete(0, 'end')
        path_entry.insert(0, paid2_path)
        check('before held paid2 load')
        press('Load journey')
        if 'Journey loaded from' not in status():
            raise RuntimeError('held paid2 Load did not succeed: %s' % status())
        held = snapshot()
        if (held['identity']['entry_point']['name'] != 'L10_1_e_L10_5'
                or [held['walker']['x'], held['walker']['y']] != [2454, 1186]
                or held['committed_overrides'].get('L12_Colonel_povtor') != 2.0
                or 'L06_MarvCapital_s1_GetAmulet'
                in held['committed_overrides']
                or held['quest_requests']):
            raise RuntimeError('held paid2 state mismatch: %r' % held)
        result['held_paid2'] = held

        select_exit('tg_exit_L10_2.scr')
        press('Take selected exit')
        wait_level('l10_2', 'L10_2_e_L10_1', 'palace approach')
        select_exit('tg_exit_L10_2_1.scr')
        press('Take selected exit')
        wait_level('l10_2_1', 'L10_2_1_e_L10_2', 'palace arrival')
        select_actor('L10_2_1.P251_King')
        press('Go to selected actor')
        wait_page(13482, 'King opening')
        result['offer'] = {'page': 13482,
                           'replies': list(session.view['selectable_keys'])}
        shot('01-king')

        offer_path = os.path.join(os.path.dirname(out_path),
                                  'c351-r2-open-offer.journey')
        if os.path.exists(offer_path):
            os.remove(offer_path)
        path_entry.delete(0, 'end')
        path_entry.insert(0, offer_path)
        before_offer = snapshot()
        press('Save journey')
        if 'Journey save refused' not in status():
            raise RuntimeError('open-offer Save did not refuse: %s' % status())
        if os.path.exists(offer_path):
            raise RuntimeError('open-offer Save created a file')
        if snapshot() != before_offer:
            raise RuntimeError('open-offer Save changed live state')
        result['offer_refusal'] = {'status': status(),
                                   'path': offer_path,
                                   'path_exists': False}

        for key, page in ((13483, 9042), (13485, 14946),
                          (13488, 9014), (13490, 15102),
                          (13493, 13494), (13496, 13498),
                          (13497, 9015), (13499, None)):
            choose(key)
            if page is not None:
                wait_page(page, 'page %s' % page)
            elif session.view is not None:
                raise RuntimeError('13499 did not close the page')
        earned = snapshot()
        result['earned'] = earned
        shot('02-earned')

        select_exit('tg_exit_L21_2.scr')
        press('Take selected exit')
        wait_level('l21_2', 'L21_2_e_L10_2_1', 'cave arrival')
        arrival = [session.walker.x, session.walker.y]
        if arrival != [3906, 2902]:
            raise RuntimeError('cave arrival is %r' % arrival)
        for step_index in range(2):
            before_step = [session.walker.x, session.walker.y]
            labels = (('Step down', 'Step up', 'Step left', 'Step right')
                      if step_index == 0 else
                      ('Step right', 'Step left', 'Step up', 'Step down'))
            for label in labels:
                press(label)
                if [session.walker.x, session.walker.y] != before_step:
                    break
            if [session.walker.x, session.walker.y] == before_step:
                raise RuntimeError('cave step did not move')
        walked = [session.walker.x, session.walker.y]
        if walked == arrival:
            raise RuntimeError('cave save position equals arrival')
        saved_path = os.path.join(os.path.dirname(out_path),
                                  'c351-r2-tk-produced.journey')
        if os.path.exists(saved_path):
            os.remove(saved_path)
        path_entry.delete(0, 'end')
        path_entry.insert(0, saved_path)
        press('Save journey')
        if 'Journey saved' not in status():
            raise RuntimeError('palace cave Save did not succeed: %s' % status())
        if not os.path.isfile(saved_path):
            raise RuntimeError('palace cave Save did not create a file')
        with open(saved_path, 'rb') as stream:
            saved_bytes = stream.read()
        if placed_checkpoint.document_profile(
                saved_bytes) != placed_checkpoint.PALACE_CAVE_WALK_PROFILE:
            raise RuntimeError('palace cave Save wrote the wrong profile')
        document = json.loads(saved_bytes.decode('utf-8'))
        if (document['identity']['entry_point']['name']
                != 'L21_2_e_L10_2_1'
                or [document['walker']['x'], document['walker']['y']] != walked
                or document['committed'] != earned['committed_overrides']
                or document['requests'] != earned['quest_requests']):
            raise RuntimeError('saved document does not match the live receiver')
        result['save'] = {
            'path': saved_path,
            'sha256': hashlib.sha256(saved_bytes).hexdigest(),
            'bytes': len(saved_bytes),
            'arrival': arrival,
            'walked': walked,
            'committed': document['committed'],
            'requests': document['requests'],
            'owner': [[row['item_reference'], row['amount']]
                      for row in document['owner']['items']],
            'ledger': document['script_owners'],
        }
        shot('03-saved')
        require_no_new_input(baseline, what='palace child run')
        panel.destroy()
        root.destroy()

    original_mainloop = tkinter.Tk.mainloop
    try:
        tkinter.Tk.mainloop = fake_mainloop
        input_play.main([
            '--play', 'l1_3',
            '--resume-checkpoint', paid1_path])
    finally:
        tkinter.Tk.mainloop = original_mainloop
    with open(out_path, 'w', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, sort_keys=True,
                  indent=2)
        stream.write('\n')


if __name__ == '__main__':
    main()
