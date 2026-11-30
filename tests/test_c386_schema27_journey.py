"""C386 r2: fail-closed background-safe schema27 widget proof (PORT_ONLY)."""
import ctypes
import hashlib
import io
import json
import os
import subprocess
import sys
import time
import unittest
import shutil  # noqa: E402
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from tests.test_tk_journey_panel import (  # noqa: E402
    GATE, _acquisition, _journey_status, _make_gated_tk, _probe_gate)
import input_play  # noqa: E402
import placed_checkpoint  # noqa: E402
import placed_terminal  # noqa: E402
import placed_session  # noqa: E402
import tkinter  # noqa: E402
from host_data import pak_data_dir  # noqa: E402

PAID = ('runs/c255-acq-20261121T000948Z-13404-338000/'
        'c342-shots/c342-paid2.journey')
CHILD_CASE = [None]


def sha(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()
def widgets(widget):
    found = [widget]
    for child in widget.winfo_children():
        found.extend(widgets(child))
    return found


def record_actions(tools, sink):
    for name in ('press', 'choose', 'select_exit', 'select_actor',
                 'set_path'):
        original = tools[name]

        def wrapped(*args, _name=name, _original=original):
            sink.append([_name] + [str(value) for value in args])
            return _original(*args)

        tools[name] = wrapped


def ui_state(panel):
    return {
        'entries': [w.get() for w in widgets(panel)
                    if w.winfo_class() == 'Entry'],
        'selectors': [
            {'values': [str(v) for v in w.cget('values')],
             'selected': str(w.get())}
            for w in widgets(panel) if w.winfo_class() == 'TCombobox']}



def run_viewer(case, argv, actions):
    created = []
    real_session = placed_terminal.PlacedTerminalSession

    def capture(*args, **kwargs):
        session = real_session(*args, **kwargs)
        created.append(session)
        return session

    original_mainloop = tkinter.Tk.mainloop
    real_toplevel = tkinter.Toplevel

    def gated_toplevel(*args, **kwargs):
        case.assertTrue(GATE, 'background-safe Tk gate is off')
        return real_toplevel(*args, **kwargs)

    def fake_mainloop(root, *args, **kwargs):
        actions(root, created)
        for window in list(root.winfo_children()):
            if window.winfo_class() == 'Toplevel':
                window.destroy()
        root.destroy()

    real_tk = tkinter.Tk
    gate_record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
    gated_tk = _make_gated_tk(
        case, lambda label: _probe_gate(case, label), gate_record, real_tk)
    try:
        with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
            with mock.patch.object(real_tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Toplevel',
                                       side_effect=gated_toplevel):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.main(argv)
    finally:
        tkinter.Tk.mainloop = original_mainloop
    return created


def panel_tools(case, root, panel, created):
    def gate(label):
        _probe_gate(case, label)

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
                if values and any('tg_' in value for value in values) == exits:
                    return child
            found = find_combo(child, exits)
            if found is not None:
                return found
        return None

    def entries():
        found = []

        def walk(widget):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                walk(child)
        walk(panel)
        return found

    def press(text):
        gate('before widget %s' % text)
        button = find_button(panel, text)
        case.assertIsNotNone(button, text)
        button.invoke()
        gate('after widget %s' % text)
        panel.update()

    def choose(key):
        frames = [c for c in panel.winfo_children()
                  if c.winfo_class() == 'Frame']
        buttons = [c for c in frames[-1].winfo_children()
                   if c.winfo_class() == 'Button']
        keys = list(created[0].view['selectable_keys'])
        gate('before reply %s' % key)
        buttons[keys.index(key)].invoke()
        gate('after reply %s' % key)
        panel.update()

    def select_exit(needle):
        combo = find_combo(panel, True)
        values = [str(value) for value in combo['values']]
        gate('before exit %s' % needle)
        combo.current(next(i for i, value in enumerate(values)
                           if needle in value))
        combo.event_generate('<<ComboboxSelected>>')
        gate('after exit %s' % needle)
        panel.update()

    def select_actor(name):
        combo = find_combo(panel, False)
        values = [str(value) for value in combo['values']]
        gate('before actor %s' % name)
        combo.current(next(i for i, value in enumerate(values)
                           if name in value))
        combo.event_generate('<<ComboboxSelected>>')
        gate('after actor %s' % name)
        panel.update()

    def set_path(value):
        gate('before path edit')
        entry = entries()[0]
        entry.delete(0, 'end')
        entry.insert(0, value)
        gate('after path edit')

    def wait_page(page, timeout=60.0):
        gate('before page wait %s' % page)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            panel.update()
            view = created[0].view
            if (page is None and view is None) or (
                    view is not None and view['phrase_key'] == page):
                return
            time.sleep(0.02)
        case.fail('page %r not reached' % page)

    def wait_level(level, entry, timeout=60.0):
        gate('before level wait %s' % level)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            panel.update()
            session = created[0]
            if (session.level == level and session.entry_point
                    and session.entry_point.get('name') == entry):
                return
            time.sleep(0.02)
        case.fail('%s/%s not reached' % (level, entry))

    def snapshot():
        gate('before inspect')
        buf = io.StringIO()
        created[0].print_inspect(buf)
        return json.loads(buf.getvalue())

    def status():
        gate('before status read')
        return _journey_status(panel)

    return {'gate': gate, 'find_text': find_text,
            'press': press, 'choose': choose, 'select_exit': select_exit,
            'select_actor': select_actor, 'set_path': set_path,
            'wait_page': wait_page, 'wait_level': wait_level,
            'snapshot': snapshot, 'entries': entries, 'status': status}


def producer_child(case, out_dir):
    saved = os.path.join(out_dir, 'earned-schema27.journey')
    saved29 = os.path.join(out_dir, 'earned-schema29.journey')
    invalid = os.path.join(out_dir, 'altered-l11.journey')
    events = []
    action_log = []

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'commander payment journey' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before paid2 launcher')
        launchers[0].invoke()
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        case.assertEqual(len(tops), 1)
        panel = tops[0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        tools['select_exit']('tg_exit_L10_2.scr')
        tools['press']('Take selected exit')
        tools['wait_level']('l10_2', 'L10_2_e_L10_1')
        tools['select_exit']('tg_exit_L10_2_1.scr')
        tools['press']('Take selected exit')
        tools['wait_level']('l10_2_1', 'L10_2_1_e_L10_2')
        tools['select_actor']('L10_2_1.P251_King')
        tools['press']('Go to selected actor')
        tools['wait_page'](13482)
        for key, page in ((13483, 9042), (13485, 14946), (13488, 9014),
                          (13490, 15102), (13493, 13494), (13496, 13498),
                          (13497, 9015), (13499, None)):
            tools['choose'](key)
            tools['wait_page'](page)
        tools['select_actor']('L10_2_1.P251_King')
        tools['press']('Go to selected actor')
        tools['wait_page'](13503)
        for key, page in ((13504, 13506), (13507, None)):
            tools['choose'](key)
            tools['wait_page'](page)
        case.assertEqual(created[0].committed[
            'L11_Turbern_King_povtor'], 2.0)
        tools['select_actor']('L10_2_1.P251_King')
        tools['press']('Go to selected actor')
        tools['wait_page'](13510)
        tools['choose'](12873)
        tools['wait_page'](None)
        tools['select_exit']('tg_exit_L21_2.scr')
        tools['press']('Take selected exit')
        tools['wait_level']('l21_2', 'L21_2_e_L10_2_1')
        before_step = [created[0].walker.x, created[0].walker.y]
        for label in ('Step down', 'Step up', 'Step left', 'Step right'):
            tools['press'](label)
            if [created[0].walker.x, created[0].walker.y] != before_step:
                break
        case.assertNotEqual([created[0].walker.x, created[0].walker.y],
                            before_step)
        tools['set_path'](saved)
        tools['press']('Save journey')
        case.assertIn('Journey saved', tools['status']())
        payload = open(saved, 'rb').read()
        case.assertEqual(placed_checkpoint.document_profile(payload),
                         placed_checkpoint.POST_AUDIENCE_PROFILE)
        document = json.loads(payload)
        case.assertEqual(document['committed'][
            'L11_Turbern_King_povtor'], 2.0)
        events.append(('saved', tools['snapshot'](), sha(saved)))
        bad = json.loads(payload)
        bad['committed']['L11_Turbern_King_povtor'] = 1.0
        with open(invalid, 'wb') as stream:
            stream.write(json.dumps(
                bad, sort_keys=True, ensure_ascii=False).encode('utf-8'))
        before_second_step = [created[0].walker.x, created[0].walker.y]
        for label in ('Step down', 'Step up', 'Step left', 'Step right'):
            tools['press'](label)
            if [created[0].walker.x, created[0].walker.y] != before_second_step:
                break
        case.assertNotEqual([created[0].walker.x, created[0].walker.y],
                            before_second_step)
        held = tools['snapshot']()
        events.append(('held-before-refusal', held, ui_state(panel)))
        selections = [str(c.get()) for c in panel.winfo_children()
                      if c.winfo_class() == 'TCombobox']
        invalid_sha = sha(invalid)
        saved_sha = sha(saved)
        tools['set_path'](invalid)
        tools['press']('Load journey')
        case.assertIn('post-audience committed state is not the exact closed '
                      'P251 palace progress', tools['status']())
        case.assertEqual(tools['snapshot'](), held)
        case.assertEqual([str(c.get()) for c in panel.winfo_children()
                          if c.winfo_class() == 'TCombobox'], selections)
        case.assertEqual(sha(invalid), invalid_sha)
        case.assertEqual(sha(saved), saved_sha)
        events.append(('refused', tools['snapshot'](), invalid_sha,
                       ui_state(panel)))
        tools['set_path'](saved)
        tools['press']('Load journey')
        restored = tools['snapshot']()
        case.assertEqual(restored['walker']['x'], document['walker']['x'])
        case.assertEqual(restored['walker']['y'], document['walker']['y'])
        for key in ('committed_overrides', 'current_owner', 'quest_requests',
                    'script_owners', 'party', 'party_result',
                    'calculated_diary_rows'):
            case.assertEqual(restored[key], held[key])
        events.append(('retried', restored, saved_sha, ui_state(panel)))
        before_reply = restored
        tools['select_exit']('tg_exit_L10_5.scr')
        tools['press']('Take selected exit')
        tools['wait_level']('l10_5', 'L10_5_e_L21_2')
        tools['select_exit']('tg_exit_L10_1.scr')
        tools['press']('Take selected exit')
        tools['wait_level']('l10_1', 'L10_1_e_L10_5')
        tools['select_actor']('L10.P540_Turbernian_Commander')
        tools['press']('Go to selected actor')
        tools['wait_page'](7649)
        pre_reply = tools['snapshot']()
        events.append(('pre-7651', pre_reply))
        tools['choose'](7651)
        tools['wait_page'](None)
        after = tools['snapshot']()
        expected = dict(pre_reply['committed_overrides'])
        expected['L12_Colonel_povtor'] = 1.0
        case.assertEqual(after['committed_overrides'], expected)
        for key in ('current_owner', 'quest_requests', 'script_owners',
                    'party', 'party_result', 'calculated_diary_rows'):
            case.assertEqual(after[key], pre_reply[key])
        case.assertEqual(after['calculated_diary'],
                         {'roots': [], 'pending': []})
        events.append(('held-7651', after, sha(saved)))
        saved29 = os.path.join(out_dir, 'earned-schema29.journey')
        tools['set_path'](saved29)
        tools['press']('Save journey')
        case.assertIn('Journey saved', tools['status']())
        payload29 = open(saved29, 'rb').read()
        case.assertEqual(placed_checkpoint.document_profile(payload29),
                         placed_checkpoint.POST_7651_PROFILE)
        document29 = json.loads(payload29)
        case.assertEqual(document29['committed'][
            'L11_Turbern_King_povtor'], 2.0)
        case.assertEqual(document29['committed'][
            'L12_Colonel_povtor'], 1.0)
        events.append(('saved-7651', tools['snapshot'](), sha(saved29)))

    run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint',
                      os.path.join(ROOT, PAID)], actions)
    manifest = {'pid': os.getpid(), 'parent_pid': os.getppid(),
                'argv': sys.argv, 'cwd': os.getcwd(),
                'events': events, 'actions': action_log,
                'saved_sha256': sha(saved),
                'saved29_sha256': sha(saved29),
                'invalid_sha256': sha(invalid)}
    with open(os.path.join(out_dir, 'producer.json'), 'w',
              encoding='utf-8') as stream:
        json.dump(manifest, stream, ensure_ascii=False, indent=2)


def fresh_child(case, out_dir):
    saved = os.path.join(out_dir, 'earned-schema27.journey')
    events = []
    action_log = []

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launcher = tools['find_text'](root, 'post-audience cave journey')
        case.assertIsNotNone(launcher)
        tools['gate']('before schema27 launcher')
        launcher.invoke()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'][0]
        tools = panel_tools(case, root, panel, created)
        tools['select_exit']('tg_exit_L10_5.scr')
        tools['press']('Take selected exit')
        tools['wait_level']('l10_5', 'L10_5_e_L21_2')
        tools['select_exit']('tg_exit_L10_1.scr')
        tools['press']('Take selected exit')
        tools['wait_level']('l10_1', 'L10_1_e_L10_5')
        tools['select_actor']('L10.P540_Turbernian_Commander')
        tools['press']('Go to selected actor')
        tools['wait_page'](7649)
        state = tools['snapshot']()
        case.assertEqual(list(created[0].view['selectable_keys']),
                         [7650, 7651])
        events.append(('fresh-7649', state, sha(saved)))

    run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved], actions)
    with open(os.path.join(out_dir, 'fresh.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(),
                   'events': events, 'actions': action_log,
                   'saved_sha256': sha(saved)}, stream,
                  ensure_ascii=False, indent=2)


def continuous_fresh_child(case, out_dir):
    saved29 = os.path.join(out_dir, 'earned-schema29.journey')
    action_log = []
    events = []
    handler = {'calls': 0, 'returns': []}
    real_choose = placed_session.PlacedSession.choose

    def counted(self, key, *args, **kwargs):
        returned = real_choose(self, key, *args, **kwargs)
        handler['calls'] += 1
        handler['returns'].append({'key': key,
                                   'last_reply': self.last_reply})
        return returned

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-7651' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before saved29 launcher')
        launchers[0].invoke()
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        case.assertEqual(len(tops), 1)
        panel = tops[0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        events.append(('restored', tools['snapshot'](), ui_state(panel)))
        tools['select_actor']('L10.P540_Turbernian_Commander')
        tools['press']('Go to selected actor')
        tools['press']('Open / nearest speaker')
        tools['wait_page'](7644)
        before = tools['snapshot']()
        tools['choose'](7645)
        tools['wait_page'](None)
        after = tools['snapshot']()
        expected = dict(before['committed_overrides'])
        expected['L12_Colonel_povtor'] = 2.0
        case.assertEqual(after['committed_overrides'], expected)
        case.assertEqual(after['quest_requests'], before['quest_requests'])
        case.assertEqual(after['script_owners'], before['script_owners'])
        events.append(('7645', after, ui_state(panel)))

    with mock.patch.object(placed_session.PlacedSession, 'choose', counted):
        run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved29],
                   actions)
    with open(os.path.join(out_dir, 'continuous-fresh.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(),
                   'events': events, 'actions': action_log,
                   'handler': handler, 'saved29_sha256': sha(saved29)},
                  stream, ensure_ascii=False, indent=2)


def reward_child(case, out_dir):
    source29 = os.path.join(out_dir, 'earned-schema29.journey')
    saved26 = os.path.join(out_dir, 'earned-schema26.journey')
    invalid26 = os.path.join(out_dir, 'altered-branch-schema26.journey')
    events = []
    action_log = []
    handler = {'calls': 0, 'keys': []}
    real_choose = placed_session.PlacedSession.choose

    def counted(self, key, *args, **kwargs):
        returned = real_choose(self, key, *args, **kwargs)
        handler['calls'] += 1
        handler['keys'].append(key)
        return returned

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-7651' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before C450 launcher')
        launchers[0].invoke()
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        case.assertEqual(len(tops), 1)
        panel = tops[0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        events.append(('restored', tools['snapshot'](), ui_state(panel)))
        tools['select_actor']('L10.P540_Turbernian_Commander')
        tools['press']('Go to selected actor')
        tools['press']('Open / nearest speaker')
        tools['wait_page'](7644)
        keys = list(created[0].view['selectable_keys'])
        case.assertEqual(keys, [7645, 7646])
        opening = tools['snapshot']()
        events.append(('page7644', opening, ui_state(panel)))
        tools['choose'](7646)
        tools['wait_page'](8390)
        keys = list(created[0].view['selectable_keys'])
        case.assertEqual(keys, [7634, 7635])
        before = tools['snapshot']()
        events.append(('page8390', before, ui_state(panel)))
        tools['choose'](7634)
        tools['wait_page'](10433)
        granted = tools['snapshot']()
        owner_open = sorted((row['item_reference'], row['amount'])
                            for row in opening['current_owner']['items'])
        owner_before = sorted((row['item_reference'], row['amount'])
                              for row in before['current_owner']['items'])
        owner_after = sorted((row['item_reference'], row['amount'])
                             for row in granted['current_owner']['items'])
        case.assertEqual(owner_open, [(532, 1), (812, 995)])
        case.assertEqual(owner_before, [(532, 2), (812, 995)])
        case.assertEqual(owner_after, owner_before)
        case.assertEqual(granted['quest_requests'], before['quest_requests'])
        case.assertEqual(granted['script_owners'], before['script_owners'])
        events.append(('granted', granted, ui_state(panel)))
        tools['press']('Dismiss')
        tools['wait_page'](None)
        closed = tools['snapshot']()
        case.assertEqual(closed['last_reply'], 7634)
        events.append(('dismissed', closed, ui_state(panel)))
        tools['set_path'](saved26)
        tools['press']('Save journey')
        case.assertIn('Journey saved', tools['status']())
        with open(saved26, 'rb') as stream:
            raw = stream.read()
        case.assertEqual(placed_checkpoint.document_profile(raw),
                         placed_checkpoint.POST_8390_PROFILE)
        payload = json.loads(raw)
        case.assertEqual(payload['branch'], 7634)
        case.assertEqual(payload['committed'], closed['committed_overrides'])
        case.assertEqual(sorted((row['item_reference'], row['amount'])
                                for row in payload['owner']['items']),
                         [(532, 2), (812, 995)])
        events.append(('saved26', tools['snapshot'](), sha(saved26)))
        with open(invalid26, 'wb') as stream:
            bad = dict(payload, branch=7635)
            stream.write(json.dumps(bad, sort_keys=True,
                                    ensure_ascii=False).encode('utf-8'))
        before_step = [created[0].walker.x, created[0].walker.y]
        for label in ('Step down', 'Step up', 'Step left', 'Step right'):
            tools['press'](label)
            if [created[0].walker.x, created[0].walker.y] != before_step:
                break
        case.assertNotEqual([created[0].walker.x, created[0].walker.y],
                            before_step)
        held = tools['snapshot']()
        held_ui = ui_state(panel)
        valid_sha = sha(saved26)
        invalid_sha = sha(invalid26)
        tools['set_path'](invalid26)
        tools['press']('Load journey')
        case.assertIn('post-8390 branch', tools['status']())
        case.assertEqual(tools['snapshot'](), held)
        case.assertEqual(ui_state(panel)['selectors'], held_ui['selectors'])
        case.assertEqual(ui_state(panel)['entries'], [invalid26])
        case.assertEqual(sha(saved26), valid_sha)
        case.assertEqual(sha(invalid26), invalid_sha)
        events.append(('held-refused', held, held_ui))
        tools['set_path'](saved26)
        tools['press']('Load journey')
        case.assertIn('Journey loaded from', tools['status']())
        retried = tools['snapshot']()
        case.assertEqual(retried['committed_overrides'], payload['committed'])
        case.assertEqual(retried['quest_requests'], payload['requests'])
        case.assertEqual([retried['walker']['x'], retried['walker']['y']],
                         [payload['walker']['x'], payload['walker']['y']])
        events.append(('held-retried', retried, ui_state(panel)))

    with mock.patch.object(placed_session.PlacedSession, 'choose', counted):
        run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', source29],
                   actions)
    with open(os.path.join(out_dir, 'reward.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(),
                   'events': events, 'actions': action_log,
                   'handler': handler, 'source29_sha256': sha(source29),
                   'saved26_sha256': sha(saved26),
                   'invalid26_sha256': sha(invalid26)},
                  stream, ensure_ascii=False, indent=2)


def reward_fresh_child(case, out_dir):
    saved26 = os.path.join(out_dir, 'earned-schema26.journey')
    events = []
    action_log = []
    handler = {'calls': 0}
    real_choose = placed_session.PlacedSession.choose

    def counted(self, key, *args, **kwargs):
        handler['calls'] += 1
        return real_choose(self, key, *args, **kwargs)

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-8390' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before fresh schema26 launcher')
        launchers[0].invoke()
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        case.assertEqual(len(tops), 1)
        panel = tops[0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        initial = tools['snapshot']()
        case.assertIsNone(initial['page'])
        events.append(('restored', initial, ui_state(panel)))
        if os.environ.get('ZLATO2RE_C459_FRESH_INVENTORY') == '1':
            tools['press']('Inventory')
            children = [w for w in widgets(panel)
                        if w.winfo_class() == 'Toplevel' and w is not panel]
            case.assertEqual(len(children), 1)
            listing = [w for w in widgets(children[0])
                       if w.winfo_class() == 'Listbox'][0]
            recipient = [w for w in widgets(children[0])
                         if w.winfo_class() == 'Listbox'][1]
            detail = [w for w in widgets(children[0])
                      if w.winfo_class() == 'Text'][0]
            selector = [w for w in widgets(children[0])
                        if w.winfo_class() == 'Entry'][0]
            rows = list(listing.get(0, 'end'))
            recipients = list(recipient.get(0, 'end'))
            case.assertEqual(rows, ['1. Деньги  x995',
                                    '2. Качественный стальной меч  x2'])
            case.assertTrue(any('MON_1_0_1' in row and 'amount=5' in row
                                for row in recipients))
            selector.insert(0, '2')
            tools['press']('Inspect exact selector')
            text = detail.get('1.0', 'end')
            case.assertIn('amount=2', text)
            case.assertIn('packaged_name: Качественный стальной меч', text)
            capture = {'rows': rows, 'recipients': recipients, 'detail': text,
                       'total': [w.cget('text') for w in widgets(children[0])
                                 if w.winfo_class() == 'Label'
                                 and 'Carried total' in w.cget('text')]}
            events.append(('inventory', capture, ui_state(panel)))
            tools['press']('Close inventory')
        tools['select_actor']('L10.P540_Turbernian_Commander')
        tools['press']('Go to selected actor')
        tools['press']('Open / nearest speaker')
        tools['wait_page'](7644)
        case.assertEqual(list(created[0].view['selectable_keys']),
                         [7645, 7646])
        after = tools['snapshot']()
        case.assertEqual(after['committed_overrides'],
                         initial['committed_overrides'])
        case.assertEqual(after['quest_requests'], initial['quest_requests'])
        case.assertEqual(after['script_owners'], initial['script_owners'])
        case.assertEqual(after['current_owner'], initial['current_owner'])
        events.append(('no-regrant', after, ui_state(panel)))

    with mock.patch.object(placed_session.PlacedSession, 'choose', counted):
        run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved26],
                   actions)
    with open(os.path.join(out_dir, 'reward-fresh.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(),
                   'events': events, 'actions': action_log,
                   'handler': handler, 'saved26_sha256': sha(saved26)},
                  stream, ensure_ascii=False, indent=2)


def inventory_child(case, out_dir):
    saved26 = os.path.join(out_dir, 'earned-schema26.journey')
    invalid26 = os.path.join(out_dir, 'altered-branch-schema26.journey')
    events = []
    action_log = []

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-8390' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before inventory launcher')
        launchers[0].invoke()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'][0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        initial = tools['snapshot']()
        tools['press']('Inventory')
        tops = [w for w in widgets(panel) if w.winfo_class() == 'Toplevel'
                and w is not panel]
        case.assertEqual(len(tops), 1)
        window = tops[0]
        listing = [w for w in widgets(window)
                   if w.winfo_class() == 'Listbox'][0]
        recipient = [w for w in widgets(window)
                     if w.winfo_class() == 'Listbox'][1]
        detail = [w for w in widgets(window)
                  if w.winfo_class() == 'Text'][0]
        rows = list(listing.get(0, 'end'))
        recipients = list(recipient.get(0, 'end'))
        case.assertTrue(any('x995' in row for row in rows))
        case.assertTrue(any('x2' in row and 'меч' in row.lower()
                            for row in rows), rows)
        case.assertTrue(any('MON_1_0_1' in row and 'amount=5' in row
                            for row in recipients))
        capture = {'rows': rows, 'recipients': recipients,
                   'total': [w.cget('text') for w in widgets(window)
                             if w.winfo_class() == 'Label'
                             and 'Carried total' in w.cget('text')]}
        events.append(('opened', capture, ui_state(panel)))
        selector = [w for w in widgets(window)
                    if w.winfo_class() == 'Entry'][0]
        selector.delete(0, 'end')
        selector.insert(0, '2')
        tools['press']('Inspect exact selector')
        good_detail = detail.get('1.0', 'end')
        case.assertIn('amount=2', good_detail)
        case.assertIn('packaged_name: Качественный стальной меч', good_detail)
        case.assertNotIn('refused', good_detail.lower())
        valid = tools['snapshot']()
        valid_sha = sha(saved26)
        selector.delete(0, 'end')
        selector.insert(0, '9:9')
        tools['press']('Inspect exact selector')
        case.assertIn('Item detail refused', detail.get('1.0', 'end'))
        case.assertEqual(tools['snapshot'](), valid)
        case.assertEqual(list(listing.get(0, 'end')), rows)
        case.assertEqual(sha(saved26), valid_sha)
        events.append(('refused', {'detail': detail.get('1.0', 'end'),
                                   'rows': list(listing.get(0, 'end'))},
                       ui_state(panel)))
        selector.delete(0, 'end')
        selector.insert(0, '2')
        tools['press']('Inspect exact selector')
        case.assertEqual(detail.get('1.0', 'end'), good_detail)
        case.assertEqual(tools['snapshot'](), initial)
        events.append(('retried', {'detail': detail.get('1.0', 'end'),
                                   'rows': list(listing.get(0, 'end'))},
                       ui_state(panel)))
        def view():
            return {
                'window_id': id(window),
                'rows': list(listing.get(0, 'end')),
                'selection': list(listing.curselection()),
                'detail': detail.get('1.0', 'end'),
                'total': [w.cget('text') for w in widgets(window)
                          if w.winfo_class() == 'Label'
                          and 'Carried total' in w.cget('text')],
                'selector': selector.get(),
                'path': [w.get() for w in widgets(panel)
                         if w.winfo_class() == 'Entry']}

        held = {'view': view(), 'session': tools['snapshot'](),
                'valid_sha': sha(saved26), 'invalid_sha': sha(invalid26)}
        tools['set_path'](invalid26)
        tools['press']('Load journey')
        case.assertIn('post-8390 branch', tools['status']())
        after_bad = view()
        case.assertEqual(after_bad.pop('path'), [invalid26, '2'])
        expected_bad = dict(held['view'])
        expected_bad.pop('path')
        case.assertEqual(after_bad, expected_bad)
        case.assertEqual(tools['snapshot'](), held['session'])
        case.assertEqual(sha(saved26), held['valid_sha'])
        case.assertEqual(sha(invalid26), held['invalid_sha'])
        events.append(('held-refused', held, after_bad))
        tools['set_path'](saved26)
        tools['press']('Load journey')
        case.assertIn('Journey loaded from', tools['status']())
        after_good = view()
        case.assertEqual(after_good.pop('path'), [saved26, '2'])
        case.assertEqual(after_good['window_id'], held['view']['window_id'])
        case.assertEqual(after_good['rows'], held['view']['rows'])
        case.assertEqual(after_good['total'], held['view']['total'])
        case.assertEqual(after_good['selector'], held['view']['selector'])
        case.assertEqual(tools['snapshot'](), held['session'])
        case.assertEqual(id(window), held['view']['window_id'])
        events.append(('held-retried', after_good, ui_state(panel)))

    run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved26],
               actions)
    with open(os.path.join(out_dir, 'inventory.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(),
                   'events': events, 'actions': action_log,
                   'saved26_sha256': sha(saved26)},
                  stream, ensure_ascii=False, indent=2)


def inventory_fresh_child(case, out_dir):
    saved26 = os.path.join(out_dir, 'earned-schema26.journey')
    events = []
    action_log = []
    handler = {'calls': 0}
    real_choose = placed_session.PlacedSession.choose

    def counted(self, key, *args, **kwargs):
        handler['calls'] += 1
        return real_choose(self, key, *args, **kwargs)

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-8390' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before fresh inventory launcher')
        launchers[0].invoke()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'][0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        initial = tools['snapshot']()
        case.assertIsNone(initial['page'])
        tools['press']('Inventory')
        tops = [w for w in widgets(panel) if w.winfo_class() == 'Toplevel'
                and w is not panel]
        case.assertEqual(len(tops), 1)
        window = tops[0]
        listing = [w for w in widgets(window)
                   if w.winfo_class() == 'Listbox'][0]
        recipient = [w for w in widgets(window)
                     if w.winfo_class() == 'Listbox'][1]
        detail = [w for w in widgets(window)
                  if w.winfo_class() == 'Text'][0]
        selector = [w for w in widgets(window)
                    if w.winfo_class() == 'Entry'][0]
        rows = list(listing.get(0, 'end'))
        recipients = list(recipient.get(0, 'end'))
        case.assertTrue(any('x995' in row for row in rows))
        case.assertTrue(any('x2' in row and 'меч' in row.lower()
                            for row in rows))
        case.assertTrue(any('MON_1_0_1' in row and 'amount=5' in row
                            for row in recipients))
        events.append(('restored', {'rows': rows, 'recipients': recipients,
                                    'session': initial},
                       ui_state(panel)))
        selector.delete(0, 'end')
        selector.insert(0, '2')
        tools['press']('Inspect exact selector')
        detail_text = detail.get('1.0', 'end')
        case.assertIn('amount=2', detail_text)
        case.assertIn('packaged_name: Качественный стальной меч', detail_text)
        case.assertEqual(tools['snapshot'](), initial)
        events.append(('sword-detail', {'detail': detail_text,
                                        'rows': list(listing.get(0, 'end'))},
                       ui_state(panel)))

    with mock.patch.object(placed_session.PlacedSession, 'choose', counted):
        run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved26],
                   actions)
    with open(os.path.join(out_dir, 'inventory-fresh.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(),
                   'events': events, 'actions': action_log,
                   'handler': handler, 'saved26_sha256': sha(saved26)},
                  stream, ensure_ascii=False, indent=2)


def repeat_choice_child(case, out_dir):
    saved26 = os.path.join(out_dir, 'earned-schema26.journey')
    events = []
    input_sha = sha(saved26)
    action_log = []
    handler = {'calls': 0, 'keys': []}
    real_choose = placed_session.PlacedSession.choose

    def counted(self, key, *args, **kwargs):
        returned = real_choose(self, key, *args, **kwargs)
        handler['calls'] += 1
        handler['keys'].append(key)
        return returned

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-8390' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before C456 repeat launcher')
        launchers[0].invoke()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'][0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        initial = tools['snapshot']()
        case.assertIsNone(initial['page'])
        events.append(('restored', initial, ui_state(panel)))
        tools['select_actor']('L10.P540_Turbernian_Commander')
        tools['press']('Go to selected actor')
        tools['press']('Open / nearest speaker')
        tools['wait_page'](7644)
        case.assertEqual(list(created[0].view['selectable_keys']),
                         [7645, 7646])
        opening = tools['snapshot']()
        tools['choose'](7646)
        tools['wait_page'](8390)
        after7646 = tools['snapshot']()
        case.assertEqual(sorted((row['item_reference'], row['amount'])
                                for row in after7646['current_owner']['items']),
                         [(532, 2), (812, 995)])
        case.assertEqual(after7646['committed_overrides'],
                         opening['committed_overrides'])
        case.assertEqual(after7646['quest_requests'],
                         opening['quest_requests'])
        case.assertEqual(after7646['script_owners'],
                         opening['script_owners'])
        events.append(('page8390', after7646, ui_state(panel)))
        with open(saved26, 'rb') as stream:
            branch = json.load(stream)['branch']
        tools['choose'](branch)
        tools['wait_page'](10433 if branch == 7634 else 7648)
        chosen = tools['snapshot']()
        case.assertEqual(sorted((row['item_reference'], row['amount'])
                                for row in chosen['current_owner']['items']),
                         [(532, 2), (812, 995)])
        case.assertEqual(chosen['quest_requests'],
                         opening['quest_requests'])
        events.append(('continued', chosen, ui_state(panel)))
        if os.environ.get('ZLATO2RE_C457_TERMINAL') == '1':
            if branch == 7634:
                tools['choose'](7637)
                tools['wait_page'](7640)
                terminal = tools['snapshot']()
                tools['press']('Dismiss')
                tools['wait_page'](None)
            else:
                tools['choose'](4526)
                tools['wait_page'](None)
                terminal = tools['snapshot']()
            case.assertEqual(sorted((row['item_reference'], row['amount'])
                                    for row in terminal['current_owner']['items']),
                             [(532, 2), (812, 995)])
            case.assertEqual(terminal['quest_requests'],
                             opening['quest_requests'])
            events.append(('terminal', terminal, ui_state(panel)))
        if os.environ.get('ZLATO2RE_C458_TERMINAL') == '1':
            terminal_doc = os.path.join(out_dir, 'saved-as-terminal.journey')
            bad_doc = os.path.join(out_dir, 'bad-terminal.journey')
            tools['set_path'](terminal_doc)
            tools['press']('Save journey')
            case.assertIn('Journey saved', tools['status']())
            with open(terminal_doc, 'rb') as stream:
                raw = stream.read()
            payload = json.loads(raw)
            case.assertEqual(payload['boundary'], 'terminal_closed')
            case.assertEqual(payload['branch'], branch)
            case.assertEqual(payload['terminal_reply'],
                             7637 if branch == 7634 else 4526)
            events.append(('terminal-saved', {'sha256': sha(terminal_doc),
                                              'branch': payload['branch']}))
            tools['press']('Inventory')
            children = [w for w in widgets(panel)
                        if w.winfo_class() == 'Toplevel' and w is not panel]
            case.assertEqual(len(children), 1)
            listing = [w for w in widgets(children[0])
                       if w.winfo_class() == 'Listbox'][0]
            case.assertEqual(list(listing.get(0, 'end')),
                             ['1. Деньги  x995',
                              '2. Качественный стальной меч  x2'])
            recipient = [w for w in widgets(children[0])
                         if w.winfo_class() == 'Listbox'][1]
            detail = [w for w in widgets(children[0])
                      if w.winfo_class() == 'Text'][0]
            selector = [w for w in widgets(children[0])
                        if w.winfo_class() == 'Entry'][0]
            total = [w.cget('text') for w in widgets(children[0])
                     if w.winfo_class() == 'Label'
                     and 'Carried total' in w.cget('text')]
            held_view = {'window_id': id(children[0]),
                         'rows': list(listing.get(0, 'end')),
                         'recipients': list(recipient.get(0, 'end')),
                         'detail': detail.get('1.0', 'end'),
                         'total': total, 'selector': selector.get(),
                         'path': ui_state(panel)['entries'],
                         'session': tools['snapshot']()}
            events.append(('held-view', held_view))
            held = held_view['session']
            bad = dict(payload, terminal_reply=(
                7637 if payload['terminal_reply'] == 4526 else 4526))
            with open(bad_doc, 'wb') as stream:
                stream.write(json.dumps(bad, sort_keys=True,
                                        ensure_ascii=False).encode('utf-8'))
            valid_sha = sha(terminal_doc)
            bad_sha = sha(bad_doc)
            tools['set_path'](bad_doc)
            held_view['path'] = ui_state(panel)['entries']
            tools['press']('Load journey')
            case.assertIn('terminal boundary does not match',
                          tools['status']())
            case.assertEqual(tools['snapshot'](), held)
            case.assertEqual(list(listing.get(0, 'end')),
                             ['1. Деньги  x995',
                              '2. Качественный стальной меч  x2'])
            case.assertEqual(list(recipient.get(0, 'end')),
                             held_view['recipients'])
            case.assertEqual(detail.get('1.0', 'end'), held_view['detail'])
            case.assertEqual([w.cget('text') for w in widgets(children[0])
                              if w.winfo_class() == 'Label'
                              and 'Carried total' in w.cget('text')],
                             held_view['total'])
            case.assertEqual(selector.get(), held_view['selector'])
            case.assertEqual(ui_state(panel)['entries'], held_view['path'])
            case.assertEqual(sha(terminal_doc), valid_sha)
            case.assertEqual(sha(bad_doc), bad_sha)
            events.append(('terminal-refused', held))
            tools['set_path'](terminal_doc)
            tools['press']('Load journey')
            case.assertIn('Journey loaded from', tools['status']())
            case.assertEqual(list(listing.get(0, 'end')),
                             ['1. Деньги  x995',
                              '2. Качественный стальной меч  x2'])
            case.assertEqual(sha(terminal_doc), valid_sha)
            events.append(('terminal-retried', tools['snapshot']()))
            tools['press']('Close inventory')
            tools['select_actor']('L10.P540_Turbernian_Commander')
            tools['press']('Go to selected actor')
            tools['press']('Open / nearest speaker')
            tools['wait_page'](7644)
            reopened = tools['snapshot']()
            case.assertEqual(sorted((row['item_reference'], row['amount'])
                                    for row in reopened['current_owner']['items']),
                             [(532, 2), (812, 995)])
            case.assertEqual(list(created[0].view['selectable_keys']),
                             [7645, 7646])
            events.append(('reopened-no-regrant', reopened, ui_state(panel)))
        tools['press']('Dismiss')
        tools['wait_page'](None)
        closed = tools['snapshot']()
        if os.environ.get('ZLATO2RE_C457_TERMINAL') == '1':
            case.assertIn(closed['last_reply'],
                          placed_checkpoint.POST_8390_TERMINAL)
        else:
            case.assertEqual(closed['last_reply'], branch)
        events.append(('dismissed', closed, ui_state(panel)))
        if os.environ.get('ZLATO2RE_C456_SAVE_AS') == '1':
            output = os.path.join(out_dir, 'saved-as-second.journey')
            tools['set_path'](output)
            tools['press']('Save journey')
            case.assertIn('Journey saved', tools['status']())
            with open(saved26, 'rb') as stream:
                original = stream.read()
            with open(output, 'rb') as stream:
                written = stream.read()
            case.assertEqual(placed_checkpoint.document_profile(written),
                             placed_checkpoint.POST_8390_PROFILE)
            case.assertEqual(json.loads(written)['branch'],
                             json.loads(original)['branch'])
            case.assertEqual(sha(saved26), input_sha)
            events.append(('saved-second', {'sha256': sha(output)}))

    with mock.patch.object(placed_session.PlacedSession, 'choose', counted):
        run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved26],
                   actions)
    with open(os.path.join(out_dir, 'repeat-choice.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(), 'events': events,
                   'actions': action_log, 'handler': handler,
                   'saved26_sha256': sha(saved26)},
                  stream, ensure_ascii=False, indent=2)


def post_readmit_child(case, out_dir):
    saved26 = os.path.join(out_dir, 'earned-schema26.journey')
    wrong26 = os.path.join(out_dir, 'altered-branch-schema26.journey')
    input_sha = sha(saved26)
    events = []
    action_log = []

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-8390' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before C454 re-admission launcher')
        launchers[0].invoke()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'][0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        tools['press']('Inventory')
        children = [w for w in widgets(panel) if w.winfo_class() == 'Toplevel'
                    and w is not panel]
        case.assertEqual(len(children), 1)
        window = children[0]
        listing = [w for w in widgets(window)
                   if w.winfo_class() == 'Listbox'][0]
        recipient = [w for w in widgets(window)
                     if w.winfo_class() == 'Listbox'][1]
        detail = [w for w in widgets(window)
                  if w.winfo_class() == 'Text'][0]
        selector = [w for w in widgets(window)
                    if w.winfo_class() == 'Entry'][0]
        before = {'window_id': id(window),
                  'rows': list(listing.get(0, 'end')),
                  'recipients': list(recipient.get(0, 'end')),
                  'detail': detail.get('1.0', 'end'),
                  'total': [w.cget('text') for w in widgets(window)
                            if w.winfo_class() == 'Label'
                            and 'Carried total' in w.cget('text')]}
        case.assertEqual(before['rows'],
                         ['1. Деньги  x995',
                          '2. Качественный стальной меч  x2'])
        events.append(('before', before))
        tools['press']('Restart')
        case.assertEqual(id(window), before['window_id'])
        case.assertTrue(any('unavailable' in row.lower()
                            for row in listing.get(0, 'end')))
        tools['press']('Re-admit post-8390 capital')
        case.assertIn('re-admitted at the earned capital boundary',
                      tools['status']())
        case.assertEqual(id(window), before['window_id'])
        tools['set_path'](saved26)
        tools['press']('Load journey')
        case.assertIn('Journey loaded from', tools['status']())
        loaded = {'window_id': id(window),
                  'rows': list(listing.get(0, 'end')),
                  'recipients': list(recipient.get(0, 'end')),
                  'total': [w.cget('text') for w in widgets(window)
                            if w.winfo_class() == 'Label'
                            and 'Carried total' in w.cget('text')],
                  'session': tools['snapshot']()}
        case.assertEqual(loaded['window_id'], before['window_id'])
        case.assertEqual(loaded['rows'], before['rows'])
        case.assertEqual(loaded['recipients'], before['recipients'])
        case.assertEqual(loaded['total'], before['total'])
        events.append(('loaded', loaded))
        selector.delete(0, 'end')
        selector.insert(0, '2')
        tools['press']('Inspect exact selector')
        case.assertIn('Item: kind=0 reference=532 amount=2 raw_flags=132',
                      detail.get('1.0', 'end'))
        case.assertIn('packaged_name: Качественный стальной меч',
                      detail.get('1.0', 'end'))
        held = {'rows': list(listing.get(0, 'end')),
                'detail': detail.get('1.0', 'end'),
                'session': tools['snapshot'](), 'sha': sha(saved26)}
        tools['set_path'](wrong26)
        tools['press']('Load journey')
        case.assertIn('post-8390 branch', tools['status']())
        case.assertEqual(list(listing.get(0, 'end')), held['rows'])
        case.assertEqual(detail.get('1.0', 'end'), held['detail'])
        case.assertEqual(tools['snapshot'](), held['session'])
        case.assertEqual(sha(saved26), held['sha'])
        events.append(('refused', held))
        tools['set_path'](saved26)
        tools['press']('Load journey')
        case.assertIn('Journey loaded from', tools['status']())
        case.assertEqual(list(listing.get(0, 'end')), before['rows'])
        case.assertEqual(sha(saved26), held['sha'])
        events.append(('retried', {'rows': list(listing.get(0, 'end'))}))
        tools['press']('Close inventory')
        tools['press']('Inventory')
        tops = [w for w in widgets(panel) if w.winfo_class() == 'Toplevel'
                and w is not panel]
        case.assertEqual(len(tops), 1)
        case.assertNotEqual(id(tops[0]), before['window_id'])
        reopened = [w for w in widgets(tops[0])
                    if w.winfo_class() == 'Listbox'][0]
        case.assertEqual(list(reopened.get(0, 'end')), before['rows'])
        events.append(('reopened', {'rows': list(reopened.get(0, 'end'))}))
        if os.environ.get('ZLATO2RE_C455_SAVE_AS') == '1':
            output = os.path.join(out_dir, 'saved-as-schema26.journey')
            tools['set_path'](output)
            tools['press']('Save journey')
            case.assertIn('Journey saved', tools['status']())
            with open(saved26, 'rb') as stream:
                original = stream.read()
            with open(output, 'rb') as stream:
                written = stream.read()
            case.assertEqual(hashlib.sha256(written).hexdigest(),
                             hashlib.sha256(original).hexdigest())
            case.assertEqual(placed_checkpoint.document_profile(written),
                             placed_checkpoint.POST_8390_PROFILE)
            payload = json.loads(written)
            source_payload = json.loads(original)
            case.assertEqual(payload['branch'], source_payload['branch'])
            case.assertEqual(payload['committed'],
                             source_payload['committed'])
            case.assertEqual(payload['requests'], source_payload['requests'])
            case.assertEqual(payload['owner'], source_payload['owner'])
            case.assertEqual(payload['walker'], source_payload['walker'])
            case.assertEqual(sha(saved26), input_sha)
            events.append(('saved-as', {'sha256': sha(output),
                                        'branch': payload['branch']}))

    run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved26],
               actions)
    with open(os.path.join(out_dir, 'post-readmit.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(), 'events': events,
                   'actions': action_log, 'saved26_sha256': sha(saved26),
                   'wrong26_sha256': sha(wrong26)},
                  stream, ensure_ascii=False, indent=2)


def branch7635_child(case, out_dir):
    source29 = os.path.join(out_dir, 'earned-schema29.journey')
    saved26 = os.path.join(out_dir, 'earned-schema26-branch7635.journey')
    wrong26 = os.path.join(out_dir, 'earned-schema26.journey')
    events = []
    action_log = []

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-7651' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before C453 launcher')
        launchers[0].invoke()
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        case.assertEqual(len(tops), 1)
        panel = tops[0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        tools['select_actor']('L10.P540_Turbernian_Commander')
        tools['press']('Go to selected actor')
        tools['press']('Open / nearest speaker')
        tools['wait_page'](7644)
        opening = tools['snapshot']()
        events.append(('page7644', opening, ui_state(panel)))
        tools['choose'](7646)
        tools['wait_page'](8390)
        before = tools['snapshot']()
        case.assertEqual(list(created[0].view['selectable_keys']),
                         [7634, 7635])
        owner_open = sorted((row['item_reference'], row['amount'])
                            for row in opening['current_owner']['items'])
        owner_before = sorted((row['item_reference'], row['amount'])
                              for row in before['current_owner']['items'])
        case.assertEqual(owner_open, [(532, 1), (812, 995)])
        case.assertEqual(owner_before, [(532, 2), (812, 995)])
        case.assertEqual(before['quest_requests'], opening['quest_requests'])
        events.append(('page8390', before, ui_state(panel)))
        tools['choose'](7635)
        tools['wait_page'](7648)
        chosen = tools['snapshot']()
        case.assertEqual(sorted((row['item_reference'], row['amount'])
                                for row in chosen['current_owner']['items']),
                         owner_before)
        case.assertEqual(chosen['quest_requests'], before['quest_requests'])
        events.append(('page7648', chosen, ui_state(panel)))
        tools['press']('Dismiss')
        tools['wait_page'](None)
        closed = tools['snapshot']()
        case.assertEqual(closed['last_reply'], 7635)
        events.append(('dismissed', closed, ui_state(panel)))
        tools['set_path'](saved26)
        tools['press']('Save journey')
        case.assertIn('Journey saved', tools['status']())
        with open(saved26, 'rb') as stream:
            raw = stream.read()
        case.assertEqual(placed_checkpoint.document_profile(raw),
                         placed_checkpoint.POST_8390_PROFILE)
        payload = json.loads(raw)
        case.assertEqual(payload['branch'], 7635)
        case.assertEqual(sorted((row['item_reference'], row['amount'])
                                for row in payload['owner']['items']),
                         [(532, 2), (812, 995)])
        case.assertEqual(payload['committed'], closed['committed_overrides'])
        events.append(('saved', payload, sha(saved26)))
        held = tools['snapshot']()
        held_ui = ui_state(panel)
        valid_sha = sha(saved26)
        wrong_sha = sha(wrong26)
        tools['set_path'](wrong26)
        tools['press']('Load journey')
        case.assertIn('post-8390 branch', tools['status']())
        case.assertEqual(tools['snapshot'](), held)
        case.assertEqual(ui_state(panel)['selectors'], held_ui['selectors'])
        case.assertEqual(sha(saved26), valid_sha)
        case.assertEqual(sha(wrong26), wrong_sha)
        events.append(('refused', held, held_ui))
        tools['set_path'](saved26)
        tools['press']('Load journey')
        case.assertIn('Journey loaded from', tools['status']())
        retried = tools['snapshot']()
        case.assertEqual(retried['committed_overrides'], payload['committed'])
        case.assertEqual(retried['quest_requests'], payload['requests'])
        events.append(('retried', retried, ui_state(panel)))

    run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', source29],
               actions)
    with open(os.path.join(out_dir, 'branch7635.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(), 'events': events,
                   'actions': action_log, 'source29_sha256': sha(source29),
                   'saved26_sha256': sha(saved26),
                   'wrong26_sha256': sha(wrong26)},
                  stream, ensure_ascii=False, indent=2)


def branch7635_fresh_child(case, out_dir):
    saved26 = os.path.join(out_dir, 'earned-schema26-branch7635.journey')
    events = []
    action_log = []
    handler = {'calls': 0, 'keys': []}
    real_choose = placed_session.PlacedSession.choose

    def counted(self, key, *args, **kwargs):
        returned = real_choose(self, key, *args, **kwargs)
        handler['calls'] += 1
        handler['keys'].append(key)
        return returned

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-8390' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before C453 fresh reader')
        launchers[0].invoke()
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        case.assertEqual(len(tops), 1)
        panel = tops[0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        initial = tools['snapshot']()
        case.assertIsNone(initial['page'])
        events.append(('restored', initial, ui_state(panel)))
        tools['press']('Inventory')
        children = [w for w in widgets(panel) if w.winfo_class() == 'Toplevel'
                    and w is not panel]
        case.assertEqual(len(children), 1)
        window = children[0]
        listing = [w for w in widgets(window)
                   if w.winfo_class() == 'Listbox'][0]
        recipient = [w for w in widgets(window)
                     if w.winfo_class() == 'Listbox'][1]
        detail = [w for w in widgets(window)
                  if w.winfo_class() == 'Text'][0]
        selector = [w for w in widgets(window)
                    if w.winfo_class() == 'Entry'][0]
        rows = list(listing.get(0, 'end'))
        recipients = list(recipient.get(0, 'end'))
        case.assertEqual(rows, ['1. Деньги  x995',
                                '2. Качественный стальной меч  x2'])
        case.assertTrue(any('MON_1_0_1' in row and 'amount=5' in row
                            for row in recipients))
        selector.insert(0, '2')
        tools['press']('Inspect exact selector')
        text = detail.get('1.0', 'end')
        case.assertIn('amount=2', text)
        case.assertIn('packaged_name: Качественный стальной меч', text)
        total = [w.cget('text') for w in widgets(window)
                 if w.winfo_class() == 'Label'
                 and 'Carried total' in w.cget('text')]
        case.assertEqual(total, ['Carried total: 40 native units (4 kg) '
                                 'from 2 owned row(s)'])
        events.append(('inventory', {'rows': rows, 'recipients': recipients,
                                     'detail': text, 'total': total},
                       ui_state(panel)))
        tools['press']('Close inventory')
        tools['select_actor']('L10.P540_Turbernian_Commander')
        tools['press']('Go to selected actor')
        tools['press']('Open / nearest speaker')
        tools['wait_page'](7644)
        after = tools['snapshot']()
        case.assertEqual(sorted((row['item_reference'], row['amount'])
                                for row in after['current_owner']['items']),
                         [(532, 2), (812, 995)])
        case.assertEqual(after['committed_overrides'],
                         initial['committed_overrides'])
        case.assertEqual(after['quest_requests'], initial['quest_requests'])
        case.assertEqual(after['script_owners'], initial['script_owners'])
        events.append(('no-regrant', after, ui_state(panel)))

    with mock.patch.object(placed_session.PlacedSession, 'choose', counted):
        run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved26],
                   actions)
    with open(os.path.join(out_dir, 'branch7635-fresh.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(), 'events': events,
                   'actions': action_log, 'handler': handler,
                   'saved26_sha256': sha(saved26)},
                  stream, ensure_ascii=False, indent=2)


def inventory_restart_child(case, out_dir):
    saved26 = os.path.join(out_dir, 'earned-schema26.journey')
    invalid26 = os.path.join(out_dir, 'altered-branch-schema26.journey')
    events = []
    action_log = []

    def actions(root, created):
        tools = panel_tools(case, root, root, created)
        launchers = [w for w in widgets(root) if w.winfo_class() == 'Button'
                     and 'post-8390' in w.cget('text')]
        case.assertEqual(len(launchers), 1)
        tools['gate']('before restart-inventory launcher')
        launchers[0].invoke()
        panel = [w for w in root.winfo_children()
                 if w.winfo_class() == 'Toplevel'][0]
        tools = panel_tools(case, root, panel, created)
        record_actions(tools, action_log)
        before_sha = sha(saved26)
        tools['press']('Inventory')
        tops = [w for w in widgets(panel) if w.winfo_class() == 'Toplevel'
                and w is not panel]
        case.assertEqual(len(tops), 1)
        window = tops[0]
        listing = [w for w in widgets(window)
                   if w.winfo_class() == 'Listbox'][0]
        recipient = [w for w in widgets(window)
                     if w.winfo_class() == 'Listbox'][1]
        detail = [w for w in widgets(window)
                  if w.winfo_class() == 'Text'][0]
        selector = [w for w in widgets(window)
                    if w.winfo_class() == 'Entry'][0]
        selector.insert(0, '2')
        tools['press']('Inspect exact selector')
        earned = {'window_id': id(window),
                  'rows': list(listing.get(0, 'end')),
                  'recipients': list(recipient.get(0, 'end')),
                  'detail': detail.get('1.0', 'end'),
                  'total': [w.cget('text') for w in widgets(window)
                            if w.winfo_class() == 'Label'
                            and 'Carried total' in w.cget('text')],
                  'selector': selector.get(),
                  'session': tools['snapshot']()}
        case.assertTrue(any('x995' in row for row in earned['rows']))
        case.assertTrue(any('x2' in row for row in earned['rows']))
        events.append(('earned', earned))
        tools['press']('Restart')
        restarted = {'window_id': id(window),
                     'rows': list(listing.get(0, 'end')),
                     'recipients': list(recipient.get(0, 'end')),
                     'detail': detail.get('1.0', 'end'),
                     'total': [w.cget('text') for w in widgets(window)
                               if w.winfo_class() == 'Label'
                               and 'Carried total' in w.cget('text')],
                     'selector': selector.get(),
                     'session': tools['snapshot']()}
        case.assertEqual(restarted['window_id'], earned['window_id'])
        case.assertTrue(any('unavailable' in row.lower()
                            for row in restarted['rows']))
        case.assertFalse(any('x995' in row for row in restarted['rows']))
        case.assertFalse(any('x2' in row for row in restarted['rows']))
        case.assertFalse(any('MON_1_0_1' in row for row in restarted['recipients']))
        case.assertEqual(restarted['detail'].strip(), '')
        case.assertEqual(restarted['total'], ['Carried total unavailable'])
        case.assertEqual(sha(saved26), before_sha)
        events.append(('restarted', restarted))
        held = {'window_id': id(window),
                'rows': list(listing.get(0, 'end')),
                'recipients': list(recipient.get(0, 'end')),
                'detail': detail.get('1.0', 'end'),
                'total': [w.cget('text') for w in widgets(window)
                          if w.winfo_class() == 'Label'
                          and 'Carried total' in w.cget('text')],
                'session': tools['snapshot'](), 'sha': sha(saved26)}
        for path in (invalid26, saved26):
            tools['set_path'](path)
            tools['press']('Load journey')
            case.assertIn('neither the reached capital boundary nor a fresh '
                          'capital launch', tools['status']())
            case.assertEqual(id(window), held['window_id'])
            case.assertEqual(list(listing.get(0, 'end')), held['rows'])
            case.assertEqual(list(recipient.get(0, 'end')),
                             held['recipients'])
            case.assertEqual(detail.get('1.0', 'end'), held['detail'])
            case.assertEqual([w.cget('text') for w in widgets(window)
                              if w.winfo_class() == 'Label'
                              and 'Carried total' in w.cget('text')],
                             held['total'])
            case.assertEqual(tools['snapshot'](), held['session'])
            case.assertEqual(sha(saved26), held['sha'])
        events.append(('load-refused', held))
        tools['press']('Close inventory')
        tools['press']('Inventory')
        tops = [w for w in widgets(panel) if w.winfo_class() == 'Toplevel'
                and w is not panel]
        case.assertEqual(len(tops), 1)
        reopened = [w for w in widgets(tops[0]) if w.winfo_class() == 'Listbox'][0]
        case.assertEqual(list(reopened.get(0, 'end')), held['rows'])
        case.assertEqual(sha(saved26), held['sha'])
        events.append(('reopened', {'rows': list(reopened.get(0, 'end'))}))

    run_viewer(case, ['--play', 'l1_3', '--resume-checkpoint', saved26],
               actions)
    with open(os.path.join(out_dir, 'inventory-restart.json'), 'w',
              encoding='utf-8') as stream:
        json.dump({'pid': os.getpid(), 'parent_pid': os.getppid(),
                   'argv': sys.argv, 'cwd': os.getcwd(),
                   'events': events, 'actions': action_log,
                   'saved26_sha256': sha(saved26)},
                  stream, ensure_ascii=False, indent=2)


class _ChildCase(unittest.TestCase):
    def runTest(self):
        pass


@unittest.skipUnless(GATE, 'C386 r2 requires ZLATO2RE_TK_UI=1')
class TestSchema27BackgroundSafeWidgets(unittest.TestCase):
    def test_c386_r2_distinct_children_and_complete_consumer(self):
        out_dir = os.path.join(_acquisition(), 'c386-r2-background-safe')
        os.makedirs(out_dir, exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1')
        children = {}
        for mode, script in (('producer', 'producer.json'),
                             ('fresh', 'fresh.json')):
            result = subprocess.run(
                [sys.executable, os.path.abspath(__file__), '--child', mode,
                 out_dir], cwd=ROOT, env=env, capture_output=True, text=True,
                timeout=600)
            with open(os.path.join(out_dir, mode + '.stdout.log'), 'w',
                      encoding='utf-8', newline='') as stream:
                stream.write(result.stdout)
            with open(os.path.join(out_dir, mode + '.stderr.log'), 'w',
                      encoding='utf-8', newline='') as stream:
                stream.write(result.stderr)
            self.assertEqual(result.returncode, 0,
                             mode + ': ' + result.stderr[-2000:])
            with open(os.path.join(out_dir, script), encoding='utf-8') as s:
                children[mode] = json.load(s)
        self.assertNotEqual(children['producer']['pid'],
                            children['fresh']['pid'])
        self.assertEqual(children['producer']['saved_sha256'],
                         children['fresh']['saved_sha256'])
        import inspect

        source = inspect.getsource(panel_tools)
        for api in ('SetForegroundWindow', 'BringWindowToTop',
                    'AttachThreadInput', 'focus_force', '.lift('):
            self.assertNotIn(api, source)
        manifest = {
            'children': children,
            'streams': {mode: {
                'stdout_sha256': sha(os.path.join(
                    out_dir, mode + '.stdout.log')),
                'stderr_sha256': sha(os.path.join(
                    out_dir, mode + '.stderr.log'))}
                for mode in children},
            'source_sha256': {
                'test': sha(os.path.abspath(__file__)),
                'input_play': sha(os.path.join(
                    ROOT, 'replay', 'input_play.py')),
                'checkpoint': sha(os.path.join(
                    ROOT, 'replay', 'placed_checkpoint.py')),
                'terminal': sha(os.path.join(
                    ROOT, 'replay', 'placed_terminal.py')),
                'paid2': sha(os.path.join(ROOT, PAID)),
            },
        }
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C449 requires ZLATO2RE_TK_UI=1')
    def test_c449_continuous_p251_to_schema29_consumer(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C449_OUT',
            os.path.join(ROOT, 'runs', 'iteration2568-c449')))
        os.makedirs(out_dir, exist_ok=True)
        saved = os.path.join(out_dir, 'earned-schema27.journey')
        saved29 = os.path.join(out_dir, 'earned-schema29.journey')
        invalid = os.path.join(out_dir, 'altered-l11.journey')
        env = dict(os.environ, ZLATO2RE_TK_UI='1')
        children = {}
        processes = {}
        for mode, script in (('continuous-producer', 'producer.json'),
                             ('continuous-fresh', 'continuous-fresh.json')):
            result = subprocess.run(
                [sys.executable, os.path.abspath(__file__), '--child', mode,
                 out_dir], cwd=ROOT, env=env, capture_output=True,
                timeout=600)
            with open(os.path.join(out_dir, mode + '.stdout.log'), 'wb') as s:
                s.write(result.stdout)
            with open(os.path.join(out_dir, mode + '.stderr.log'), 'wb') as s:
                s.write(result.stderr)
            self.assertEqual(result.returncode, 0,
                             mode + ': ' + result.stderr[-2000:].decode(
                                 'utf-8', 'replace'))
            with open(os.path.join(out_dir, script), encoding='utf-8') as s:
                children[mode] = json.load(s)
            processes[mode] = {'parent_pid': os.getpid(),
                               'child_pid': children[mode]['pid'],
                               'argv': [sys.executable,
                                        os.path.abspath(__file__),
                                        '--child', mode, out_dir],
                               'cwd': ROOT, 'returncode': result.returncode}
        self.assertNotEqual(children['continuous-producer']['pid'],
                            children['continuous-fresh']['pid'])
        self.assertEqual(children['continuous-producer']['saved29_sha256'],
                         children['continuous-fresh']['saved29_sha256'])
        self.assertEqual(children['continuous-fresh']['handler']['calls'], 1)
        self.assertEqual(children['continuous-fresh']['handler'][
            'returns'][0]['key'], 7645)
        events = {name: (state, rest) for name, state, *rest in
                  children['continuous-producer']['events']}
        fresh_events = {name: (state, rest) for name, state, *rest in
                        children['continuous-fresh']['events']}
        ui = {name: rest[-1] for name, (_state, rest) in events.items()
              if rest}
        fresh_ui = {name: rest[-1] for name, (_state, rest)
                    in fresh_events.items() if rest}
        declared = ('identity', 'source_snapshot', 'checkpoint_identity',
                    'walker', 'page', 'replies', 'committed_overrides',
                    'quest_requests', 'current_owner', 'script_owners',
                    'party', 'party_result', 'calculated_diary',
                    'calculated_quest_registration', 'calculated_diary_rows',
                    'last_reply', 'published', 'closed_kind', 'delivery',
                    'retired_header')
        self.assertEqual(ui['held-before-refusal']['selectors'],
                         ui['refused']['selectors'])
        self.assertEqual(ui['refused']['entries'], [invalid])
        self.assertEqual(ui['retried']['entries'], [saved])
        self.assertEqual(fresh_ui['restored']['entries'], [saved29])
        for key in declared:
            self.assertEqual(events['held-before-refusal'][0][key],
                             events['refused'][0][key], key)
        with open(os.path.join(out_dir, 'earned-schema27.journey'),
                  'rb') as stream:
            saved27 = json.loads(stream.read())
        with open(os.path.join(out_dir, 'earned-schema29.journey'),
                  'rb') as stream:
            saved29 = json.loads(stream.read())
        owner_fields = ('kind_u32', 'item_reference', 'technical_name',
                        'amount', 'raw_flags', 'stack_limit')
        for event, document in ((events['retried'][0], saved27),
                                (fresh_events['restored'][0], saved29)):
            self.assertEqual(event['committed_overrides'],
                             document['committed'])
            self.assertEqual(event['quest_requests'], document['requests'])
            self.assertEqual(event['script_owners'], document['script_owners'])
            self.assertEqual([[row.get(field) for field in owner_fields]
                              for row in event['current_owner']['items']],
                             [[row.get(field) for field in owner_fields]
                              for row in document['owner']['items']])
            self.assertEqual([event['walker']['x'], event['walker']['y']],
                             [document['walker']['x'],
                              document['walker']['y']])
        allowed_7651 = {
            'committed_overrides', 'identity', 'page', 'replies',
            'last_reply', 'closed_kind', 'published', 'delivery',
            'calculated_diary', 'calculated_quest_registration',
            'retired_header'}
        pre, after = events['pre-7651'][0], events['held-7651'][0]
        expected = dict(pre['committed_overrides'])
        expected['L12_Colonel_povtor'] = 1.0
        self.assertEqual(after['committed_overrides'], expected)
        for key in declared:
            if key not in allowed_7651:
                self.assertEqual(pre[key], after[key], key)
        self.assertEqual(pre['identity']['level'], after['identity']['level'])
        self.assertEqual(pre['identity']['entry_point'],
                         after['identity']['entry_point'])
        allowed_7645 = allowed_7651 | {'checkpoint_identity'}
        fresh_before = fresh_events['restored'][0]
        fresh_after = fresh_events['7645'][0]
        expected = dict(fresh_before['committed_overrides'])
        expected['L12_Colonel_povtor'] = 2.0
        self.assertEqual(fresh_after['committed_overrides'], expected)
        for key in declared:
            if key not in allowed_7645:
                self.assertEqual(fresh_before[key], fresh_after[key], key)
        self.assertEqual(fresh_before['identity']['level'],
                         fresh_after['identity']['level'])
        self.assertEqual(fresh_before['identity']['entry_point'],
                         fresh_after['identity']['entry_point'])
        manifest = {
            'children': children, 'processes': processes,
            'paid2_sha256': sha(os.path.join(ROOT, PAID)),
            'schema27_sha256': sha(os.path.join(
                out_dir, 'earned-schema27.journey')),
            'schema29_sha256': children['continuous-producer'][
                'saved29_sha256'],
            'altered_sha256': children['continuous-producer'][
                'invalid_sha256'],
            'resource_fingerprints': {
                'schema27': saved27.get('resource_sha256'),
                'schema29': saved29.get('resource_sha256'),
                'source_snapshot': events['retried'][0]['source_snapshot']},
            'source_hashes': {
                'test': sha(os.path.abspath(__file__)),
                'input_play': sha(os.path.join(ROOT, 'replay',
                                               'input_play.py')),
                'placed_checkpoint': sha(os.path.join(
                    ROOT, 'replay', 'placed_checkpoint.py')),
                'placed_terminal': sha(os.path.join(
                    ROOT, 'replay', 'placed_terminal.py')),
                'placed_session': sha(os.path.join(
                    ROOT, 'replay', 'placed_session.py'))},
            'streams': {mode: {
                'stdout_sha256': sha(os.path.join(
                    out_dir, mode + '.stdout.log')),
                'stderr_sha256': sha(os.path.join(
                    out_dir, mode + '.stderr.log'))}
                for mode in children},
            'actions': {mode: children[mode]['actions']
                        for mode in children},
            'ui_boundaries': {
                'held': ui['held-before-refusal'],
                'refused': ui['refused'], 'retried': ui['retried'],
                'fresh_restored': fresh_ui['restored']},
            'transition_allowlists': {
                '7651': sorted(allowed_7651),
                '7645': sorted(allowed_7645)},
            'owner_fields': list(owner_fields),
            'declared_keys': list(declared)}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C458 requires ZLATO2RE_TK_UI=1')
    def test_c458_terminal_checkpoint_consumers(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C458_OUT',
            os.path.join(ROOT, 'runs', 'iteration2591-c458')))
        os.makedirs(out_dir, exist_ok=True)
        jobs = []
        for label, source, fresh_mode, fresh_file in (
                ('branch7634',
                 'runs/iteration2588-c457/branch7634/earned-schema26.journey',
                 'reward-fresh', 'earned-schema26.journey'),
                ('branch7635',
                 'runs/iteration2588-c457/branch7635/earned-schema26.journey',
                 'branch7635-fresh', 'earned-schema26-branch7635.journey')):
            child_dir = os.path.join(out_dir, label)
            os.makedirs(child_dir, exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, source),
                            os.path.join(child_dir,
                                         'earned-schema26.journey'))
            env = dict(os.environ, ZLATO2RE_TK_UI='1',
                       ZLATO2RE_JOURNEY_AUDIO='0',
                       ZLATO2RE_C457_TERMINAL='1',
                       ZLATO2RE_C458_TERMINAL='1',
                       ZLATO2RE_C459_FRESH_INVENTORY='1')
            held = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', 'repeat-choice', child_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            self.assertEqual(held.returncode, 0,
                             held.stderr[-2000:].decode('utf-8', 'replace'))
            for name, stream in (('held.stdout.log', held.stdout),
                                 ('held.stderr.log', held.stderr)):
                with open(os.path.join(child_dir, name), 'wb') as out:
                    out.write(stream)
            with open(os.path.join(child_dir, 'repeat-choice.json'),
                      encoding='utf-8') as stream:
                writer = json.load(stream)
            names = [name for name, *_ in writer['events']]
            for expected in ('terminal-saved', 'terminal-refused',
                             'terminal-retried', 'reopened-no-regrant'):
                self.assertIn(expected, names)
            terminal_doc = os.path.join(child_dir,
                                        'saved-as-terminal.journey')
            reader_dir = os.path.join(out_dir, label + '-fresh')
            os.makedirs(reader_dir, exist_ok=True)
            shutil.copyfile(terminal_doc,
                            os.path.join(reader_dir, fresh_file))
            graphical = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', fresh_mode, reader_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            self.assertEqual(graphical.returncode, 0,
                             graphical.stderr[-2000:].decode('utf-8', 'replace'))
            for name, stream in (('graphical.stdout.log', graphical.stdout),
                                 ('graphical.stderr.log', graphical.stderr)):
                with open(os.path.join(reader_dir, name), 'wb') as out:
                    out.write(stream)
            fresh_name = ('reward-fresh.json' if fresh_mode == 'reward-fresh'
                          else 'branch7635-fresh.json')
            with open(os.path.join(reader_dir, fresh_name),
                      encoding='utf-8') as stream:
                fresh = json.load(stream)
            self.assertEqual(fresh['handler']['calls'], 0)
            self.assertIn('no-regrant',
                          [name for name, *_ in fresh['events']])
            cli = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', terminal_doc], cwd=ROOT,
                input=b'inspect\nopen\ninspect\nquit\n',
                capture_output=True, timeout=300)
            self.assertEqual(cli.returncode, 0, cli.stderr[-2000:])
            with open(os.path.join(reader_dir, 'cli.stdout.log'), 'wb') as out:
                out.write(cli.stdout)
            with open(os.path.join(reader_dir, 'cli.stderr.log'), 'wb') as out:
                out.write(cli.stderr)
            cli_text = cli.stdout.decode('utf-8', 'replace')
            self.assertNotIn('Refused:', cli_text)
            rows = [json.loads(line[line.index('{"identity"'):])
                    for line in cli_text.splitlines()
                    if '{"identity"' in line]
            self.assertEqual(len(rows), 2)
            for row in rows:
                self.assertEqual(sorted((item['item_reference'],
                                         item['amount'])
                                        for item in row['current_owner']['items']),
                                 [(532, 2), (812, 995)])
            with open(terminal_doc, 'rb') as stream:
                written = json.load(stream)
            self.assertEqual(written['boundary'], 'terminal_closed')
            bad_doc = os.path.join(child_dir, 'bad-terminal.journey')
            with open(bad_doc, 'rb') as stream:
                bad_payload = json.load(stream)
            self.assertNotEqual(sha(bad_doc), sha(terminal_doc))
            self.assertEqual({key: value for key, value in bad_payload.items()
                              if key != 'terminal_reply'},
                             {key: value for key, value in written.items()
                              if key != 'terminal_reply'})
            jobs.append({'label': label, 'pid': writer['pid'],
                         'fresh_pid': fresh['pid'],
                         'terminal_sha256': sha(terminal_doc),
                         'bad_terminal_sha256': sha(bad_doc),
                         'terminal_reply': written['terminal_reply'],
                         'events': names, 'cli_rows': len(rows),
                         'streams': {
                             'held_stdout': sha(os.path.join(
                                 child_dir, 'held.stdout.log')),
                             'held_stderr': sha(os.path.join(
                                 child_dir, 'held.stderr.log')),
                             'fresh_stdout': sha(os.path.join(
                                 reader_dir, 'graphical.stdout.log')),
                             'cli_stdout': sha(os.path.join(
                                 reader_dir, 'cli.stdout.log')),
                             'cli_stderr': sha(os.path.join(
                                 reader_dir, 'cli.stderr.log'))}})
        self.assertEqual(jobs[0]['terminal_reply'], 7637)
        self.assertEqual(jobs[1]['terminal_reply'], 4526)
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'pid': os.getpid(), 'jobs': jobs,
                       'prelaunch_hashes': {
                           name: sha(os.path.join(ROOT, 'replay', name))
                           for name in ('placed_checkpoint.py',
                                        'placed_terminal.py',
                                        'placed_session.py',
                                        'input_play.py')},
                       'resource_hashes': {
                           name: sha(os.path.join(pak_data_dir(), name))
                           for name in ('scripts.pak', 'levels.pak',
                                        'items.pak', 'sdb.pak')}},
                      stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C457 requires ZLATO2RE_TK_UI=1')
    def test_c457_terminal_successor_continuation(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C457_OUT',
            os.path.join(ROOT, 'runs', 'iteration2588-c457')))
        os.makedirs(out_dir, exist_ok=True)
        jobs = []
        for label, document, branch_key, terminal_key, terminal_ordinal in (
                ('branch7634',
                 'runs/iteration2585-c456/branch7634-writer/'
                 'saved-as-second.journey', 7634, 7637, 1),
                ('branch7635',
                 'runs/iteration2585-c456/branch7635-writer/'
                 'saved-as-second.journey', 7635, 4526, 1)):
            child_dir = os.path.join(out_dir, label)
            os.makedirs(child_dir, exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, document),
                            os.path.join(child_dir,
                                         'earned-schema26.journey'))
            env = dict(os.environ, ZLATO2RE_TK_UI='1',
                       ZLATO2RE_JOURNEY_AUDIO='0',
                       ZLATO2RE_C457_TERMINAL='1')
            tk = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', 'repeat-choice', child_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            self.assertEqual(tk.returncode, 0,
                             tk.stderr[-2000:].decode('utf-8', 'replace'))
            with open(os.path.join(child_dir, 'repeat-choice.json'),
                      encoding='utf-8') as stream:
                child = json.load(stream)
            names = [name for name, *_ in child['events']]
            self.assertIn('terminal', names)
            self.assertIn('reopened-no-regrant', names)
            self.assertEqual(child['handler']['keys'],
                             [7646, branch_key, terminal_key])
            source = os.path.join(ROOT, document)
            commands = ['inspect', 'open', 'inspect', 'choose 2', 'inspect',
                        'choose %d' % (1 if branch_key == 7634 else 2),
                        'inspect', 'choose %d' % terminal_ordinal, 'inspect',
                        'quit']
            cli = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', source], cwd=ROOT,
                input='\n'.join(commands) + '\n', capture_output=True,
                text=True, timeout=300)
            self.assertEqual(cli.returncode, 0, cli.stderr)
            self.assertNotIn('Refused:', cli.stdout)
            rows = [json.loads(line[line.index('{"identity"'):])
                    for line in cli.stdout.splitlines()
                    if '{"identity"' in line]
            self.assertEqual(len(rows), 5)
            for row in rows:
                self.assertEqual(sorted((item['item_reference'],
                                         item['amount'])
                                        for item in row['current_owner']['items']),
                                 [(532, 2), (812, 995)])
            before_sha = sha(source)
            wrong = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', source], cwd=ROOT,
                input='\n'.join(commands[:-1] + ['choose 99', 'inspect',
                                                 'quit']) + '\n',
                capture_output=True, text=True, timeout=300)
            self.assertEqual(wrong.returncode, 0, wrong.stderr)
            self.assertIn('Refused:', wrong.stdout)
            wrong_rows = [json.loads(line[line.index('{"identity"'):])
                          for line in wrong.stdout.splitlines()
                          if '{"identity"' in line]
            self.assertEqual(wrong_rows[-2]['current_owner'],
                             wrong_rows[-1]['current_owner'])
            self.assertEqual(sha(source), before_sha)
            jobs.append({'label': label, 'pid': child['pid'],
                         'document_sha256': before_sha,
                         'handler': child['handler'],
                         'events': names, 'cli_rows': len(rows)})
        self.assertNotEqual(jobs[0]['document_sha256'],
                            jobs[1]['document_sha256'])
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'pid': os.getpid(), 'jobs': jobs}, stream,
                      ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C456 requires ZLATO2RE_TK_UI=1')
    def test_c456_second_generation_save_and_readers(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C456_OUT',
            os.path.join(ROOT, 'runs', 'iteration2585-c456')))
        os.makedirs(out_dir, exist_ok=True)
        jobs = []
        for label, writer_dir, fresh_mode, fresh_file, wrong in (
                ('branch7634', 'runs/iteration2582-c455/branch7634',
                 'reward-fresh', 'earned-schema26.journey',
                 'runs/iteration2582-c455/branch7635/'
                 'saved-as-schema26.journey'),
                ('branch7635', 'runs/iteration2582-c455/branch7635',
                 'branch7635-fresh', 'earned-schema26-branch7635.journey',
                 'runs/iteration2582-c455/branch7634/'
                 'saved-as-schema26.journey')):
            writer_child = os.path.join(out_dir, label + '-writer')
            os.makedirs(writer_child, exist_ok=True)
            first = os.path.join(ROOT, writer_dir,
                                 'saved-as-schema26.journey')
            shutil.copyfile(first, os.path.join(writer_child,
                                                'earned-schema26.journey'))
            env = dict(os.environ, ZLATO2RE_TK_UI='1',
                       ZLATO2RE_JOURNEY_AUDIO='0',
                       ZLATO2RE_C456_SAVE_AS='1')
            produced = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', 'repeat-choice', writer_child], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            self.assertEqual(produced.returncode, 0,
                             produced.stderr[-2000:].decode('utf-8', 'replace'))
            with open(os.path.join(writer_child, 'repeat-choice.json'),
                      encoding='utf-8') as stream:
                writer = json.load(stream)
            self.assertEqual([name for name, *_ in writer['events']][-1],
                             'saved-second')
            second = os.path.join(writer_child, 'saved-as-second.journey')
            reader_dir = os.path.join(out_dir, label + '-reader')
            os.makedirs(reader_dir, exist_ok=True)
            shutil.copyfile(second, os.path.join(reader_dir, fresh_file))
            graphical = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', fresh_mode, reader_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            self.assertEqual(graphical.returncode, 0,
                             graphical.stderr[-2000:].decode('utf-8', 'replace'))
            fresh_name = ('reward-fresh.json' if fresh_mode == 'reward-fresh'
                          else 'branch7635-fresh.json')
            with open(os.path.join(reader_dir, fresh_name),
                      encoding='utf-8') as stream:
                fresh = json.load(stream)
            self.assertEqual(fresh['handler']['calls'], 0)
            self.assertIn('no-regrant',
                          [name for name, *_ in fresh['events']])
            cli = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', second], cwd=ROOT,
                input='inspect\nopen\ninspect\nquit\n',
                capture_output=True, text=True, timeout=300)
            self.assertEqual(cli.returncode, 0, cli.stderr)
            self.assertNotIn('Refused:', cli.stdout)
            rows = [json.loads(line[line.index('{"identity"'):])
                    for line in cli.stdout.splitlines()
                    if '{"identity"' in line]
            self.assertEqual(len(rows), 2)
            with open(second, 'rb') as stream:
                written = json.load(stream)
            for row in rows:
                self.assertEqual(sorted((item['item_reference'],
                                         item['amount'])
                                        for item in row['current_owner']['items']),
                                 [(532, 2), (812, 995)])
                self.assertEqual(row['committed_overrides'],
                                 written['committed'])
                self.assertEqual(row['quest_requests'], written['requests'])
                self.assertEqual((row['walker']['x'], row['walker']['y']),
                                 (written['walker']['x'],
                                  written['walker']['y']))
            wrong_doc = os.path.join(ROOT, wrong)
            before_sha = sha(second)
            held = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', second], cwd=ROOT,
                input='\n'.join(['inspect', 'load ' + wrong_doc, 'inspect',
                                 'load ' + second, 'inspect', 'quit']) + '\n',
                capture_output=True, text=True, timeout=300)
            self.assertEqual(held.returncode, 0, held.stderr)
            self.assertIn('post-8390 branch', held.stdout)
            held_rows = [json.loads(line[line.index('{"identity"'):])
                         for line in held.stdout.splitlines()
                         if '{"identity"' in line]
            self.assertEqual(len(held_rows), 3)
            self.assertEqual(held_rows[1]['current_owner'],
                             held_rows[0]['current_owner'])
            self.assertEqual(held_rows[2]['current_owner'],
                             held_rows[0]['current_owner'])
            self.assertEqual(sha(second), before_sha)
            jobs.append({'label': label, 'writer_pid': writer['pid'],
                         'graphical_pid': fresh['pid'],
                         'first_sha256': sha(first),
                         'second_sha256': before_sha,
                         'cli_rows': len(rows)})
        self.assertNotEqual(jobs[0]['second_sha256'],
                            jobs[1]['second_sha256'])
        manifest = {'pid': os.getpid(), 'jobs': jobs}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C456 requires ZLATO2RE_TK_UI=1')
    def test_c456_fresh_repeat_choice_conservation(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C456_OUT',
            os.path.join(ROOT, 'runs', 'iteration2584-c456')))
        os.makedirs(out_dir, exist_ok=True)
        jobs = []
        for label, writer_dir in (
                ('branch7634', 'runs/iteration2582-c455/branch7634'),
                ('branch7635', 'runs/iteration2582-c455/branch7635')):
            child_dir = os.path.join(out_dir, label)
            os.makedirs(child_dir, exist_ok=True)
            saved = os.path.join(ROOT, writer_dir,
                                 'saved-as-schema26.journey')
            shutil.copyfile(saved, os.path.join(child_dir,
                                                'earned-schema26.journey'))
            env = dict(os.environ, ZLATO2RE_TK_UI='1',
                       ZLATO2RE_JOURNEY_AUDIO='0')
            result = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', 'repeat-choice', child_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            with open(os.path.join(child_dir, 'stdout.log'), 'wb') as s:
                s.write(result.stdout)
            with open(os.path.join(child_dir, 'stderr.log'), 'wb') as s:
                s.write(result.stderr)
            self.assertEqual(result.returncode, 0,
                             result.stderr[-2000:].decode('utf-8', 'replace'))
            with open(os.path.join(child_dir, 'repeat-choice.json'),
                      encoding='utf-8') as stream:
                child = json.load(stream)
            self.assertEqual([name for name, *_ in child['events']],
                             ['restored', 'page8390', 'continued',
                              'dismissed'])
            self.assertEqual(child['handler']['keys'], [7646, 7634 if
                                                        label == 'branch7634'
                                                        else 7635])
            self.assertEqual(sha(os.path.join(
                child_dir, 'earned-schema26.journey')), sha(saved))
            jobs.append({'label': label, 'pid': child['pid'],
                         'argv': child['argv'], 'cwd': child['cwd'],
                         'handler': child['handler'],
                         'input_sha256': sha(saved),
                         'stdout_sha256': sha(os.path.join(
                             child_dir, 'stdout.log')),
                         'stderr_sha256': sha(os.path.join(
                             child_dir, 'stderr.log')),
                         'events': [name for name, *_ in child['events']]})
        manifest = {'pid': os.getpid(), 'jobs': jobs,
                    'source_hashes': {
                        'input_play': sha(os.path.join(
                            ROOT, 'replay', 'input_play.py')),
                        'test': sha(os.path.abspath(__file__))}}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C455 requires ZLATO2RE_TK_UI=1')
    def test_c455_independent_graphical_and_cli_readers(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C455_OUT',
            os.path.join(ROOT, 'runs', 'iteration2583-c455')))
        os.makedirs(out_dir, exist_ok=True)
        jobs = []
        for label, writer_dir, fresh_mode, fresh_file in (
                ('branch7634', 'runs/iteration2582-c455/branch7634',
                 'reward-fresh', 'earned-schema26.journey'),
                ('branch7635', 'runs/iteration2582-c455/branch7635',
                 'branch7635-fresh', 'earned-schema26-branch7635.journey')):
            saved = os.path.join(ROOT, writer_dir, 'saved-as-schema26.journey')
            child_dir = os.path.join(out_dir, label)
            os.makedirs(child_dir, exist_ok=True)
            shutil.copyfile(saved, os.path.join(child_dir, fresh_file))
            env = dict(os.environ, ZLATO2RE_TK_UI='1',
                       ZLATO2RE_JOURNEY_AUDIO='0')
            graphical = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', fresh_mode, child_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            with open(os.path.join(child_dir, 'graphical.stdout.log'),
                      'wb') as s:
                s.write(graphical.stdout)
            with open(os.path.join(child_dir, 'graphical.stderr.log'),
                      'wb') as s:
                s.write(graphical.stderr)
            self.assertEqual(graphical.returncode, 0,
                             graphical.stderr[-2000:].decode('utf-8', 'replace'))
            fresh_name = ('reward-fresh.json' if fresh_mode == 'reward-fresh'
                          else 'branch7635-fresh.json')
            with open(os.path.join(child_dir, fresh_name),
                      encoding='utf-8') as stream:
                fresh = json.load(stream)
            self.assertEqual(fresh['handler']['calls'], 0)
            self.assertIn('no-regrant',
                          [name for name, *_ in fresh['events']])
            cli = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', saved], cwd=ROOT,
                input='inspect\nopen\ninspect\nquit\n',
                capture_output=True, text=True, timeout=300)
            self.assertEqual(cli.returncode, 0, cli.stderr)
            self.assertNotIn('Refused:', cli.stdout)
            rows = [json.loads(line[line.index('{"identity"'):])
                    for line in cli.stdout.splitlines()
                    if '{"identity"' in line]
            self.assertEqual(len(rows), 2)
            for row in rows:
                self.assertEqual(sorted((item['item_reference'],
                                         item['amount'])
                                        for item in row['current_owner']['items']),
                                 [(532, 2), (812, 995)])
                with open(saved, 'rb') as stream:
                    written = json.load(stream)
                self.assertEqual(row['committed_overrides'],
                                 written['committed'])
                self.assertEqual(row['quest_requests'], written['requests'])
                self.assertEqual((row['walker']['x'], row['walker']['y']),
                                 (written['walker']['x'],
                                  written['walker']['y']))
            before_sha = sha(saved)
            wrong = os.path.join(ROOT, (
                'runs/iteration2578-c453/earned-schema26-branch7635.journey'
                if label == 'branch7634' else
                'runs/iteration2571-c450/earned-schema26.journey'))
            held = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', saved], cwd=ROOT,
                input='\n'.join(['inspect', 'load ' + wrong, 'inspect',
                                 'load ' + saved, 'inspect', 'quit']) + '\n',
                capture_output=True, text=True, timeout=300)
            self.assertEqual(held.returncode, 0, held.stderr)
            self.assertIn('post-8390 branch', held.stdout)
            held_rows = [json.loads(line[line.index('{"identity"'):])
                         for line in held.stdout.splitlines()
                         if '{"identity"' in line]
            self.assertEqual(len(held_rows), 3)
            self.assertEqual(held_rows[1]['current_owner'],
                             held_rows[0]['current_owner'])
            self.assertEqual(held_rows[2]['current_owner'],
                             held_rows[0]['current_owner'])
            self.assertEqual(sha(saved), before_sha)
            jobs.append({'label': label,
                         'saved_sha256': sha(saved),
                         'graphical_pid': fresh['pid'],
                         'graphical_events': [name for name, *_ in
                                              fresh['events']],
                         'cli_rows': len(rows),
                         'cli_stdout_sha256': hashlib.sha256(
                             cli.stdout.encode('utf-8')).hexdigest()})
        self.assertNotEqual(jobs[0]['saved_sha256'], jobs[1]['saved_sha256'])
        manifest = {'pid': os.getpid(), 'jobs': jobs}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C455 requires ZLATO2RE_TK_UI=1')
    def test_c455_visible_save_as_after_restart_both_branches(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C455_OUT',
            os.path.join(ROOT, 'runs', 'iteration2582-c455')))
        os.makedirs(out_dir, exist_ok=True)
        jobs = []
        for label, valid_name, wrong_name in (
                ('branch7634',
                 'runs/iteration2571-c450/earned-schema26.journey',
                 'runs/iteration2578-c453/earned-schema26-branch7635.journey'),
                ('branch7635',
                 'runs/iteration2578-c453/earned-schema26-branch7635.journey',
                 'runs/iteration2571-c450/earned-schema26.journey')):
            child_dir = os.path.join(out_dir, label)
            os.makedirs(child_dir, exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, valid_name),
                            os.path.join(child_dir,
                                         'earned-schema26.journey'))
            shutil.copyfile(os.path.join(ROOT, wrong_name),
                            os.path.join(child_dir,
                                         'altered-branch-schema26.journey'))
            env = dict(os.environ, ZLATO2RE_TK_UI='1',
                       ZLATO2RE_JOURNEY_AUDIO='0',
                       ZLATO2RE_C455_SAVE_AS='1')
            result = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', 'post-readmit', child_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            with open(os.path.join(child_dir, 'stdout.log'), 'wb') as s:
                s.write(result.stdout)
            with open(os.path.join(child_dir, 'stderr.log'), 'wb') as s:
                s.write(result.stderr)
            self.assertEqual(result.returncode, 0,
                             result.stderr[-2000:].decode('utf-8', 'replace'))
            with open(os.path.join(child_dir, 'post-readmit.json'),
                      encoding='utf-8') as stream:
                child = json.load(stream)
            self.assertEqual([name for name, *_ in child['events']][-1],
                             'saved-as')
            output = os.path.join(child_dir, 'saved-as-schema26.journey')
            jobs.append({'label': label, 'pid': child['pid'],
                         'argv': child['argv'], 'cwd': child['cwd'],
                         'input_sha256': sha(os.path.join(
                             child_dir, 'earned-schema26.journey')),
                         'output_sha256': sha(output),
                         'stdout_sha256': sha(os.path.join(
                             child_dir, 'stdout.log')),
                         'stderr_sha256': sha(os.path.join(
                             child_dir, 'stderr.log')),
                         'events': child['events']})
        self.assertNotEqual(jobs[0]['output_sha256'],
                            jobs[1]['output_sha256'])
        manifest = {'pid': os.getpid(), 'jobs': jobs,
                    'source_hashes': {
                        'input_play': sha(os.path.join(
                            ROOT, 'replay', 'input_play.py')),
                        'test': sha(os.path.abspath(__file__))}}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C454 requires ZLATO2RE_TK_UI=1')
    def test_c454_both_branches_post_restart_fresh_continuity(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C454_OUT',
            os.path.join(ROOT, 'runs', 'iteration2581-c454')))
        os.makedirs(out_dir, exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0')
        jobs = []
        for label, valid_name, wrong_name, fresh_mode, fresh_event in (
                ('branch7634',
                 'runs/iteration2571-c450/earned-schema26.journey',
                 'runs/iteration2578-c453/earned-schema26-branch7635.journey',
                 'reward-fresh', 'no-regrant'),
                ('branch7635',
                 'runs/iteration2578-c453/earned-schema26-branch7635.journey',
                 'runs/iteration2571-c450/earned-schema26.journey',
                 'branch7635-fresh', 'no-regrant')):
            child_dir = os.path.join(out_dir, label)
            os.makedirs(child_dir, exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, valid_name),
                            os.path.join(child_dir,
                                         'earned-schema26.journey'))
            shutil.copyfile(os.path.join(ROOT, valid_name),
                            os.path.join(
                                child_dir,
                                'earned-schema26-branch7635.journey'))
            shutil.copyfile(os.path.join(ROOT, wrong_name),
                            os.path.join(child_dir,
                                         'altered-branch-schema26.journey'))
            result = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', 'post-readmit', child_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            self.assertEqual(result.returncode, 0,
                             result.stderr[-2000:].decode('utf-8', 'replace'))
            with open(os.path.join(child_dir, 'post-readmit.json'),
                      encoding='utf-8') as stream:
                child = json.load(stream)
            self.assertEqual([name for name, *_ in child['events']],
                             ['before', 'loaded', 'refused', 'retried',
                              'reopened'])
            fresh = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', fresh_mode, child_dir], cwd=ROOT, env=env,
                capture_output=True, timeout=600)
            self.assertEqual(fresh.returncode, 0,
                             fresh.stderr[-2000:].decode('utf-8', 'replace'))
            fresh_name = ('reward-fresh.json' if fresh_mode == 'reward-fresh'
                          else 'branch7635-fresh.json')
            with open(os.path.join(child_dir, fresh_name),
                      encoding='utf-8') as stream:
                fresh_child = json.load(stream)
            self.assertNotEqual(fresh_child['pid'], child['pid'])
            self.assertEqual(fresh_child['handler']['calls'], 0)
            self.assertIn(fresh_event, [name for name, *_ in
                                        fresh_child['events']])
            jobs.append({'label': label, 'pid': child['pid'],
                         'fresh_pid': fresh_child['pid'],
                         'document_sha256': sha(os.path.join(
                             child_dir, 'earned-schema26.journey')),
                         'events': child['events'],
                         'fresh_events': [name for name, *_ in
                                          fresh_child['events']]})
        self.assertNotEqual(jobs[0]['document_sha256'],
                            jobs[1]['document_sha256'])
        manifest = {'pid': os.getpid(), 'jobs': jobs,
                    'source_hashes': {
                        'input_play': sha(os.path.join(
                            ROOT, 'replay', 'input_play.py')),
                        'test': sha(os.path.abspath(__file__))}}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C454 requires ZLATO2RE_TK_UI=1')
    def test_c454_post_readmit_same_toplevel_load(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C454_OUT',
            os.path.join(ROOT, 'runs', 'iteration2580-c454')))
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(os.path.join(
            ROOT, 'runs/iteration2571-c450/earned-schema26.journey'),
                        os.path.join(out_dir, 'earned-schema26.journey'))
        shutil.copyfile(os.path.join(
            ROOT, 'runs/iteration2578-c453/earned-schema26-branch7635.journey'),
                        os.path.join(out_dir, 'altered-branch-schema26.journey'))
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0')
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'post-readmit', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'post-readmit.stdout.log'),
                  'wb') as s:
            s.write(result.stdout)
        with open(os.path.join(out_dir, 'post-readmit.stderr.log'),
                  'wb') as s:
            s.write(result.stderr)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'post-readmit.json'),
                  encoding='utf-8') as stream:
            child = json.load(stream)
        self.assertNotEqual(child['pid'], os.getpid())
        self.assertEqual([name for name, *_ in child['events']],
                         ['before', 'loaded', 'refused', 'retried',
                          'reopened'])
        manifest = {'pid': os.getpid(), 'child_pid': child['pid'],
                    'argv': child['argv'], 'cwd': child['cwd'],
                    'returncode': result.returncode,
                    'saved26_sha256': sha(os.path.join(
                        out_dir, 'earned-schema26.journey')),
                    'wrong26_sha256': sha(os.path.join(
                        out_dir, 'altered-branch-schema26.journey')),
                    'streams': {'stdout_sha256': sha(os.path.join(
                        out_dir, 'post-readmit.stdout.log')),
                                'stderr_sha256': sha(os.path.join(
                                    out_dir, 'post-readmit.stderr.log'))},
                    'source_hashes': {
                        'input_play': sha(os.path.join(
                            ROOT, 'replay', 'input_play.py')),
                        'test': sha(os.path.abspath(__file__))},
                    'child': child}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C454 requires ZLATO2RE_TK_UI=1')
    def test_c454_restart_capital_provenance_refusal_both_branches(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C454_OUT',
            os.path.join(ROOT, 'runs', 'iteration2579-c454')))
        os.makedirs(out_dir, exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0')
        jobs = []
        for label, source_name, wrong_name in (
                ('branch7634', 'runs/iteration2571-c450/earned-schema26.journey',
                 'runs/iteration2578-c453/earned-schema26-branch7635.journey'),
                ('branch7635',
                 'runs/iteration2578-c453/earned-schema26-branch7635.journey',
                 'runs/iteration2571-c450/earned-schema26.journey')):
            child_dir = os.path.join(out_dir, label)
            os.makedirs(child_dir, exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, source_name),
                            os.path.join(child_dir,
                                         'earned-schema26.journey'))
            shutil.copyfile(os.path.join(ROOT, wrong_name),
                            os.path.join(child_dir,
                                         'altered-branch-schema26.journey'))
            result = subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 '--child', 'inventory-restart', child_dir], cwd=ROOT,
                env=env, capture_output=True, timeout=600)
            with open(os.path.join(child_dir, 'stdout.log'), 'wb') as s:
                s.write(result.stdout)
            with open(os.path.join(child_dir, 'stderr.log'), 'wb') as s:
                s.write(result.stderr)
            self.assertEqual(result.returncode, 0, result.stderr[-2000:].decode(
                'utf-8', 'replace'))
            with open(os.path.join(child_dir, 'inventory-restart.json'),
                      encoding='utf-8') as stream:
                child = json.load(stream)
            self.assertEqual([name for name, *_ in child['events']],
                             ['earned', 'restarted', 'load-refused',
                              'reopened'])
            jobs.append({
                'label': label, 'pid': child['pid'],
                'parent_pid': child['parent_pid'],
                'argv': child['argv'], 'cwd': child['cwd'],
                'source_sha256': sha(os.path.join(child_dir,
                                                 'earned-schema26.journey')),
                'wrong_sha256': sha(os.path.join(
                    child_dir, 'altered-branch-schema26.journey')),
                'stdout_sha256': sha(os.path.join(child_dir, 'stdout.log')),
                'stderr_sha256': sha(os.path.join(child_dir, 'stderr.log')),
                'events': child['events']})
        self.assertNotEqual(jobs[0]['pid'], jobs[1]['pid'])
        self.assertNotEqual(jobs[0]['source_sha256'],
                            jobs[1]['source_sha256'])
        manifest = {'pid': os.getpid(), 'jobs': jobs,
                    'source_hashes': {
                        'input_play': sha(os.path.join(
                            ROOT, 'replay', 'input_play.py')),
                        'placed_terminal': sha(os.path.join(
                            ROOT, 'replay', 'placed_terminal.py')),
                        'test': sha(os.path.abspath(__file__))}}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C453 requires ZLATO2RE_TK_UI=1')
    def test_c453_branch7635_producer_and_held_guard(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C453_OUT',
            os.path.join(ROOT, 'runs', 'iteration2577-c453')))
        os.makedirs(out_dir, exist_ok=True)
        source29 = 'runs/iteration2568-c449/earned-schema29.journey'
        shutil.copyfile(os.path.join(ROOT, source29),
                        os.path.join(out_dir, 'earned-schema29.journey'))
        shutil.copyfile(os.path.join(
            ROOT, 'runs/iteration2571-c450/earned-schema26.journey'),
                        os.path.join(out_dir, 'earned-schema26.journey'))
        self.assertEqual(sha(os.path.join(ROOT, source29)),
                         'c47637f72474d2c9fbaaeb54cf0342e3f86704b235f2f671622e97a1dc281c2c')
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0')
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'branch7635', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'branch7635.stdout.log'),
                  'wb') as s:
            s.write(result.stdout)
        with open(os.path.join(out_dir, 'branch7635.stderr.log'),
                  'wb') as s:
            s.write(result.stderr)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'branch7635.json'),
                  encoding='utf-8') as stream:
            child = json.load(stream)
        self.assertNotEqual(child['pid'], os.getpid())
        self.assertEqual([name for name, *_ in child['events']],
                         ['page7644', 'page8390', 'page7648', 'dismissed',
                          'saved', 'refused', 'retried'])
        fresh = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'branch7635-fresh', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'branch7635-fresh.stdout.log'),
                  'wb') as s:
            s.write(fresh.stdout)
        with open(os.path.join(out_dir, 'branch7635-fresh.stderr.log'),
                  'wb') as s:
            s.write(fresh.stderr)
        self.assertEqual(fresh.returncode, 0, fresh.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'branch7635-fresh.json'),
                  encoding='utf-8') as stream:
            fresh_child = json.load(stream)
        self.assertNotEqual(fresh_child['pid'], child['pid'])
        self.assertEqual(fresh_child['handler'], {'calls': 0, 'keys': []})
        self.assertEqual([name for name, *_ in fresh_child['events']],
                         ['restored', 'inventory', 'no-regrant'])
        fresh_inventory = next(item for name, item, *_ in
                               fresh_child['events'] if name == 'inventory')
        self.assertEqual(fresh_inventory['rows'],
                         ['1. Деньги  x995',
                          '2. Качественный стальной меч  x2'])
        self.assertEqual(fresh_inventory['total'],
                         ['Carried total: 40 native units (4 kg) '
                          'from 2 owned row(s)'])
        self.assertEqual(fresh_child['saved26_sha256'],
                         '2d7b3466af69e970ffe7b003d8c04b5ce3ea0ab2ed3281db1ab8ade2a415191e')
        manifest = {
            'pid': os.getpid(), 'child_pid': child['pid'],
            'fresh_child_pid': fresh_child['pid'],
            'argv': [sys.executable, os.path.abspath(__file__),
                     '--child', 'branch7635', out_dir],
            'cwd': ROOT, 'returncode': result.returncode,
            'source29_sha256': sha(os.path.join(
                out_dir, 'earned-schema29.journey')),
            'saved26_sha256': sha(os.path.join(
                out_dir, 'earned-schema26-branch7635.journey')),
            'wrong26_sha256': sha(os.path.join(
                out_dir, 'earned-schema26.journey')),
            'streams': {'stdout_sha256': sha(os.path.join(
                out_dir, 'branch7635.stdout.log')),
                        'stderr_sha256': sha(os.path.join(
                            out_dir, 'branch7635.stderr.log')),
                        'fresh_stdout_sha256': sha(os.path.join(
                            out_dir, 'branch7635-fresh.stdout.log')),
                        'fresh_stderr_sha256': sha(os.path.join(
                            out_dir, 'branch7635-fresh.stderr.log'))},
            'source_hashes': {'test': sha(os.path.abspath(__file__))},
            'fresh_child': fresh_child}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C452 requires ZLATO2RE_TK_UI=1')
    def test_c452_inventory_restart_lifecycle(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C452_OUT',
            os.path.join(ROOT, 'runs', 'iteration2575-c452')))
        os.makedirs(out_dir, exist_ok=True)
        source = 'runs/iteration2571-c450/earned-schema26.journey'
        shutil.copyfile(os.path.join(ROOT, source),
                        os.path.join(out_dir, 'earned-schema26.journey'))
        self.assertEqual(sha(os.path.join(ROOT, source)),
                         'b1a6eff711f62a5eeb5346a71b4cb57189c78713d106f109ca65ca6800e00d24')
        invalid = 'runs/iteration2571-c450/altered-branch-schema26.journey'
        shutil.copyfile(os.path.join(ROOT, invalid),
                        os.path.join(out_dir,
                                     'altered-branch-schema26.journey'))
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0')
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'inventory-restart', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'inventory-restart.stdout.log'),
                  'wb') as s:
            s.write(result.stdout)
        with open(os.path.join(out_dir, 'inventory-restart.stderr.log'),
                  'wb') as s:
            s.write(result.stderr)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'inventory-restart.json'),
                  encoding='utf-8') as stream:
            child = json.load(stream)
        self.assertNotEqual(child['pid'], os.getpid())
        self.assertEqual([name for name, *_ in child['events']],
                         ['earned', 'restarted', 'load-refused',
                          'reopened'])
        fresh = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'inventory-fresh', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'inventory-fresh.stdout.log'),
                  'wb') as s:
            s.write(fresh.stdout)
        with open(os.path.join(out_dir, 'inventory-fresh.stderr.log'),
                  'wb') as s:
            s.write(fresh.stderr)
        self.assertEqual(fresh.returncode, 0, fresh.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'inventory-fresh.json'),
                  encoding='utf-8') as stream:
            fresh_child = json.load(stream)
        self.assertNotEqual(fresh_child['pid'], child['pid'])
        self.assertEqual(fresh_child['handler']['calls'], 0)
        self.assertEqual([name for name, *_ in fresh_child['events']],
                         ['restored', 'sword-detail'])
        earned_rows = next(item['rows'] for name, item, *_ in child['events']
                           if name == 'earned')
        fresh_rows = next(item['rows'] for name, item, *_ in
                          fresh_child['events'] if name == 'restored')
        self.assertEqual(fresh_rows, earned_rows)
        earned_total = next(item['total'] for name, item, *_ in child['events']
                           if name == 'earned')
        fresh_total = ['Carried total: 40 native units (4 kg) from 2 owned row(s)']
        self.assertEqual(fresh_total, earned_total)
        manifest = {
            'pid': os.getpid(), 'child_pid': child['pid'],
            'fresh_child_pid': fresh_child['pid'],
            'argv': [sys.executable, os.path.abspath(__file__),
                     '--child', 'inventory-restart', out_dir],
            'cwd': ROOT, 'returncode': result.returncode,
            'document_sha256': sha(os.path.join(
                out_dir, 'earned-schema26.journey')),
            'streams': {'stdout_sha256': sha(os.path.join(
                out_dir, 'inventory-restart.stdout.log')),
                        'stderr_sha256': sha(os.path.join(
                            out_dir, 'inventory-restart.stderr.log')),
                        'fresh_stdout_sha256': sha(os.path.join(
                            out_dir, 'inventory-fresh.stdout.log')),
                        'fresh_stderr_sha256': sha(os.path.join(
                            out_dir, 'inventory-fresh.stderr.log'))},
            'source_hashes': {'test': sha(os.path.abspath(__file__)),
                              'input_play': sha(os.path.join(
                                  ROOT, 'replay', 'input_play.py'))},
            'fresh_child': fresh_child}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C451 requires ZLATO2RE_TK_UI=1')
    def test_c451_earned_schema26_inventory_consumer(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C451_OUT',
            os.path.join(ROOT, 'runs', 'iteration2574-c451')))
        os.makedirs(out_dir, exist_ok=True)
        source = 'runs/iteration2571-c450/earned-schema26.journey'
        shutil.copyfile(os.path.join(ROOT, source),
                        os.path.join(out_dir, 'earned-schema26.journey'))
        self.assertEqual(sha(os.path.join(ROOT, source)),
                         'b1a6eff711f62a5eeb5346a71b4cb57189c78713d106f109ca65ca6800e00d24')
        bad_source = 'runs/iteration2571-c450/altered-branch-schema26.journey'
        shutil.copyfile(os.path.join(ROOT, bad_source),
                        os.path.join(out_dir, 'altered-branch-schema26.journey'))
        self.assertEqual(sha(os.path.join(ROOT, bad_source)),
                         '2d7b3466af69e970ffe7b003d8c04b5ce3ea0ab2ed3281db1ab8ade2a415191e')
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0')
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'inventory', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'inventory.stdout.log'), 'wb') as s:
            s.write(result.stdout)
        with open(os.path.join(out_dir, 'inventory.stderr.log'), 'wb') as s:
            s.write(result.stderr)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'inventory.json'),
                  encoding='utf-8') as stream:
            child = json.load(stream)
        self.assertNotEqual(child['pid'], os.getpid())
        self.assertEqual([name for name, *_ in child['events']],
                         ['opened', 'refused', 'retried',
                          'held-refused', 'held-retried'])
        fresh = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'inventory-fresh', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'inventory-fresh.stdout.log'),
                  'wb') as s:
            s.write(fresh.stdout)
        with open(os.path.join(out_dir, 'inventory-fresh.stderr.log'),
                  'wb') as s:
            s.write(fresh.stderr)
        self.assertEqual(fresh.returncode, 0, fresh.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'inventory-fresh.json'),
                  encoding='utf-8') as stream:
            fresh_child = json.load(stream)
        self.assertNotEqual(fresh_child['pid'], child['pid'])
        self.assertEqual(fresh_child['handler']['calls'], 0)
        self.assertEqual([name for name, *_ in fresh_child['events']],
                         ['restored', 'sword-detail'])
        manifest = {
            'pid': os.getpid(), 'child_pid': child['pid'],
            'fresh_child_pid': fresh_child['pid'],
            'argv': [sys.executable, os.path.abspath(__file__),
                     '--child', 'inventory', out_dir],
            'cwd': ROOT, 'returncode': result.returncode,
            'document_sha256': sha(os.path.join(
                out_dir, 'earned-schema26.journey')),
            'invalid_document_sha256': sha(os.path.join(
                out_dir, 'altered-branch-schema26.journey')),
            'streams': {
                'stdout_sha256': sha(os.path.join(
                    out_dir, 'inventory.stdout.log')),
                'stderr_sha256': sha(os.path.join(
                    out_dir, 'inventory.stderr.log')),
                'fresh_stdout_sha256': sha(os.path.join(
                    out_dir, 'inventory-fresh.stdout.log')),
                'fresh_stderr_sha256': sha(os.path.join(
                    out_dir, 'inventory-fresh.stderr.log'))},
            'fresh_child': fresh_child}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    @unittest.skipUnless(GATE, 'C450 requires ZLATO2RE_TK_UI=1')
    def test_c450_production_reward_and_schema26_save(self):
        out_dir = os.path.abspath(os.environ.get(
            'ZLATO2RE_C450_OUT',
            os.path.join(ROOT, 'runs', 'iteration2571-c450')))
        os.makedirs(out_dir, exist_ok=True)
        source29 = ('runs/iteration2568-c449/earned-schema29.journey')
        shutil.copyfile(os.path.join(ROOT, source29),
                        os.path.join(out_dir, 'earned-schema29.journey'))
        self.assertEqual(sha(os.path.join(
            ROOT, source29)),
            'c47637f72474d2c9fbaaeb54cf0342e3f86704b235f2f671622e97a1dc281c2c')
        env = dict(os.environ, ZLATO2RE_TK_UI='1',
                   ZLATO2RE_JOURNEY_AUDIO='0')
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'reward', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'reward.stdout.log'), 'wb') as stream:
            stream.write(result.stdout)
        with open(os.path.join(out_dir, 'reward.stderr.log'), 'wb') as stream:
            stream.write(result.stderr)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'reward.json'),
                  encoding='utf-8') as stream:
            child = json.load(stream)
        self.assertEqual(child['handler']['keys'], [7646, 7634])
        self.assertNotEqual(child['pid'], os.getpid())
        names = [name for name, *_ in child['events']]
        self.assertEqual(names, ['restored', 'page7644', 'page8390',
                                 'granted', 'dismissed', 'saved26',
                                 'held-refused', 'held-retried'])
        fresh = subprocess.run(
            [sys.executable, os.path.abspath(__file__),
             '--child', 'reward-fresh', out_dir], cwd=ROOT, env=env,
            capture_output=True, timeout=600)
        with open(os.path.join(out_dir, 'reward-fresh.stdout.log'), 'wb') as s:
            s.write(fresh.stdout)
        with open(os.path.join(out_dir, 'reward-fresh.stderr.log'), 'wb') as s:
            s.write(fresh.stderr)
        self.assertEqual(fresh.returncode, 0, fresh.stderr[-2000:].decode(
            'utf-8', 'replace'))
        with open(os.path.join(out_dir, 'reward-fresh.json'),
                  encoding='utf-8') as stream:
            fresh_child = json.load(stream)
        self.assertNotEqual(fresh_child['pid'], child['pid'])
        self.assertEqual(fresh_child['handler']['calls'], 0)
        self.assertEqual([name for name, *_ in fresh_child['events']],
                         ['restored', 'no-regrant'])
        manifest = {
            'pid': os.getpid(), 'child_pid': child['pid'],
            'argv': [sys.executable, os.path.abspath(__file__),
                     '--child', 'reward', out_dir],
            'cwd': ROOT, 'returncode': result.returncode,
            'source29_sha256': sha(os.path.join(
                out_dir, 'earned-schema29.journey')),
            'fresh_child_pid': fresh_child['pid'],
            'invalid26_sha256': child['invalid26_sha256'],
            'streams': {
                'stdout_sha256': sha(os.path.join(
                    out_dir, 'reward.stdout.log')),
                'stderr_sha256': sha(os.path.join(
                    out_dir, 'reward.stderr.log')),
                'fresh_stdout_sha256': sha(os.path.join(
                    out_dir, 'reward-fresh.stdout.log')),
                'fresh_stderr_sha256': sha(os.path.join(
                    out_dir, 'reward-fresh.stderr.log'))},
            'source_hashes': {
                'test': sha(os.path.abspath(__file__)),
                'input_play': sha(os.path.join(ROOT, 'replay',
                                               'input_play.py')),
                'placed_terminal': sha(os.path.join(
                    ROOT, 'replay', 'placed_terminal.py'))},
            'child': child, 'fresh_child': fresh_child}
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)



if __name__ == '__main__':
    if '--child' in sys.argv:
        index = sys.argv.index('--child')
        mode = sys.argv[index + 1]
        out_dir = sys.argv[index + 2]
        case = _ChildCase()
        CHILD_CASE[0] = case
        if mode == 'producer':
            producer_child(case, out_dir)
        elif mode == 'fresh':
            fresh_child(case, out_dir)
        elif mode == 'continuous-producer':
            producer_child(case, out_dir)
        elif mode == 'continuous-fresh':
            continuous_fresh_child(case, out_dir)
        elif mode == 'reward':
            reward_child(case, out_dir)
        elif mode == 'reward-fresh':
            reward_fresh_child(case, out_dir)
        elif mode == 'inventory':
            inventory_child(case, out_dir)
        elif mode == 'inventory-fresh':
            inventory_fresh_child(case, out_dir)
        elif mode == 'inventory-restart':
            inventory_restart_child(case, out_dir)
        elif mode == 'branch7635':
            branch7635_child(case, out_dir)
        elif mode == 'branch7635-fresh':
            branch7635_fresh_child(case, out_dir)
        elif mode == 'post-readmit':
            post_readmit_child(case, out_dir)
        elif mode == 'repeat-choice':
            repeat_choice_child(case, out_dir)
        else:
            raise SystemExit('unknown child mode')
    else:
        unittest.main()
